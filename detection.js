"""
models/train_transfer.py
────────────────────────
Fine-tunes MobileNetV2 or EfficientNetB0 on the malaria cell dataset.

Usage:
    # EfficientNetB0 (default — best accuracy)
    python models/train_transfer.py --model efficientnetb0

    # MobileNetV2
    python models/train_transfer.py --model mobilenetv2

    # Full options
    python models/train_transfer.py \
        --model     efficientnetb0 \
        --data_dir  data/ \
        --save_dir  models/weights/ \
        --epochs    25 \
        --batch     32 \
        --unfreeze  20
"""

import argparse
import json
import os
from pathlib import Path

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"

import tensorflow as tf
from tensorflow.keras import layers, models, callbacks, optimizers
from tensorflow.keras.preprocessing.image import ImageDataGenerator


IMG_SIZE = (224, 224)
INPUT_SHAPE = (224, 224, 3)


def build_transfer_model(model_name: str, unfreeze_last_n: int = 20) -> tf.keras.Model:
    """
    Builds a transfer-learning model:
      1. Load ImageNet-pretrained base (no top).
      2. Freeze all base layers.
      3. Unfreeze the last `unfreeze_last_n` layers for fine-tuning.
      4. Add GlobalAveragePooling + Dense head.

    Parameters
    ----------
    model_name : str
        "mobilenetv2" or "efficientnetb0"
    unfreeze_last_n : int
        Number of base layers to unfreeze for fine-tuning.
    """
    if model_name == "mobilenetv2":
        base = tf.keras.applications.MobileNetV2(
            input_shape=INPUT_SHAPE, include_top=False, weights="imagenet"
        )
        preprocess_fn = tf.keras.applications.mobilenet_v2.preprocess_input
    elif model_name == "efficientnetb0":
        base = tf.keras.applications.EfficientNetB0(
            input_shape=INPUT_SHAPE, include_top=False, weights="imagenet"
        )
        preprocess_fn = tf.keras.applications.efficientnet.preprocess_input
    else:
        raise ValueError(f"Unknown model: {model_name}")

    # Freeze base
    base.trainable = False

    # Unfreeze last N layers
    for layer in base.layers[-unfreeze_last_n:]:
        if not isinstance(layer, layers.BatchNormalization):
            layer.trainable = True

    # Build model
    inp = layers.Input(shape=INPUT_SHAPE)
    x = layers.Lambda(preprocess_fn, name="preprocess")(inp)
    x = base(x, training=False)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dense(256, activation="relu")(x)
    x = layers.Dropout(0.4)(x)
    out = layers.Dense(1, activation="sigmoid", name="output")(x)

    return models.Model(inp, out, name=f"MalariaNet_{model_name.title()}")


def get_data_generators(data_dir: Path, batch_size: int):
    train_aug = ImageDataGenerator(
        rescale=1.0 / 255,
        horizontal_flip=True,
        vertical_flip=True,
        rotation_range=20,
        zoom_range=0.15,
        brightness_range=(0.8, 1.2),
        shear_range=0.1,
    )
    val_aug = ImageDataGenerator(rescale=1.0 / 255)

    train_gen = train_aug.flow_from_directory(
        str(data_dir / "train"), target_size=IMG_SIZE, batch_size=batch_size, class_mode="binary", shuffle=True,
    )
    val_gen = val_aug.flow_from_directory(
        str(data_dir / "validation"), target_size=IMG_SIZE, batch_size=batch_size, class_mode="binary", shuffle=False,
    )
    return train_gen, val_gen


def train(
    model_name: str, data_dir: str, save_dir: str,
    epochs: int, batch_size: int, lr: float, unfreeze_last_n: int,
):
    save_path = Path(save_dir)
    save_path.mkdir(parents=True, exist_ok=True)
    metrics_dir = Path("models/metrics")
    metrics_dir.mkdir(parents=True, exist_ok=True)

    print(f"\n── Building {model_name.title()} ──────────────────────────")
    model = build_transfer_model(model_name, unfreeze_last_n)
    model.summary()

    model.compile(
        optimizer=optimizers.Adam(learning_rate=lr),
        loss="binary_crossentropy",
        metrics=["accuracy", tf.keras.metrics.AUC(name="auc")],
    )

    train_gen, val_gen = get_data_generators(Path(data_dir), batch_size)

    weights_file = save_path / f"{model_name}.h5"
    cbs = [
        callbacks.EarlyStopping(monitor="val_accuracy", patience=5, restore_best_weights=True, verbose=1),
        callbacks.ReduceLROnPlateau(monitor="val_loss", factor=0.5, patience=3, verbose=1),
        callbacks.ModelCheckpoint(str(weights_file), save_best_only=True, monitor="val_accuracy", verbose=1),
        callbacks.TensorBoard(log_dir=f"logs/{model_name}", histogram_freq=1),
    ]

    # Phase 1 — frozen base
    print(f"\n── Phase 1: Frozen base ({epochs // 2} epochs) ──────────────")
    history1 = model.fit(train_gen, epochs=epochs // 2, validation_data=val_gen, callbacks=cbs[:-1])

    # Phase 2 — fine-tuning (lower LR)
    print(f"\n── Phase 2: Fine-tuning ({epochs - epochs // 2} epochs) ──────")
    tf.keras.backend.set_value(model.optimizer.lr, lr * 0.1)
    history2 = model.fit(
        train_gen, epochs=epochs, initial_epoch=epochs // 2,
        validation_data=val_gen, callbacks=cbs,
    )

    model.save(str(weights_file))
    print(f"\n✓ Saved → {weights_file}")

    # Merge history
    def merge(h1, h2, key):
        return h1.history.get(key, []) + h2.history.get(key, [])

    hist_data = {
        "model": model_name,
        "epochs": list(range(1, len(merge(history1, history2, "accuracy")) + 1)),
        "train_accuracy": [round(v, 4) for v in merge(history1, history2, "accuracy")],
        "val_accuracy":   [round(v, 4) for v in merge(history1, history2, "val_accuracy")],
        "train_loss":     [round(v, 4) for v in merge(history1, history2, "loss")],
        "val_loss":       [round(v, 4) for v in merge(history1, history2, "val_loss")],
    }
    with open(metrics_dir / f"{model_name}_history.json", "w") as f:
        json.dump(hist_data, f, indent=2)

    print(f"✓ History saved → models/metrics/{model_name}_history.json")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Fine-tune MobileNetV2 or EfficientNetB0 for malaria detection")
    p.add_argument("--model",     default="efficientnetb0", choices=["mobilenetv2", "efficientnetb0"])
    p.add_argument("--data_dir",  default="data/")
    p.add_argument("--save_dir",  default="models/weights/")
    p.add_argument("--epochs",    type=int,   default=25)
    p.add_argument("--batch",     type=int,   default=32)
    p.add_argument("--lr",        type=float, default=1e-4)
    p.add_argument("--unfreeze",  type=int,   default=20, help="Last N base layers to unfreeze")
    args = p.parse_args()

    train(args.model, args.data_dir, args.save_dir, args.epochs, args.batch, args.lr, args.unfreeze)

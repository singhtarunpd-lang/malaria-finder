"""
models/train_custom_cnn.py
──────────────────────────
Trains a custom 3-block CNN for binary malaria cell classification.

Usage:
    python models/train_custom_cnn.py \
        --data_dir  data/ \
        --save_dir  models/weights/ \
        --epochs    25 \
        --batch     32

Dataset layout expected:
    data/
      train/
        Parasitized/  *.png ...
        Uninfected/   *.png ...
      validation/
        Parasitized/  *.png ...
        Uninfected/   *.png ...
"""

import argparse
import json
import os
from pathlib import Path

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"  # suppress TF info logs

import numpy as np
import tensorflow as tf
from tensorflow.keras import layers, models, callbacks, optimizers
from tensorflow.keras.preprocessing.image import ImageDataGenerator


# ── Hyper-parameters ──────────────────────────────────────────────────────────
IMG_SIZE = (224, 224)
INPUT_SHAPE = (224, 224, 3)
NUM_CLASSES = 1          # sigmoid for binary


def build_custom_cnn() -> tf.keras.Model:
    """
    Architecture:
        Input(224×224×3)
        → Conv(32,3×3)+BN+ReLU → MaxPool
        → Conv(64,3×3)+BN+ReLU → MaxPool
        → Conv(128,3×3)+BN+ReLU → MaxPool
        → GlobalAvgPool
        → Dense(256,ReLU) → Dropout(0.5)
        → Dense(1,sigmoid)
    """
    inp = layers.Input(shape=INPUT_SHAPE, name="input")

    x = layers.Conv2D(32, 3, padding="same", name="conv1")(inp)
    x = layers.BatchNormalization()(x)
    x = layers.Activation("relu")(x)
    x = layers.MaxPooling2D(2)(x)

    x = layers.Conv2D(64, 3, padding="same", name="conv2")(x)
    x = layers.BatchNormalization()(x)
    x = layers.Activation("relu")(x)
    x = layers.MaxPooling2D(2)(x)

    x = layers.Conv2D(128, 3, padding="same", name="conv3")(x)
    x = layers.BatchNormalization()(x)
    x = layers.Activation("relu")(x)
    x = layers.MaxPooling2D(2)(x)

    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dense(256, activation="relu")(x)
    x = layers.Dropout(0.5)(x)
    out = layers.Dense(NUM_CLASSES, activation="sigmoid", name="output")(x)

    return models.Model(inp, out, name="MalariaNet_CustomCNN")


def get_data_generators(data_dir: Path, batch_size: int):
    """Returns (train_gen, val_gen) ImageDataGenerators with augmentation."""
    train_aug = ImageDataGenerator(
        rescale=1.0 / 255,
        horizontal_flip=True,
        vertical_flip=True,
        rotation_range=20,
        zoom_range=0.15,
        brightness_range=(0.8, 1.2),
        width_shift_range=0.1,
        height_shift_range=0.1,
    )
    val_aug = ImageDataGenerator(rescale=1.0 / 255)

    train_gen = train_aug.flow_from_directory(
        str(data_dir / "train"),
        target_size=IMG_SIZE,
        batch_size=batch_size,
        class_mode="binary",
        shuffle=True,
    )
    val_gen = val_aug.flow_from_directory(
        str(data_dir / "validation"),
        target_size=IMG_SIZE,
        batch_size=batch_size,
        class_mode="binary",
        shuffle=False,
    )
    return train_gen, val_gen


def train(data_dir: str, save_dir: str, epochs: int, batch_size: int, lr: float):
    save_path = Path(save_dir)
    save_path.mkdir(parents=True, exist_ok=True)
    metrics_dir = Path("models/metrics")
    metrics_dir.mkdir(parents=True, exist_ok=True)

    print("\n── Building Custom CNN ──────────────────────────────")
    model = build_custom_cnn()
    model.summary()

    model.compile(
        optimizer=optimizers.Adam(learning_rate=lr),
        loss="binary_crossentropy",
        metrics=["accuracy", tf.keras.metrics.AUC(name="auc")],
    )

    train_gen, val_gen = get_data_generators(Path(data_dir), batch_size)

    cbs = [
        callbacks.EarlyStopping(monitor="val_accuracy", patience=5, restore_best_weights=True, verbose=1),
        callbacks.ReduceLROnPlateau(monitor="val_loss", factor=0.5, patience=3, verbose=1),
        callbacks.ModelCheckpoint(str(save_path / "custom_cnn_best.h5"), save_best_only=True, monitor="val_accuracy", verbose=1),
    ]

    print("\n── Training ─────────────────────────────────────────")
    history = model.fit(train_gen, epochs=epochs, validation_data=val_gen, callbacks=cbs)

    model.save(str(save_path / "custom_cnn.h5"))
    print(f"\n✓ Saved weights → {save_path / 'custom_cnn.h5'}")

    # Save history
    hist_data = {
        "model": "custom_cnn",
        "epochs": list(range(1, len(history.history["accuracy"]) + 1)),
        "train_accuracy": [round(v, 4) for v in history.history["accuracy"]],
        "val_accuracy":   [round(v, 4) for v in history.history["val_accuracy"]],
        "train_loss":     [round(v, 4) for v in history.history["loss"]],
        "val_loss":       [round(v, 4) for v in history.history["val_loss"]],
    }
    with open(metrics_dir / "custom_cnn_history.json", "w") as f:
        json.dump(hist_data, f, indent=2)

    print("✓ Training history saved")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Train Custom CNN for malaria detection")
    p.add_argument("--data_dir",  default="data/",          help="Root dataset directory")
    p.add_argument("--save_dir",  default="models/weights/", help="Where to save .h5 weights")
    p.add_argument("--epochs",    type=int,   default=25)
    p.add_argument("--batch",     type=int,   default=32)
    p.add_argument("--lr",        type=float, default=1e-4)
    args = p.parse_args()

    train(args.data_dir, args.save_dir, args.epochs, args.batch, args.lr)

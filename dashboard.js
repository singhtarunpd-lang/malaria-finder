"""
models/evaluate.py
──────────────────
Evaluates a trained model on the validation set and writes JSON metrics.

Usage:
    python models/evaluate.py --model efficientnetb0
    python models/evaluate.py --model all
"""

import argparse
import json
import os
from pathlib import Path

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"

import numpy as np


def evaluate_model(model_name: str, weights_dir: str, data_dir: str):
    """Evaluate one model and return metrics dict."""
    try:
        import tensorflow as tf
        from tensorflow.keras.preprocessing.image import ImageDataGenerator
        from sklearn.metrics import (
            confusion_matrix, classification_report,
            roc_auc_score, precision_recall_fscore_support,
        )
    except ImportError as e:
        print(f"Missing dependency: {e}. Install with: pip install tensorflow scikit-learn")
        return

    weights_path = Path(weights_dir) / f"{model_name}.h5"
    if not weights_path.exists():
        print(f"[!] Weights not found: {weights_path} — skipping")
        return

    print(f"\n── Evaluating {model_name} ──────────────────────────────")
    model = tf.keras.models.load_model(str(weights_path))

    val_gen = ImageDataGenerator(rescale=1.0 / 255).flow_from_directory(
        str(Path(data_dir) / "validation"),
        target_size=(224, 224),
        batch_size=32,
        class_mode="binary",
        shuffle=False,
    )

    # Predict
    probs = model.predict(val_gen, verbose=1).flatten()
    preds = (probs >= 0.5).astype(int)
    labels = val_gen.classes

    # Metrics
    tn, fp, fn, tp = confusion_matrix(labels, preds).ravel()
    precision, recall, f1, _ = precision_recall_fscore_support(labels, preds, average="binary")
    auc = roc_auc_score(labels, probs)
    accuracy = (tp + tn) / (tp + tn + fp + fn)
    specificity = tn / (tn + fp)

    metrics = {
        "model": model_name,
        "accuracy":    round(float(accuracy),    4),
        "precision":   round(float(precision),   4),
        "recall":      round(float(recall),      4),
        "f1":          round(float(f1),          4),
        "roc_auc":     round(float(auc),         4),
        "specificity": round(float(specificity), 4),
        "tp": int(tp), "tn": int(tn),
        "fp": int(fp), "fn": int(fn),
    }

    print(f"  Accuracy:    {accuracy:.4f}")
    print(f"  Precision:   {precision:.4f}")
    print(f"  Recall:      {recall:.4f}")
    print(f"  F1:          {f1:.4f}")
    print(f"  ROC AUC:     {auc:.4f}")
    print(f"  Specificity: {specificity:.4f}")
    print(f"  Confusion:   TP={tp} TN={tn} FP={fp} FN={fn}")

    metrics_dir = Path("models/metrics")
    metrics_dir.mkdir(parents=True, exist_ok=True)
    out_file = metrics_dir / f"{model_name}_metrics.json"
    with open(out_file, "w") as f:
        json.dump(metrics, f, indent=2)

    print(f"\n✓ Saved → {out_file}")
    return metrics


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--model",       default="efficientnetb0",
                   help="Model name or 'all'")
    p.add_argument("--weights_dir", default="models/weights/")
    p.add_argument("--data_dir",    default="data/")
    args = p.parse_args()

    models_to_eval = (
        ["custom_cnn", "mobilenetv2", "efficientnetb0"]
        if args.model == "all"
        else [args.model]
    )

    for m in models_to_eval:
        evaluate_model(m, args.weights_dir, args.data_dir)

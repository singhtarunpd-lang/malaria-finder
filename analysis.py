"""
Application configuration — reads from environment variables.
Copy .env.example to .env and fill in your keys before running.
"""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


class Config:
    # ── Flask ────────────────────────────────────────────────────────────────
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-in-production")
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB upload limit

    # ── Gemini AI ────────────────────────────────────────────────────────────
    GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
    GEMINI_MODEL = "gemini-1.5-flash"           # fast multimodal model
    GEMINI_PRO_MODEL = "gemini-1.5-pro"         # used for deep analysis

    # ── Upload / Image ───────────────────────────────────────────────────────
    UPLOAD_FOLDER = BASE_DIR / "static" / "uploads"
    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "tiff", "bmp", "webp"}
    IMAGE_SIZE = (224, 224)

    # ── Model paths (TF/Keras weights, populated after training) ─────────────
    MODEL_DIR = BASE_DIR / "models" / "weights"
    CUSTOM_CNN_WEIGHTS = MODEL_DIR / "custom_cnn.h5"
    MOBILENET_WEIGHTS = MODEL_DIR / "mobilenetv2.h5"
    EFFICIENTNET_WEIGHTS = MODEL_DIR / "efficientnetb0.h5"

    # ── Dataset ──────────────────────────────────────────────────────────────
    DATASET_DIR = BASE_DIR / "data"
    TRAIN_DIR = DATASET_DIR / "train"
    VAL_DIR = DATASET_DIR / "validation"
    CLASSES = ["Uninfected", "Parasitized"]

    # ── Training defaults ────────────────────────────────────────────────────
    BATCH_SIZE = 32
    EPOCHS = 25
    LEARNING_RATE = 1e-4
    VALIDATION_SPLIT = 0.2


class DevelopmentConfig(Config):
    DEBUG = True
    TESTING = False


class ProductionConfig(Config):
    DEBUG = False
    TESTING = False


class TestingConfig(Config):
    TESTING = True
    DEBUG = True

"""
ImagePreprocessor — resizes, normalizes, and encodes cell images.

Works with:
  - File paths   (prepare)
  - Base-64 data (prepare_from_b64)

Returns (numpy array ready for model, base64 JPEG for Gemini Vision).
"""

from __future__ import annotations

import base64
import io
from typing import Tuple

import numpy as np
from PIL import Image, ImageOps


class ImagePreprocessor:
    """
    Parameters
    ----------
    target_size : tuple[int, int]
        (width, height) to resize to — default (224, 224) for standard CNNs.
    """

    def __init__(self, target_size: Tuple[int, int] = (224, 224)):
        self.target_size = target_size

    # ── Public API ────────────────────────────────────────────────────────────

    def prepare(self, path: str) -> Tuple[np.ndarray, str]:
        """Load from disk, preprocess, return (array, base64)."""
        img = Image.open(path).convert("RGB")
        return self._process(img)

    def prepare_from_b64(self, b64_string: str) -> Tuple[np.ndarray, str]:
        """Load from base-64 string, preprocess, return (array, base64)."""
        # Strip data URI prefix if present
        if "," in b64_string:
            b64_string = b64_string.split(",", 1)[1]
        raw = base64.b64decode(b64_string)
        img = Image.open(io.BytesIO(raw)).convert("RGB")
        return self._process(img)

    # ── Internal ──────────────────────────────────────────────────────────────

    def _process(self, img: Image.Image) -> Tuple[np.ndarray, str]:
        """
        Pipeline:
          1. Auto-orient (EXIF)
          2. Resize with Lanczos resampling
          3. Pixel normalisation to [0, 1]
          4. Expand dims → shape (1, H, W, 3)
          5. Encode resized image to base-64 JPEG for Gemini
        """
        img = ImageOps.exif_transpose(img)            # 1. orient
        img = img.resize(self.target_size, Image.LANCZOS)  # 2. resize

        arr = np.array(img, dtype=np.float32) / 255.0  # 3. normalise
        arr = np.expand_dims(arr, axis=0)               # 4. batch dim

        b64 = self._to_b64(img)                         # 5. encode
        return arr, b64

    @staticmethod
    def _to_b64(img: Image.Image) -> str:
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=90)
        return base64.b64encode(buf.getvalue()).decode("utf-8")

    def augment(self, img: Image.Image) -> list[Image.Image]:
        """
        Returns a list of augmented versions of `img` for data augmentation.
        Used during dataset preparation / training.
        """
        from PIL import ImageEnhance, ImageFilter
        import random

        variants: list[Image.Image] = [img]

        # Horizontal flip
        variants.append(ImageOps.mirror(img))

        # Vertical flip
        variants.append(ImageOps.flip(img))

        # Random rotation ±20°
        angle = random.uniform(-20, 20)
        variants.append(img.rotate(angle, expand=False, fillcolor=(200, 180, 180)))

        # Brightness jitter 0.8–1.2
        factor = random.uniform(0.8, 1.2)
        variants.append(ImageEnhance.Brightness(img).enhance(factor))

        # Slight blur (Gaussian noise proxy)
        variants.append(img.filter(ImageFilter.GaussianBlur(radius=0.8)))

        return variants

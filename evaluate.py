"""
Detection blueprint — handles image upload, preprocessing, model inference,
and Gemini-powered clinical interpretation.
"""

import os
import uuid
import base64
import traceback
from pathlib import Path
from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename

from ..services.preprocessor import ImagePreprocessor
from ..services.predictor import MalariaPredictor
from ..services.gemini_service import GeminiService

detection_bp = Blueprint("detection", __name__)


def _allowed_file(filename: str, allowed: set) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed


@detection_bp.route("/upload", methods=["POST"])
def upload_and_predict():
    """
    POST /api/detect/upload
    Accepts: multipart/form-data with 'image' file + optional 'model' field.
    Returns: JSON prediction result with Gemini clinical interpretation.
    """
    # ── Validate file ────────────────────────────────────────────────────────
    if "image" not in request.files:
        return jsonify({"error": "No image file provided"}), 400

    file = request.files["image"]
    if file.filename == "":
        return jsonify({"error": "Empty filename"}), 400

    allowed = current_app.config["ALLOWED_EXTENSIONS"]
    if not _allowed_file(file.filename, allowed):
        return jsonify({"error": f"File type not allowed. Accepted: {', '.join(allowed)}"}), 400

    # ── Save upload ──────────────────────────────────────────────────────────
    upload_dir = Path(current_app.config["UPLOAD_FOLDER"])
    upload_dir.mkdir(parents=True, exist_ok=True)

    ext = file.filename.rsplit(".", 1)[1].lower()
    unique_name = f"{uuid.uuid4().hex}.{ext}"
    save_path = upload_dir / unique_name
    file.save(str(save_path))

    try:
        # ── Preprocess ───────────────────────────────────────────────────────
        preprocessor = ImagePreprocessor(target_size=current_app.config["IMAGE_SIZE"])
        img_array, img_b64 = preprocessor.prepare(str(save_path))

        # ── Predict ──────────────────────────────────────────────────────────
        model_choice = request.form.get("model", "efficientnetb0")
        predictor = MalariaPredictor(
            model_name=model_choice,
            weights_dir=current_app.config["MODEL_DIR"],
        )
        prediction = predictor.predict(img_array)

        # ── Gemini clinical interpretation ───────────────────────────────────
        gemini = GeminiService(
            api_key=current_app.config["GEMINI_API_KEY"],
            model=current_app.config["GEMINI_MODEL"],
        )
        interpretation = gemini.interpret_cell_image(
            image_b64=img_b64,
            prediction=prediction,
        )

        # ── Build response ───────────────────────────────────────────────────
        return jsonify({
            "success": True,
            "filename": unique_name,
            "image_url": f"/static/uploads/{unique_name}",
            "prediction": prediction,
            "interpretation": interpretation,
            "model_used": model_choice,
        })

    except Exception as exc:
        traceback.print_exc()
        return jsonify({"error": str(exc)}), 500


@detection_bp.route("/batch", methods=["POST"])
def batch_predict():
    """
    POST /api/detect/batch
    Accepts JSON body: {"images": [{"name": str, "data": "<base64>"}]}
    Returns: list of predictions.
    """
    data = request.get_json(silent=True)
    if not data or "images" not in data:
        return jsonify({"error": "JSON body with 'images' array required"}), 400

    images = data["images"]
    if len(images) > 50:
        return jsonify({"error": "Maximum 50 images per batch"}), 400

    model_choice = data.get("model", "efficientnetb0")
    preprocessor = ImagePreprocessor(target_size=(224, 224))
    predictor = MalariaPredictor(
        model_name=model_choice,
        weights_dir=current_app.config["MODEL_DIR"],
    )
    gemini = GeminiService(
        api_key=current_app.config["GEMINI_API_KEY"],
        model=current_app.config["GEMINI_MODEL"],
    )

    results = []
    for item in images:
        try:
            img_array, img_b64 = preprocessor.prepare_from_b64(item["data"])
            prediction = predictor.predict(img_array)
            interpretation = gemini.interpret_cell_image(img_b64, prediction)
            results.append({
                "name": item.get("name", "unknown"),
                "success": True,
                "prediction": prediction,
                "interpretation": interpretation,
            })
        except Exception as exc:
            results.append({"name": item.get("name", "unknown"), "success": False, "error": str(exc)})

    summary = {
        "total": len(results),
        "parasitized": sum(1 for r in results if r.get("prediction", {}).get("label") == "Parasitized"),
        "uninfected": sum(1 for r in results if r.get("prediction", {}).get("label") == "Uninfected"),
        "failed": sum(1 for r in results if not r.get("success")),
    }

    return jsonify({"success": True, "summary": summary, "results": results})

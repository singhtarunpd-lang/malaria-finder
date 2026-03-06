"""
Analysis blueprint — returns model metrics, training history,
and Gemini-powered deep clinical / research analysis.
"""

from flask import Blueprint, request, jsonify, current_app
from ..services.gemini_service import GeminiService
from ..services.metrics_service import MetricsService

analysis_bp = Blueprint("analysis", __name__)


@analysis_bp.route("/metrics", methods=["GET"])
def get_metrics():
    """
    GET /api/analysis/metrics?model=efficientnetb0
    Returns cached evaluation metrics for a given model.
    """
    model = request.args.get("model", "efficientnetb0")
    svc = MetricsService()
    return jsonify(svc.get_model_metrics(model))


@analysis_bp.route("/compare", methods=["GET"])
def compare_models():
    """
    GET /api/analysis/compare
    Returns comparison table across all three models.
    """
    svc = MetricsService()
    return jsonify(svc.compare_all())


@analysis_bp.route("/training-history", methods=["GET"])
def training_history():
    """
    GET /api/analysis/training-history?model=efficientnetb0
    Returns epoch-by-epoch accuracy and loss curves.
    """
    model = request.args.get("model", "efficientnetb0")
    svc = MetricsService()
    return jsonify(svc.get_training_history(model))


@analysis_bp.route("/deep-analysis", methods=["POST"])
def deep_analysis():
    """
    POST /api/analysis/deep-analysis
    Body: { "prediction": {...}, "scenario": "rural|hospital|research" }
    Uses Gemini Pro to generate a detailed clinical/research report.
    """
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "JSON body required"}), 400

    prediction = data.get("prediction", {})
    scenario = data.get("scenario", "hospital")
    image_b64 = data.get("image_b64", None)

    gemini = GeminiService(
        api_key=current_app.config["GEMINI_API_KEY"],
        model=current_app.config["GEMINI_PRO_MODEL"],
    )

    report = gemini.generate_clinical_report(
        prediction=prediction,
        scenario=scenario,
        image_b64=image_b64,
    )

    return jsonify({"success": True, "report": report})


@analysis_bp.route("/ask-gemini", methods=["POST"])
def ask_gemini():
    """
    POST /api/analysis/ask-gemini
    Body: { "question": str, "context": str }
    General malaria / model Q&A powered by Gemini.
    """
    data = request.get_json(silent=True)
    if not data or "question" not in data:
        return jsonify({"error": "'question' field required"}), 400

    gemini = GeminiService(
        api_key=current_app.config["GEMINI_API_KEY"],
        model=current_app.config["GEMINI_MODEL"],
    )

    answer = gemini.answer_question(
        question=data["question"],
        context=data.get("context", ""),
    )

    return jsonify({"success": True, "answer": answer})

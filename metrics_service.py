"""
Flask application factory — wires together blueprints, config, and extensions.
"""

from flask import Flask
from .config import Config


def create_app(config_class=Config) -> Flask:
    app = Flask(__name__, template_folder="../templates", static_folder="../static")
    app.config.from_object(config_class)

    # ── Blueprints ──────────────────────────────────────────────────────────
    from .routes.main import main_bp
    from .routes.detection import detection_bp
    from .routes.analysis import analysis_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(detection_bp, url_prefix="/api/detect")
    app.register_blueprint(analysis_bp, url_prefix="/api/analysis")

    return app

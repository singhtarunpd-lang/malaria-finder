"""
Main blueprint — serves the HTML pages (index, dashboard, about).
"""

from flask import Blueprint, render_template

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    """Landing / upload page."""
    return render_template("index.html", page="index")


@main_bp.route("/dashboard")
def dashboard():
    """Model metrics & training dashboard."""
    return render_template("dashboard.html", page="dashboard")


@main_bp.route("/about")
def about():
    """Pipeline overview page."""
    return render_template("about.html", page="about")

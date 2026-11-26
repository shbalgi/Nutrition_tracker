"""Server-rendered HTML pages. Each page's data is loaded by the JSON API in routes_api.py."""
from flask import Blueprint, redirect, render_template, url_for

from .auth import current_user_id, login_required

pages_bp = Blueprint("pages", __name__)


@pages_bp.get("/")
@login_required
def dashboard():
    return render_template("dashboard.html")


@pages_bp.get("/log")
@login_required
def log():
    return render_template("log.html")


@pages_bp.get("/dishes")
@login_required
def dishes():
    return render_template("dishes.html")


@pages_bp.get("/targets")
@login_required
def targets():
    return render_template("targets.html")


@pages_bp.get("/history")
@login_required
def history():
    return render_template("history.html")


@pages_bp.get("/account")
@login_required
def account():
    return render_template("account.html")


@pages_bp.get("/login")
def login():
    if current_user_id() is not None:
        return redirect(url_for("pages.dashboard"))
    return render_template("login.html")


@pages_bp.get("/register")
def register():
    if current_user_id() is not None:
        return redirect(url_for("pages.dashboard"))
    return render_template("register.html")

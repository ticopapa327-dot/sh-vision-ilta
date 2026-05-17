from __future__ import annotations

from functools import wraps
import csv
import io

from flask import Blueprint, Response, jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

from .db import get_db
from .services.query_service import get_history, get_terms, run_query
from .services.carriers import CARRIER_PROFILES, GENERAL_PLATFORMS, VESSEL_PLATFORMS, get_prefix_reference

bp = Blueprint("web", __name__)


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            return redirect(url_for("web.login"))
        return view(*args, **kwargs)

    return wrapped


@bp.get("/login")
def login():
    if session.get("user_id"):
        return redirect(url_for("web.index"))
    return render_template("login.html")


@bp.post("/login")
def do_login():
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    user = get_db().execute("select * from users where username = ?", (username,)).fetchone()
    if not user or not check_password_hash(user["password_hash"], password):
        return render_template("login.html", error="用户名或密码不正确"), 401
    session.clear()
    session.permanent = True
    session["user_id"] = user["id"]
    session["username"] = user["username"]
    return redirect(url_for("web.index"))


@bp.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("web.login"))


@bp.get("/")
@login_required
def index():
    return render_template("index.html", username=session.get("username"))


@bp.post("/api/query")
@login_required
def api_query():
    payload = request.get_json(silent=True) or {}
    query_text = str(payload.get("query", "")).strip()
    if not query_text:
        return jsonify({"ok": False, "message": "请输入箱号、提单号或船名航次"}), 400
    result = run_query(int(session["user_id"]), query_text)
    return jsonify({"ok": True, "data": result})


@bp.get("/api/history")
@login_required
def api_history():
    return jsonify({"ok": True, "data": get_history(int(session["user_id"]))})


@bp.get("/api/history.csv")
@login_required
def api_history_export():
    output = io.StringIO()
    output.write("\ufeff")
    writer = csv.writer(output)
    writer.writerow(["查询对象", "查询类型", "摘要", "查询时间"])
    for row in get_history(int(session["user_id"]), limit=500):
        writer.writerow([row["query_text"], row["query_type_label"], row["summary"], row["created_at"]])
    return Response(
        output.getvalue(),
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=ilta-query-history.csv"},
    )


@bp.get("/api/terms")
@login_required
def api_terms():
    return jsonify({"ok": True, "data": get_terms()})


@bp.get("/api/channels")
@login_required
def api_channels():
    carriers = [
        {
            "carrier": profile["name"],
            "platform": profile["platform"]["name"],
            "url": profile["platform"]["url"],
        }
        for profile in CARRIER_PROFILES.values()
    ]
    return jsonify(
        {
            "ok": True,
            "data": {
                "carriers": carriers,
                "general": GENERAL_PLATFORMS,
                "vessels": VESSEL_PLATFORMS,
            },
        }
    )


@bp.get("/api/prefixes")
@login_required
def api_prefixes():
    return jsonify({"ok": True, "data": get_prefix_reference()})


@bp.get("/health")
def health():
    return jsonify({"ok": True, "message": "服务正常"})

from __future__ import annotations

from datetime import timedelta

from flask import Flask

from .config import AppConfig
from .db import close_db, ensure_schema
from .routes import bp


def create_app(config: type[AppConfig] = AppConfig) -> Flask:
    url_prefix = config.URL_PREFIX
    static_url_path = f"{url_prefix}/static" if url_prefix else "/static"
    app = Flask(__name__, instance_relative_config=True, static_url_path=static_url_path)
    app.config.from_object(config)
    app.secret_key = app.config["SECRET_KEY"]
    app.permanent_session_lifetime = timedelta(hours=8)

    ensure_schema(app)
    app.teardown_appcontext(close_db)
    app.register_blueprint(bp, url_prefix=url_prefix)
    return app

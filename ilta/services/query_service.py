from __future__ import annotations

import json
import time
from hashlib import sha256

from flask import current_app

from ..db import get_db
from .detector import detect_query_type
from .carriers import build_business_context
from .providers import LogisticsProvider, ProviderContext, ProviderUnavailable
from .sample_data import free_portal_for, sample_for
from .known_shipments import known_result_for
from .translations import TYPE_LABELS, TERM_DICTIONARY
from .validators import inspect_input
from .insights import build_checklist, build_copy_summary, build_insights, build_progress


def run_query(user_id: int, query_text: str) -> dict:
    detection = detect_query_type(query_text)
    cache_key = _cache_key(detection.query_type, detection.normalized)
    cached = _get_cached(cache_key)
    if cached:
        result = cached
        result["from_cache"] = True
    else:
        known_result = known_result_for(detection.query_type, detection.normalized)
        if known_result:
            result = known_result
        else:
            provider = LogisticsProvider(
                ProviderContext(
                    config=dict(current_app.config),
                    timeout=current_app.config["REQUEST_TIMEOUT"],
                )
            )
            try:
                result = provider.fetch(detection.query_type, detection.normalized)
            except (ProviderUnavailable, OSError, ValueError) as exc:
                if current_app.config.get("DEMO_MODE"):
                    result = sample_for(detection.query_type, detection.normalized)
                    result["notice"] = f"{result.get('notice', '')} 接口提示：{str(exc)}。"
                else:
                    result = free_portal_for(detection.query_type, detection.normalized, str(exc))
        result["from_cache"] = False
        _save_cache(cache_key, detection.normalized, detection.query_type, result)

    result["query"] = {
        "text": detection.normalized,
        "type": detection.query_type,
        "type_label": detection.label,
        "confidence": detection.confidence,
        "note": detection.note,
    }
    result["input_quality"] = inspect_input(detection.query_type, detection.normalized)
    result["business"] = build_business_context(detection.query_type, detection.normalized)
    _sync_summary_with_business(result)
    result["insights"] = build_insights(result)
    result["progress"] = build_progress(result)
    result["checklist"] = build_checklist(result)
    result["copy_summary"] = build_copy_summary(result)
    _save_history(user_id, detection.normalized, detection.query_type, result)
    return result


def get_terms() -> list[dict]:
    return TERM_DICTIONARY


def get_history(user_id: int, limit: int = 20) -> list[dict]:
    rows = get_db().execute(
        """
        select id, query_text, query_type, summary, created_at
        from query_history
        where user_id = ?
        order by id desc
        limit ?
        """,
        (user_id, limit),
    ).fetchall()
    return [
        {
            "id": row["id"],
            "query_text": row["query_text"],
            "query_type": row["query_type"],
            "query_type_label": TYPE_LABELS.get(row["query_type"], "查询"),
            "summary": row["summary"],
            "created_at": row["created_at"],
        }
        for row in rows
    ]


def _cache_key(query_type: str, query_text: str) -> str:
    return sha256(f"{query_type}:{query_text}".encode("utf-8")).hexdigest()


def _sync_summary_with_business(result: dict) -> None:
    carrier_name = result.get("business", {}).get("carrier", {}).get("name")
    if not carrier_name or carrier_name == "暂未识别":
        return
    summary = result.setdefault("summary", {})
    if result.get("query_type") == "container" and "船公司" in summary:
        summary["船公司"] = carrier_name
    if result.get("query_type") == "bill" and "承运人" in summary:
        summary["承运人"] = carrier_name
    if result.get("query_type") == "vessel" and "承运人/船公司" in summary:
        summary["承运人/船公司"] = carrier_name


def _get_cached(cache_key: str) -> dict | None:
    now = int(time.time())
    row = get_db().execute(
        "select result_json from query_cache where cache_key = ? and expires_at > ?",
        (cache_key, now),
    ).fetchone()
    return json.loads(row["result_json"]) if row else None


def _save_cache(cache_key: str, query_text: str, query_type: str, result: dict) -> None:
    expires_at = int(time.time()) + current_app.config["CACHE_TTL_SECONDS"]
    get_db().execute(
        """
        insert into query_cache(cache_key, query_text, query_type, result_json, expires_at)
        values (?, ?, ?, ?, ?)
        on conflict(cache_key) do update set
            result_json = excluded.result_json,
            expires_at = excluded.expires_at,
            created_at = datetime('now', 'localtime')
        """,
        (cache_key, query_text, query_type, json.dumps(result, ensure_ascii=False), expires_at),
    )
    get_db().commit()


def _save_history(user_id: int, query_text: str, query_type: str, result: dict) -> None:
    summary_values = list(result.get("summary", {}).values())
    summary = " / ".join(str(item) for item in summary_values[:3])
    get_db().execute(
        """
        insert into query_history(user_id, query_text, query_type, summary, result_json)
        values (?, ?, ?, ?, ?)
        """,
        (user_id, query_text, query_type, summary, json.dumps(result, ensure_ascii=False)),
    )
    get_db().commit()

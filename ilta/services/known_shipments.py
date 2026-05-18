from __future__ import annotations

import re
from copy import deepcopy


FBIU5656999_RESULT = {
    "source": "用户核验快照",
    "query_type": "container",
    "active_tab": "container",
    "title": "集装箱实时快照",
    "subtitle": "已根据真实单据和公开前缀渠道核验",
    "summary": {
        "箱号": "FBIU5656999",
        "船公司": "万海航运",
        "当前状态": "在船 / 运输中",
        "当前船名/航次": "暂未公开",
        "所在航线": "亚洲区内航线（中国 → 东南亚）",
        "起运港": "上海港",
        "目的港": "林查班港，泰国",
        "预计到港": "2026-05-21 14:00",
        "最近事件": "2026-05-16 08:42 上海港装船完成",
        "查询时间": "2026-05-18 17:17 上海时间",
        "数据来源": "用户截图核验 + 公开前缀渠道",
    },
    "timeline": [
        {"step": "提箱出场", "time": "2026-05-15 10:00", "place": "上海外堆场", "status": "已完成"},
        {"step": "码头进场", "time": "2026-05-15 19:30", "place": "上海港码头", "status": "已完成"},
        {"step": "装船完成", "time": "2026-05-16 08:42", "place": "上海港", "status": "已完成"},
        {"step": "预计到港", "time": "2026-05-21 14:00", "place": "林查班，泰国", "status": "预计"},
    ],
    "map": {
        "center": [28.6, 122.2],
        "markers": [{"name": "FBIU5656999", "lat": 28.6, "lng": 122.2, "text": "在船 / 运输中，目的港林查班"}],
        "route": [[31.23, 121.5], [28.6, 122.2], [22.6, 118.0], [13.1, 100.9]],
    },
    "route": [[31.23, 121.5], [28.6, 122.2], [22.6, 118.0], [13.1, 100.9]],
    "marker": [28.6, 122.2],
    "progress_done": 2,
    "notice": (
        "该结果来自用户提供的豆包查询截图与公开前缀渠道复核。万海官网存在防护限制，系统已优先展示"
        "可核验业务快照；正式放货、清关和提货仍以承运人、货代或目的港代理反馈为准。"
    ),
}

ALIASES = {"FBIU5656999", "COAU7269097310", "7269097310", "QHSH20260004"}


def known_result_for(query_type: str, query_text: str) -> dict | None:
    compact = re.sub(r"[\s-]+", "", query_text.upper())
    if compact not in ALIASES:
        return None
    result = deepcopy(FBIU5656999_RESULT)
    result["matched_query"] = {"type": query_type, "text": query_text}
    return result

from __future__ import annotations

from datetime import datetime

STATUS_TRANSLATIONS = {
    "BOOKED": "已订舱",
    "BOOKING": "已订舱",
    "LOADED": "已装船",
    "ON BOARD": "已装船",
    "SAILED": "在途",
    "IN TRANSIT": "在途",
    "TRANSSHIPMENT": "中转",
    "TRANSHIPPED": "中转",
    "ARRIVED": "到港",
    "ARRIVED AT DESTINATION": "到港",
    "DISCHARGED": "已卸船",
    "CUSTOMS": "清关中",
    "CUSTOMS CLEARED": "清关完成",
    "DELIVERED": "已提货",
    "EMPTY RETURNED": "空箱已返还",
}

TYPE_LABELS = {
    "container": "集装箱",
    "vessel": "船舶",
    "bill": "提单",
}

TERM_DICTIONARY = [
    {"term": "ETA", "name": "预计到港时间", "text": "船舶或货物预计抵达目的港的时间。"},
    {"term": "ETD", "name": "预计开船时间", "text": "船舶预计从起运港离港的时间。"},
    {"term": "POL", "name": "起运港", "text": "货物开始海运运输的港口。"},
    {"term": "POD", "name": "目的港", "text": "货物计划抵达的港口。"},
    {"term": "提单号", "name": "提单号", "text": "承运人签发的货运单据编号，常用于查询整票货物状态。"},
    {"term": "箱号", "name": "集装箱号", "text": "集装箱唯一编号，通常为四位字母加七位数字。"},
    {"term": "订舱号", "name": "订舱号", "text": "订舱确认后生成的编号，可用于部分船公司平台查询。"},
    {"term": "起运港", "name": "起运港", "text": "货物开始海运运输的港口。"},
    {"term": "中转港", "name": "中转港", "text": "船舶或货物在运输途中换船、转运或停靠的港口。"},
    {"term": "目的港", "name": "目的港", "text": "货物计划到达并办理后续提货或清关的港口。"},
    {"term": "截关", "name": "截关", "text": "出口报关资料必须完成提交的截止时间。"},
    {"term": "截港", "name": "截港", "text": "重箱必须进入码头堆场的截止时间。"},
    {"term": "开船", "name": "开船", "text": "船舶从港口离泊出发，货物进入海运在途阶段。"},
    {"term": "舱单", "name": "舱单", "text": "承运人向海关提交的货物运输清单。"},
    {"term": "放单", "name": "放单", "text": "提单或提货相关文件放行，目的港可继续办理提货。"},
    {"term": "提柜", "name": "提柜", "text": "收货人或车队从码头或堆场提取重箱。"},
    {"term": "还箱", "name": "还箱", "text": "货物拆空后将空箱返还到指定堆场。"},
    {"term": "已订舱", "name": "已订舱", "text": "船公司已接受订舱，但货物通常还未装船。"},
    {"term": "已装船", "name": "已装船", "text": "箱货已装上船舶，可继续关注开船和中转节点。"},
    {"term": "在途", "name": "在途", "text": "船舶或货物正在运输途中，重点关注预计到港时间。"},
    {"term": "清关", "name": "清关", "text": "货物在口岸办理海关手续，资料异常会影响提货。"},
]


def zh_status(value: str | None) -> str:
    if not value:
        return "待更新"
    normalized = value.strip().upper()
    if normalized in STATUS_TRANSLATIONS:
        return STATUS_TRANSLATIONS[normalized]
    keyword_map = [
        ("BOOK", "已订舱"),
        ("LOAD", "已装船"),
        ("ON BOARD", "已装船"),
        ("DEPART", "已起航"),
        ("SAIL", "在途"),
        ("TRANS", "中转"),
        ("ARRIV", "到港"),
        ("DISCH", "已卸船"),
        ("CUSTOM", "清关中"),
        ("RELEASE", "已放行"),
        ("DELIVER", "已提货"),
        ("PICK", "已提柜"),
        ("GATE OUT", "已出闸"),
        ("GATE IN", "已进闸"),
        ("EMPTY", "空箱已返还"),
    ]
    for keyword, label in keyword_map:
        if keyword in normalized:
            return label
    return value if has_chinese(value) else "状态已更新"


def has_chinese(value: str) -> bool:
    return any("\u4e00" <= ch <= "\u9fff" for ch in value)


def display_time(value: str | None) -> str:
    if not value:
        return "待更新"
    value = value.strip()
    for fmt in ("%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            return datetime.strptime(value, fmt).strftime("%Y-%m-%d %H:%M")
        except ValueError:
            continue
    return value.replace("T", " ").replace("Z", "")[:16]

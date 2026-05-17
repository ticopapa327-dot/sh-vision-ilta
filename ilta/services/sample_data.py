from __future__ import annotations

from copy import deepcopy


CONTAINER_SAMPLE = {
    "source": "演示数据",
    "query_type": "container",
    "active_tab": "container",
    "title": "集装箱跟踪结果",
    "subtitle": "已根据箱号自动识别",
    "summary": {
        "箱号": "MSKU1234567",
        "船公司": "马士基",
        "当前状态": "在途",
        "起运港": "上海洋山港",
        "中转港": "新加坡港",
        "目的港": "鹿特丹港",
        "预计到港": "2026-06-08 16:30",
    },
    "timeline": [
        {"step": "订舱", "time": "2026-05-10 09:20", "place": "上海", "status": "已完成"},
        {"step": "装船", "time": "2026-05-13 18:10", "place": "上海洋山港", "status": "已完成"},
        {"step": "起航", "time": "2026-05-14 03:40", "place": "上海洋山港", "status": "已完成"},
        {"step": "中转", "time": "2026-05-20 08:00", "place": "新加坡港", "status": "预计"},
        {"step": "到港", "time": "2026-06-08 16:30", "place": "鹿特丹港", "status": "预计"},
        {"step": "提货", "time": "待更新", "place": "鹿特丹", "status": "待更新"},
    ],
    "map": {
        "center": [22.4, 121.2],
        "markers": [{"name": "当前位置", "lat": 22.4, "lng": 121.2, "text": "船舶驶离上海，前往新加坡"}],
        "route": [[31.1, 121.9], [22.4, 121.2], [1.26, 103.82], [51.95, 4.14]],
    },
    "notice": "当前未配置真实接口密钥，展示可运行演示数据。配置接口密钥后会优先读取真实接口。",
}

VESSEL_SAMPLE = {
    "source": "演示数据",
    "query_type": "vessel",
    "active_tab": "vessel",
    "title": "船舶实时定位结果",
    "subtitle": "已根据船名/航次自动识别",
    "summary": {
        "船名": "MAERSK EMDEN",
        "MMSI": "563123456",
        "航次": "426W",
        "当前位置": "北太平洋航线",
        "经纬度": "22.40, 121.20",
        "航速": "18.6 节",
        "始发港": "上海洋山港",
        "目的港": "鹿特丹港",
        "预计到港": "2026-06-08 16:30",
    },
    "timeline": [
        {"step": "离港", "time": "2026-05-14 03:40", "place": "上海洋山港", "status": "已完成"},
        {"step": "航行", "time": "2026-05-16 13:30", "place": "北太平洋航线", "status": "进行中"},
        {"step": "预计靠港", "time": "2026-06-08 16:30", "place": "鹿特丹港", "status": "预计"},
    ],
    "map": {
        "center": [22.4, 121.2],
        "markers": [{"name": "MAERSK EMDEN", "lat": 22.4, "lng": 121.2, "text": "航速 18.6 节，目的港鹿特丹"}],
        "route": [[31.1, 121.9], [22.4, 121.2], [1.26, 103.82], [51.95, 4.14]],
    },
    "notice": "当前未配置真实接口密钥，展示可运行演示数据。配置接口密钥后会优先读取真实接口。",
}

BILL_SAMPLE = {
    "source": "演示数据",
    "query_type": "bill",
    "active_tab": "bill",
    "title": "提单/货物状态结果",
    "subtitle": "已根据提单号自动识别",
    "summary": {
        "提单号": "MOLU1234567",
        "承运人": "海运承运人",
        "当前状态": "已装船",
        "报关状态": "清关资料已提交",
        "起运港": "宁波舟山港",
        "目的港": "汉堡港",
        "预计到港": "2026-06-11 09:00",
    },
    "timeline": [
        {"step": "订舱", "time": "2026-05-09 10:00", "place": "宁波", "status": "已完成"},
        {"step": "报关", "time": "2026-05-12 15:40", "place": "宁波口岸", "status": "已完成"},
        {"step": "装船", "time": "2026-05-13 22:15", "place": "宁波舟山港", "status": "已完成"},
        {"step": "中转", "time": "2026-05-24 11:20", "place": "釜山港", "status": "预计"},
        {"step": "到港", "time": "2026-06-11 09:00", "place": "汉堡港", "status": "预计"},
    ],
    "map": {
        "center": [29.9, 122.1],
        "markers": [{"name": "货物当前位置", "lat": 29.9, "lng": 122.1, "text": "已装船，等待离港更新"}],
        "route": [[29.9, 122.1], [35.1, 129.0], [53.54, 9.96]],
    },
    "notice": "当前未配置真实接口密钥，展示可运行演示数据。配置接口密钥后会优先读取真实接口。",
}


def sample_for(query_type: str, query_text: str) -> dict:
    base = {
        "container": CONTAINER_SAMPLE,
        "vessel": VESSEL_SAMPLE,
        "bill": BILL_SAMPLE,
    }.get(query_type, BILL_SAMPLE)
    data = deepcopy(base)
    first_key = {"container": "箱号", "vessel": "船名", "bill": "提单号"}.get(query_type, "查询编号")
    if query_type == "vessel" and query_text.isdigit() and len(query_text) in {7, 9}:
        data["summary"]["船舶编号"] = query_text
        data["summary"]["船名"] = "待匹配"
    else:
        data["summary"][first_key] = query_text
    return data


def free_portal_for(query_type: str, query_text: str, reason: str = "") -> dict:
    first_key = {"container": "箱号", "vessel": "船名/编号", "bill": "提单号"}.get(query_type, "查询对象")
    carrier_key = "船公司" if query_type == "container" else "承运人" if query_type == "bill" else "承运人/船公司"
    title = {
        "container": "集装箱免费查询入口",
        "vessel": "船舶免费定位入口",
        "bill": "提单/货物免费查询入口",
    }.get(query_type, "免费查询入口")
    notice = "免费模式不抓取私有平台、不伪造实时节点；请使用下方真实免费查询入口打开官方或公开页面查询。"
    if reason:
        notice = f"{notice} 接口提示：{reason}。"
    return {
        "source": "真实免费入口",
        "query_type": query_type,
        "active_tab": query_type,
        "title": title,
        "subtitle": "已自动识别并生成合规公开查询入口",
        "summary": {
            first_key: query_text,
            carrier_key: "待系统识别",
            "当前状态": "待到官方入口查询",
            "预计到港": "待官方入口确认",
            "查询方式": "免费公开入口",
        },
        "timeline": [
            {"step": "识别编号", "time": "当前", "place": "ILTA", "status": "已完成"},
            {"step": "打开入口", "time": "当前", "place": "官方/公开平台", "status": "待操作"},
            {"step": "核验节点", "time": "查询后", "place": "承运人/公开平台", "status": "待确认"},
            {"step": "记录结果", "time": "查询后", "place": "业务跟进表", "status": "待完成"},
        ],
        "map": {"center": [31.1, 121.9], "markers": [], "route": []},
        "notice": notice,
    }

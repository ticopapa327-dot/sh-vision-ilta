from __future__ import annotations

import re
from copy import deepcopy
from urllib.parse import quote_plus


CARRIER_PROFILES = {
    "maersk": {
        "name": "马士基",
        "aliases": ["MAERSK", "MSK", "SEALAND"],
        "container_prefixes": ["MSKU", "MSCU", "MAEU", "MRKU", "MRSU", "SEAU", "SESU"],
        "bill_prefixes": ["MAEU", "MCPU"],
        "platform": {
            "name": "马士基官方货物跟踪",
            "url": "https://www.maersk.com/tracking/",
            "hint": "可用箱号、提单号或订舱号核验最新节点。",
        },
    },
    "msc": {
        "name": "地中海航运",
        "aliases": ["MSC", "MEDITERRANEAN"],
        "container_prefixes": ["MSMU", "MEDU", "MSDU", "CAIU", "GLDU"],
        "bill_prefixes": ["MEDU", "MSCU"],
        "platform": {
            "name": "地中海航运官方货物跟踪",
            "url": "https://www.msc.com/en/track-a-shipment",
            "hint": "可用箱号或提单号查询船公司节点。",
        },
    },
    "cosco": {
        "name": "中远海运",
        "aliases": ["COSCO", "CSCL"],
        "container_prefixes": ["COSU", "CSNU", "CBHU", "CCLU", "COCU"],
        "bill_prefixes": ["COSU", "COSC", "CSNU", "COAU"],
        "platform": {
            "name": "中远海运官方货物跟踪",
            "url": "https://elines.coscoshipping.com/ebusiness/cargoTracking",
            "hint": "可按箱号、订舱号或提单号核验中远海运数据。",
        },
    },
    "cma": {
        "name": "达飞轮船",
        "aliases": ["CMA CGM", "CMA", "APL", "ANL", "CNC"],
        "container_prefixes": ["CMAU", "CGMU", "APLU", "ANLU", "CNCU"],
        "bill_prefixes": ["CMDU", "CMAU"],
        "platform": {
            "name": "达飞轮船官方货物跟踪",
            "url": "https://www.cma-cgm.com/eBusiness/Tracking",
            "hint": "可按箱号、订舱号或提单号查询货物状态。",
        },
    },
    "one": {
        "name": "海洋网联船务",
        "aliases": ["ONE", "OCEAN NETWORK", "NYK", "MOL", "K LINE"],
        "container_prefixes": ["ONEU", "ONEY", "MOLU", "NYKU", "KKFU", "KMTU"],
        "bill_prefixes": ["ONEY", "MOLU", "NYKU"],
        "platform": {
            "name": "海洋网联官方货物跟踪",
            "url": "https://ecomm.one-line.com/ecom/CUP_HOM_3301.do",
            "hint": "可用箱号、订舱号或提单号查看当前及预计节点。",
        },
    },
    "hapag": {
        "name": "赫伯罗特",
        "aliases": ["HAPAG", "HLC", "HL"],
        "container_prefixes": ["HLBU", "HLCU", "HLXU", "UACU"],
        "bill_prefixes": ["HLCU", "HLBU"],
        "platform": {
            "name": "赫伯罗特官方货物跟踪",
            "url": "https://www.hapag-lloyd.com/en/online-business/track/track.html",
            "hint": "可输入箱号或订舱号查看运输节点。",
        },
    },
    "evergreen": {
        "name": "长荣海运",
        "aliases": ["EVERGREEN", "EMC"],
        "container_prefixes": ["EISU", "EITU", "EMCU", "EGHU", "EGLV"],
        "bill_prefixes": ["EGLV", "EMCU"],
        "platform": {
            "name": "长荣海运官方货物跟踪",
            "url": "https://ct.shipmentlink.com/servlet/TDB1_CargoTracking.do",
            "hint": "可用箱号、订舱号或提单号核验长荣节点。",
        },
    },
    "hmm": {
        "name": "现代商船",
        "aliases": ["HMM", "HYUNDAI"],
        "container_prefixes": ["HMMU", "HMDU", "HDMU"],
        "bill_prefixes": ["HDMU", "HMMU"],
        "platform": {
            "name": "现代商船官方货物跟踪",
            "url": "https://www.hmm21.com/e-service/general/trackTrace/TrackTrace.do",
            "hint": "可用箱号或提单号查询承运节点。",
        },
    },
    "yangming": {
        "name": "阳明海运",
        "aliases": ["YANG MING", "YML"],
        "container_prefixes": ["YMLU", "YMMU", "YMPU", "YMTU"],
        "bill_prefixes": ["YMLU", "YMMU"],
        "platform": {
            "name": "阳明海运官方货物跟踪",
            "url": "https://www.yangming.com/e-service/track_trace/track_trace.aspx",
            "hint": "可按箱号、提单号或订舱号查询。",
        },
    },
    "oocl": {
        "name": "东方海外",
        "aliases": ["OOCL", "ORIENT OVERSEAS"],
        "container_prefixes": ["OOLU", "OOCU", "OCLU"],
        "bill_prefixes": ["OOLU", "OOCL"],
        "platform": {
            "name": "东方海外官方货物跟踪",
            "url": "https://www.oocl.com/eng/ourservices/eservices/trackandtrace/Pages/default.aspx",
            "hint": "可查询货物状态、航线、船名航次和预计到港。",
        },
    },
    "zim": {
        "name": "以星航运",
        "aliases": ["ZIM"],
        "container_prefixes": ["ZIMU", "ZCSU", "ZIMX"],
        "bill_prefixes": ["ZIMU", "ZIM"],
        "platform": {
            "name": "以星航运官方货物跟踪",
            "url": "https://www.zim.com/tools/track-a-shipment",
            "hint": "可用提单号、订舱号或箱号查询货物状态。",
        },
    },
    "pil": {
        "name": "太平船务",
        "aliases": ["PIL", "PACIFIC INTERNATIONAL"],
        "container_prefixes": ["PILU", "PCIU", "PCIY"],
        "bill_prefixes": ["PILU", "PCIU"],
        "platform": {
            "name": "太平船务官方货物跟踪",
            "url": "https://www.pilship.com/",
            "hint": "首页可进入货物跟踪，按箱号、提单号或订舱号核验。",
        },
    },
    "wanhai": {
        "name": "万海航运",
        "aliases": ["WAN HAI", "WANHAI", "WHL"],
        "container_prefixes": ["WHLU", "WHSU", "WANU", "FBIU", "FBLU", "SEGU", "UETU", "CAAU", "OTPU", "SZLU"],
        "bill_prefixes": ["WHLU", "WHLC"],
        "platform": {
            "name": "万海航运官方货物跟踪",
            "url": "https://www.wanhai.com/views/cargoTrack/CargoTrackList.xhtml",
            "hint": "可按箱号或提单号查询货物节点。",
        },
    },
}

VESSEL_PLATFORMS = [
    {
        "name": "船讯网船舶定位",
        "url": "https://www.shipxy.com/",
        "hint": "适合中文界面查询船名、呼号、国际海事组织编号或水上移动通信业务标识码。",
    },
    {
        "name": "船舶定位接口服务",
        "url": "https://www.vesselfinder.com/vessel-positions-api",
        "hint": "接入真实接口时通常使用水上移动通信业务标识码或国际海事组织编号。",
    },
    {
        "name": "海事动态接口服务",
        "url": "https://servicedocs.marinetraffic.com/",
        "hint": "适合后续接入船舶实时位置和航次数据。",
    },
]

GENERAL_PLATFORMS = [
    {
        "name": "综合箱货跟踪",
        "url": "https://www.vesselfinder.com/container-tracking",
        "hint": "适合无法判断船公司时，用箱号、提单号或订舱号做第一轮核验。",
    },
    {
        "name": "综合物流跟踪接口",
        "url": "https://docs.searates.com/reference/tracking/general-information",
        "hint": "后续接入接口时，可按箱号、提单号或订舱号统一查询。",
    },
]


def get_known_container_prefixes() -> set[str]:
    return {prefix for profile in CARRIER_PROFILES.values() for prefix in profile["container_prefixes"]}


def get_known_bill_prefixes() -> set[str]:
    return {prefix for profile in CARRIER_PROFILES.values() for prefix in profile["bill_prefixes"]}


def build_business_context(query_type: str, query_text: str) -> dict:
    carrier = identify_carrier(query_type, query_text)
    platforms = []
    if carrier:
        platforms.append(deepcopy(carrier["platform"]))
    if query_type == "vessel":
        platforms.extend(deepcopy(VESSEL_PLATFORMS))
    else:
        platforms.extend(deepcopy(GENERAL_PLATFORMS))

    return {
        "carrier": {"name": carrier["name"]} if carrier else {"name": "暂未识别"},
        "recommended_platforms": platforms,
        "free_query_links": build_free_query_links(query_type, query_text, carrier),
        "number_tips": _number_tips(query_type),
        "next_steps": _next_steps(query_type, carrier),
    }


def build_free_query_links(query_type: str, query_text: str, carrier: dict | None = None) -> list[dict]:
    encoded = quote_plus(query_text)
    links = []
    if carrier and query_type in {"container", "bill"}:
        links.append(
            {
                "name": carrier["platform"]["name"],
                "url": carrier["platform"]["url"],
                "hint": f"打开后粘贴 {query_text} 查询，结果以承运人官方页面为准。",
                "query_text": query_text,
            }
        )
        if carrier.get("name") == "万海航运":
            links.extend(
                [
                    {
                        "name": "GoComet 万海公开跟踪",
                        "url": "https://www.gocomet.com/online-container-tracking/carriers/wan-hai",
                        "hint": f"打开后粘贴 {query_text} 查询，可作为万海箱号辅助核验入口。",
                        "query_text": query_text,
                    },
                    {
                        "name": "Shipsgo FBIU 前缀查询",
                        "url": "https://shipsgo.com/ocean/container-prefixes/fbiu/container-tracking",
                        "hint": "公开前缀页显示 FBIU 可用于万海相关箱号辅助跟踪。",
                        "query_text": query_text,
                    },
                    {
                        "name": "Traqo 万海公开查询",
                        "url": "https://traqocontainer.com/shipping-lines/wan-hai",
                        "hint": "公开页面列出万海常见箱主前缀，可用于辅助确认承运人。",
                        "query_text": query_text,
                    },
                ]
            )

    if query_type == "vessel":
        return [
            {
                "name": "VesselFinder 船舶公开搜索",
                "url": f"https://www.vesselfinder.com/vessels?name={encoded}",
                "hint": "可按船名、国际海事组织编号或水上移动通信业务标识码搜索公开船舶位置。",
                "query_text": query_text,
            },
            {
                "name": "MarineTraffic 船舶公开搜索",
                "url": f"https://www.marinetraffic.com/en/ais/index/search/all?keyword={encoded}",
                "hint": "可按船名或唯一编号搜索船舶动态，免费可见范围以平台页面为准。",
                "query_text": query_text,
            },
            {
                "name": "船讯网中文船舶定位",
                "url": "https://www.shipxy.com/",
                "hint": f"打开后粘贴 {query_text} 查询，适合中文界面核验船舶位置。",
                "query_text": query_text,
            },
        ]

    links.extend(
        [
            {
                "name": "VesselFinder 集装箱公开查询",
                "url": "https://www.vesselfinder.com/container-tracking",
                "hint": f"打开后粘贴 {query_text} 查询，适合无法确认承运人时先核验。",
                "query_text": query_text,
            },
            {
                "name": "SeaRates 综合物流公开查询",
                "url": f"https://www.searates.com/container/tracking/?number={encoded}",
                "hint": "综合平台可做辅助核验，最终节点仍以承运人或货代反馈为准。",
                "query_text": query_text,
            },
        ]
    )
    return links


def get_prefix_reference() -> list[dict]:
    rows = []
    seen = set()
    for profile in CARRIER_PROFILES.values():
        for prefix in profile["container_prefixes"]:
            key = (prefix, profile["name"], "container")
            if key in seen:
                continue
            seen.add(key)
            rows.append(
                {
                    "prefix": prefix,
                    "carrier": profile["name"],
                    "type": "container",
                    "type_label": "箱号前缀",
                    "platform": profile["platform"]["name"],
                    "url": profile["platform"]["url"],
                }
            )
        for prefix in profile["bill_prefixes"]:
            key = (prefix, profile["name"], "bill")
            if key in seen:
                continue
            seen.add(key)
            rows.append(
                {
                    "prefix": prefix,
                    "carrier": profile["name"],
                    "type": "bill",
                    "type_label": "提单前缀",
                    "platform": profile["platform"]["name"],
                    "url": profile["platform"]["url"],
                }
            )
    return sorted(rows, key=lambda item: (item["prefix"], item["type"]))


def identify_carrier(query_type: str, query_text: str) -> dict | None:
    compact = re.sub(r"[\s-]+", "", query_text.upper())
    prefix = compact[:4]
    if query_type in {"container", "bill"} and len(prefix) == 4:
        key = "container_prefixes" if query_type == "container" else "bill_prefixes"
        for profile in CARRIER_PROFILES.values():
            if prefix in profile[key] or prefix in profile["container_prefixes"] or prefix in profile["bill_prefixes"]:
                return profile

    if query_type == "vessel":
        normalized = query_text.upper()
        for profile in CARRIER_PROFILES.values():
            if any(alias in normalized for alias in profile["aliases"]):
                return profile

    return None


def _number_tips(query_type: str) -> list[str]:
    if query_type == "container":
        return [
            "箱号通常印在集装箱门体或装箱单上，由四位字母加七位数字组成。",
            "如果船公司识别不准，优先用订舱确认书或提单上的承运人复核。",
        ]
    if query_type == "bill":
        return [
            "提单号通常出现在提单草稿、放单邮件或货代订舱文件中。",
            "同一票货可能对应多个箱号，查不到时可改用箱号查询。",
        ]
    return [
        "船名可在订舱确认书、船期表或提单草稿中找到。",
        "真实船舶定位接口通常使用国际海事组织编号或水上移动通信业务标识码更准确。",
    ]


def _next_steps(query_type: str, carrier: dict | None) -> list[str]:
    carrier_name = carrier["name"] if carrier else "承运人"
    if query_type == "container":
        return [
            f"先确认箱号是否完整，再用{carrier_name}官方平台复核最新节点。",
            "重点看当前状态、预计到港和是否有中转港变化。",
            "如预计到港临近仍无更新，联系货代或船公司客服确认。",
        ]
    if query_type == "bill":
        return [
            f"先用{carrier_name}官方平台核验提单号是否有货物节点。",
            "若只显示订舱信息，继续向货代索要对应箱号。",
            "报关或清关异常时，优先核对报关资料、舱单和目的港代理反馈。",
        ]
    return [
        "先确认输入的是船名、航次、国际海事组织编号或水上移动通信业务标识码。",
        "定位结果只代表船舶位置，货物是否在船上仍需用箱号或提单号复核。",
        "如果船名重复，优先使用国际海事组织编号或水上移动通信业务标识码查询。",
    ]

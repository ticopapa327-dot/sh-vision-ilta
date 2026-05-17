from __future__ import annotations

from dataclasses import dataclass
from typing import Any
import re

import requests

from .sample_data import sample_for
from .translations import display_time, zh_status


class ProviderUnavailable(RuntimeError):
    pass


@dataclass
class ProviderContext:
    config: dict[str, Any]
    timeout: float


class LogisticsProvider:
    def __init__(self, context: ProviderContext):
        self.context = context

    def fetch(self, query_type: str, query_text: str) -> dict:
        if self.context.config.get("DEMO_MODE"):
            return sample_for(query_type, query_text)
        if query_type == "vessel":
            return self._fetch_vessel(query_text)
        if query_type == "container":
            return self._fetch_container(query_text)
        return self._fetch_bill(query_text)

    def _fetch_vessel(self, vessel_name: str) -> dict:
        api_key = self.context.config.get("VESSELFINDER_API_KEY") or self.context.config.get("MARINETRAFFIC_API_KEY")
        if not api_key:
            raise ProviderUnavailable("未配置船舶定位接口密钥")

        vessel_id = re.sub(r"\D", "", vessel_name)
        if len(vessel_id) == 7:
            params = {"userkey": api_key, "imo": vessel_id, "format": "json", "extradata": "voyage"}
        elif len(vessel_id) == 9:
            params = {"userkey": api_key, "mmsi": vessel_id, "format": "json", "extradata": "voyage"}
        else:
            raise ProviderUnavailable("船舶定位真实接口通常需要 MMSI 或 IMO，船名匹配需接入企业船舶主数据")

        response = requests.get(
            "https://api.vesselfinder.com/vessels",
            params=params,
            timeout=self.context.timeout,
        )
        response.raise_for_status()
        payload = response.json()
        vessel = payload[0] if isinstance(payload, list) and payload else payload
        ais = vessel.get("AIS") or vessel
        voyage = vessel.get("VOYAGE") or vessel.get("Voyage") or {}
        lat = float(ais.get("LATITUDE") or ais.get("LAT") or ais.get("lat") or 0)
        lng = float(ais.get("LONGITUDE") or ais.get("LON") or ais.get("lng") or 0)

        return {
            "source": "船舶定位接口",
            "query_type": "vessel",
            "active_tab": "vessel",
            "title": "船舶实时定位结果",
            "subtitle": "已读取船舶定位接口",
            "summary": {
                "船名": ais.get("NAME") or vessel_name,
                "MMSI": str(ais.get("MMSI") or "待更新"),
                "航次": str(voyage.get("VOYAGE") or "待更新"),
                "当前位置": "已获取定位",
                "经纬度": f"{lat:.4f}, {lng:.4f}" if lat and lng else "待更新",
                "航速": f"{ais.get('SPEED')} 节" if ais.get("SPEED") else "待更新",
                "始发港": voyage.get("DEP_PORT") or voyage.get("LAST_PORT") or "待更新",
                "目的港": ais.get("DESTINATION") or "待更新",
                "预计到港": display_time(ais.get("ETA") or ais.get("ETA_AIS")),
            },
            "timeline": [
                {"step": "定位更新", "time": display_time(ais.get("TIMESTAMP")), "place": "海上航线", "status": "已更新"}
            ],
            "map": {
                "center": [lat or 31.1, lng or 121.9],
                "markers": [{"name": ais.get("NAME") or vessel_name, "lat": lat, "lng": lng, "text": "船舶最新定位"}]
                if lat and lng
                else [],
                "route": [],
            },
            "notice": "真实接口数据已完成中文清洗，原始字段未在页面展示。",
        }

    def _fetch_container(self, container_no: str) -> dict:
        api_key = self.context.config.get("VESSELFINDER_CONTAINER_API_KEY")
        if not api_key:
            raise ProviderUnavailable("未配置集装箱跟踪接口密钥")

        response = requests.get(
            f"https://container.vesselfinder.com/api/1.0/container/{api_key}/{container_no}/AUTO",
            timeout=self.context.timeout,
        )
        response.raise_for_status()
        payload = response.json()
        if payload.get("status") in {"queued", "processing"}:
            raise ProviderUnavailable("接口正在准备数据，请稍后重试")

        shipment = payload.get("shipment") or payload
        events = shipment.get("events") or []
        timeline = [
            {
                "step": zh_status(str(event.get("description") or event.get("status") or "")),
                "time": display_time(event.get("date") or event.get("time")),
                "place": event.get("location") or "待更新",
                "status": "已更新",
            }
            for event in events
        ]
        return {
            "source": "集装箱跟踪接口",
            "query_type": "container",
            "active_tab": "container",
            "title": "集装箱跟踪结果",
            "subtitle": "已读取集装箱跟踪接口",
            "summary": {
                "箱号": container_no,
                "船公司": shipment.get("sealine_name") or "待更新",
                "当前状态": zh_status(shipment.get("status")),
                "起运港": shipment.get("origin") or "待更新",
                "中转港": shipment.get("transshipment") or "待更新",
                "目的港": shipment.get("destination") or "待更新",
                "预计到港": display_time(shipment.get("eta")),
            },
            "timeline": timeline,
            "map": _map_from_shipment(shipment),
            "notice": "真实接口数据已完成中文清洗，原始字段未在页面展示。",
        }

    def _fetch_bill(self, bill_no: str) -> dict:
        username = self.context.config.get("MAERSK_TRACKING_USERNAME")
        password = self.context.config.get("MAERSK_TRACKING_PASSWORD")
        if not username or not password:
            raise ProviderUnavailable("未配置提单跟踪接口账号")

        # 不同承运人授权接口差异很大。这里保留认证配置位，实际商用前按承运人文档扩展。
        raise ProviderUnavailable("提单真实接口适配待按企业承运人账号启用")


def _map_from_shipment(shipment: dict) -> dict:
    position = shipment.get("current_position") or {}
    lat = float(position.get("lat") or 0)
    lng = float(position.get("lng") or position.get("lon") or 0)
    return {
        "center": [lat or 31.1, lng or 121.9],
        "markers": [{"name": "当前位置", "lat": lat, "lng": lng, "text": "集装箱最新定位"}] if lat and lng else [],
        "route": [],
    }

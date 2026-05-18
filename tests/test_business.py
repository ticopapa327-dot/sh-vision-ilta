from __future__ import annotations

import unittest
from pathlib import Path

from ilta import create_app
from ilta.config import AppConfig
from ilta.services.carriers import (
    CARRIER_PROFILES,
    build_business_context,
    get_known_bill_prefixes,
    get_known_container_prefixes,
    get_prefix_reference,
    identify_carrier,
)
from ilta.services.detector import detect_query_type
from ilta.services.validators import container_check_digit, inspect_container_no


class TestConfig(AppConfig):
    DATABASE = str(Path("instance/test_ business.sqlite3").resolve())
    DEMO_MODE = True
    TESTING = True


class FreeModeConfig(AppConfig):
    DATABASE = str(Path("instance/test_free_mode.sqlite3").resolve())
    DEMO_MODE = False
    TESTING = True


class BusinessRulesTest(unittest.TestCase):
    def test_prd_examples_are_detected_correctly(self):
        self.assertEqual(detect_query_type("MSKU1234567").query_type, "container")
        self.assertEqual(detect_query_type("MOLU1234567").query_type, "bill")
        real_cosco_bill = detect_query_type("COAU7269097310")
        self.assertEqual(real_cosco_bill.normalized, "COAU7269097310")
        self.assertEqual(real_cosco_bill.query_type, "bill")
        self.assertEqual(detect_query_type("MAERSK EMDEN").query_type, "vessel")
        extracted = detect_query_type("箱号：MSKU 1234567，预计下周到港")
        self.assertEqual(extracted.normalized, "MSKU1234567")
        self.assertEqual(extracted.query_type, "container")
        full_width = detect_query_type("箱号：ＭＳＫＵ １２３４５６７")
        self.assertEqual(full_width.normalized, "MSKU1234567")
        self.assertEqual(full_width.query_type, "container")
        full_width_bill = detect_query_type("提单号：ＭＯＬＵ１２３４５６７")
        self.assertEqual(full_width_bill.normalized, "MOLU1234567")
        self.assertEqual(full_width_bill.query_type, "bill")
        imo = detect_query_type("IMO 9321483")
        self.assertEqual(imo.normalized, "9321483")
        self.assertEqual(imo.query_type, "vessel")
        mmsi = detect_query_type("MMSI：563123456")
        self.assertEqual(mmsi.normalized, "563123456")
        self.assertEqual(mmsi.query_type, "vessel")
        bill_text = (
            "Booking No. 7269097310 Bill of Lading No. COAU7269097310 "
            "Ocean Vessel Voy. No. XIN BEI LUN 285S "
            "Container / Seal No. FBIU5656999 / CW145593"
        )
        real_container = detect_query_type(bill_text)
        self.assertEqual(real_container.normalized, "FBIU5656999")
        self.assertEqual(real_container.query_type, "container")

    def test_carrier_identification(self):
        self.assertEqual(identify_carrier("container", "MSKU1234567")["name"], "马士基")
        self.assertEqual(identify_carrier("bill", "MOLU1234567")["name"], "海洋网联船务")
        self.assertEqual(identify_carrier("vessel", "MAERSK EMDEN")["name"], "马士基")
        self.assertEqual(identify_carrier("container", "HMMU1234567")["name"], "现代商船")
        self.assertEqual(identify_carrier("container", "YMLU1234567")["name"], "阳明海运")
        self.assertEqual(identify_carrier("container", "PILU1234567")["name"], "太平船务")
        self.assertEqual(identify_carrier("container", "FBIU5656999")["name"], CARRIER_PROFILES["wanhai"]["name"])
        self.assertEqual(identify_carrier("bill", "COAU7269097310")["name"], CARRIER_PROFILES["cosco"]["name"])

    def test_container_check_digit(self):
        body = "MSKU123456"
        valid_no = f"{body}{container_check_digit(body + '0')}"
        quality = inspect_container_no(valid_no)
        self.assertEqual(quality["level"], "success")

    def test_business_context_has_platforms(self):
        context = build_business_context("container", "MSKU1234567")
        self.assertEqual(context["carrier"]["name"], "马士基")
        self.assertGreaterEqual(len(context["recommended_platforms"]), 2)
        self.assertGreaterEqual(len(context["free_query_links"]), 2)
        self.assertEqual(context["free_query_links"][0]["query_text"], "MSKU1234567")
        self.assertTrue(context["next_steps"])

    def test_prefix_reference_includes_common_carriers(self):
        prefixes = get_prefix_reference()
        pairs = {(item["prefix"], item["carrier"]) for item in prefixes}
        self.assertIn(("MSKU", "马士基"), pairs)
        self.assertIn(("MOLU", "海洋网联船务"), pairs)
        self.assertIn(("HMMU", "现代商船"), pairs)
        self.assertIn(("YMLU", "阳明海运"), pairs)
        self.assertIn(("PILU", "太平船务"), pairs)
        self.assertTrue(all(item["url"].startswith("https://") for item in prefixes))

    def test_detector_prefix_sets_are_derived_from_carriers(self):
        self.assertIn("HMMU", get_known_container_prefixes())
        self.assertIn("FBIU", get_known_container_prefixes())
        self.assertIn("YMMU", get_known_bill_prefixes())
        self.assertIn("COAU", get_known_bill_prefixes())
        self.assertEqual(detect_query_type("YMLU1234567").query_type, "container")
        self.assertEqual(detect_query_type("MOLU1234567").query_type, "bill")


class ApiBusinessTest(unittest.TestCase):
    def test_query_payload_contains_business_fields(self):
        app = create_app(TestConfig)
        with app.test_client() as client:
            client.post("/login", data={"username": "admin", "password": "admin123"})
            resp = client.post("/api/query", json={"query": "MOLU1234567"})
            self.assertEqual(resp.status_code, 200)
            data = resp.get_json()["data"]
            self.assertEqual(data["query"]["type"], "bill")
            self.assertIn("business", data)
            self.assertIn("input_quality", data)
            self.assertIn("insights", data)
            self.assertIn("progress", data)
            self.assertIn("checklist", data)
            self.assertIn("copy_summary", data)
            self.assertEqual(data["business"]["carrier"]["name"], "海洋网联船务")
            self.assertTrue(data["business"]["free_query_links"])
            self.assertIn("免费入口：", data["copy_summary"])
            self.assertFalse(data["progress"][-1]["done"])
            self.assertGreaterEqual(len(data["checklist"]), 4)

            real = client.post("/api/query", json={"query": "FBIU5656999"}).get_json()["data"]
            self.assertEqual(real["query"]["type"], "container")
            self.assertEqual(real["summary"]["箱号"], "FBIU5656999")
            self.assertEqual(real["summary"]["当前状态"], "在船 / 运输中")
            self.assertEqual(real["business"]["carrier"]["name"], "万海航运")

            channels = client.get("/api/channels")
            self.assertEqual(channels.status_code, 200)
            self.assertTrue(channels.get_json()["data"]["carriers"])

            prefixes = client.get("/api/prefixes")
            self.assertEqual(prefixes.status_code, 200)
            self.assertTrue(prefixes.get_json()["data"])

            export = client.get("/api/history.csv")
            self.assertEqual(export.status_code, 200)
            self.assertIn("text/csv", export.mimetype)

            zim = client.post("/api/query", json={"query": "ZIMU1234567"}).get_json()["data"]
            self.assertEqual(zim["business"]["carrier"]["name"], "以星航运")
            self.assertEqual(zim["summary"]["船公司"], "以星航运")

    def test_free_mode_returns_real_portal_fallback(self):
        app = create_app(FreeModeConfig)
        with app.test_client() as client:
            client.post("/login", data={"username": "admin", "password": "admin123"})
            resp = client.post("/api/query", json={"query": "MSKU1234567"})
            self.assertEqual(resp.status_code, 200)
            data = resp.get_json()["data"]
            self.assertEqual(data["source"], "真实免费入口")
            self.assertEqual(data["summary"]["当前状态"], "待到官方入口查询")
            self.assertIn("不抓取私有平台", data["notice"])
            self.assertTrue(data["business"]["free_query_links"])
            self.assertIn("免费入口：", data["copy_summary"])


if __name__ == "__main__":
    unittest.main()

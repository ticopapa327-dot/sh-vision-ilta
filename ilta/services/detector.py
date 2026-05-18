from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

from .carriers import get_known_bill_prefixes, get_known_container_prefixes


CONTAINER_RE = re.compile(r"^[A-Z]{4}\d{7}$")
BILL_RE = re.compile(r"^[A-Z]{3,6}\d{6,14}$")
VESSEL_HINT_RE = re.compile(r"[A-Z][A-Z0-9 .-]{2,}")

KNOWN_CONTAINER_PREFIXES = get_known_container_prefixes()
KNOWN_BILL_PREFIXES = get_known_bill_prefixes()
BILL_FIRST_PREFIXES = {"MOLU", "ONEY", "COSC", "COAU"}


@dataclass(frozen=True)
class QueryDetection:
    normalized: str
    query_type: str
    label: str
    confidence: float
    note: str = ""


def detect_query_type(raw_text: str) -> QueryDetection:
    extracted, note = extract_query_candidate(raw_text)
    normalized = re.sub(r"\s+", " ", extracted.strip().upper())
    compact = re.sub(r"[\s-]+", "", normalized)

    if re.match(r"^\d{7}$|^\d{9}$", compact):
        return QueryDetection(compact, "vessel", "船舶实时定位", 0.9, note or "已识别为船舶唯一编号")

    prefix = compact[:4]
    if BILL_RE.match(compact) and prefix in BILL_FIRST_PREFIXES:
        return QueryDetection(compact, "bill", "提单/货物状态", 0.94, note)

    if CONTAINER_RE.match(compact) and prefix not in KNOWN_BILL_PREFIXES:
        confidence = 0.98 if prefix in KNOWN_CONTAINER_PREFIXES else 0.82
        return QueryDetection(compact, "container", "集装箱跟踪", confidence, note)

    if prefix in KNOWN_CONTAINER_PREFIXES and CONTAINER_RE.match(compact):
        return QueryDetection(compact, "container", "集装箱跟踪", 0.98, note)

    if " " in normalized or "/" in normalized:
        return QueryDetection(normalized, "vessel", "船舶实时定位", 0.85, note)

    if BILL_RE.match(compact):
        confidence = 0.92 if prefix in KNOWN_BILL_PREFIXES else 0.86
        return QueryDetection(compact, "bill", "提单/货物状态", confidence, note)

    if VESSEL_HINT_RE.match(normalized) and any(ch.isalpha() for ch in normalized):
        return QueryDetection(normalized, "vessel", "船舶实时定位", 0.72, note)

    return QueryDetection(normalized, "bill", "提单/货物状态", 0.55, note)


def extract_query_candidate(raw_text: str) -> tuple[str, str]:
    text = unicodedata.normalize("NFKC", raw_text).strip()
    upper = text.upper()
    compact_text = re.sub(r"[\s-]+", "", upper)

    vessel_id = re.search(r"(?:IMO|MMSI|国际海事组织编号|水上移动通信业务标识码)[:：#\s-]*(\d{7,9})", upper)
    if vessel_id:
        return vessel_id.group(1), "已从粘贴文本中提取船舶唯一编号"

    labeled_container = re.search(
        r"(?:CONTAINER\s*/?\s*SEAL\s*NO\.?|CONTAINER\s+NO\.?|CNTR\s*(?:NO\.?|NUMBER)?|箱号)"
        r"[\s:：.#-]*([A-Z]{4}[\s-]*\d(?:[\s-]*\d){6})",
        upper,
    )
    if labeled_container:
        value = re.sub(r"[\s-]+", "", labeled_container.group(1))
        return value, "已从粘贴文本中提取箱号"

    labeled_bill = re.search(
        r"(?:BILL\s+OF\s+LADING\s+NO\.?|B/L\s*(?:NO\.?|NUMBER)?|BL\s*(?:NO\.?|NUMBER)?|提单号)"
        r"[\s:：.#-]*([A-Z]{2,8}[\s-]*\d(?:[\s-]*\d){3,14})",
        upper,
    )
    if labeled_bill:
        value = re.sub(r"[\s-]+", "", labeled_bill.group(1))
        return value, "已从粘贴文本中提取提单号"

    for prefix in BILL_FIRST_PREFIXES:
        bill_first = re.search(rf"{prefix}(?:[\s-]*\d){{6,14}}", upper)
        if bill_first:
            value = re.sub(r"[\s-]+", "", bill_first.group(0))
            note = "已从粘贴文本中提取提单号" if value != compact_text else ""
            return value, note

    container = re.search(r"[A-Z]{4}[\s-]*\d[\s-]*\d[\s-]*\d[\s-]*\d[\s-]*\d[\s-]*\d[\s-]*\d", upper)
    if container:
        value = re.sub(r"[\s-]+", "", container.group(0))
        note = "已从粘贴文本中提取箱号" if value != upper else ""
        return value, note

    bill = re.search(r"[A-Z]{3,6}\d{6,14}", compact_text)
    if bill:
        note = "已从粘贴文本中提取提单号" if bill.group(0) != compact_text else ""
        return bill.group(0), note

    vessel = re.search(r"(?:船名|VESSEL|VESSEL NAME|船舶)[:：\s]+([A-Z0-9][A-Z0-9 .-]{2,40})", upper)
    if vessel:
        return vessel.group(1).strip(" .-"), "已从粘贴文本中提取船名"

    return text, ""

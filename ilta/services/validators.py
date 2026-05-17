from __future__ import annotations

import re


LETTER_VALUES = {
    "A": 10,
    "B": 12,
    "C": 13,
    "D": 14,
    "E": 15,
    "F": 16,
    "G": 17,
    "H": 18,
    "I": 19,
    "J": 20,
    "K": 21,
    "L": 23,
    "M": 24,
    "N": 25,
    "O": 26,
    "P": 27,
    "Q": 28,
    "R": 29,
    "S": 30,
    "T": 31,
    "U": 32,
    "V": 34,
    "W": 35,
    "X": 36,
    "Y": 37,
    "Z": 38,
}


def inspect_input(query_type: str, query_text: str) -> dict:
    if query_type == "container":
        return inspect_container_no(query_text)
    if query_type == "bill":
        return {
            "title": "提单号检查",
            "level": "info",
            "message": "提单号格式由承运人制定，建议同时用船公司官方入口和货代单据核验。",
            "details": ["如无法查询，可改用箱号或订舱号。"],
        }
    return {
        "title": "船舶查询检查",
        "level": "info",
        "message": "船名可能重名，使用国际海事组织编号或水上移动通信业务标识码更准确。",
        "details": ["如果定位结果不确定，请回到订舱确认书核对船名和航次。"],
    }


def inspect_container_no(container_no: str) -> dict:
    compact = re.sub(r"[\s-]+", "", container_no.upper())
    if not re.match(r"^[A-Z]{4}\d{7}$", compact):
        return {
            "title": "箱号格式检查",
            "level": "warning",
            "message": "箱号格式不完整，标准格式通常为四位字母加七位数字。",
            "details": ["请核对是否漏输字母、数字或把字母 O 误写为数字 0。"],
        }

    category = compact[3]
    expected = container_check_digit(compact)
    actual = int(compact[-1])
    details = [
        f"箱主代码：{compact[:3]}",
        f"设备类别：{_category_label(category)}",
        f"系统计算校验位：{expected}",
    ]
    if expected == actual:
        return {
            "title": "箱号格式检查",
            "level": "success",
            "message": "箱号格式和校验位均通过。",
            "details": details,
        }
    return {
        "title": "箱号格式检查",
        "level": "warning",
        "message": f"箱号格式正确，但校验位不匹配，建议核对最后一位数字是否应为 {expected}。",
        "details": details,
    }


def container_check_digit(container_no: str) -> int:
    body = container_no[:10]
    total = 0
    for index, char in enumerate(body):
        value = LETTER_VALUES[char] if char.isalpha() else int(char)
        total += value * (2**index)
    digit = total % 11
    return 0 if digit == 10 else digit


def _category_label(category: str) -> str:
    return {
        "U": "货运集装箱",
        "J": "可拆卸设备",
        "Z": "挂车或底盘车",
    }.get(category, "非标准类别，请核对箱号第四位")

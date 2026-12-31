"""页面共用的校验、表格与导出辅助。"""

from __future__ import annotations

import re
from typing import Any, Iterable, Mapping

import pandas as pd

from lexiflow.analytics import MASTERY_LABELS, QUESTION_TYPE_LABELS, mastery_key, parse_datetime
from lexiflow.quiz import QUESTION_TYPE_LABELS as QUIZ_TYPE_LABELS

WORD_COLUMNS = [
    "单词",
    "音标",
    "词性",
    "中文释义",
    "分类",
    "难度",
    "掌握度",
    "练习次数",
    "正确率",
]

WORD_EXPORT_COLUMNS = [
    "单词",
    "音标",
    "词性",
    "中文释义",
    "英文例句",
    "中文例句",
    "分类",
    "难度",
    "掌握度",
    "练习次数",
    "答对次数",
    "正确率(%)",
]


def validate_word_payload(payload: Mapping[str, Any]) -> tuple[dict[str, str], list[str]]:
    """清洗并校验词条表单；返回可写入的数据与错误列表。"""

    data = {
        "word": str(payload.get("word") or "").strip(),
        "phonetic": str(payload.get("phonetic") or "").strip(),
        "part_of_speech": str(payload.get("part_of_speech") or "").strip(),
        "meaning_zh": str(payload.get("meaning_zh") or "").strip(),
        "example_en": str(payload.get("example_en") or "").strip(),
        "example_zh": str(payload.get("example_zh") or "").strip(),
        "category": str(payload.get("category") or "").strip(),
        "difficulty": str(payload.get("difficulty") or "").strip(),
    }
    errors: list[str] = []
    if not data["word"]:
        errors.append("请填写英文单词。")
    elif not re.fullmatch(r"[A-Za-z][A-Za-z\s'’\-]*", data["word"]):
        errors.append("英文单词只能包含英文字母、空格、连字符或撇号，且以字母开头。")
    if not data["meaning_zh"]:
        errors.append("请填写中文释义。")
    if not data["part_of_speech"]:
        errors.append("请选择词性。")
    if not data["category"]:
        errors.append("请填写或选择分类。")
    if not data["difficulty"]:
        errors.append("请选择难度。")
    limits = {
        "word": (80, "英文单词"),
        "phonetic": (120, "音标"),
        "part_of_speech": (20, "词性"),
        "meaning_zh": (255, "中文释义"),
        "example_en": (500, "英文例句"),
        "example_zh": (500, "中文例句"),
        "category": (40, "分类"),
        "difficulty": (10, "难度"),
    }
    for key, (limit, label) in limits.items():
        if len(data[key]) > limit:
            errors.append(f"{label}不能超过 {limit} 个字符。")
    return data, errors


def word_display_frame(words: Iterable[Mapping[str, Any]]) -> pd.DataFrame:
    rows = []
    for item in words:
        mastery = item.get("mastery") or mastery_key(
            int(item.get("attempts") or 0), float(item.get("accuracy") or 0)
        )
        rows.append(
            {
                "单词": item.get("word", ""),
                "音标": item.get("phonetic", ""),
                "词性": item.get("part_of_speech", ""),
                "中文释义": item.get("meaning_zh", ""),
                "分类": item.get("category", ""),
                "难度": item.get("difficulty", ""),
                "掌握度": MASTERY_LABELS.get(mastery, "未学习"),
                "练习次数": int(item.get("attempts") or 0),
                "正确率": float(item.get("accuracy") or 0.0),
            }
        )
    return pd.DataFrame(rows, columns=WORD_COLUMNS)


def word_export_frame(words: Iterable[Mapping[str, Any]]) -> pd.DataFrame:
    rows = []
    for item in words:
        mastery = item.get("mastery") or mastery_key(
            int(item.get("attempts") or 0), float(item.get("accuracy") or 0)
        )
        rows.append(
            {
                "单词": item.get("word", ""),
                "音标": item.get("phonetic", ""),
                "词性": item.get("part_of_speech", ""),
                "中文释义": item.get("meaning_zh", ""),
                "英文例句": item.get("example_en", ""),
                "中文例句": item.get("example_zh", ""),
                "分类": item.get("category", ""),
                "难度": item.get("difficulty", ""),
                "掌握度": MASTERY_LABELS.get(mastery, "未学习"),
                "练习次数": int(item.get("attempts") or 0),
                "答对次数": int(item.get("correct_count") or 0),
                "正确率(%)": round(float(item.get("accuracy") or 0.0), 1),
            }
        )
    return pd.DataFrame(rows, columns=WORD_EXPORT_COLUMNS)


def csv_bytes(frame: pd.DataFrame) -> bytes:
    """带 UTF-8 BOM，Excel 直接打开也不会中文乱码。"""

    return frame.to_csv(index=False).encode("utf-8-sig")


def _correct_answer(record: Mapping[str, Any]) -> str:
    if record.get("question_type") == "en_to_zh":
        return str(record.get("meaning_zh") or "")
    return str(record.get("word") or "")


def records_display_frame(records: Iterable[Mapping[str, Any]]) -> pd.DataFrame:
    rows = []
    for record in records:
        try:
            answered = parse_datetime(record.get("answered_at")).strftime("%m-%d %H:%M")
        except (TypeError, ValueError):
            answered = str(record.get("answered_at") or "")
        rows.append(
            {
                "时间": answered,
                "单词": record.get("word", ""),
                "题型": QUIZ_TYPE_LABELS.get(
                    record.get("question_type"), QUESTION_TYPE_LABELS.get(record.get("question_type"), "")
                ),
                "你的答案": record.get("user_answer") or "（未作答）",
                "正确答案": _correct_answer(record),
                "结果": "✓ 正确" if int(record.get("is_correct") or 0) else "✗ 错误",
            }
        )
    return pd.DataFrame(rows, columns=["时间", "单词", "题型", "你的答案", "正确答案", "结果"])


def records_export_frame(records: Iterable[Mapping[str, Any]]) -> pd.DataFrame:
    rows = []
    for record in records:
        try:
            answered = parse_datetime(record.get("answered_at")).strftime("%Y-%m-%d %H:%M:%S")
        except (TypeError, ValueError):
            answered = str(record.get("answered_at") or "")
        rows.append(
            {
                "答题时间": answered,
                "单词": record.get("word", ""),
                "音标": record.get("phonetic", ""),
                "分类": record.get("category", ""),
                "难度": record.get("difficulty", ""),
                "题型": QUIZ_TYPE_LABELS.get(
                    record.get("question_type"), QUESTION_TYPE_LABELS.get(record.get("question_type"), "")
                ),
                "你的答案": record.get("user_answer") or "",
                "正确答案": _correct_answer(record),
                "是否正确": "正确" if int(record.get("is_correct") or 0) else "错误",
            }
        )
    return pd.DataFrame(
        rows,
        columns=["答题时间", "单词", "音标", "分类", "难度", "题型", "你的答案", "正确答案", "是否正确"],
    )

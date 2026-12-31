"""学习数据的统计辅助函数（与 Streamlit 解耦，便于单元测试）。"""

from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime, time, timedelta
from typing import Any, Iterable, Mapping
from zoneinfo import ZoneInfo

DEFAULT_TIMEZONE = "Asia/Shanghai"

MASTERY_LABELS = {
    "new": "未学习",
    "learning": "学习中",
    "mastered": "已掌握",
}
MASTERY_ORDER = ("mastered", "learning", "new")
MASTERY_COLORS = {
    "mastered": "#2A7862",
    "learning": "#DFA93F",
    "new": "#E5DED1",
}

QUESTION_TYPE_LABELS = {
    "en_to_zh": "英译中 · 选择题",
    "zh_to_en": "中译英 · 拼写题",
}


def now_local(timezone: str = DEFAULT_TIMEZONE) -> datetime:
    """返回指定时区的当前本地时间（去掉 tzinfo，便于写入 DATETIME 列）。"""

    return datetime.now(ZoneInfo(timezone)).replace(tzinfo=None, microsecond=0)


def mastery_key(attempts: int, accuracy: float) -> str:
    """掌握度规则：至少练习 3 次且正确率不低于 80% 视为已掌握。"""

    attempts = int(attempts or 0)
    if attempts <= 0:
        return "new"
    if attempts >= 3 and float(accuracy or 0) >= 80.0:
        return "mastered"
    return "learning"


def parse_date(value: Any) -> date:
    """兼容 MySQL 的 date/datetime 与 SQLite 的文本日期。"""

    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value)[:10])


def parse_datetime(value: Any) -> datetime:
    if isinstance(value, datetime):
        return value
    if isinstance(value, date):
        return datetime.combine(value, time.min)
    text = str(value).strip().replace("T", " ")
    if "." in text:
        text = text.split(".", 1)[0]
    for pattern in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return datetime.strptime(text[:19], pattern)
        except ValueError:
            continue
    return datetime.fromisoformat(text)


def calculate_streak(active_days: Iterable[date], today: date) -> int:
    """从今天（若今天未学习则从昨天）向前数连续有学习记录的天数。"""

    days = set(active_days)
    if not days:
        return 0
    cursor = today
    if cursor not in days:
        cursor = today - timedelta(days=1)
        if cursor not in days:
            return 0
    streak = 0
    while cursor in days:
        streak += 1
        cursor -= timedelta(days=1)
    return streak


def fill_daily_series(
    rows: Iterable[Mapping[str, Any]], days: int, today: date
) -> list[dict[str, Any]]:
    """把 SQL 的按日聚合成补全为连续的 N 天序列，没有记录的天补 0。"""

    grouped: dict[date, tuple[int, int]] = {}
    for row in rows:
        grouped[parse_date(row["day"])] = (
            int(row.get("attempts") or 0),
            int(row.get("correct_count") or 0),
        )

    series: list[dict[str, Any]] = []
    for offset in range(days - 1, -1, -1):
        current = today - timedelta(days=offset)
        attempts, correct = grouped.get(current, (0, 0))
        series.append(
            {
                "day": current,
                "attempts": attempts,
                "correct": correct,
                "accuracy": round(correct * 100.0 / attempts, 1) if attempts else 0.0,
            }
        )
    return series


def mastery_distribution(words: Iterable[Mapping[str, Any]]) -> dict[str, int]:
    counts = {"mastered": 0, "learning": 0, "new": 0}
    for word in words:
        key = word.get("mastery") or mastery_key(
            int(word.get("attempts") or 0), float(word.get("accuracy") or 0)
        )
        counts[key] = counts.get(key, 0) + 1
    return counts


def summarize_records(records: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    records = list(records)
    total = len(records)
    correct = sum(int(record.get("is_correct") or 0) for record in records)
    return {
        "total": total,
        "correct": correct,
        "accuracy": round(correct * 100.0 / total, 1) if total else 0.0,
    }


def category_breakdown(records: Iterable[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """按词库分类统计答题量与正确率。"""

    grouped: dict[str, dict[str, int]] = defaultdict(lambda: {"attempts": 0, "correct": 0})
    for record in records:
        category = record.get("category") or "未分类"
        grouped[category]["attempts"] += 1
        if int(record.get("is_correct") or 0):
            grouped[category]["correct"] += 1

    result = []
    for category, counts in grouped.items():
        attempts = counts["attempts"]
        correct = counts["correct"]
        result.append(
            {
                "category": category,
                "attempts": attempts,
                "correct": correct,
                "accuracy": round(correct * 100.0 / attempts, 1) if attempts else 0.0,
            }
        )
    result.sort(key=lambda item: (item["attempts"], item["accuracy"]), reverse=True)
    return result

"""出题、判分与结果整理。这里不依赖 Streamlit，方便单元测试。"""

from __future__ import annotations

import random
from typing import Any, Iterable, Mapping, Sequence

MODE_OPTIONS = {
    "mixed": "混合挑战",
    "en_to_zh": "英译中 · 选择题",
    "zh_to_en": "中译英 · 拼写题",
}
MODE_DESCRIPTIONS = {
    "mixed": "两种题型随机出现，全面检验词汇掌握程度。",
    "en_to_zh": "看到英文，从四个中文释义中选出正确的一项。",
    "zh_to_en": "根据中文释义，拼写出对应的英文单词。",
}
QUESTION_TYPE_LABELS = {
    "en_to_zh": "英译中 · 选择题",
    "zh_to_en": "中译英 · 拼写题",
}
SPELLING_TYPES = ("zh_to_en",)


def normalize_answer(value: Any) -> str:
    """拼写题判分前统一大小写与首尾/多余空白。"""

    return " ".join(str(value or "").strip().lower().split())


def is_correct(item: Mapping[str, Any], answer: Any) -> bool:
    if item["question_type"] in SPELLING_TYPES:
        return normalize_answer(answer) == normalize_answer(item["correct_answer"])
    return str(answer or "").strip() == str(item["correct_answer"]).strip()


def _spelling_hint(word: str) -> str:
    letters = [char for char in word if char.isalpha()]
    first = next((char.upper() for char in word if char.isalpha()), "?")
    return f"{len(letters)} 个字母 · 首字母 {first}"


def _build_choice_item(
    word: Mapping[str, Any],
    distractors: Sequence[Mapping[str, Any]],
    rng: random.Random,
) -> dict[str, Any]:
    correct = str(word["meaning_zh"])
    seen = {correct}
    candidates: list[str] = []
    for other in distractors:
        meaning = str(other.get("meaning_zh") or "").strip()
        if not meaning or meaning in seen:
            continue
        seen.add(meaning)
        candidates.append(meaning)
    if len(candidates) < 3:
        raise ValueError(
            "当前词库中可用的中文释义不足 4 个，无法生成选择题。请改用拼写题，或先向词库添加更多词条。"
        )
    options = [correct, *rng.sample(candidates, 3)]
    rng.shuffle(options)
    return {
        "word_id": word["id"],
        "word": word["word"],
        "phonetic": word.get("phonetic") or "",
        "part_of_speech": word.get("part_of_speech") or "",
        "meaning_zh": word["meaning_zh"],
        "example_en": word.get("example_en") or "",
        "example_zh": word.get("example_zh") or "",
        "category": word.get("category") or "",
        "difficulty": word.get("difficulty") or "",
        "question_type": "en_to_zh",
        "prompt": word["word"],
        "hint": word.get("part_of_speech") or "",
        "options": options,
        "correct_answer": correct,
    }


def _build_spelling_item(word: Mapping[str, Any]) -> dict[str, Any]:
    correct = str(word["word"])
    return {
        "word_id": word["id"],
        "word": correct,
        "phonetic": word.get("phonetic") or "",
        "part_of_speech": word.get("part_of_speech") or "",
        "meaning_zh": word["meaning_zh"],
        "example_en": word.get("example_en") or "",
        "example_zh": word.get("example_zh") or "",
        "category": word.get("category") or "",
        "difficulty": word.get("difficulty") or "",
        "question_type": "zh_to_en",
        "prompt": word["meaning_zh"],
        "hint": _spelling_hint(correct),
        "options": [],
        "correct_answer": correct,
    }


def generate_quiz(
    words: Sequence[Mapping[str, Any]],
    count: int,
    mode: str = "mixed",
    rng: random.Random | None = None,
    distractor_pool: Sequence[Mapping[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """从目标词条中不重复抽题；选择题的干扰项可来自更大的词库。"""

    if mode not in MODE_OPTIONS:
        raise ValueError("未知的练习模式。")
    word_list = list(words)
    if not word_list:
        raise ValueError("当前筛选范围内没有可用的词条。")
    count = int(count)
    if count < 1:
        raise ValueError("题目数量必须大于 0。")
    if count > len(word_list):
        raise ValueError(f"题目数量不能超过可用词条数量（{len(word_list)} 个）。")
    if any(not item.get("meaning_zh") or not item.get("word") for item in word_list):
        raise ValueError("词条数据不完整，请先补全单词和中文释义。")

    rng = rng or random.Random()
    pool = list(distractor_pool) if distractor_pool is not None else word_list
    sampled = rng.sample(word_list, count)
    items: list[dict[str, Any]] = []
    for index, word in enumerate(sampled, start=1):
        qtype = rng.choice(("en_to_zh", "zh_to_en")) if mode == "mixed" else mode
        if qtype == "en_to_zh":
            item = _build_choice_item(word, pool, rng)
        else:
            item = _build_spelling_item(word)
        item["number"] = index
        items.append(item)
    return items


def grade_quiz(
    items: Sequence[Mapping[str, Any]], answers: Mapping[int, Any]
) -> list[dict[str, Any]]:
    """返回带用户答案与判分结果的逐题明细，顺序与题目一致。"""

    results: list[dict[str, Any]] = []
    for index, item in enumerate(items):
        answer = answers.get(index, "")
        answer_text = "" if answer is None else str(answer)
        results.append(
            {
                **dict(item),
                "user_answer": answer_text,
                "is_correct": is_correct(item, answer_text),
            }
        )
    return results


def score_percent(results: Iterable[Mapping[str, Any]]) -> int:
    results = list(results)
    if not results:
        return 0
    correct = sum(1 for item in results if item.get("is_correct"))
    return round(correct * 100 / len(results))

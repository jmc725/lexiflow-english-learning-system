"""单词练习：配置 → 答题 → 逐题解析，练习结果实时写入数据库。"""

from __future__ import annotations

import random
import uuid
from typing import Any, Mapping

import streamlit as st

from lexiflow.analytics import QUESTION_TYPE_LABELS, now_local
from lexiflow.config import Settings
from lexiflow.db import DatabaseError, Repository
from lexiflow.quiz import MODE_DESCRIPTIONS, MODE_OPTIONS, generate_quiz, grade_quiz, score_percent
from lexiflow.seed_data import DIFFICULTIES
from lexiflow.ui import (
    e,
    go_to,
    page_header,
    quiz_summary_html,
    score_ring_html,
    section_header,
)


def _answer_key(quiz_id: str, index: int) -> str:
    return f"quiz_{quiz_id}_answer_{index}"


def _reset_quiz() -> None:
    st.session_state.pop("quiz", None)


def _render_setup(repo: Repository, settings: Settings) -> None:
    all_words = repo.list_words()
    categories = repo.get_categories()
    category_choices = ["全部词库", *categories]
    difficulty_choices = ["全部难度", *DIFFICULTIES]
    if st.session_state.get("quiz_category") not in category_choices:
        st.session_state.pop("quiz_category", None)
    if st.session_state.get("quiz_difficulty") not in difficulty_choices:
        st.session_state.pop("quiz_difficulty", None)
    if st.session_state.get("quiz_mode") not in MODE_OPTIONS:
        st.session_state.pop("quiz_mode", None)

    with st.container(key="quiz_setup"):
        category_col, difficulty_col, count_col = st.columns([1.15, 0.95, 1.0], gap="medium")
        with category_col:
            category = st.selectbox("出题范围", category_choices, key="quiz_category")
        with difficulty_col:
            difficulty = st.selectbox("难度", difficulty_choices, key="quiz_difficulty")

        pool = repo.list_words(
            category=None if category == "全部词库" else category,
            difficulty=None if difficulty == "全部难度" else difficulty,
        )
        count_options = [n for n in (5, 10, 15, 20) if n <= len(pool)]
        if len(pool) > 0 and not count_options:
            count_options = [len(pool)]
        if count_options:
            if st.session_state.get("quiz_count") not in count_options:
                st.session_state.pop("quiz_count", None)
            with count_col:
                count = st.selectbox(
                    "题目数量",
                    count_options,
                    index=count_options.index(10) if 10 in count_options else len(count_options) - 1,
                    format_func=lambda n: f"{n} 题",
                    key="quiz_count",
                )
        else:
            count = 0
            with count_col:
                st.caption("题目数量")
                st.markdown("**暂无可用词条**")

        mode = st.radio(
            "练习模式",
            list(MODE_OPTIONS.keys()),
            format_func=lambda key: MODE_OPTIONS[key],
            horizontal=True,
            key="quiz_mode",
        )
        st.caption(MODE_DESCRIPTIONS.get(mode, ""))

    unique_meanings = len({item["meaning_zh"] for item in all_words})
    needs_choice = mode in {"mixed", "en_to_zh"}
    enough_for_choice = unique_meanings >= 4
    ready = bool(pool) and enough_for_choice and count > 0

    st.markdown('<div style="height:8px"></div>', unsafe_allow_html=True)
    info_col, start_col = st.columns([3.2, 1.25], gap="medium")
    with info_col:
        if not all_words:
            st.warning("词库为空。请先到“词汇库”添加词条，或者恢复演示数据。")
        elif not pool:
            st.warning("当前出题范围和难度下没有词条，请调整筛选条件。")
        elif needs_choice and not enough_for_choice:
            st.warning("当前词库可用的中文释义不足 4 个，暂时无法生成选择题。可以先使用“中译英 · 拼写题”。")
        else:
            st.markdown(
                '<div class="result-bar"><span>'
                f"当前范围共有 <b>{len(pool)}</b> 个词条，本轮随机抽取 <b>{count}</b> 个，每个词条只出现一次。"
                "</span></div>",
                unsafe_allow_html=True,
            )
    with start_col:
        start_clicked = st.button(
            "开始练习",
            key="start_quiz",
            type="primary",
            width="stretch",
            disabled=not ready,
        )

    st.caption("练习提示：选择题直接点选；拼写题不区分大小写，提交前请检查拼写。")

    if not start_clicked:
        return
    if not ready:
        st.error("当前条件还无法开始练习，请根据上方提示调整。")
        return
    try:
        items = generate_quiz(
            pool,
            count,
            mode,
            rng=random.Random(),
            distractor_pool=all_words,
        )
    except ValueError as exc:
        st.error(str(exc))
        return
    quiz_id = uuid.uuid4().hex[:8]
    st.session_state["quiz"] = {
        "id": quiz_id,
        "phase": "taking",
        "items": items,
        "mode": mode,
        "mode_label": MODE_OPTIONS[mode],
        "filters": {
            "category": "全部词库" if category == "全部词库" else category,
            "difficulty": "全部难度" if difficulty == "全部难度" else difficulty,
            "instruction": MODE_DESCRIPTIONS[mode],
        },
        "created_at": now_local(settings.timezone).strftime("%Y-%m-%d %H:%M"),
    }
    st.rerun()


def _render_question(index: int, total: int, item: Mapping[str, Any], quiz_id: str) -> None:
    badge = e(QUESTION_TYPE_LABELS.get(item["question_type"], "词汇题"))
    if item["question_type"] == "en_to_zh":
        body = (
            f'<div class="q-word">{e(item["word"])}</div>'
            f'<div class="q-meta"><span class="phon">{e(item.get("phonetic") or "")}</span>'
            f'<span class="pos-chip">{e(item.get("part_of_speech") or "")}</span></div>'
        )
    else:
        body = (
            f'<div class="q-meaning">{e(item["meaning_zh"])}</div>'
            f'<div class="q-meta"><span class="pos-chip">{e(item.get("part_of_speech") or "")}</span>'
            f'<span>{e(item.get("hint") or "")}</span></div>'
        )
    st.markdown(
        f'<div class="quiz-question"><div class="q-head"><div>'
        f'<div class="q-index">QUESTION {index:02d} / {total:02d}</div>{body}'
        f'</div><span class="q-badge">{badge}</span></div>'
        '<div class="q-divider"></div></div>',
        unsafe_allow_html=True,
    )
    if item["question_type"] == "en_to_zh":
        st.radio(
            f"第 {index} 题",
            item["options"],
            index=None,
            key=_answer_key(quiz_id, index - 1),
            label_visibility="collapsed",
        )
    else:
        st.text_input(
            f"第 {index} 题：请拼写英文单词",
            key=_answer_key(quiz_id, index - 1),
            placeholder="输入英文单词，注意拼写",
            label_visibility="collapsed",
        )


def _render_taking(repo: Repository, settings: Settings, quiz: dict[str, Any]) -> None:
    items = quiz["items"]
    quiz_id = quiz["id"]
    st.markdown(quiz_summary_html(quiz), unsafe_allow_html=True)
    with st.form("quiz_answer_form"):
        for index, item in enumerate(items, start=1):
            _render_question(index, len(items), item, quiz_id)
            if index < len(items):
                st.markdown(
                    '<div style="height:1px;background:#ece4d6;margin:16px 0 15px 0;"></div>',
                    unsafe_allow_html=True,
                )
        st.markdown('<div style="height:8px"></div>', unsafe_allow_html=True)
        with st.container(key="quiz_submit_zone"):
            submitted = st.form_submit_button("提交答案 · 查看结果", type="primary")

    if not submitted:
        return

    answers: dict[int, Any] = {}
    missing: list[int] = []
    for index, item in enumerate(items):
        value = st.session_state.get(_answer_key(quiz_id, index))
        if value is None or str(value).strip() == "":
            missing.append(index + 1)
        answers[index] = value or ""
    if missing:
        st.error("还有第 " + "、".join(str(number) for number in missing) + " 题未作答，请全部完成后再提交。")
        return

    results = grade_quiz(items, answers)
    answered_at = now_local(settings.timezone)
    records = [
        {
            "word_id": result["word_id"],
            "question_type": result["question_type"],
            "user_answer": result["user_answer"],
            "is_correct": result["is_correct"],
            "answered_at": answered_at,
        }
        for result in results
    ]
    try:
        repo.create_records(records)
    except DatabaseError as exc:
        st.error(f"答案已判定，但保存练习记录失败：{exc}")
        return
    quiz["results"] = results
    quiz["score"] = score_percent(results)
    quiz["phase"] = "review"
    quiz["completed_at"] = answered_at.strftime("%Y-%m-%d %H:%M")
    st.session_state["quiz"] = quiz
    st.rerun()


def _review_html(results: list[Mapping[str, Any]]) -> str:
    cards: list[str] = []
    for index, item in enumerate(results, start=1):
        correct = bool(item.get("is_correct"))
        status = "✓ 回答正确" if correct else "✗ 回答错误"
        user_answer = item.get("user_answer") or "（未作答）"
        correct_answer = str(item.get("correct_answer") or "")
        if correct:
            answer_row = (
                '<div class="review-row"><span class="label">你的答案</span>'
                f'<span class="answer-ok">{e(user_answer)}</span></div>'
            )
        else:
            answer_row = (
                '<div class="review-row"><span class="label">你的答案</span>'
                f'<span class="answer-bad">{e(user_answer)}</span>'
                '<span class="label" style="margin-left:10px">正确答案</span>'
                f'<span class="correct-answer">{e(correct_answer)}</span></div>'
            )
        phonetic = e(item.get("phonetic") or "")
        example_en = e(item.get("example_en") or "")
        example_zh = e(item.get("example_zh") or "")
        example_html = ""
        if example_en or example_zh:
            example_html = (
                f'<div class="review-example">{example_en}'
                f'<div class="review-example-zh">{example_zh}</div></div>'
            )
        cards.append(
            f'<div class="review-item {"correct" if correct else "wrong"}">'
            '<div class="review-head">'
            f'<span class="review-num">{index:02d}</span>'
            f'<span class="review-word">{e(item.get("word", ""))}</span>'
            f'<span class="review-phon">{phonetic}</span>'
            f'<span class="review-status">{status}</span></div>'
            f'<div class="review-meaning">{e(item.get("meaning_zh", ""))}</div>'
            f"{answer_row}{example_html}</div>"
        )
    return '<div class="review-list">' + "".join(cards) + "</div>"


def _render_review(repo: Repository, settings: Settings, quiz: dict[str, Any]) -> None:
    results = quiz.get("results") or []
    if not results:
        _reset_quiz()
        st.rerun()
        return
    correct = sum(1 for item in results if item.get("is_correct"))
    total = len(results)
    score = int(quiz.get("score") or score_percent(results))
    if score >= 90:
        title = "太棒了，这些词已经装进脑子里了。"
    elif score >= 75:
        title = "状态不错，再巩固一下就更稳了。"
    elif score >= 60:
        title = "基础已经打底，重点看看下面的错题。"
    else:
        title = "别急，错题正是下一次进步的起点。"
    st.markdown(
        '<div class="result-hero"><div class="result-copy">'
        '<div class="result-kicker">Practice Complete</div>'
        f'<div class="result-title">{e(title)}</div>'
        f'<div class="result-sub">本轮答对 {correct} / {total} 题，成绩已写入学习统计。</div>'
        f"</div>{score_ring_html(score)}</div>",
        unsafe_allow_html=True,
    )
    action_cols = st.columns([1.2, 1.15, 3.4], gap="small")
    with action_cols[0]:
        st.button(
            "再练一组",
            key="review_again",
            type="primary",
            width="stretch",
            on_click=_reset_quiz,
        )
    with action_cols[1]:
        st.button(
            "查看学习统计",
            key="review_statistics",
            width="stretch",
            on_click=go_to,
            args=("statistics",),
        )
    section_header(
        "逐题解析",
        "绿色为答对，暖色为答错；错题会展示你的答案、正确答案与例句。",
        kicker="Review",
    )
    st.markdown(_review_html(results), unsafe_allow_html=True)


def render(repo: Repository, settings: Settings) -> None:
    page_header(
        "DAILY PRACTICE",
        "单词练习",
        "从词库中随机抽题，选择题与拼写题自由组合。提交后立即判分、逐题解析，并把结果记入学习档案。",
    )
    quiz = st.session_state.get("quiz")
    if not quiz or quiz.get("phase") not in {"taking", "review"}:
        _render_setup(repo, settings)
    elif quiz["phase"] == "taking":
        _render_taking(repo, settings, quiz)
    else:
        _render_review(repo, settings, quiz)

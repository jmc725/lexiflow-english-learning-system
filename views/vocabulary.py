"""词汇库：搜索、筛选、新增、编辑、删除与导出。"""

from __future__ import annotations

from typing import Any, Mapping, Sequence

import streamlit as st

from lexiflow.analytics import MASTERY_LABELS, now_local
from lexiflow.config import Settings
from lexiflow.db import DatabaseError, Repository
from lexiflow.seed_data import CATEGORIES, DIFFICULTIES, PARTS_OF_SPEECH
from lexiflow.ui import empty_state_html, flash, page_header
from views.common import csv_bytes, validate_word_payload, word_display_frame, word_export_frame

_MASTERY_OPTIONS = {"全部掌握度": None, **{label: key for key, label in MASTERY_LABELS.items()}}


def _field_payload(
    prefix: str,
    values: Mapping[str, Any],
    category_options: Sequence[str],
    pos_options: Sequence[str],
) -> dict[str, Any]:
    """渲染词条表单字段并返回原始输入；由 validate_word_payload 统一校验。"""

    col_word, col_phonetic, col_pos = st.columns([1.25, 1.25, 0.72], gap="small")
    with col_word:
        word = st.text_input(
            "英文单词 *",
            value=str(values.get("word") or ""),
            key=f"{prefix}_word",
            max_chars=80,
            placeholder="例如 resilient",
        )
    with col_phonetic:
        phonetic = st.text_input(
            "音标",
            value=str(values.get("phonetic") or ""),
            key=f"{prefix}_phonetic",
            max_chars=120,
            placeholder="例如 /rɪˈzɪliənt/",
        )
    with col_pos:
        current_pos = str(values.get("part_of_speech") or "")
        pos_choices = list(dict.fromkeys([*pos_options, current_pos])) if current_pos else list(pos_options)
        pos_index = pos_choices.index(current_pos) if current_pos in pos_choices else 0
        part_of_speech = st.selectbox(
            "词性 *",
            pos_choices,
            index=pos_index,
            key=f"{prefix}_pos",
        )

    col_meaning, col_category, col_difficulty = st.columns([1.65, 1.0, 0.72], gap="small")
    with col_meaning:
        meaning_zh = st.text_input(
            "中文释义 *",
            value=str(values.get("meaning_zh") or ""),
            key=f"{prefix}_meaning",
            max_chars=255,
            placeholder="例如 有韧性的；能迅速恢复的",
        )
    with col_category:
        current_category = str(values.get("category") or "")
        category_choices = list(category_options) or list(CATEGORIES)
        if current_category and current_category not in category_choices:
            category_choices = [*category_choices, current_category]
        default_category = current_category if current_category else (
            "四六级" if "四六级" in category_choices else category_choices[0]
        )
        category = st.selectbox(
            "分类 *",
            category_choices,
            index=category_choices.index(default_category),
            key=f"{prefix}_category",
            accept_new_options=True,
            placeholder="选择或输入新分类",
        )
    with col_difficulty:
        current_difficulty = str(values.get("difficulty") or "中等")
        difficulty_choices = list(dict.fromkeys([*DIFFICULTIES, current_difficulty]))
        difficulty = st.selectbox(
            "难度 *",
            difficulty_choices,
            index=difficulty_choices.index(current_difficulty),
            key=f"{prefix}_difficulty",
        )

    col_en, col_zh = st.columns(2, gap="small")
    with col_en:
        example_en = st.text_input(
            "英文例句",
            value=str(values.get("example_en") or ""),
            key=f"{prefix}_example_en",
            max_chars=500,
            placeholder="例如 She is resilient in the face of setbacks.",
        )
    with col_zh:
        example_zh = st.text_input(
            "中文例句",
            value=str(values.get("example_zh") or ""),
            key=f"{prefix}_example_zh",
            max_chars=500,
            placeholder="例如 面对挫折时，她很有韧性。",
        )
    return {
        "word": word,
        "phonetic": phonetic,
        "part_of_speech": part_of_speech,
        "meaning_zh": meaning_zh,
        "example_en": example_en,
        "example_zh": example_zh,
        "category": category,
        "difficulty": difficulty,
    }


def _add_word_form(repo: Repository, category_options: Sequence[str], expanded: bool) -> None:
    with st.expander("添加新词条", expanded=expanded):
        st.caption("带 * 的为必填项；分类可以直接输入一个新名称。")
        with st.form("add_word_form", clear_on_submit=True):
            payload = _field_payload("add", {}, category_options, PARTS_OF_SPEECH)
            submitted = st.form_submit_button("保存到词库", type="primary")
        if submitted:
            data, errors = validate_word_payload(payload)
            if errors:
                st.error(" ".join(errors))
                return
            if repo.get_word_by_text(data["word"]) is not None:
                st.error(f"词库中已经存在 “{data['word']}”，请直接编辑已有词条。")
                return
            try:
                repo.create_word(data)
            except DatabaseError as exc:
                st.error(str(exc))
                return
            flash("success", f"已添加词条 “{data['word']}”。")
            st.rerun()


def _manage_words(
    repo: Repository,
    settings: Settings,
    words: Sequence[Mapping[str, Any]],
    category_options: Sequence[str],
) -> None:
    with st.expander("编辑或删除词条", expanded=False):
        word_map = {int(item["id"]): item for item in words}
        ids = sorted(word_map, key=lambda word_id: str(word_map[word_id]["word"]).lower())
        if not ids:
            st.caption("词库为空，暂时没有可以管理的词条。")
            return
        if st.session_state.get("vocab_manage_id") not in ids:
            st.session_state.pop("vocab_manage_id", None)
        selected_id = st.selectbox(
            "选择要管理的词条",
            ids,
            format_func=lambda word_id: (
                f"{word_map[word_id]['word']}  ·  {word_map[word_id]['meaning_zh']}"
            ),
            key="vocab_manage_id",
        )
        if selected_id is None:
            return
        selected = word_map[int(selected_id)]
        version = int(st.session_state.get("vocab_form_version", 0))
        field_prefix = f"edit_{selected_id}_{version}"
        st.caption("修改左侧信息后点击“保存修改”；删除操作在右侧，且需要二次确认。")

        edit_col, delete_col = st.columns([1.75, 1.0], gap="large")
        with edit_col:
            with st.form(f"edit_word_form_{selected_id}_{version}"):
                payload = _field_payload(
                    field_prefix,
                    selected,
                    category_options,
                    PARTS_OF_SPEECH,
                )
                update_clicked = st.form_submit_button("保存修改", type="primary")
            if update_clicked:
                data, errors = validate_word_payload(payload)
                if errors:
                    st.error(" ".join(errors))
                else:
                    duplicate = repo.get_word_by_text(data["word"])
                    if duplicate is not None and int(duplicate["id"]) != int(selected_id):
                        st.error(f"词库中已经存在 “{data['word']}”，请换一个单词。")
                    else:
                        try:
                            repo.update_word(int(selected_id), data)
                        except DatabaseError as exc:
                            st.error(str(exc))
                        else:
                            st.session_state["vocab_form_version"] = version + 1
                            flash("success", f"已更新词条 “{data['word']}”。")
                            st.rerun()
        with delete_col:
            st.markdown("**删除词条**")
            st.caption("删除后，该词条及其全部练习记录会一并移除，且无法恢复。")
            confirmed = st.checkbox(
                "我确认删除该词条及练习记录",
                key=f"confirm_delete_{selected_id}_{version}",
            )
            with st.container(key="vocab_delete_zone"):
                delete_clicked = st.button(
                    "删除词条",
                    key="delete_word_button",
                    disabled=not confirmed,
                    width="stretch",
                )
            if delete_clicked:
                try:
                    repo.delete_word(int(selected_id))
                except DatabaseError as exc:
                    st.error(str(exc))
                else:
                    st.session_state["vocab_form_version"] = version + 1
                    st.session_state.pop("quiz", None)
                    flash("success", "词条及其练习记录已删除。")
                    st.rerun()


def render(repo: Repository, settings: Settings) -> None:
    page_header(
        "MY VOCABULARY",
        "我的词汇库",
        "把想记住的词收进这里，随时搜索、修改和整理。每个词条都会自动跟随你的练习进度。",
    )
    all_words = repo.list_words()
    category_options = repo.get_categories() or list(CATEGORIES)

    filter_cols = st.columns([2.0, 1.05, 0.95, 1.0], gap="small")
    with filter_cols[0]:
        search = st.text_input(
            "搜索词条",
            placeholder="输入单词、中文释义或例句",
            key="vocab_search",
        )
    with filter_cols[1]:
        category_choices = ["全部分类", *category_options]
        if st.session_state.get("vocab_category") not in category_choices:
            st.session_state.pop("vocab_category", None)
        category = st.selectbox("分类", category_choices, key="vocab_category")
    with filter_cols[2]:
        difficulty_choices = ["全部难度", *DIFFICULTIES]
        if st.session_state.get("vocab_difficulty") not in difficulty_choices:
            st.session_state.pop("vocab_difficulty", None)
        difficulty = st.selectbox("难度", difficulty_choices, key="vocab_difficulty")
    with filter_cols[3]:
        mastery_choices = list(_MASTERY_OPTIONS.keys())
        if st.session_state.get("vocab_mastery") not in mastery_choices:
            st.session_state.pop("vocab_mastery", None)
        mastery_choice = st.selectbox("掌握度", mastery_choices, key="vocab_mastery")

    filtered = repo.list_words(
        search=search,
        category=None if category == "全部分类" else category,
        difficulty=None if difficulty == "全部难度" else difficulty,
    )
    wanted_mastery = _MASTERY_OPTIONS.get(mastery_choice)
    if wanted_mastery:
        filtered = [item for item in filtered if item["mastery"] == wanted_mastery]

    stamp = now_local(settings.timezone).strftime("%Y%m%d_%H%M")
    result_col, export_col = st.columns([3.1, 1.25], gap="small")
    with result_col:
        st.markdown(
            '<div class="result-bar"><span>找到 <b>'
            f"{len(filtered)}</b> 个词条"
            f'<span class="dot"></span>词库共 {len(all_words)} 个词条</span></div>',
            unsafe_allow_html=True,
        )
    with export_col:
        st.download_button(
            "导出当前结果 CSV",
            data=csv_bytes(word_export_frame(filtered)),
            file_name=f"lexiflow_words_{stamp}.csv",
            mime="text/csv",
            key="vocab_download",
            disabled=not filtered,
            width="stretch",
        )

    if filtered:
        st.dataframe(
            word_display_frame(filtered),
            hide_index=True,
            width="stretch",
            height=min(522, 43 + 35 * len(filtered)),
            column_config={
                "单词": st.column_config.TextColumn("单词", width="small"),
                "音标": st.column_config.TextColumn("音标", width="small"),
                "词性": st.column_config.TextColumn("词性", width="small"),
                "中文释义": st.column_config.TextColumn("中文释义", width="medium"),
                "分类": st.column_config.TextColumn("分类", width="small"),
                "难度": st.column_config.TextColumn("难度", width="small"),
                "掌握度": st.column_config.TextColumn("掌握度", width="small"),
                "练习次数": st.column_config.NumberColumn("练习次数", width="small", format="%d"),
                "正确率": st.column_config.ProgressColumn(
                    "正确率", width="small", min_value=0.0, max_value=100.0, format="%.0f%%"
                ),
            },
        )
        st.caption("提示：表格可横向滚动和排序；导出的 CSV 包含例句与学习进度。")
    else:
        st.markdown(
            empty_state_html(
                "book",
                "没有找到符合条件的词条",
                "请尝试更换关键词或筛选条件；也可以展开下方“添加新词条”，录入一个新词。",
            ),
            unsafe_allow_html=True,
        )

    _add_word_form(repo, category_options, expanded=not all_words)
    _manage_words(repo, settings, all_words, category_options)

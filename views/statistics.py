"""学习统计：指标、趋势、掌握度、分类表现、薄弱词与记录导出。"""

from __future__ import annotations

from typing import Any, Iterable, Mapping

import altair as alt
import pandas as pd
import streamlit as st

from lexiflow.analytics import (
    MASTERY_COLORS,
    MASTERY_LABELS,
    MASTERY_ORDER,
    category_breakdown,
    mastery_distribution,
    now_local,
    summarize_records,
)
from lexiflow.config import Settings
from lexiflow.db import Repository
from lexiflow.ui import (
    e,
    empty_state_html,
    format_percent,
    go_to,
    page_header,
    section_header,
    stat_grid,
)
from views.common import csv_bytes, records_display_frame, records_export_frame


def _activity_chart(daily: list[dict[str, Any]], days: int) -> alt.LayerChart:
    frame = pd.DataFrame(
        [
            {
                "日期": row["day"].strftime("%m/%d"),
                "完整日期": row["day"].isoformat(),
                "答题数": int(row["attempts"]),
                "正确率": float(row["accuracy"]),
            }
            for row in daily
        ]
    )
    base = alt.Chart(frame).encode(
        x=alt.X(
            "日期:N",
            sort=None,
            title=None,
            axis=alt.Axis(
                labelAngle=-35 if days > 14 else 0,
                labelOverlap="greedy",
                labelPadding=8,
                tickSize=0,
                domain=False,
            ),
        )
    )
    bars = base.mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, color="#2b7a63").encode(
        y=alt.Y(
            "答题数:Q",
            title="答题数",
            axis=alt.Axis(grid=True, tickMinStep=1, format="d", titlePadding=9),
        ),
        tooltip=["完整日期:N", "答题数:Q", "正确率:Q"],
    )
    line = base.mark_line(
        color="#d7a044",
        strokeWidth=2.4,
        point=alt.OverlayMarkDef(
            filled=True, size=44 if days <= 14 else 28, color="#d7a044", stroke="#fffdf8", strokeWidth=2
        ),
    ).encode(
        y=alt.Y(
            "正确率:Q",
            title="正确率 %",
            scale=alt.Scale(domain=[0, 100]),
            axis=alt.Axis(grid=False, format=".0f", titlePadding=9),
        ),
        tooltip=["完整日期:N", "答题数:Q", "正确率:Q"],
    )
    return (
        alt.layer(bars, line)
        .resolve_scale(y="independent")
        .properties(height=252)
        .configure_view(strokeOpacity=0)
        .configure_axis(
            gridColor="#ece5d8",
            domainColor="#ded6c7",
            tickColor="#ded6c7",
            labelColor="#7b857e",
            titleColor="#7b857e",
            labelFontSize=11,
            titleFontSize=11,
            titleFontWeight="normal",
            labelFont="Segoe UI, Microsoft YaHei, sans-serif",
            titleFont="Segoe UI, Microsoft YaHei, sans-serif",
        )
    )


def _mastery_chart(counts: Mapping[str, int]) -> alt.Chart:
    rows = []
    for index, key in enumerate(MASTERY_ORDER):
        rows.append(
            {
                "阶段": MASTERY_LABELS[key],
                "数量": int(counts.get(key, 0)),
                "顺序": index,
            }
        )
    frame = pd.DataFrame(rows)
    return (
        alt.Chart(frame)
        .mark_arc(innerRadius=62, outerRadius=90, cornerRadius=5, padAngle=0.025)
        .encode(
            theta=alt.Theta("数量:Q", stack=True),
            order=alt.Order("顺序:Q"),
            color=alt.Color(
                "阶段:N",
                scale=alt.Scale(
                    domain=[MASTERY_LABELS[key] for key in MASTERY_ORDER],
                    range=[MASTERY_COLORS[key] for key in MASTERY_ORDER],
                ),
                legend=alt.Legend(
                    title=None,
                    orient="bottom",
                    columns=3,
                    symbolType="circle",
                    labelFontSize=12,
                    labelColor="#58685f",
                    labelFont="Segoe UI, Microsoft YaHei, sans-serif",
                    padding=14,
                    offset=8,
                ),
            ),
            tooltip=[alt.Tooltip("阶段:N"), alt.Tooltip("数量:Q", title="词条数")],
        )
        .properties(height=214)
        .configure_view(strokeOpacity=0)
    )


def _category_bars_html(stats: Iterable[Mapping[str, Any]]) -> str:
    rows: list[str] = []
    for item in stats:
        accuracy = float(item["accuracy"])
        width = max(0.0, min(accuracy, 100.0))
        fill_class = "good" if accuracy >= 80 else ("fair" if accuracy >= 60 else "low")
        rows.append(
            '<div class="category-row">'
            '<div class="category-head">'
            f'<span><b class="cat-title">{e(item["category"])}</b>'
            f'<span class="cat-attempts">答对 {int(item["correct"])} / {int(item["attempts"])} 题</span></span>'
            f'<span class="cat-acc">{accuracy:.0f}%</span></div>'
            f'<div class="cat-track"><div class="cat-fill {fill_class}" style="width:{width:.1f}%"></div></div>'
            "</div>"
        )
    return '<div class="category-list">' + "".join(rows) + "</div>"


def _weak_words_html(words: Iterable[Mapping[str, Any]]) -> str:
    weak = [
        item
        for item in words
        if int(item.get("attempts") or 0) > 0 and int(item.get("correct_count") or 0) < int(item.get("attempts") or 0)
    ]
    weak.sort(key=lambda item: (float(item.get("accuracy") or 0), -int(item.get("attempts") or 0)))
    weak = weak[:5]
    if not weak:
        return (
            '<div class="weak-empty">目前还没有答错过的词条。<br>'
            "继续保持，新的错题会自动出现在这里。</div>"
        )
    rows: list[str] = []
    for item in weak:
        attempts = int(item.get("attempts") or 0)
        wrong = attempts - int(item.get("correct_count") or 0)
        rows.append(
            '<div class="weak-item"><div>'
            f'<div class="weak-word">{e(item["word"])}</div>'
            f'<div class="weak-meta">{e(item["meaning_zh"])} · 答错 {wrong} / {attempts} 次</div>'
            "</div>"
            f'<div class="weak-accuracy">{float(item.get("accuracy") or 0):.0f}%<small>正确率</small></div></div>'
        )
    return '<div class="weak-list">' + "".join(rows) + "</div>"


def render(repo: Repository, settings: Settings) -> None:
    page_header(
        "LEARNING INSIGHTS",
        "学习统计",
        "每一次作答都会成为你的学习画像。看看最近的节奏、掌握程度，以及最值得再巩固的几个词。",
    )
    records = repo.list_records()
    if not records:
        st.markdown(
            empty_state_html(
                "chart",
                "还没有学习数据",
                "完成第一组单词练习后，这里会生成你的学习趋势、正确率和薄弱词分析。",
            ),
            unsafe_allow_html=True,
        )
        st.button(
            "去完成第一组练习",
            key="stats_empty_cta",
            type="primary",
            on_click=go_to,
            args=("practice",),
        )
        return

    words = repo.list_words()
    overview = repo.get_overview(daily_goal=settings.daily_goal)
    summary = summarize_records(records)
    total = int(summary["total"])
    correct = int(summary["correct"])
    mastery_counts = mastery_distribution(words)

    st.markdown(
        stat_grid(
            [
                {
                    "label": "累计答题",
                    "value": total,
                    "suffix": "题",
                    "note": f"答对 {correct} 题 · 今日已练 {overview['today_attempts']} 题",
                    "icon": "target",
                    "tone": "amber",
                },
                {
                    "label": "总正确率",
                    "value": format_percent(summary["accuracy"], 0),
                    "note": "全部练习的平均正确率",
                    "icon": "chart",
                    "tone": "blue",
                },
                {
                    "label": "已学习单词",
                    "value": overview["learned_words"],
                    "suffix": f"/ {overview['total_words']} 词",
                    "note": f"其中已掌握 {overview['mastered_words']} 个词",
                    "icon": "book",
                    "tone": "green",
                },
                {
                    "label": "连续学习",
                    "value": overview["streak"],
                    "suffix": "天",
                    "note": "每天完成至少 1 题即计入连续学习",
                    "icon": "flame",
                    "tone": "terra",
                },
            ]
        ),
        unsafe_allow_html=True,
    )

    st.markdown('<div style="height:10px"></div>', unsafe_allow_html=True)
    activity_col, mastery_col = st.columns([1.55, 1.0], gap="medium")
    with activity_col:
        with st.container(key="card-activity"):
            section_header("学习节奏", "柱形为每天答题数，折线为当天正确率。")
            days = st.radio(
                "时间范围",
                options=[7, 14, 30],
                format_func=lambda value: f"近 {value} 天",
                horizontal=True,
                key="stats_range",
                label_visibility="collapsed",
            )
            daily = repo.get_daily_activity(days=int(days or 7))
            st.altair_chart(_activity_chart(daily, int(days or 7)), width="stretch")
    with mastery_col:
        with st.container(key="card-mastery"):
            section_header("掌握进度", "至少练习 3 次且正确率达到 80%，记为已掌握。")
            if sum(mastery_counts.values()) == 0:
                st.caption("词库为空，暂无掌握度数据。")
            else:
                st.altair_chart(_mastery_chart(mastery_counts), width="stretch")
            counts_line = (
                f'<div class="mastery-counts">'
                f'<span><b>{mastery_counts["mastered"]}</b> 已掌握</span>'
                f'<span><b>{mastery_counts["learning"]}</b> 学习中</span>'
                f'<span><b>{mastery_counts["new"]}</b> 未学习</span></div>'
            )
            st.markdown(counts_line, unsafe_allow_html=True)

    st.markdown('<div style="height:12px"></div>', unsafe_allow_html=True)
    category_col, weak_col = st.columns([1.35, 1.0], gap="medium")
    with category_col:
        with st.container(key="card-category"):
            section_header("分类表现", "按词库分类查看答题量与正确率。")
            stats = category_breakdown(records)
            st.markdown(_category_bars_html(stats), unsafe_allow_html=True)
    with weak_col:
        with st.container(key="card-weak"):
            section_header("最需巩固的词", "按正确率从低到高排列，最多展示 5 个。")
            st.markdown(_weak_words_html(words), unsafe_allow_html=True)

    st.markdown('<div style="height:12px"></div>', unsafe_allow_html=True)
    with st.container(key="card-recent"):
        head_col, download_col = st.columns([3.0, 1.25], gap="small")
        with head_col:
            section_header("最近练习记录", "展示最近 10 次作答；可导出全部记录做进一步分析。")
        with download_col:
            stamp = now_local(settings.timezone).strftime("%Y%m%d_%H%M")
            st.markdown('<div style="height:24px"></div>', unsafe_allow_html=True)
            st.download_button(
                "导出全部练习记录 CSV",
                data=csv_bytes(records_export_frame(records)),
                file_name=f"lexiflow_records_{stamp}.csv",
                mime="text/csv",
                key="stats_download",
                width="stretch",
            )
        st.dataframe(
            records_display_frame(records[:10]),
            hide_index=True,
            width="stretch",
            height=min(415, 43 + 35 * min(len(records), 10)),
        )

"""学习看板。"""

from __future__ import annotations

from typing import Any

import altair as alt
import pandas as pd
import streamlit as st

from lexiflow.analytics import now_local
from lexiflow.config import Settings
from lexiflow.db import Repository
from lexiflow.ui import (
    daily_word_html,
    format_percent,
    go_to,
    hero_html,
    section_header,
    stat_grid,
)
from views.common import records_display_frame


def _activity_chart(daily: list[dict[str, Any]]) -> alt.LayerChart:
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
            axis=alt.Axis(labelAngle=0, labelPadding=7, tickSize=0, domain=False),
        )
    )
    bars = base.mark_bar(size=22, cornerRadiusTopLeft=5, cornerRadiusTopRight=5, color="#2b7a63").encode(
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
        point=alt.OverlayMarkDef(filled=True, size=52, color="#d7a044", stroke="#fffdf8", strokeWidth=2),
    ).encode(
        y=alt.Y(
            "正确率:Q",
            title="正确率 %",
            scale=alt.Scale(domain=[0, 100]),
            axis=alt.Axis(grid=False, format=".0f", titlePadding=9),
        ),
        tooltip=["完整日期:N", "答题数:Q", "正确率:Q"],
    )
    chart = (
        alt.layer(bars, line)
        .resolve_scale(y="independent")
        .properties(height=232)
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
    return chart


def render(repo: Repository, settings: Settings) -> None:
    overview = repo.get_overview(daily_goal=settings.daily_goal)
    words = repo.list_words()
    today = now_local(settings.timezone).date()
    daily_word = words[today.toordinal() % len(words)] if words else None

    st.markdown(hero_html(overview, settings.timezone), unsafe_allow_html=True)

    action_cols = st.columns([1.22, 1.0, 1.0, 3.4], gap="small")
    with action_cols[0]:
        st.button(
            "开始今天的练习",
            key="dash_start_practice",
            type="primary",
            width="stretch",
            on_click=go_to,
            args=("practice",),
        )
    with action_cols[1]:
        st.button(
            "浏览词汇库",
            key="dash_open_vocabulary",
            width="stretch",
            on_click=go_to,
            args=("vocabulary",),
        )
    with action_cols[2]:
        st.button(
            "查看学习统计",
            key="dash_open_statistics",
            width="stretch",
            on_click=go_to,
            args=("statistics",),
        )

    total_attempts = int(overview["total_attempts"])
    goal = int(overview["daily_goal"])
    today_attempts = int(overview["today_attempts"])
    progress_pct = round(min(today_attempts * 100.0 / goal, 100))
    categories = repo.get_categories()
    accuracy_value = format_percent(overview["accuracy"], 0) if total_attempts else "—"
    st.markdown(
        stat_grid(
            [
                {
                    "label": "词库总量",
                    "value": overview["total_words"],
                    "suffix": "词",
                    "note": f"覆盖 {len(categories)} 个学习分类",
                    "icon": "book",
                    "tone": "green",
                },
                {
                    "label": "今日练习",
                    "value": today_attempts,
                    "suffix": f"/ {goal} 题",
                    "note": f"今日目标已完成 {progress_pct}%",
                    "icon": "target",
                    "tone": "amber",
                },
                {
                    "label": "累计正确率",
                    "value": accuracy_value,
                    "note": f"累计答题 {total_attempts} 题 · 答对 {overview['total_correct']} 题"
                    if total_attempts
                    else "完成第一组练习后显示",
                    "icon": "chart",
                    "tone": "blue",
                },
                {
                    "label": "连续学习",
                    "value": overview["streak"],
                    "suffix": "天",
                    "note": f"已学习 {overview['learned_words']} / {overview['total_words']} 个词条",
                    "icon": "flame",
                    "tone": "terra",
                },
            ]
        ),
        unsafe_allow_html=True,
    )

    st.markdown('<div style="height:8px"></div>', unsafe_allow_html=True)
    left, right = st.columns([1.62, 1.0], gap="medium")
    with left:
        with st.container(key="card-activity"):
            section_header("近 7 天学习节奏", "柱形表示每天答题数，折线表示当天正确率。")
            if total_attempts:
                st.altair_chart(_activity_chart(overview["daily"]), width="stretch")
            else:
                st.markdown(
                    '<div class="chart-empty"><div class="chart-empty-icon">'
                    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" '
                    'stroke-linecap="round" stroke-linejoin="round"><path d="M4 20V10"/><path d="M10 20V4"/>'
                    '<path d="M16 20v-7"/><path d="M22 20H2"/></svg></div>'
                    "<b>第一组练习之后，这里会出现你的学习曲线</b>"
                    "<p>柱形代表每天答题数，折线代表正确率。先完成今天的 10 分钟吧。</p></div>",
                    unsafe_allow_html=True,
                )
    with right:
        if daily_word:
            st.markdown(daily_word_html(daily_word), unsafe_allow_html=True)
        else:
            st.info("词库为空，先添加一些词条吧。")

    recent = repo.list_records(limit=5)
    st.markdown('<div style="height:8px"></div>', unsafe_allow_html=True)
    if recent:
        with st.container(key="card-recent"):
            section_header("最近练习", "最近 5 次作答记录")
            st.dataframe(
                records_display_frame(recent),
                hide_index=True,
                width="stretch",
                height=min(230, 42 + 35 * len(recent)),
            )
    else:
        st.caption("还没有练习记录。完成一组单词练习后，这里会出现你的学习足迹。")

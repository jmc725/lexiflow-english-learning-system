"""可复用的界面片段与交互辅助。"""

from __future__ import annotations

import html
from datetime import date
from typing import Any, Iterable, Mapping

import streamlit as st

from .analytics import now_local
from .styles import BASE_CSS

NAV_ORDER = ("dashboard", "vocabulary", "practice", "statistics")
NAV_LABELS = {
    "dashboard": "学习看板",
    "vocabulary": "词汇库",
    "practice": "单词练习",
    "statistics": "学习统计",
}

_ICONS = {
    "book": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
        'stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/>'
        '<path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>'
    ),
    "target": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
        'stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/>'
        '<circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.4" fill="currentColor" stroke="none"/></svg>'
    ),
    "flame": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
        'stroke-linecap="round" stroke-linejoin="round"><path d="M12 3c.6 3.5-2.7 5.3-2.7 8.5A3.5 3.5 0 0 0 12 15a3.5 3.5 0 0 0 3.5-3.5C15.5 9.2 13.8 8 13 6c2.9 1.4 5.5 4 5.5 7.7A7 7 0 0 1 12 21a7 7 0 0 1-6.5-7.3C5.5 9.3 9.4 6.5 12 3z"/></svg>'
    ),
    "chart": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
        'stroke-linecap="round" stroke-linejoin="round"><path d="M4 20V10"/><path d="M10 20V4"/>'
        '<path d="M16 20v-7"/><path d="M22 20H2"/></svg>'
    ),
    "check": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
        'stroke-linecap="round" stroke-linejoin="round"><path d="M20 6 9 17l-5-5"/></svg>'
    ),
    "spark": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
        'stroke-linecap="round" stroke-linejoin="round"><path d="m12 3 1.9 5.4L19 10l-5.1 1.6L12 17l-1.9-5.4L5 10l5.1-1.6L12 3z"/>'
        '<path d="m19 16 .8 2.2L22 19l-2.2.8L19 22l-.8-2.2L16 19l2.2-.8L19 16z"/></svg>'
    ),
    "clock": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
        'stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>'
    ),
}


def e(value: Any) -> str:
    """HTML 转义，所有进入自定义 HTML 的动态内容都必须经过这里。"""

    return html.escape("" if value is None else str(value), quote=True)


def apply_styles() -> None:
    st.markdown(f"<style>{BASE_CSS}</style>", unsafe_allow_html=True)


def go_to(page: str) -> None:
    """按钮回调：在组件实例化之前切换侧边栏导航。"""

    st.session_state["nav"] = page


def flash(kind: str, message: str) -> None:
    st.session_state["_flash"] = (kind, message)


def show_flash() -> None:
    data = st.session_state.pop("_flash", None)
    if not data:
        return
    kind, message = data
    renderer = {
        "success": st.success,
        "error": st.error,
        "warning": st.warning,
        "info": st.info,
    }.get(kind, st.info)
    renderer(message)


def format_percent(value: float, digits: int = 0) -> str:
    return f"{float(value or 0):.{digits}f}%"


def weekday_cn(value: date) -> str:
    return "一二三四五六日"[value.weekday()]


def greeting(timezone: str) -> str:
    hour = now_local(timezone).hour
    if hour < 6:
        return "夜深了"
    if hour < 12:
        return "早上好"
    if hour < 18:
        return "下午好"
    return "晚上好"


def page_header(eyebrow: str, title: str, subtitle: str) -> None:
    st.markdown(
        f'<div class="page-head"><div class="eyebrow">{e(eyebrow)}</div>'
        f"<h1>{e(title)}</h1><p>{e(subtitle)}</p></div>",
        unsafe_allow_html=True,
    )


def section_header(title: str, subtitle: str = "", kicker: str = "") -> None:
    kick = f'<div class="eyebrow section-kicker">{e(kicker)}</div>' if kicker else ""
    sub = f"<p>{e(subtitle)}</p>" if subtitle else ""
    st.markdown(
        f'<div class="section-head"><div>{kick}<h2>{e(title)}</h2>{sub}</div></div>',
        unsafe_allow_html=True,
    )


def sidebar_brand_html() -> str:
    return (
        '<div class="side-brand"><div class="brand-mark">L</div><div>'
        '<div class="brand-name">拾词 LexiFlow</div>'
        '<div class="brand-sub">English, daily.</div></div></div>'
    )


def sidebar_progress_html(
    today_attempts: int, daily_goal: int, streak: int, learned_words: int, total_words: int
) -> str:
    goal = max(int(daily_goal), 1)
    percent = min(round(int(today_attempts) * 100 / goal), 100)
    return (
        '<div class="side-caption">Today\'s Practice</div>'
        '<div class="side-progress">'
        f'<div class="side-progress-head"><b>{int(today_attempts)} / {goal} 题</b><span>{percent}%</span></div>'
        f'<div class="side-track"><div class="side-fill" style="width:{percent}%"></div></div>'
        "</div>"
        '<div class="side-stats">'
        f'<div class="side-stat"><b>{int(streak)}</b><span>连续学习 · 天</span></div>'
        f'<div class="side-stat"><b>{int(learned_words)} / {int(total_words)}</b><span>已学习词条</span></div>'
        "</div>"
    )


def sidebar_backend_html(dialect: str, host: str = "") -> str:
    if dialect == "mysql":
        return (
            '<div class="db-chip mysql"><span class="db-dot"></span><div class="db-copy">'
            "<b>课程模式 · MySQL / TiDB</b>"
            f"<small>已连接 {e(host)}</small></div></div>"
        )
    return (
        '<div class="db-chip sqlite"><span class="db-dot"></span><div class="db-copy">'
        "<b>演示模式 · SQLite</b>"
        "<small>零配置本地体验；填入 MySQL 配置即可切换。</small></div></div>"
    )


SIDEBAR_FOOTER_HTML = (
    '<div class="side-foot">LexiFlow · 课程设计作品<br>每一次练习，都会自动保存。</div>'
)


def hero_html(overview: Mapping[str, Any], timezone: str) -> str:
    today = now_local(timezone).date()
    greeting_text = greeting(timezone)
    total_words = int(overview.get("total_words", 0))
    mastered = int(overview.get("mastered_words", 0))
    streak = int(overview.get("streak", 0))
    return f"""
    <div class="hero">
      <div class="hero-copy">
        <div class="hero-kicker"><span class="dot"></span>Your Daily English Ritual</div>
        <h1 class="hero-title">把英语，学成<br>每天的小习惯。</h1>
        <p class="hero-sub">{e(greeting_text)}，今天是 {today.month} 月 {today.day} 日 · 星期{weekday_cn(today)}。积累一个词，读懂一句话，今天也为自己留出十分钟。</p>
        <div class="hero-tags">
          <span>词库 {total_words} 词</span>
          <span>已掌握 {mastered} 词</span>
          <span>连续学习 {streak} 天</span>
        </div>
      </div>
      <div class="hero-art" aria-hidden="true">
        <div class="orbit orbit-1"></div>
        <div class="orbit orbit-2"></div>
        <div class="letter-card">
          <span class="letter-small">TODAY'S LETTER</span>
          <span class="letter-big">Aa</span>
          <span class="letter-line"></span>
        </div>
        <div class="floating-pill pill-1">+ 1 new word</div>
        <div class="floating-pill pill-2">keep going ✦</div>
      </div>
    </div>
    """


def stat_grid(cards: Iterable[Mapping[str, Any]]) -> str:
    items = []
    for card in cards:
        icon = _ICONS.get(str(card.get("icon", "book")), _ICONS["book"])
        suffix = f"<small>{e(card['suffix'])}</small>" if card.get("suffix") else ""
        items.append(
            f'<div class="stat-card tone-{e(card.get("tone", "green"))}">'
            f'<div class="stat-top"><span class="stat-label">{e(card.get("label", ""))}</span>'
            f'<span class="stat-icon">{icon}</span></div>'
            f'<div class="stat-value">{e(card.get("value", "0"))}{suffix}</div>'
            f'<div class="stat-note">{e(card.get("note", ""))}</div></div>'
        )
    return '<div class="stat-grid">' + "".join(items) + "</div>"


def daily_word_html(word: Mapping[str, Any]) -> str:
    phonetic = e(word.get("phonetic") or "")
    pos = e(word.get("part_of_speech") or "")
    return f"""
    <div class="daily-card">
      <div class="daily-kicker">Word of the Day · 每日一词</div>
      <div class="daily-word">{e(word.get("word", ""))}</div>
      <div class="daily-meta"><span>{phonetic}</span><span class="pos-chip">{pos}</span></div>
      <div class="daily-meaning">{e(word.get("meaning_zh", ""))}</div>
      <div class="daily-example">{e(word.get("example_en", ""))}</div>
      <div class="daily-example-zh">{e(word.get("example_zh", ""))}</div>
    </div>
    """


def empty_state_html(icon: str, title: str, description: str) -> str:
    svg = _ICONS.get(icon, _ICONS["book"])
    return (
        f'<div class="empty-state"><div class="empty-icon">{svg}</div>'
        f"<h3>{e(title)}</h3><p>{e(description)}</p></div>"
    )


def quiz_summary_html(quiz: Mapping[str, Any]) -> str:
    items = quiz.get("items", [])
    filters = quiz.get("filters", {})
    scope = filters.get("category") or "全部词库"
    level = filters.get("difficulty") or "全部难度"
    mode = quiz.get("mode_label") or ""
    return f"""
    <div class="quiz-summary">
      <div>
        <div class="quiz-summary-title">本轮练习 · {len(items)} 题</div>
        <div class="quiz-summary-sub">{e(filters.get("instruction", "认真作答，提交后会立即给出逐题解析。"))}</div>
      </div>
      <div class="quiz-pills">
        <span class="quiz-pill">{e(mode)}</span>
        <span class="quiz-pill">{e(scope)}</span>
        <span class="quiz-pill">{e(level)}</span>
      </div>
    </div>
    """


def score_ring_html(score: int) -> str:
    return (
        f'<div class="score-ring" style="--score:{max(0, min(int(score), 100))}">'
        '<div class="score-ring-inner"><b>'
        f"{int(score)}%</b><small>正确率</small></div></div>"
    )

"""拾词 LexiFlow · 英语学习系统（Streamlit 入口）。

本地直接运行 `streamlit run app.py` 时，如果完全没有配置 MySQL/TiDB 连接项，
会自动使用 SQLite 演示模式；在 Streamlit secrets 或环境变量中提供完整
MySQL 连接配置后，自动切换到课程要求的 MySQL / TiDB 后端。只填写了部分
连接项时会给出明确的配置提示，不会悄悄退回演示模式。
"""

from __future__ import annotations

import hmac

import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError

st.set_page_config(
    page_title="拾词 LexiFlow · 英语学习系统",
    page_icon="📖",
    layout="wide",
    initial_sidebar_state="auto",
)

from lexiflow.config import AuthConfig, ConfigError, Settings, load_settings  # noqa: E402
from lexiflow.db import DatabaseError, Repository, create_repository  # noqa: E402
from lexiflow.ui import (  # noqa: E402
    NAV_LABELS,
    NAV_ORDER,
    SIDEBAR_FOOTER_HTML,
    apply_styles,
    e,
    flash,
    page_header,
    show_flash,
    sidebar_backend_html,
    sidebar_brand_html,
    sidebar_progress_html,
)
from views import dashboard, practice, statistics, vocabulary  # noqa: E402


def _read_settings() -> Settings:
    try:
        stored = st.secrets.to_dict()
    except StreamlitSecretNotFoundError as exc:
        if getattr(exc, "error_id", None) == "no-secrets-found":
            stored = {}
        else:
            raise ConfigError(
                "读取 Streamlit secrets 失败，请检查 .streamlit/secrets.toml 的 TOML 格式或目录结构。"
            ) from exc
    except Exception as exc:  # noqa: BLE001 - 把底层格式错误转成友好提示
        raise ConfigError("读取 Streamlit secrets 失败，请检查配置文件格式。") from exc

    secret_mysql = stored.get("mysql", {})
    secret_app = stored.get("app", {})
    secret_auth = stored.get("auth", {})
    if not all(isinstance(item, dict) for item in (secret_mysql, secret_app, secret_auth)):
        raise ConfigError("Streamlit secrets 中的 [mysql]、[app] 与 [auth] 必须是配置表。")
    return load_settings(
        secret_mysql=secret_mysql,
        secret_app=secret_app,
        secret_auth=secret_auth,
    )


@st.cache_resource(show_spinner="正在准备你的学习空间…")
def _get_repository(settings: Settings) -> Repository:
    return create_repository(settings)


def _setup_page(eyebrow: str, title: str, subtitle: str) -> None:
    apply_styles()
    page_header(eyebrow, title, subtitle)


def _render_config_error(message: str) -> None:
    _setup_page(
        "SETUP NEEDED",
        "学习空间还差一步配置。",
        "应用还没有成功连上数据库。根据下面的提示补齐配置后，刷新页面即可。",
    )
    st.error(message)
    st.markdown(
        """
#### 如何解决

1. **先本地体验**：不要设置任何 MySQL 的 `DB_*` 连接变量，也不需要创建 secrets 文件。应用会自动进入 SQLite 演示模式，数据保存在 `data/lexiflow.db`。
2. **连接 MySQL / TiDB**：复制 `.streamlit/secrets.toml.example` 为 `.streamlit/secrets.toml`，填写 `[mysql]` 下的 `DB_HOST`、`DB_PORT`、`DB_USER`、`DB_PASSWORD`、`DB_NAME`。
3. **TiDB Cloud**：端口使用 `4000`，开启 `DB_SSL = true`，账号建议使用具备建表权限的数据库用户。
4. 保存文件后刷新浏览器页面。具体步骤与建表 SQL 见项目 [README](README.md)。
        """
    )


def _render_database_error(message: str) -> None:
    _setup_page(
        "CONNECTION ERROR",
        "暂时没有连上数据库。",
        "配置已经读取，但建立连接或初始化数据表时遇到了问题。",
    )
    st.error(message)
    st.markdown(
        """
#### 排查顺序

- 检查 `DB_HOST`、`DB_PORT`、`DB_USER`、`DB_PASSWORD`、`DB_NAME` 是否填写正确，密码中如含特殊字符请用双引号包裹。
- 本地 MySQL 默认端口为 `3306`，TiDB Cloud 通常为 `4000`；TiDB Cloud 需要 `DB_SSL = true`。
- 确认数据库账号具备该库的建表权限，且 TiDB / MySQL 实例可以接受当前网络访问。
- 如果只想先体验功能，可以临时移除数据库配置，应用会回到 SQLite 演示模式。
        """
    )


def _credentials_ok(username: str, password: str, auth: AuthConfig) -> bool:
    entered_user = str(username or "").strip().encode("utf-8")
    entered_password = str(password or "").encode("utf-8")
    return hmac.compare_digest(entered_user, auth.username.encode("utf-8")) and hmac.compare_digest(
        entered_password, auth.password.encode("utf-8")
    )


def _logout() -> None:
    st.session_state.clear()


def _render_login(auth: AuthConfig) -> None:
    left, right = st.columns([1.08, 0.92], gap="large", vertical_alignment="center")
    with left:
        st.markdown(
            """
            <div class="login-hero">
              <div class="login-brand">
                <span class="login-mark">L</span>
                <div>
                  <div class="login-brand-name">拾词 LexiFlow</div>
                  <div class="login-brand-sub">English, daily.</div>
                </div>
              </div>
              <div class="login-kicker">WELCOME BACK</div>
              <h1 class="login-headline">把每天的十分钟，<br>留给英语。</h1>
              <p class="login-copy">登录后继续整理词库、完成单词练习，并查看专属于你的学习统计。</p>
              <div class="login-tags">
                <span>词汇积累</span><span>即时判分</span><span>学习趋势</span>
              </div>
              <div class="login-quote" aria-hidden="true">
                <span class="login-quote-letter">Aa</span>
                <span class="login-quote-line"></span>
                <span class="login-quote-text">Learn a little,<br>every day.</span>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with right:
        with st.container(key="login_card"):
            st.markdown(
                '<div class="login-card-kicker">SIGN IN</div>'
                '<div class="login-card-title">进入学习空间</div>'
                '<p class="login-card-sub">使用课程提供的测试账号登录。</p>',
                unsafe_allow_html=True,
            )
            with st.form("login_form"):
                username = st.text_input(
                    "测试账号",
                    key="login_username",
                    placeholder="请输入测试账号",
                    autocomplete="username",
                )
                password = st.text_input(
                    "密码",
                    type="password",
                    key="login_password",
                    placeholder="请输入密码",
                    autocomplete="current-password",
                )
                submitted = st.form_submit_button(
                    "登录",
                    key="login_submit",
                    type="primary",
                    width="stretch",
                )
            if submitted:
                if _credentials_ok(username, password, auth):
                    st.session_state["authenticated"] = True
                    st.session_state["auth_user"] = auth.username
                    flash("success", "登录成功，欢迎回来。")
                    st.rerun()
                else:
                    st.error("账号或密码不正确，请检查后重试。")
            st.markdown(
                '<div class="login-foot">登录状态只在当前浏览器会话中有效；使用完毕后可以在左下角退出。</div>',
                unsafe_allow_html=True,
            )


try:
    settings = _read_settings()
except ConfigError as exc:
    _render_config_error(str(exc))
    st.stop()

try:
    repository = _get_repository(settings)
except DatabaseError as exc:
    _render_database_error(str(exc))
    st.stop()

apply_styles()

if not st.session_state.get("authenticated"):
    _render_login(settings.auth)
    st.stop()

with st.sidebar:
    st.markdown(sidebar_brand_html(), unsafe_allow_html=True)
    st.markdown(
        '<div class="side-caption" style="margin-top:0;">Explore</div>',
        unsafe_allow_html=True,
    )
    if "nav" not in st.session_state:
        st.session_state["nav"] = NAV_ORDER[0]
    page = st.radio(
        "页面导航",
        options=list(NAV_ORDER),
        format_func=lambda key: NAV_LABELS[key],
        key="nav",
        label_visibility="collapsed",
    )
    try:
        overview = repository.get_overview(daily_goal=settings.daily_goal)
        sidebar_stats_ok = True
    except DatabaseError as exc:
        overview = {}
        sidebar_stats_ok = False
        sidebar_error = str(exc)
    if sidebar_stats_ok:
        st.markdown(
            sidebar_progress_html(
                today_attempts=int(overview.get("today_attempts", 0)),
                daily_goal=int(overview.get("daily_goal", settings.daily_goal)),
                streak=int(overview.get("streak", 0)),
                learned_words=int(overview.get("learned_words", 0)),
                total_words=int(overview.get("total_words", 0)),
            ),
            unsafe_allow_html=True,
        )
    else:
        st.warning(sidebar_error)
    st.markdown(
        sidebar_backend_html(
            repository.db.dialect,
            settings.mysql.host if settings.mysql is not None else "",
        ),
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="side-user"><span>Current account</span>'
        f'<b>{e(st.session_state.get("auth_user", settings.auth.username))}</b></div>',
        unsafe_allow_html=True,
    )
    st.button("退出登录", key="logout_button", on_click=_logout, width="stretch")
    st.markdown(SIDEBAR_FOOTER_HTML, unsafe_allow_html=True)

show_flash()
try:
    if page == "dashboard":
        dashboard.render(repository, settings)
    elif page == "vocabulary":
        vocabulary.render(repository, settings)
    elif page == "practice":
        practice.render(repository, settings)
    elif page == "statistics":
        statistics.render(repository, settings)
except DatabaseError as exc:
    st.error(f"数据操作没有完成：{exc}")

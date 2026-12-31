"""界面主题样式。集中维护，便于调整视觉风格。"""

BASE_CSS = r"""
:root {
    --paper: #f4f0e7;
    --paper-deep: #ebe4d6;
    --ink: #172a23;
    --ink-soft: #33473f;
    --muted: #6f7a73;
    --forest: #173f33;
    --forest-2: #1f5a48;
    --teal: #2a7862;
    --amber: #dca640;
    --line: #e4ddcf;
    --card: #fffdf8;
    --white: #ffffff;
}

html { scroll-behavior: smooth; }
body, .stApp, .stApp button, .stApp input, .stApp textarea, .stApp select {
    font-family: "Segoe UI", "PingFang SC", "Microsoft YaHei", "Noto Sans SC", system-ui, sans-serif;
}
.stApp {
    color: var(--ink);
    background:
        radial-gradient(1100px 480px at 88% -6%, rgba(52, 128, 106, 0.16), transparent 62%),
        radial-gradient(760px 420px at 4% 4%, rgba(225, 174, 81, 0.12), transparent 66%),
        var(--paper);
    background-attachment: fixed;
}
:where(.stApp) p { line-height: 1.65; }
[data-testid="stHeader"] { background: transparent; height: 2.4rem; }
[data-testid="stToolbar"] { padding: 0.35rem 0.65rem !important; background: transparent !important; }
[data-testid="stToolbarActions"], [data-testid="stAppDeployButton"], [data-testid="stMainMenu"],
[data-testid="stDecoration"], [data-testid="stStatusWidget"] { display: none !important; }
[data-testid="stExpandSidebarButton"] {
    width: 36px !important; height: 36px !important;
    display: grid !important; place-items: center;
    border-radius: 12px !important;
    background: #173f33 !important;
    color: #f4d28a !important;
    box-shadow: 0 8px 20px rgba(13, 42, 33, 0.28);
    transition: background 0.17s ease, transform 0.17s ease;
}
[data-testid="stExpandSidebarButton"]:hover { background: #1f5a48 !important; transform: translateY(-1px); }
[data-testid="stExpandSidebarButton"] span { color: #f4d28a !important; font-size: 20px !important; }
.block-container, [data-testid="stMainBlockContainer"] {
    max-width: 1380px;
    padding: 2.75rem 2.9rem 4rem 2.9rem;
}
[data-testid="stSidebarCollapsedControl"] {
    color: #f1e8d4;
    background: #123128;
    border-radius: 0 12px 12px 0;
}

/* ------------------------------ 侧边栏 ------------------------------ */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0e2c24 0%, #14392e 52%, #0e2922 100%) !important;
    border-right: none;
    min-width: 280px !important;
    max-width: 280px !important;
}
[data-testid="stSidebar"] > div { background: transparent !important; }
[data-testid="stSidebarContent"] { padding: 1.25rem 1.05rem 1rem 1.05rem; }
[data-testid="stSidebarUserContent"] { padding-top: 0 !important; }
.side-brand {
    display: flex; align-items: center; gap: 12px;
    padding: 4px 6px 21px 6px;
    margin-bottom: 14px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.10);
}
.brand-mark {
    width: 44px; height: 44px; flex: 0 0 44px;
    display: grid; place-items: center;
    border-radius: 14px;
    background: linear-gradient(150deg, #f4d38e, #d9a23f);
    color: #14372d;
    font-family: Georgia, "Times New Roman", serif;
    font-size: 1.7rem; font-weight: 700; line-height: 1;
    transform: rotate(-3deg);
    box-shadow: 0 9px 22px rgba(0, 0, 0, 0.22);
}
.brand-name { color: #fbf6e9; font-size: 1.17rem; font-weight: 700; letter-spacing: 0.03em; line-height: 1.25; }
.brand-sub { color: #9fb9ab; font-size: 0.62rem; letter-spacing: 0.19em; margin-top: 3px; text-transform: uppercase; }
.side-caption {
    color: #96b1a2; font-size: 0.68rem; font-weight: 600;
    letter-spacing: 0.17em; text-transform: uppercase;
    margin: 23px 6px 9px 6px;
}
[data-testid="stSidebar"] [role="radiogroup"] { gap: 4px; }
[data-testid="stSidebar"] [role="radiogroup"] label {
    width: 100%;
    margin: 0 !important;
    padding: 10px 13px !important;
    border-radius: 12px;
    background: transparent !important;
    cursor: pointer;
    transition: background 0.18s ease, transform 0.18s ease;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover { background: rgba(255, 255, 255, 0.065) !important; }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background: rgba(255, 255, 255, 0.105) !important;
    box-shadow: inset 3px 0 0 #e6b45b;
}
[data-testid="stSidebar"] [role="radiogroup"] label > div > div:first-child { display: none !important; }
[data-testid="stSidebar"] [role="radiogroup"] label p {
    color: #e9e3d5 !important;
    font-size: 0.96rem !important;
    font-weight: 550 !important;
    letter-spacing: 0.02em;
}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p { color: #fff9ea !important; font-weight: 650 !important; }
.side-progress-head { display: flex; justify-content: space-between; align-items: baseline; margin: 0 5px; }
.side-progress-head b { color: #fff7e7; font-size: 0.9rem; font-weight: 600; }
.side-progress-head span { color: #e6b45b; font-size: 0.72rem; font-weight: 700; }
.side-track { height: 6px; margin: 9px 5px 0 5px; border-radius: 99px; background: rgba(255, 255, 255, 0.11); overflow: hidden; }
.side-fill { height: 100%; border-radius: 99px; background: linear-gradient(90deg, #d8a343, #f5d58e); box-shadow: 0 0 12px rgba(240, 190, 95, 0.35); }
.side-stats { display: flex; gap: 8px; margin: 14px 5px 0 5px; }
.side-stat { flex: 1; padding: 10px 11px 9px 11px; border-radius: 14px; background: rgba(255, 255, 255, 0.055); border: 1px solid rgba(255, 255, 255, 0.075); }
.side-stat b { display: block; color: #fff7e8; font-family: Georgia, "Times New Roman", serif; font-size: 1.26rem; font-weight: 600; line-height: 1.15; }
.side-stat span { display: block; margin-top: 4px; color: #9db5a7; font-size: 0.68rem; letter-spacing: 0.02em; }
.side-user {
    display: flex; align-items: center; justify-content: space-between; gap: 10px;
    margin: 18px 5px 9px 5px; padding-top: 13px;
    border-top: 1px solid rgba(255, 255, 255, 0.09);
}
.side-user span { color: #8fa99a; font-size: 0.61rem; font-weight: 600; letter-spacing: 0.12em; text-transform: uppercase; }
.side-user b { color: #f8f1e2; font-size: 0.79rem; font-weight: 600; overflow-wrap: anywhere; text-align: right; }
.st-key-logout_button .stButton > button {
    width: 100%;
    min-height: 36px !important;
    background: rgba(255, 255, 255, 0.06) !important;
    color: #e9e2d3 !important;
    border: 1px solid rgba(255, 255, 255, 0.14) !important;
    border-radius: 12px !important;
    box-shadow: none !important;
    font-size: 0.8rem !important;
}
.st-key-logout_button .stButton > button:hover {
    background: rgba(255, 255, 255, 0.12) !important;
    border-color: rgba(255, 255, 255, 0.26) !important;
    color: #fff9ea !important;
    box-shadow: none !important;
}
.db-chip {
    display: flex; align-items: flex-start; gap: 9px;
    margin: 20px 5px 0 5px; padding: 11px 12px;
    border-radius: 14px;
    background: rgba(6, 25, 19, 0.42);
    border: 1px solid rgba(255, 255, 255, 0.085);
}
.db-dot { width: 7px; height: 7px; flex: 0 0 7px; margin-top: 5px; border-radius: 50%; background: #7ed5a2; box-shadow: 0 0 0 3px rgba(126, 213, 162, 0.13); }
.db-chip.sqlite .db-dot { background: #e6b45b; box-shadow: 0 0 0 3px rgba(230, 180, 91, 0.13); }
.db-copy b { display: block; color: #e8e1d2; font-size: 0.76rem; font-weight: 600; letter-spacing: 0.01em; }
.db-copy small { display: block; margin-top: 2px; color: #8fa99a; font-size: 0.66rem; line-height: 1.5; word-break: break-all; }
.side-foot { margin: 14px 5px 0 5px; color: #7d998a; font-size: 0.66rem; line-height: 1.65; }

/* ------------------------------ 页面标题与通用 ------------------------------ */
.page-head { margin: 5px 0 22px 0; }
.page-head .eyebrow { margin-bottom: 9px; }
.page-head h1 {
    margin: 0 0 9px 0; padding: 0;
    color: var(--ink);
    font-size: 2.15rem; line-height: 1.22; font-weight: 700;
    letter-spacing: -0.035em;
}
.page-head p { margin: 0; max-width: 760px; color: var(--muted); font-size: 0.96rem; line-height: 1.75; }
.eyebrow { color: #ad791f; font-size: 0.69rem; font-weight: 700; letter-spacing: 0.18em; text-transform: uppercase; }
.section-head { display: flex; align-items: flex-end; justify-content: space-between; gap: 14px; margin: 26px 2px 12px 2px; }
.section-head h2 { margin: 0; color: var(--ink); font-size: 1.28rem; line-height: 1.35; font-weight: 650; letter-spacing: -0.02em; }
.section-head p { margin: 4px 0 0 0; color: var(--muted); font-size: 0.82rem; line-height: 1.55; }
.section-head .section-kicker { margin-bottom: 6px; }
.result-bar { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px; margin: 16px 2px 8px 2px; color: var(--muted); font-size: 0.84rem; }
.result-bar b { color: var(--ink); font-family: Georgia, "Times New Roman", serif; font-size: 1.18rem; font-weight: 600; margin: 0 2px; }
.result-bar .dot { display: inline-block; width: 4px; height: 4px; border-radius: 50%; background: #c5bca9; margin: 0 7px; vertical-align: middle; }
.empty-state { margin: 10px 0 6px 0; padding: 36px 28px; text-align: center; border: 1px dashed #d8d0c0; border-radius: 22px; background: rgba(255, 253, 248, 0.62); }
.empty-state .empty-icon { width: 50px; height: 50px; margin: 0 auto 13px auto; display: grid; place-items: center; border-radius: 16px; background: #e8f0e9; color: #2a7862; }
.empty-state .empty-icon svg { width: 24px; height: 24px; }
.empty-state h3 { margin: 0 0 7px 0; color: var(--ink); font-size: 1.08rem; font-weight: 650; }
.empty-state p { margin: 0 auto; max-width: 470px; color: var(--muted); font-size: 0.86rem; line-height: 1.7; }
.chart-empty {
    min-height: 232px; display: flex; flex-direction: column; align-items: center; justify-content: center;
    padding: 24px 20px; text-align: center;
    border: 1px dashed #ddd4c3; border-radius: 16px;
    background: linear-gradient(150deg, rgba(247, 244, 235, 0.55), rgba(255, 253, 248, 0.45));
}
.chart-empty-icon { width: 40px; height: 40px; display: grid; place-items: center; margin-bottom: 11px; border-radius: 13px; background: #e6f0e8; color: #2a7862; }
.chart-empty-icon svg { width: 21px; height: 21px; }
.chart-empty b { color: var(--ink); font-size: 0.88rem; font-weight: 600; line-height: 1.6; }
.chart-empty p { margin: 5px 0 0 0; max-width: 380px; color: var(--muted); font-size: 0.77rem; line-height: 1.7; }

/* ------------------------------ 首页 Hero ------------------------------ */
.hero {
    position: relative; overflow: hidden;
    display: flex; align-items: stretch; justify-content: space-between;
    min-height: 306px; padding: 39px 44px 37px 44px; margin: 2px 0 16px 0;
    border-radius: 28px;
    color: #f9f3e4;
    background:
        radial-gradient(520px 300px at 95% 115%, rgba(229, 178, 86, 0.24), transparent 65%),
        radial-gradient(430px 280px at 72% -30%, rgba(112, 190, 165, 0.30), transparent 70%),
        linear-gradient(122deg, #12362c 0%, #184d3e 56%, #1d5e4b 100%);
    box-shadow: 0 24px 60px rgba(18, 58, 47, 0.20);
}
.hero::before {
    content: ""; position: absolute; left: -90px; bottom: -150px; width: 330px; height: 330px;
    border-radius: 50%; border: 1px solid rgba(255, 255, 255, 0.08);
}
.hero::after {
    content: ""; position: absolute; left: 150px; top: -190px; width: 360px; height: 360px;
    border-radius: 50%; border: 1px solid rgba(255, 255, 255, 0.055);
}
.hero-copy { position: relative; z-index: 2; max-width: 650px; }
.hero-kicker { display: flex; align-items: center; gap: 9px; color: #e8c27d; font-size: 0.67rem; font-weight: 700; letter-spacing: 0.19em; text-transform: uppercase; }
.hero-kicker .dot { width: 5px; height: 5px; border-radius: 50%; background: #e8c27d; box-shadow: 0 0 0 4px rgba(232, 194, 125, 0.14); }
.hero-title {
    margin: 17px 0 13px 0; padding: 0;
    color: #fcf8ee;
    font-family: "Songti SC", "STSong", "SimSun", Georgia, serif;
    font-size: 2.72rem; line-height: 1.27; font-weight: 700; letter-spacing: 0.005em;
}
.hero-sub { margin: 0; max-width: 500px; color: rgba(246, 240, 226, 0.78); font-size: 0.92rem; line-height: 1.8; }
.hero-tags { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 23px; }
.hero-tags span { padding: 6px 12px; border-radius: 999px; background: rgba(255, 255, 255, 0.085); border: 1px solid rgba(255, 255, 255, 0.115); color: #f5eddb; font-size: 0.75rem; letter-spacing: 0.01em; }
.hero-art { position: relative; z-index: 1; flex: 0 0 280px; width: 280px; min-width: 240px; }
.orbit { position: absolute; border-radius: 50%; border: 1px solid rgba(242, 208, 145, 0.22); }
.orbit-1 { width: 246px; height: 246px; top: 8px; right: 3px; }
.orbit-2 { width: 188px; height: 188px; top: 37px; right: 32px; border-style: dashed; }
.letter-card {
    position: absolute; top: 34px; right: 56px; width: 156px; height: 188px;
    display: flex; flex-direction: column;
    padding: 19px 17px 16px 17px; border-radius: 23px;
    color: #153e33;
    background: linear-gradient(155deg, #fdf6e6 0%, #eedcba 100%);
    box-shadow: 0 22px 44px rgba(3, 24, 18, 0.35);
    transform: rotate(5deg);
}
.letter-small { color: #94703a; font-size: 0.52rem; font-weight: 700; letter-spacing: 0.16em; }
.letter-big { margin-top: 18px; font-family: Georgia, "Times New Roman", serif; font-size: 4.82rem; font-weight: 500; line-height: 1; }
.letter-line { width: 36px; height: 2px; margin-top: 14px; background: #c99a4d; border-radius: 2px; }
.floating-pill { position: absolute; z-index: 2; padding: 8px 12px; border-radius: 999px; color: #173e34; font-size: 0.68rem; font-weight: 650; letter-spacing: 0.01em; white-space: nowrap; box-shadow: 0 10px 24px rgba(4, 25, 19, 0.26); }
.pill-1 { top: 12px; right: -1px; background: #f7ecd7; transform: rotate(4deg); }
.pill-2 { right: 5px; bottom: 13px; background: linear-gradient(135deg, #edc372, #dfa541); transform: rotate(-4deg); }

/* ------------------------------ 指标卡片 ------------------------------ */
.stat-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 13px; margin: 4px 0 6px 0; }
.stat-card {
    position: relative; overflow: hidden;
    padding: 18px 19px 16px 19px;
    border: 1px solid rgba(225, 217, 202, 0.86); border-radius: 20px;
    background: rgba(255, 253, 248, 0.84);
    box-shadow: 0 9px 26px rgba(32, 48, 40, 0.045);
}
.stat-card::after { content: ""; position: absolute; right: -26px; bottom: -36px; width: 100px; height: 100px; border-radius: 50%; background: var(--tint, rgba(42, 120, 98, 0.07)); }
.stat-card.tone-green { --tint: rgba(42, 120, 98, 0.085); --icon-bg: #e4f0e8; --icon-fg: #24715b; }
.stat-card.tone-amber { --tint: rgba(220, 166, 64, 0.11); --icon-bg: #fbf0d7; --icon-fg: #a2711d; }
.stat-card.tone-blue { --tint: rgba(67, 116, 142, 0.09); --icon-bg: #e8f0f4; --icon-fg: #3d6f8a; }
.stat-card.tone-terra { --tint: rgba(186, 104, 75, 0.09); --icon-bg: #f9e9e2; --icon-fg: #a65a42; }
.stat-top { position: relative; z-index: 1; display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px; }
.stat-label { color: var(--muted); font-size: 0.78rem; font-weight: 600; letter-spacing: 0.025em; }
.stat-icon { width: 32px; height: 32px; display: grid; place-items: center; border-radius: 11px; background: var(--icon-bg, #e8f0e9); color: var(--icon-fg, #24715b); }
.stat-icon svg { width: 17px; height: 17px; }
.stat-value { position: relative; z-index: 1; color: var(--ink); font-family: Georgia, "Times New Roman", "Songti SC", serif; font-size: 1.95rem; font-weight: 600; line-height: 1.1; letter-spacing: -0.01em; }
.stat-value small { margin-left: 5px; color: var(--muted); font-family: "Segoe UI", "Microsoft YaHei", sans-serif; font-size: 0.75rem; font-weight: 400; letter-spacing: 0; }
.stat-note { position: relative; z-index: 1; margin-top: 8px; color: var(--muted); font-size: 0.73rem; line-height: 1.5; }

/* ------------------------------ 每日一词与列表 ------------------------------ */
.daily-card {
    position: relative; overflow: hidden;
    padding: 21px 22px 20px 24px; border-radius: 22px;
    border: 1px solid var(--line);
    background: linear-gradient(155deg, #fffdf7 0%, #f9f2e3 100%);
    box-shadow: 0 10px 28px rgba(36, 45, 38, 0.05);
}
.daily-card::before { content: ""; position: absolute; left: 0; top: 24px; bottom: 24px; width: 3px; border-radius: 0 4px 4px 0; background: linear-gradient(180deg, #e2ae4b, #bb7e23); }
.daily-kicker { color: #a57625; font-size: 0.64rem; font-weight: 700; letter-spacing: 0.16em; text-transform: uppercase; }
.daily-word { margin-top: 10px; color: var(--ink); font-family: Georgia, "Times New Roman", serif; font-size: 2.35rem; font-weight: 600; line-height: 1.12; letter-spacing: -0.02em; overflow-wrap: anywhere; }
.daily-meta { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin-top: 8px; color: #887b63; font-family: Georgia, "Times New Roman", serif; font-size: 0.82rem; }
.pos-chip { padding: 2px 7px; border-radius: 6px; background: #efe3cc; color: #785f36; font-family: "Segoe UI", "Microsoft YaHei", sans-serif; font-size: 0.67rem; font-weight: 600; font-style: normal; }
.daily-meaning { margin-top: 13px; color: #254337; font-size: 1rem; font-weight: 600; line-height: 1.6; }
.daily-example { margin-top: 13px; padding-top: 13px; border-top: 1px solid #eadfcb; color: #52655c; font-family: Georgia, "Times New Roman", serif; font-size: 0.88rem; line-height: 1.65; }
.daily-example-zh { margin-top: 4px; color: #8c887c; font-size: 0.79rem; line-height: 1.65; }
.weak-list { display: flex; flex-direction: column; gap: 0; }
.weak-item { display: flex; align-items: center; justify-content: space-between; gap: 14px; padding: 11px 2px; border-bottom: 1px solid #ece5d8; }
.weak-item:last-child { border-bottom: none; padding-bottom: 2px; }
.weak-word { color: var(--ink); font-family: Georgia, "Times New Roman", serif; font-size: 1.06rem; font-weight: 600; }
.weak-meta { margin-top: 2px; color: var(--muted); font-size: 0.75rem; line-height: 1.5; }
.weak-accuracy { flex: 0 0 auto; color: #a05a43; font-family: Georgia, "Times New Roman", serif; font-size: 1.17rem; font-weight: 600; }
.weak-accuracy small { color: var(--muted); font-family: "Segoe UI", "Microsoft YaHei", sans-serif; font-size: 0.68rem; font-weight: 400; margin-left: 3px; }
.weak-empty { padding: 18px 4px 12px 4px; color: var(--muted); font-size: 0.86rem; line-height: 1.8; }
.category-list { display: flex; flex-direction: column; gap: 16px; padding: 5px 2px 8px 2px; }
.category-head { display: flex; align-items: baseline; justify-content: space-between; gap: 12px; margin-bottom: 8px; }
.cat-title { color: var(--ink); font-size: 0.92rem; font-weight: 650; margin-right: 9px; }
.cat-attempts { color: #8a9189; font-size: 0.73rem; }
.cat-acc { color: #2a6b57; font-family: Georgia, "Times New Roman", serif; font-size: 1.08rem; font-weight: 600; }
.cat-track { height: 8px; border-radius: 99px; background: #ece5d8; overflow: hidden; }
.cat-fill { height: 100%; border-radius: 99px; min-width: 2px; }
.cat-fill.good { background: linear-gradient(90deg, #3e9077, #2a7862); }
.cat-fill.fair { background: linear-gradient(90deg, #e4b65f, #d59d38); }
.cat-fill.low { background: linear-gradient(90deg, #d4977e, #c57b61); }
.mastery-counts { display: flex; justify-content: center; flex-wrap: wrap; gap: 5px 16px; margin-top: -4px; color: var(--muted); font-size: 0.73rem; }
.mastery-counts b { color: var(--ink); font-family: Georgia, "Times New Roman", serif; font-size: 0.95rem; font-weight: 600; margin-right: 2px; }

/* ------------------------------ 练习设置与答题 ------------------------------ */
.quiz-summary {
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 14px;
    margin: 0 0 14px 0; padding: 17px 22px;
    border: 1px solid #dce6db; border-radius: 18px;
    background: linear-gradient(120deg, rgba(237, 245, 238, 0.92), rgba(255, 252, 245, 0.88));
}
.quiz-summary-title { color: var(--ink); font-size: 1.02rem; font-weight: 650; }
.quiz-summary-sub { margin-top: 3px; color: var(--muted); font-size: 0.79rem; }
.quiz-pills { display: flex; flex-wrap: wrap; gap: 6px; }
.quiz-pill { padding: 5px 10px; border-radius: 999px; background: #fffdf8; border: 1px solid #e1d8c6; color: #5b6a61; font-size: 0.72rem; font-weight: 600; }
.quiz-question { padding: 6px 2px 4px 2px; }
.q-head { display: flex; align-items: flex-start; justify-content: space-between; gap: 12px; margin: 0 0 8px 0; }
.q-index { color: #b38845; font-family: Georgia, "Times New Roman", serif; font-size: 0.85rem; font-weight: 600; letter-spacing: 0.04em; margin-bottom: 5px; }
.q-word { color: var(--ink); font-family: Georgia, "Times New Roman", serif; font-size: 2.05rem; font-weight: 600; line-height: 1.2; letter-spacing: -0.015em; overflow-wrap: anywhere; }
.q-meaning { color: var(--ink); font-size: 1.38rem; font-weight: 650; line-height: 1.55; }
.q-meta { margin-top: 7px; color: #847b6c; font-size: 0.8rem; display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }
.q-meta .phon { font-family: Georgia, "Times New Roman", serif; }
.q-badge { flex: 0 0 auto; padding: 5px 10px; border-radius: 999px; background: #eef2ed; color: #4d6b5b; font-size: 0.68rem; font-weight: 650; white-space: nowrap; }
.q-divider { height: 1px; background: #ede5d6; margin: 14px 0 11px 0; }

/* 答题区中的选项 */
[data-testid="stMain"] [role="radiogroup"] { gap: 4px; }
[data-testid="stMain"] [role="radiogroup"] label {
    padding: 9px 12px; border-radius: 11px; border: 1px solid transparent;
    transition: background 0.15s ease, border-color 0.15s ease;
}
[data-testid="stMain"] [role="radiogroup"] label:hover { background: rgba(255, 253, 248, 0.85); border-color: #e7dfd1; }
[data-testid="stMain"] [role="radiogroup"] label:has(input:checked) { background: #edf4ef; border-color: #cfe0d4; }
[data-testid="stMain"] [role="radiogroup"] label p { font-size: 0.91rem !important; line-height: 1.55; }
[data-testid="stMain"] [role="radiogroup"] label > div:first-child { color: #7d917f; }

.result-hero {
    position: relative; overflow: hidden;
    display: flex; align-items: center; justify-content: space-between; gap: 22px;
    padding: 28px 32px; margin: 2px 0 20px 0;
    color: #faf4e5; border-radius: 26px;
    background:
        radial-gradient(460px 260px at 95% 110%, rgba(231, 180, 88, 0.24), transparent 65%),
        linear-gradient(122deg, #14372d 0%, #1c5443 60%, #246a54 100%);
    box-shadow: 0 20px 50px rgba(18, 58, 47, 0.18);
}
.result-hero::after { content: ""; position: absolute; right: 160px; top: -120px; width: 280px; height: 280px; border-radius: 50%; border: 1px solid rgba(255, 255, 255, 0.07); }
.result-copy { position: relative; z-index: 1; }
.result-kicker { color: #e9c47f; font-size: 0.64rem; font-weight: 700; letter-spacing: 0.18em; text-transform: uppercase; }
.result-title { margin: 10px 0 7px 0; color: #fffaf0; font-family: "Songti SC", "STSong", "SimSun", Georgia, serif; font-size: 1.72rem; font-weight: 700; line-height: 1.42; letter-spacing: 0.005em; }
.result-sub { color: rgba(246, 240, 226, 0.75); font-size: 0.86rem; line-height: 1.7; }
.score-ring {
    position: relative; z-index: 1; flex: 0 0 124px; width: 124px; height: 124px;
    display: grid; place-items: center; border-radius: 50%;
    background: conic-gradient(#edc575 calc(var(--score, 0) * 1%), rgba(255, 255, 255, 0.13) 0);
}
.score-ring::before { content: ""; position: absolute; inset: 8px; border-radius: 50%; background: #173e33; }
.score-ring-inner { position: relative; z-index: 1; text-align: center; line-height: 1.1; }
.score-ring-inner b { display: block; color: #fff8e9; font-family: Georgia, "Times New Roman", serif; font-size: 1.78rem; font-weight: 600; }
.score-ring-inner small { display: block; margin-top: 5px; color: #d7b26d; font-size: 0.62rem; letter-spacing: 0.12em; }
.review-list { display: flex; flex-direction: column; gap: 11px; margin-top: 6px; }
.review-item { padding: 17px 20px 16px 20px; border-radius: 18px; border: 1px solid #e6dfd2; background: rgba(255, 253, 248, 0.82); box-shadow: 0 6px 18px rgba(34, 48, 40, 0.035); }
.review-item.correct { border-left: 3px solid #3a9278; }
.review-item.wrong { border-left: 3px solid #c98166; }
.review-head { display: flex; flex-wrap: wrap; align-items: baseline; gap: 8px 10px; }
.review-num { color: #b58a4a; font-family: Georgia, "Times New Roman", serif; font-size: 0.78rem; font-weight: 600; }
.review-word { color: var(--ink); font-family: Georgia, "Times New Roman", serif; font-size: 1.34rem; font-weight: 600; overflow-wrap: anywhere; }
.review-phon { color: #8b7f6b; font-family: Georgia, "Times New Roman", serif; font-size: 0.81rem; }
.review-status { margin-left: auto; padding: 4px 9px; border-radius: 999px; font-size: 0.68rem; font-weight: 650; white-space: nowrap; }
.review-item.correct .review-status { background: #e6f1eb; color: #28715c; }
.review-item.wrong .review-status { background: #faebe5; color: #a6523c; }
.review-meaning { margin-top: 9px; color: #33473f; font-size: 0.9rem; font-weight: 600; line-height: 1.6; }
.review-row { margin-top: 9px; display: flex; flex-wrap: wrap; align-items: baseline; gap: 6px; color: #56665d; font-size: 0.83rem; line-height: 1.65; }
.review-row .label { color: #8a9088; font-size: 0.75rem; }
.review-row .answer-ok { color: #25705a; font-weight: 600; }
.review-row .answer-bad { color: #a8553f; font-weight: 600; text-decoration: line-through; text-decoration-color: rgba(168, 85, 63, 0.45); }
.review-row .correct-answer { color: #1e5d4a; font-weight: 650; }
.review-example { margin-top: 11px; padding-top: 10px; border-top: 1px solid #eee6d8; color: #5f6e66; font-family: Georgia, "Times New Roman", serif; font-size: 0.83rem; line-height: 1.65; }
.review-example-zh { margin-top: 3px; color: #8b887c; font-family: "Segoe UI", "Microsoft YaHei", sans-serif; font-size: 0.76rem; line-height: 1.65; }

/* ------------------------------ Streamlit 原生组件覆盖 ------------------------------ */
[data-testid="stMain"] [data-testid="stWidgetLabel"] p {
    color: #55665d !important; font-size: 0.82rem !important; font-weight: 600 !important; letter-spacing: 0.01em;
}
[data-baseweb="input"], [data-baseweb="textarea"], [data-baseweb="select"] > div {
    border-radius: 12px !important;
    border-color: #dad2c3 !important;
    background-color: #fffdf9 !important;
}
[data-baseweb="input"] input, [data-baseweb="textarea"] textarea {
    background: transparent !important; color: var(--ink) !important; font-size: 0.9rem !important;
}
[data-baseweb="input"] input::placeholder, [data-baseweb="textarea"] textarea::placeholder { color: #a6aaa1 !important; }
[data-baseweb="select"] > div { color: var(--ink) !important; font-size: 0.88rem !important; min-height: 42px; }
[data-baseweb="select"] svg { color: #79867e !important; }
[data-baseweb="popover"] ul, [data-baseweb="popover"] [role="listbox"] { background: #fffdf9 !important; }
[data-baseweb="menu"] { background: #fffdf9 !important; }

[data-testid="stForm"] {
    padding: 1.25rem 1.35rem 1.15rem 1.35rem;
    border: 1px solid var(--line); border-radius: 22px;
    background: rgba(255, 253, 248, 0.82);
    box-shadow: 0 10px 28px rgba(26, 54, 44, 0.045);
}
[data-testid="stForm"] [data-testid="stHorizontalBlock"] { gap: 0.95rem; }
[data-testid="stVerticalBlockBorderWrapper"] {
    border-color: var(--line) !important;
    border-radius: 22px !important;
    background: rgba(255, 253, 248, 0.80);
    box-shadow: 0 10px 28px rgba(36, 45, 38, 0.045);
}
[data-testid="stExpander"] {
    margin-top: 10px;
    border: 1px solid var(--line) !important;
    border-radius: 18px !important;
    background: rgba(255, 253, 248, 0.80);
    box-shadow: 0 7px 20px rgba(32, 45, 37, 0.035);
    overflow: hidden;
}
[data-testid="stExpander"] summary { padding: 0.82rem 1.05rem !important; color: var(--ink); font-weight: 600; }
[data-testid="stExpander"] summary:hover { color: var(--primary-color, #1b6a55); }
[data-testid="stExpander"] [data-testid="stExpanderDetails"] { padding: 0.25rem 1.05rem 1rem 1.05rem; }
[data-testid="stDataFrame"] {
    border: 1px solid var(--line);
    border-radius: 16px;
    overflow: hidden;
    background: #fffdf9;
}
[data-testid="stAlert"] { border-radius: 14px; }
[data-testid="stCaptionContainer"] { color: #7c877f; }

/* 按钮 */
.stButton > button, [data-testid="stFormSubmitButton"] button, [data-testid="stDownloadButton"] button {
    min-height: 40px; padding: 0.48rem 1.1rem !important;
    border: 1px solid #d4cbbb !important; border-radius: 999px !important;
    background: rgba(255, 253, 248, 0.86) !important;
    color: var(--ink) !important;
    font-size: 0.86rem !important; font-weight: 600 !important; letter-spacing: 0.005em;
    box-shadow: 0 3px 10px rgba(30, 50, 40, 0.04);
    transition: background 0.17s ease, border-color 0.17s ease, color 0.17s ease, transform 0.17s ease, box-shadow 0.17s ease;
}
.stButton > button:hover, [data-testid="stFormSubmitButton"] button:hover, [data-testid="stDownloadButton"] button:hover {
    border-color: #2a7862 !important; color: #185b47 !important;
    background: #f7fbf6 !important;
    transform: translateY(-1px);
    box-shadow: 0 7px 16px rgba(30, 80, 60, 0.10);
}
.stButton > button:active, [data-testid="stFormSubmitButton"] button:active { transform: translateY(0); }
.stButton > button[kind="primary"], [data-testid="stFormSubmitButton"] button[kind="primary"],
[data-testid="stFormSubmitButton"] button[kind="primaryFormSubmit"],
.stButton > button[data-testid="stBaseButton-primary"], [data-testid="stFormSubmitButton"] button[data-testid="stBaseButton-primary"],
[data-testid="stFormSubmitButton"] button[data-testid="stBaseButton-primaryFormSubmit"] {
    background: linear-gradient(135deg, #194f3f, #206650) !important;
    border-color: #194f3f !important; color: #fdf8eb !important;
    box-shadow: 0 8px 18px rgba(25, 77, 62, 0.20);
}
.stButton > button[kind="primary"]:hover, [data-testid="stFormSubmitButton"] button[kind="primary"]:hover,
[data-testid="stFormSubmitButton"] button[kind="primaryFormSubmit"]:hover,
[data-testid="stFormSubmitButton"] button[data-testid="stBaseButton-primaryFormSubmit"]:hover {
    background: linear-gradient(135deg, #1f5d4a, #26755d) !important;
    border-color: #1f5d4a !important; color: #fffdf6 !important;
    box-shadow: 0 10px 22px rgba(25, 77, 62, 0.26);
}
button[disabled], button:disabled { opacity: 0.46 !important; transform: none !important; box-shadow: none !important; cursor: not-allowed !important; }

/* 工具容器：通过 st.container(key="...") 触发 */
.st-key-card-activity, .st-key-card-mastery, .st-key-card-category, .st-key-card-recent, .st-key-card-weak {
    padding: 19px 21px 16px 21px;
    border: 1px solid var(--line); border-radius: 22px;
    background: rgba(255, 253, 248, 0.82);
    box-shadow: 0 10px 28px rgba(36, 45, 38, 0.045);
}
.st-key-quiz_setup {
    padding: 20px 22px 14px 22px;
    border: 1px solid var(--line); border-radius: 22px;
    background: rgba(255, 253, 248, 0.82);
    box-shadow: 0 10px 28px rgba(36, 45, 38, 0.045);
}

/* ------------------------------ 登录页 ------------------------------ */
body:has(.login-hero) [data-testid="stExpandSidebarButton"] { display: none !important; }
.login-hero {
    position: relative; overflow: hidden;
    display: flex; flex-direction: column;
    min-height: 540px; padding: 38px 40px 34px 40px;
    border-radius: 28px;
    color: #f9f3e4;
    background:
        radial-gradient(520px 300px at 98% 108%, rgba(229, 178, 86, 0.27), transparent 65%),
        radial-gradient(430px 280px at 15% -28%, rgba(112, 190, 165, 0.30), transparent 70%),
        linear-gradient(126deg, #11352b 0%, #184d3e 58%, #1d5e4b 100%);
    box-shadow: 0 24px 60px rgba(18, 58, 47, 0.20);
}
.login-hero::before {
    content: ""; position: absolute; right: -70px; top: -110px; width: 330px; height: 330px;
    border-radius: 50%; border: 1px solid rgba(255, 255, 255, 0.08);
}
.login-hero::after {
    content: ""; position: absolute; left: -120px; bottom: -180px; width: 360px; height: 360px;
    border-radius: 50%; border: 1px solid rgba(255, 255, 255, 0.055);
}
.login-brand { position: relative; z-index: 2; display: flex; align-items: center; gap: 12px; margin-bottom: 36px; }
.login-mark {
    width: 44px; height: 44px; flex: 0 0 44px;
    display: grid; place-items: center; border-radius: 14px;
    background: linear-gradient(150deg, #f4d38e, #d9a23f);
    color: #14372d; font-family: Georgia, "Times New Roman", serif;
    font-size: 1.7rem; font-weight: 700; line-height: 1;
    transform: rotate(-3deg); box-shadow: 0 9px 22px rgba(0, 0, 0, 0.22);
}
.login-brand-name { color: #fbf6e9; font-size: 1.14rem; font-weight: 700; letter-spacing: 0.03em; line-height: 1.25; }
.login-brand-sub { margin-top: 3px; color: #9fb9ab; font-size: 0.62rem; letter-spacing: 0.19em; text-transform: uppercase; }
.login-kicker { position: relative; z-index: 2; color: #e8c27d; font-size: 0.67rem; font-weight: 700; letter-spacing: 0.19em; text-transform: uppercase; }
h1.login-headline {
    position: relative; z-index: 2;
    margin: 16px 0 14px 0; padding: 0;
    color: #fcf8ee;
    font-family: "Songti SC", "STSong", "SimSun", Georgia, serif;
    font-size: 2.5rem !important; line-height: 1.3 !important; font-weight: 700; letter-spacing: 0.005em;
}
.login-copy { position: relative; z-index: 2; margin: 0; max-width: 330px; color: rgba(246, 240, 226, 0.78); font-size: 0.9rem; line-height: 1.8; }
.login-tags { position: relative; z-index: 2; display: flex; flex-wrap: wrap; gap: 8px; margin-top: 22px; max-width: 300px; }
.login-tags span { padding: 6px 12px; border-radius: 999px; background: rgba(255, 255, 255, 0.085); border: 1px solid rgba(255, 255, 255, 0.115); color: #f5eddb; font-size: 0.73rem; letter-spacing: 0.01em; }
.login-quote {
    position: absolute; right: 31px; bottom: 28px; z-index: 1;
    width: 172px; height: 202px; display: flex; flex-direction: column;
    padding: 21px 18px 18px 18px; border-radius: 24px;
    color: #153e33; background: linear-gradient(155deg, #fdf6e6 0%, #eedcba 100%);
    box-shadow: 0 22px 42px rgba(3, 24, 18, 0.34);
    transform: rotate(4deg);
}
.login-quote-letter { font-family: Georgia, "Times New Roman", serif; font-size: 4.5rem; font-weight: 500; line-height: 1; }
.login-quote-line { width: 34px; height: 2px; margin: 11px 0 10px 0; background: #c99a4d; border-radius: 2px; }
.login-quote-text { color: #4f5c52; font-family: Georgia, "Times New Roman", serif; font-size: 0.79rem; font-style: italic; line-height: 1.5; }
.st-key-login_card {
    padding: 33px 32px 25px 32px;
    border: 1px solid var(--line); border-radius: 26px;
    background: rgba(255, 253, 248, 0.88);
    box-shadow: 0 18px 46px rgba(34, 48, 40, 0.075);
}
.st-key-login_card [data-testid="stForm"] {
    padding: 0; border: none; background: transparent; box-shadow: none;
}
.login-card-kicker { color: #ad791f; font-size: 0.65rem; font-weight: 700; letter-spacing: 0.18em; text-transform: uppercase; }
.login-card-title { margin: 8px 0 6px 0; color: var(--ink); font-size: 1.56rem; font-weight: 700; letter-spacing: -0.025em; line-height: 1.35; }
.login-card-sub { margin: 0 0 14px 0; color: var(--muted); font-size: 0.84rem; line-height: 1.65; }
.login-foot { margin-top: 14px; padding-top: 12px; border-top: 1px solid #ede5d8; color: #8b887c; font-size: 0.73rem; line-height: 1.65; }
.login-headline br, .login-copy br { display: block; }
.st-key-card-activity .section-head, .st-key-card-mastery .section-head, .st-key-card-category .section-head,
.st-key-card-recent .section-head, .st-key-card-weak .section-head { margin-top: 0; }
.st-key-vocab_delete_zone button {
    background: #fbeee8 !important; border-color: #e1b6a8 !important; color: #9f4938 !important;
}
.st-key-vocab_delete_zone button:hover { background: #f8e2d9 !important; border-color: #c98673 !important; color: #8b3828 !important; }
.st-key-quiz_submit_zone button { min-width: 180px; }

/* 响应式 */
@media (max-width: 1180px) {
    .block-container, [data-testid="stMainBlockContainer"] { padding-left: 2rem; padding-right: 2rem; }
    .hero { padding: 34px 32px; }
    .hero-title { font-size: 2.4rem; }
    .hero-art { flex-basis: 235px; width: 235px; }
    .letter-card { right: 37px; transform: rotate(5deg) scale(0.9); }
    .orbit-1 { right: -10px; }
    .pill-1 { right: -10px; }
    .pill-2 { right: 0; }
}
@media (max-width: 980px) {
    .hero-art { display: none; }
    .hero-copy { max-width: none; }
    .stat-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .login-hero { min-height: 440px; padding: 30px 28px 28px 28px; }
    h1.login-headline { font-size: 2.05rem !important; }
    .login-copy { max-width: 270px; font-size: 0.84rem; }
    .login-quote { right: 23px; bottom: 24px; width: 142px; height: 170px; padding: 17px 15px; }
    .login-quote-letter { font-size: 3.55rem; }
    .login-quote-text { font-size: 0.7rem; }
    .st-key-login_card { padding: 26px 23px 20px 23px; }
}
@media (max-width: 700px) {
    .block-container, [data-testid="stMainBlockContainer"] { padding: 3.35rem 1rem 2.6rem 1rem; }
    .page-head h1 { font-size: 1.75rem; }
    .hero { padding: 28px 23px; border-radius: 22px; min-height: 250px; }
    .hero-title { font-size: 1.95rem; }
    .hero-sub { font-size: 0.85rem; }
    .result-hero { padding: 22px 20px; flex-direction: column; align-items: flex-start; }
    .score-ring { align-self: center; }
    .result-title { font-size: 1.35rem; }
    .stat-grid { grid-template-columns: 1fr 1fr; gap: 9px; }
    .stat-card { padding: 14px 13px; border-radius: 16px; }
    .stat-value { font-size: 1.55rem; }
    .stat-note { font-size: 0.68rem; }
    .login-hero { min-height: 0; padding: 26px 23px 25px 23px; border-radius: 22px; margin-bottom: 2px; }
    .login-brand { margin-bottom: 24px; }
    h1.login-headline { font-size: 1.8rem !important; }
    .login-headline br { display: none; }
    .login-copy { max-width: none; padding-right: 0; }
    .login-tags { margin-top: 15px; max-width: none; }
    .login-quote { display: none; }
    .st-key-login_card { padding: 23px 18px 18px 18px; border-radius: 22px; }
    .login-card-title { font-size: 1.35rem; }
}
"""

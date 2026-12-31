# 拾词 LexiFlow · 英语学习系统

一个面向结课作业的 **Streamlit Web 应用**：以词汇库为核心，把「录入与整理 → 随机练习 → 即时判分 → 学习统计 → 数据导出」串成一个完整的学习闭环。正式数据源支持 **MySQL 8 / TiDB Cloud + PyMySQL**；本地没有数据库时，会自动使用 **SQLite 演示模式**，方便零配置先跑起来。

> 课程提交提示：课程要求的是 MySQL 8 / TiDB Cloud。请按本文 [TiDB Cloud + Streamlit Cloud 部署](#tidb-cloud--streamlit-cloud-部署) 配置 `secrets` 并部署出公网链接后再提交；不要把下面的 SQLite 演示模式当成最终部署。

## 界面预览

登录页（单账号访问控制，登录后才能进入学习空间）：

![登录页](docs/screenshots/login.png)

| 学习看板 | 学习统计 |
| --- | --- |
| ![学习看板](docs/screenshots/dashboard.png) | ![学习统计](docs/screenshots/statistics.png) |

| 我的词汇库 | 单词练习 |
| --- | --- |
| ![词汇库](docs/screenshots/vocabulary.png) | ![单词练习](docs/screenshots/practice.png) |

练习完成后的结果页（含逐题解析）：

![练习结果](docs/screenshots/result.png)

## 功能清单

### 课程最低要求（截图中的 6 项）

| 课程要求 | 本系统实现 |
| --- | --- |
| 数据录入 | 在「词汇库 → 添加新词条」录入单词、音标、词性、中文释义、中英文例句、分类、难度；写入时自动校验必填、格式、长度和重复单词。 |
| 数据查询 | 按关键词（英文、中文释义、中英文例句）+ 分类 + 难度 + 掌握度联合筛选；词条按字母顺序展示，并带练习次数和正确率。 |
| 数据修改 | 在「编辑或删除词条」选择词条，表单自动回填，修改后写回数据库并更新时间。 |
| 数据删除 | 必须勾选确认后才可删除；删除词条时同时清理该词条的练习记录，避免产生孤立数据。 |
| 统计展示 | 首页看板、7/14/30 天学习趋势（柱形 + 折线）、掌握度环图、分类正确率条形图、最需巩固的词、最近练习记录。 |
| 界面导航 | 深色侧边栏固定四个页面：学习看板、词汇库、单词练习、学习统计，页面之间可一键跳转。 |

### 已实现的加分项与扩展

- **图表可视化**：使用 Altair 绘制学习节奏组合图、掌握度环图，配合分类正确率进度条。
- **数据导出**：词库当前筛选结果导出 CSV、全部练习记录导出 CSV；统一使用 UTF-8 BOM，Excel 直接打开中文不乱码。
- **多条件联合查询**：关键词 + 分类 + 难度 + 掌握度可以同时生效。
- **练习闭环**：英译中选择题（4 选 1）、中译英拼写题、混合挑战；题量 5–20，按范围/难度抽题；提交后立即判分并逐题展示正确答案与例句。
- **学习进度规则**：至少作答 3 次且正确率 ≥ 80% 记为「已掌握」；有作答记录但未达到标准为「学习中」；无记录为「未学习」。
- **CSV 安全与界面安全**：SQL 全部使用参数化查询；自定义 HTML 中所有动态内容都经过转义。
- **响应式适配**：桌面端默认展开侧边栏；手机端默认收起内容区侧边栏，通过左上角按钮展开导航，卡片自动变为两列/单列布局。
- **单账号登录**：未登录只显示登录页；支持退出登录，账号密码可通过 `AUTH_USERNAME` / `AUTH_PASSWORD` 配置，便于课程提交时提供测试账号。

> 系统按**个人使用 + 结课作业演示**设计：提供单账号登录用于课程验收，不提供注册、找回密码、多用户数据隔离或后台管理端。

## 技术栈

- **应用**：Python 3.12（推荐）、Streamlit 1.69
- **数据库**：MySQL 8 / TiDB Cloud（正式）；SQLite（本地零配置演示）
- **驱动**：PyMySQL + `cryptography`（支持 MySQL 8 的 `caching_sha2_password`）
- **数据处理与图表**：pandas、Altair
- **测试**：pytest、Streamlit `AppTest`；界面验收使用隔离的无头 Edge（不属于运行依赖）

## 快速开始（本地演示，零配置）

### 1. 安装依赖

Windows 示例（PowerShell）：

```powershell
cd english-learning-system
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

macOS / Linux：

```bash
cd english-learning-system
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```

浏览器打开终端提示的地址（默认 `http://localhost:8501`）。

首次打开会先看到登录页。**默认测试账号：`student`，默认测试密码：`LexiFlow@2026`**。登录后左下角有“退出登录”按钮；如果部署时想改成自己的账号密码，可在 `.streamlit/secrets.toml` 的 `[auth]` 中设置 `AUTH_USERNAME` / `AUTH_PASSWORD`，或设置同名环境变量。

### 2. 两种数据模式如何切换

| 条件 | 行为 |
| --- | --- |
| `DB_HOST`、`DB_USER`、`DB_PASSWORD`、`DB_NAME` 四项均未设置 | 自动进入 **SQLite 演示模式**，数据保存在 `data/lexiflow.db`；首次启动自动建表并写入 48 个演示词条（4 个分类 × 12 个词条）。 |
| 设置了 `DB_HOST` 或任一 MySQL 连接项（`DB_USER` / `DB_PASSWORD` / `DB_NAME`） | 自动进入 **MySQL / TiDB 模式**（侧边栏显示「课程模式 · MySQL / TiDB」），应用自动建表；空库时写入同样的 48 个演示词条。**如果漏填了任一必填项，页面会明确提示缺少哪些键，不会悄悄退回演示模式。** |
| 显式设置 `DB_MODE=sqlite` 或 `LEXIFLOW_BACKEND=sqlite` | 即使有 MySQL 配置也强制使用演示库。显式设置 `DB_MODE=mysql` 则要求配置完整，不会悄悄降级。 |

> 环境变量优先级高于 Streamlit secrets。`secrets.toml` 已写入 `.gitignore`，不会被提交到 GitHub。

### 3. 重置演示数据

停止应用后删除 `data/lexiflow.db`，重新运行 `streamlit run app.py` 即可恢复到初始 48 个词条、零练习记录。MySQL 模式可在确认数据可清空后执行：

```sql
DELETE FROM study_records;
DELETE FROM words;
```

再重启应用，空词库会自动重新写入演示词条。

## 接入本地 MySQL 8

### 1. 初始化数据库

确保已安装 MySQL 8（建议 8.0 或 8.4），在项目根目录执行：

```powershell
mysql -u root -p < sql/init_mysql.sql
```

`sql/init_mysql.sql` 会创建 `lexiflow` 数据库、两张表，并插入 48 条演示词条。脚本使用 `CREATE TABLE IF NOT EXISTS` 和 `INSERT IGNORE`，可以重复执行。

然后为应用创建一个专用账号（示例密码请自行替换）：

```sql
CREATE USER 'lexiflow'@'localhost' IDENTIFIED BY 'ChangeMe_2026!';
GRANT ALL PRIVILEGES ON lexiflow.* TO 'lexiflow'@'localhost';
FLUSH PRIVILEGES;
```

> 也可以跳过手工执行 SQL：只要给应用账号建库/建表权限，应用启动时会自动建表并写入演示数据。

### 2. 填写连接配置

复制 `.streamlit/secrets.toml.example` 为 `.streamlit/secrets.toml`，改成：

```toml
[mysql]
DB_HOST = "127.0.0.1"
DB_PORT = 3306
DB_USER = "lexiflow"
DB_PASSWORD = "ChangeMe_2026!"
DB_NAME = "lexiflow"
DB_SSL = false
```

重启应用，侧边栏出现「课程模式 · MySQL / TiDB」就说明切换成功。此时所有增删改查、练习记录和统计都来自 MySQL。

## TiDB Cloud + Streamlit Cloud 部署

课程要求提交可公网访问的 Streamlit Cloud 链接。下面每一步都需要使用**你自己的** TiDB Cloud、GitHub、Streamlit Community Cloud 账号，约 15–20 分钟可以完成。

### 1. 创建 TiDB Cloud 实例并拿到连接信息

1. 登录 [TiDB Cloud](https://tidbcloud.com/)，创建一个免费实例（Serverless / Starter 套餐即可）。
2. 实例创建完成后点击 **Connect**，选择 **General** 或 **MySQL Client**，记录：
   - `Host`，形如 `gateway01.ap-southeast-1.prod.aws.tidbcloud.com`
   - `Port`，通常是 `4000`
   - `User`，形如 `xxxxx.root`
   - `Password`（只显示一次，妥善保存）
   - 默认数据库通常是 `test`
3. 保持网络访问开启。应用会自动在所选数据库中创建 `words` 和 `study_records` 表；也可以手动执行 `sql/init_mysql.sql` 中的**两条 `CREATE TABLE` 语句**（不要执行 `CREATE DATABASE` / `USE lexiflow` 两行，除非你确实要创建并使用 `lexiflow` 库）。

### 2. 上传到 GitHub

项目已经准备好 `.gitignore`，不会上传虚拟环境、演示数据库和 `secrets.toml`。在项目根目录执行：

```powershell
git init
git add .
git commit -m "feat: LexiFlow English learning system"
git branch -M main
git remote add origin https://github.com/<你的用户名>/<仓库名>.git
git push -u origin main
```

推送前建议用 `git status` 确认**没有** `.streamlit/secrets.toml` 和 `data/*.db`。

### 3. 部署到 Streamlit Community Cloud

1. 打开 [share.streamlit.io](https://share.streamlit.io/)，用 GitHub 登录并授权仓库访问。
2. 点击 **New app**，选择仓库、分支 `main`、入口文件 `app.py`。
3. 在 **Advanced settings** 里：
   - Python version 选择 **3.12**（其他 3.10+ 版本也可尝试）；
   - 把下面的 TOML 粘贴到 **Secrets**（替换成真实值）：

```toml
[mysql]
DB_HOST = "gateway01.ap-southeast-1.prod.aws.tidbcloud.com"
DB_PORT = 4000
DB_USER = "xxxxx.root"
DB_PASSWORD = "替换为你的真实密码"
DB_NAME = "test"
DB_SSL = true

[app]
APP_DAILY_GOAL = 20
APP_TIMEZONE = "Asia/Shanghai"

[auth]
AUTH_USERNAME = "student"
AUTH_PASSWORD = "改成你的测试密码"
```

4. 点击 **Deploy**。首次构建需要 2–5 分钟；部署成功后形如 `https://xxxx.streamlit.app` 的地址就是课程要求提交的部署链接。
5. 打开公网链接，先用 `[auth]` 里设置的测试账号登录，再依次验证：侧边栏显示课程模式 → 添加/编辑一个词条 → 完成一组 5 题练习 → 看统计 → 导出 CSV，然后截图留作答辩材料。

**TLS / 证书提示**：应用连接 TiDB Cloud 时默认用 `certifi` 的根证书并校验服务器身份。如果所在网络或代理导致证书校验失败，可从 TiDB Cloud 控制台下载 CA 证书放到项目 `certs/` 目录，然后在 Secrets 中加一行 `DB_SSL_CA = "certs/证书文件名.pem"`（相对项目根目录）。该文件不是私钥，可以随仓库提交。

## 配置参考

环境变量与 Streamlit secrets 使用同名键；`DB_*` 放在 `[mysql]` 下，`APP_*` 等放在 `[app]` 下或直接作为环境变量。

| 键 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `DB_HOST` | MySQL/TiDB 模式必填 | — | 数据库主机；只有在 `DB_HOST`、`DB_USER`、`DB_PASSWORD`、`DB_NAME` 都未设置时才会使用 SQLite 演示模式。 |
| `DB_PORT` | 否 | `3306` | MySQL 常为 3306，TiDB Cloud 通常为 4000。 |
| `DB_USER` | MySQL/TiDB 模式必填 | — | 数据库账号。 |
| `DB_PASSWORD` | MySQL/TiDB 模式必填 | — | 数据库密码；在 TOML 中请用双引号包裹。 |
| `DB_NAME` | MySQL/TiDB 模式必填 | — | 数据库名；TiDB Cloud 默认为 `test`，本地脚本创建的是 `lexiflow`。 |
| `DB_SSL` | 否 | TiDB 主机自动 `true`，其他 `false` | 是否启用 TLS 并校验证书。TiDB Cloud 请显式写 `true`。 |
| `DB_SSL_CA` | 否 | 使用 `certifi` 内置证书 | 自定义 CA 证书路径；相对路径以项目根目录为基准。 |
| `APP_DAILY_GOAL` | 否 | `20` | 每日目标题数，范围 1–500，仅影响看板/侧边栏进度展示。 |
| `APP_TIMEZONE` | 否 | `Asia/Shanghai` | 统计日期、连续学习天数和「今日」归属使用的时区。 |
| `SQLITE_PATH` | 否 | `data/lexiflow.db` | SQLite 演示数据库路径；相对路径以项目根目录为基准。 |
| `DB_MODE` / `LEXIFLOW_BACKEND` | 否 | 自动判断 | 可强制 `sqlite` 或 `mysql`；`mysql` 模式缺少配置会直接给出配置提示。 |
| `AUTH_USERNAME` | 否 | `student` | 登录测试账号；与 `AUTH_PASSWORD` 都不设置时使用演示默认值。 |
| `AUTH_PASSWORD` | 否 | `LexiFlow@2026` | 登录密码；正式部署时建议在 `[auth]` 中改成自己的密码。与用户名只需设置其中一个会提示配置不完整。 |

## 数据库设计

```mermaid
erDiagram
    WORDS ||--o{ STUDY_RECORDS : "被练习"
    WORDS {
        int id PK "自增主键"
        varchar word UK "英文单词，唯一"
        varchar phonetic "音标"
        varchar part_of_speech "词性"
        varchar meaning_zh "中文释义"
        varchar example_en "英文例句"
        varchar example_zh "中文例句"
        varchar category "分类，普通索引"
        varchar difficulty "难度，普通索引"
        datetime created_at "创建时间"
        datetime updated_at "更新时间"
    }
    STUDY_RECORDS {
        bigint id PK "自增主键"
        int word_id FK "关联 words.id，级联删除"
        varchar question_type "en_to_zh / zh_to_en"
        varchar user_answer "用户答案"
        tinyint is_correct "0/1 是否正确"
        datetime answered_at "答题时间，普通索引"
    }
```

设计要点：

- 两张表满足第三范式：`study_records` 只保存答题事实和 `word_id` 外键，单词、释义、分类从 `words` 关联获得，避免大量重复字段。
- `words.word` 唯一；MySQL 使用 `utf8mb4_unicode_ci`，大小写不敏感，和界面的重复检查一致。
- `study_records` 上建立 `(word_id, answered_at)` 联合索引和 `answered_at` 索引，分别服务「某词的作答历史」和「按日期统计」。
- 掌握度、正确率、每日趋势由 SQL 聚合 + Python 统计函数实时计算，不保存冗余的「掌握度」状态，避免和答题记录不一致。
- 删除词条时应用显式先删练习记录再删词条，即使目标库未强制外键，也不会留下孤立记录。

## 项目结构

```text
english-learning-system/
├── app.py                         # Streamlit 入口：配置读取、侧边栏、页面路由
├── requirements.txt               # 运行依赖
├── requirements-dev.txt           # 测试依赖
├── lexiflow/
│   ├── config.py                  # 配置加载（环境变量 > secrets > 默认值）
│   ├── db.py                      # MySQL(TiDB) / SQLite 适配器与 Repository
│   ├── analytics.py               # 掌握度、连续学习、每日趋势等纯逻辑
│   ├── quiz.py                    # 出题、判分、题型定义
│   ├── seed_data.py               # 48 条演示词条
│   ├── styles.py                  # 界面主题 CSS
│   └── ui.py                      # 界面 HTML 片段、闪屏消息、导航辅助
├── views/
│   ├── dashboard.py               # 学习看板
│   ├── vocabulary.py              # 词汇库 CRUD + 筛选 + 导出
│   ├── practice.py                # 单词练习（配置/答题/复盘）
│   ├── statistics.py              # 学习统计 + 导出
│   └── common.py                  # 表单校验、DataFrame、CSV 辅助
├── sql/
│   └── init_mysql.sql             # MySQL / TiDB 建表 + 48 条演示数据
├── scripts/
│   └── export_sql.py              # 从单一数据源重新生成 init_mysql.sql
├── tests/                         # 46 个自动化测试
├── docs/screenshots/              # 界面截图
├── .streamlit/
│   ├── config.toml                # 主题和常规设置
│   └── secrets.toml.example       # 连接配置模板（真实 secrets 不提交）
├── .gitignore
└── README.md
```

## 测试与验收

### 自动测试

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q tests
```

当前结果：**46 passed**。覆盖：

- 配置读取、MySQL 缺失项校验、只填部分连接项时不静默回退、TiDB 自动启用 SSL、自定义 CA 路径、登录账号配置；
- 掌握度边界、连续学习天数、每日趋势补零、分类统计；
- 三种出题模式、选项去重、拼写题大小写/空白容错、判分与验证错误；
- SQLite 仓储的建表/种子数据、幂等初始化、搜索（含通配符转义）、筛选、增删改、级联删除、统计；
- 词条校验与 DataFrame/CSV 字段；
- 登录门禁、错误密码提示、登录后四个页面的 `AppTest` 烟测、退出登录，以及数据库配置错误页面的友好提示。

### 浏览器端到端验收

使用隔离的 Edge 无头浏览器按真实用户路径跑通，并保存了截图：

0. 未登录只显示登录页，错误密码被拒绝；用测试账号登录后进入学习看板，点击退出后回到登录页；
1. 添加词条 `resilient` → 下载词库 CSV（49 行）→ 搜索到 1 条 → 编辑释义成功 → 勾选确认后删除，词库回到 48 条；
2. 配置 5 题混合练习 → 1 题故意答错 → 提交后得到 4/5（80%）→ 页面显示 4 条正确、1 条错误解析 → 数据库中写入 5 条答题记录（4 条正确）；
3. 统计页展示 5 题、80%、5/48 已学习、连续 1 天、趋势图、掌握度环图、分类表现和错题；近 30 天切换正常；导出练习记录 CSV（5 行）；
4. 返回看板后侧边栏、英雄区和图表同步显示 5/20 题、25%、80%、连续 1 天；
5. 全过程浏览器控制台无错误，页面没有 Streamlit 异常组件。

### MySQL 8 实机验证

本项目不仅测试了 SQLite 演示模式，还用临时 **MySQL 8.0.46** 实例完成了真实数据库验证：

- 用 `sql/init_mysql.sql` 建库建表并写入 48 条演示词条；在**空数据库**上启动应用也能自动建表并填充演示数据；
- 通过应用配置切换到「课程模式 · MySQL / TiDB」，中文词条/音标正确存取，关键词、分类、难度联合查询正常；
- 新增词条、修改释义、写入 5 条答题记录、掌握度计算（80% 正确率，练习 5 次 → 已掌握）、连续学习天数、分类统计均正确；
- 删除词条时级联清理练习记录，其他词条的记录不受影响；
- 无头浏览器在 MySQL 模式下实际完成一组 5/5 练习，数据库写入 5 条正确记录，统计页同步显示 5 题、100%。

> TiDB Cloud 实例需要你自己的云账号创建，本环境没有替你登录 TiDB Cloud；应用在 TiDB 上使用同一套 PyMySQL 驱动、参数化 MySQL SQL、TLS 证书校验和 `AUTO_INCREMENT` 建表语句。首次连接 TiDB Cloud 时，请按上文步骤先做一次「添加词条 → 答题 → 刷新后统计仍在」的确认。

## 常见问题

**Q：为什么我配置了 MySQL，页面还显示「演示模式」？**  
A：确认配置写在 `.streamlit/secrets.toml` 的 `[mysql]` 下，或设置了环境变量 `DB_HOST`，然后重启 `streamlit run`。现在只要检测到任一 MySQL 连接项（`DB_HOST` / `DB_USER` / `DB_PASSWORD` / `DB_NAME`）或 `DB_MODE=mysql`，缺少必填项时页面会明确提示补齐哪些键，而不会悄悄使用演示模式；如果 Secrets 的 TOML 语法有误，也会显示配置提示。

**Q：Streamlit Cloud 上打开后数据没了？**  
A：演示模式使用的是容器内的 SQLite 文件，重新部署/休眠重建后会丢失。课程提交必须按「TiDB Cloud + Streamlit Cloud 部署」配置 `[mysql]` secrets，侧边栏显示「课程模式」后数据才会持久保存在 TiDB。

**Q：端口 8501 被占用怎么办？**  
A：运行 `streamlit run app.py --server.port 8502`。

**Q：导出的 CSV 打开乱码？**  
A：导出文件已带 UTF-8 BOM。若使用旧版 Excel 仍乱码，请用「数据 → 从文本/CSV」并选择 UTF-8 导入。

**Q：修改或删除后界面没有马上刷新？**  
A：每次写操作成功后应用会主动重跑页面；如果自定义了浏览器缩放或网络较慢，可以手动刷新一次。删除词条会同时删除该词条的练习记录，请先确认。

**Q：怎么修改登录账号和密码？**  
A：默认演示账号为 `student` / `LexiFlow@2026`。在 `.streamlit/secrets.toml` 的 `[auth]` 下设置 `AUTH_USERNAME`、`AUTH_PASSWORD`，或在 Streamlit Cloud 的 Secrets 中加同样的 `[auth]` 段，保存后刷新或重启应用即可。只设置其中一项会提示配置不完整。

**Q：如何修改每日目标、时区？**  
A：设置 `APP_DAILY_GOAL`（1–500）、`APP_TIMEZONE`（如 `Asia/Shanghai`，需要是合法的 IANA 时区名），见配置参考。

**Q：如何重新生成建库 SQL？**  
A：修改 `lexiflow/seed_data.py` 后运行 `python scripts/export_sql.py`，会同步更新 `sql/init_mysql.sql`。

## 课程报告与答辩提示

课程要求实验报告自己撰写。本项目可以直接支撑报告中的以下部分，建议你结合自己的实际运行截图来写：

- **需求分析**：为什么把单词作为核心实体；个人学习者的四个核心场景（管理、练习、统计、导出）。
- **数据库设计**：两表结构、主键/唯一键/外键、联合索引、为什么掌握度不落库而是实时推导。
- **系统实现**：数据访问层如何用同一套 Repository 同时支持 MySQL/TiDB 与 SQLite；参数化 SQL；环境变量与 secrets 的配置优先级；出题的随机性与干扰项选择。
- **测试**：自动化测试覆盖了哪些边界；无头浏览器端到端流程如何证明「数据落库 + 统计刷新」。
- **不足与改进**：当前是单账号登录、单人学习数据；后续可扩展多用户注册与数据隔离、密码找回、单词发音与听力、错题本和间隔重复复习算法、更多题型。

如果老师查看代码，可重点解释 `lexiflow/db.py` 中 `SQLiteDatabase` / `MySQLDatabase` 的占位符转换与事务处理、`lexiflow/quiz.py` 的干扰项生成、以及 `views/common.py` 中 `validate_word_payload` 的输入校验。

## 已确认的范围与已知边界

- 本系统是**个人使用、结课作业导向**：提供单账号登录（可配置账号密码）与退出登录，不提供注册、找回密码、多用户数据隔离或后台管理端。
- 练习内容为**词汇选择题 + 拼写题**；不包含听力、口语评测或完整语法课程。
- 48 条演示词条用于快速展示，不代表完整考试词库；可以在界面继续添加自己的词条。
- 版本要求以 `requirements.txt` 为准；开发环境为 Python 3.12 + Streamlit 1.69。
- 公网部署链接与课程报告必须由你使用自己的账号/按课程要求完成；仓库已经准备好所需的入口文件、依赖、建库 SQL、配置模板与部署步骤。

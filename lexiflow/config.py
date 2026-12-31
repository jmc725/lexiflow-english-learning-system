"""应用配置：环境变量优先，其次 Streamlit secrets，完全未配置数据库时使用 SQLite 演示模式。"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping
from zoneinfo import ZoneInfo

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SQLITE_PATH = PROJECT_ROOT / "data" / "lexiflow.db"
DEFAULT_TIMEZONE = "Asia/Shanghai"
DEFAULT_DAILY_GOAL = 20
DEFAULT_AUTH_USERNAME = "student"
DEFAULT_AUTH_PASSWORD = "LexiFlow@2026"


class ConfigError(ValueError):
    """配置缺失或取值不合法。错误信息不包含密码。"""


@dataclass(frozen=True)
class MySQLConfig:
    host: str
    port: int
    user: str
    password: str
    database: str
    ssl: bool = False
    ssl_ca: str | None = None


@dataclass(frozen=True)
class AuthConfig:
    username: str
    password: str


@dataclass(frozen=True)
class Settings:
    backend: str  # "mysql" 或 "sqlite"
    sqlite_path: Path
    mysql: MySQLConfig | None = None
    timezone: str = DEFAULT_TIMEZONE
    daily_goal: int = DEFAULT_DAILY_GOAL
    auth: AuthConfig = field(
        default_factory=lambda: AuthConfig(DEFAULT_AUTH_USERNAME, DEFAULT_AUTH_PASSWORD)
    )


def _clean(value: Any) -> str:
    return "" if value is None else str(value).strip()


def _pick(env: Mapping[str, Any], key: str, *mappings: Mapping[str, Any], default: Any = None) -> Any:
    value = env.get(key)
    if value not in (None, ""):
        return value
    for mapping in mappings:
        if mapping is None:
            continue
        value = mapping.get(key)
        if value not in (None, ""):
            return value
    return default


def _as_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    return str(value or "").strip().lower() in {"1", "true", "yes", "on"}


def load_settings(
    secret_mysql: Mapping[str, Any] | None = None,
    secret_app: Mapping[str, Any] | None = None,
    env: Mapping[str, Any] | None = None,
    secret_auth: Mapping[str, Any] | None = None,
) -> Settings:
    env = os.environ if env is None else env
    secret_mysql = secret_mysql or {}
    secret_app = secret_app or {}
    secret_auth = secret_auth or {}

    timezone = _clean(
        _pick(env, "APP_TIMEZONE", secret_app, default=DEFAULT_TIMEZONE)
    ) or DEFAULT_TIMEZONE
    try:
        ZoneInfo(timezone)
    except Exception as exc:  # noqa: BLE001 - 配置项来自外部，需给出友好提示
        raise ConfigError(f"时区配置无效：{timezone}") from exc

    goal_raw = _pick(env, "APP_DAILY_GOAL", secret_app, default=DEFAULT_DAILY_GOAL)
    try:
        daily_goal = int(goal_raw)
    except (TypeError, ValueError) as exc:
        raise ConfigError("每日目标题数必须是整数。") from exc
    if not 1 <= daily_goal <= 500:
        raise ConfigError("每日目标题数应在 1 到 500 之间。")

    auth_username = _clean(_pick(env, "AUTH_USERNAME", secret_auth, default=""))
    auth_password = _clean(_pick(env, "AUTH_PASSWORD", secret_auth, default=""))
    if not auth_username and not auth_password:
        auth = AuthConfig(DEFAULT_AUTH_USERNAME, DEFAULT_AUTH_PASSWORD)
    elif auth_username and auth_password:
        auth = AuthConfig(auth_username, auth_password)
    else:
        raise ConfigError("登录配置不完整：AUTH_USERNAME 与 AUTH_PASSWORD 需要同时设置。")

    sqlite_raw = _clean(
        _pick(env, "SQLITE_PATH", secret_app, default=str(DEFAULT_SQLITE_PATH))
    )
    sqlite_path = Path(sqlite_raw)
    if not sqlite_path.is_absolute():
        sqlite_path = PROJECT_ROOT / sqlite_path

    backend_raw = _clean(
        _pick(env, "LEXIFLOW_BACKEND", secret_app, default="")
    ).lower()
    if not backend_raw:
        backend_raw = _clean(
            _pick(env, "DB_MODE", secret_app, default="")
        ).lower()
    has_db_host = bool(_clean(_pick(env, "DB_HOST", secret_mysql, default="")))
    has_mysql_hint = any(
        _clean(_pick(env, key, secret_mysql, default=""))
        for key in ("DB_USER", "DB_PASSWORD", "DB_NAME")
    )
    if backend_raw not in {"", "sqlite", "mysql"}:
        raise ConfigError("数据库模式只能是 mysql 或 sqlite。")
    # 只要出现任意一项 MySQL 连接信息，就按 MySQL 模式严格校验；
    # 避免部署时漏填 DB_HOST 却悄悄退回到不会持久化的 SQLite 演示库。
    backend = backend_raw or ("mysql" if (has_db_host or has_mysql_hint) else "sqlite")
    if backend == "sqlite":
        return Settings(
            backend="sqlite",
            sqlite_path=sqlite_path,
            timezone=timezone,
            daily_goal=daily_goal,
            auth=auth,
        )

    host = _clean(_pick(env, "DB_HOST", secret_mysql, default=""))
    user = _clean(_pick(env, "DB_USER", secret_mysql, default=""))
    password = _pick(env, "DB_PASSWORD", secret_mysql, default=None)
    database = _clean(_pick(env, "DB_NAME", secret_mysql, default=""))
    port_raw = _pick(env, "DB_PORT", secret_mysql, default=3306)
    missing = [
        key
        for key, value in (
            ("DB_HOST", host),
            ("DB_USER", user),
            ("DB_PASSWORD", "" if password is None else str(password)),
            ("DB_NAME", database),
        )
        if not _clean(value)
    ]
    if missing:
        raise ConfigError("MySQL / TiDB 连接配置不完整，缺少：" + "、".join(missing))
    try:
        port = int(port_raw)
    except (TypeError, ValueError) as exc:
        raise ConfigError("数据库端口 DB_PORT 必须是整数。") from exc
    if not 1 <= port <= 65535:
        raise ConfigError("数据库端口 DB_PORT 超出有效范围。")

    ssl_default = "true" if host.lower().endswith(".tidbcloud.com") else "false"
    ssl_enabled = _as_bool(_pick(env, "DB_SSL", secret_mysql, default=ssl_default))
    ssl_ca_raw = _clean(_pick(env, "DB_SSL_CA", secret_mysql, default=""))
    ssl_ca: str | None = None
    if ssl_ca_raw:
        ca_path = Path(ssl_ca_raw)
        ssl_ca = str(ca_path if ca_path.is_absolute() else (PROJECT_ROOT / ca_path))
    return Settings(
        backend="mysql",
        sqlite_path=sqlite_path,
        mysql=MySQLConfig(
            host=host,
            port=port,
            user=user,
            password="" if password is None else str(password),
            database=database,
            ssl=ssl_enabled,
            ssl_ca=ssl_ca,
        ),
        timezone=timezone,
        daily_goal=daily_goal,
        auth=auth,
    )

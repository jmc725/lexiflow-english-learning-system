"""数据库访问层。

正式数据源为 MySQL 8 / TiDB Cloud，通过 PyMySQL 访问；本地未配置数据库时，
使用 SQLite 作为零配置演示后端。两个后端共用同一套仓储方法与参数化 SQL，
其中 SQL 统一使用 ``?`` 占位符，MySQL 适配器会将其转换为 ``%s``。
"""

from __future__ import annotations

import sqlite3
from contextlib import closing
from datetime import date, datetime, time, timedelta
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

import certifi
import pymysql
from pymysql.cursors import DictCursor

from .analytics import calculate_streak, fill_daily_series, mastery_distribution, mastery_key, now_local
from .config import MySQLConfig, Settings


class DatabaseError(RuntimeError):
    """对外展示的数据库错误（不包含密码等敏感配置）。"""


_MYSQL_SCHEMA: tuple[str, ...] = (
    """
    CREATE TABLE IF NOT EXISTS words (
        id INT NOT NULL AUTO_INCREMENT,
        word VARCHAR(80) NOT NULL,
        phonetic VARCHAR(120) NOT NULL DEFAULT '',
        part_of_speech VARCHAR(20) NOT NULL DEFAULT '',
        meaning_zh VARCHAR(255) NOT NULL,
        example_en VARCHAR(500) NOT NULL DEFAULT '',
        example_zh VARCHAR(500) NOT NULL DEFAULT '',
        category VARCHAR(40) NOT NULL DEFAULT '未分类',
        difficulty VARCHAR(10) NOT NULL DEFAULT '中等',
        created_at DATETIME NOT NULL,
        updated_at DATETIME NOT NULL,
        PRIMARY KEY (id),
        UNIQUE KEY uq_words_word (word),
        KEY idx_words_category (category),
        KEY idx_words_difficulty (difficulty)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS study_records (
        id BIGINT NOT NULL AUTO_INCREMENT,
        word_id INT NOT NULL,
        question_type VARCHAR(20) NOT NULL,
        user_answer VARCHAR(255) NOT NULL DEFAULT '',
        is_correct TINYINT NOT NULL DEFAULT 0,
        answered_at DATETIME NOT NULL,
        PRIMARY KEY (id),
        KEY idx_records_word_time (word_id, answered_at),
        KEY idx_records_answered_at (answered_at),
        CONSTRAINT fk_study_records_word FOREIGN KEY (word_id)
            REFERENCES words (id) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
)

_SQLITE_SCHEMA: tuple[str, ...] = (
    """
    CREATE TABLE IF NOT EXISTS words (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        word TEXT NOT NULL COLLATE NOCASE UNIQUE,
        phonetic TEXT NOT NULL DEFAULT '',
        part_of_speech TEXT NOT NULL DEFAULT '',
        meaning_zh TEXT NOT NULL,
        example_en TEXT NOT NULL DEFAULT '',
        example_zh TEXT NOT NULL DEFAULT '',
        category TEXT NOT NULL DEFAULT '未分类',
        difficulty TEXT NOT NULL DEFAULT '中等',
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
    "CREATE INDEX IF NOT EXISTS idx_words_category ON words (category)",
    "CREATE INDEX IF NOT EXISTS idx_words_difficulty ON words (difficulty)",
    """
    CREATE TABLE IF NOT EXISTS study_records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        word_id INTEGER NOT NULL,
        question_type TEXT NOT NULL,
        user_answer TEXT NOT NULL DEFAULT '',
        is_correct INTEGER NOT NULL DEFAULT 0 CHECK (is_correct IN (0, 1)),
        answered_at TEXT NOT NULL,
        CONSTRAINT fk_study_records_word FOREIGN KEY (word_id)
            REFERENCES words (id) ON DELETE CASCADE
    )
    """,
    "CREATE INDEX IF NOT EXISTS idx_records_word_time ON study_records (word_id, answered_at)",
    "CREATE INDEX IF NOT EXISTS idx_records_answered_at ON study_records (answered_at)",
)


def _adapt_sqlite(params: Iterable[Any]) -> tuple[Any, ...]:
    adapted = []
    for value in params:
        if isinstance(value, datetime):
            adapted.append(value.replace(microsecond=0).isoformat(sep=" "))
        elif isinstance(value, date):
            adapted.append(value.isoformat())
        else:
            adapted.append(value)
    return tuple(adapted)


class SQLiteDatabase:
    dialect = "sqlite"

    def __init__(self, path: Path | str):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(str(self.path), timeout=15)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def ensure_schema(self) -> None:
        with closing(self._connect()) as connection:
            try:
                for statement in _SQLITE_SCHEMA:
                    connection.execute(statement)
                connection.commit()
            except sqlite3.Error as exc:
                connection.rollback()
                raise DatabaseError("初始化本地演示数据库失败。") from exc

    def fetch_all(self, sql: str, params: Sequence[Any] = ()) -> list[dict[str, Any]]:
        try:
            with closing(self._connect()) as connection:
                cursor = connection.execute(sql, _adapt_sqlite(params))
                return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as exc:
            raise DatabaseError("读取本地演示数据库失败。") from exc

    def fetch_one(self, sql: str, params: Sequence[Any] = ()) -> dict[str, Any] | None:
        try:
            with closing(self._connect()) as connection:
                cursor = connection.execute(sql, _adapt_sqlite(params))
                row = cursor.fetchone()
                return dict(row) if row is not None else None
        except sqlite3.Error as exc:
            raise DatabaseError("读取本地演示数据库失败。") from exc

    def execute(self, sql: str, params: Sequence[Any] = ()) -> int:
        try:
            with closing(self._connect()) as connection:
                cursor = connection.execute(sql, _adapt_sqlite(params))
                connection.commit()
                return int(cursor.lastrowid or 0)
        except sqlite3.Error as exc:
            raise DatabaseError("写入本地演示数据库失败。") from exc

    def executemany(self, sql: str, seq_params: Iterable[Sequence[Any]]) -> int:
        rows = [_adapt_sqlite(params) for params in seq_params]
        try:
            with closing(self._connect()) as connection:
                cursor = connection.executemany(sql, rows)
                connection.commit()
                return int(cursor.rowcount or 0)
        except sqlite3.Error as exc:
            raise DatabaseError("批量写入本地演示数据库失败。") from exc

    def execute_statements(self, statements: Sequence[tuple[str, Sequence[Any]]]) -> None:
        try:
            with closing(self._connect()) as connection:
                for sql, params in statements:
                    connection.execute(sql, _adapt_sqlite(params))
                connection.commit()
        except sqlite3.Error as exc:
            connection.rollback()
            raise DatabaseError("删除本地演示数据失败。") from exc


class MySQLDatabase:
    dialect = "mysql"

    def __init__(self, config: MySQLConfig):
        self.config = config

    def _connect(self) -> pymysql.connections.Connection:
        kwargs: dict[str, Any] = {
            "host": self.config.host,
            "port": self.config.port,
            "user": self.config.user,
            "password": self.config.password,
            "database": self.config.database,
            "charset": "utf8mb4",
            "cursorclass": DictCursor,
            "autocommit": False,
            "connect_timeout": 10,
            "read_timeout": 30,
            "write_timeout": 30,
        }
        if self.config.ssl:
            kwargs.update(
                {
                    "ssl_ca": self.config.ssl_ca or certifi.where(),
                    "ssl_verify_cert": True,
                    "ssl_verify_identity": True,
                }
            )
        return pymysql.connect(**kwargs)

    @staticmethod
    def _sql(sql: str) -> str:
        return sql.replace("?", "%s")

    @staticmethod
    def _params(params: Sequence[Any]) -> Sequence[Any]:
        return params

    def ensure_schema(self) -> None:
        try:
            connection = self._connect()
        except pymysql.MySQLError as exc:
            raise DatabaseError(
                "连接 MySQL / TiDB 失败。请检查 DB_HOST、DB_PORT、DB_USER、DB_PASSWORD、DB_NAME 与网络，"
                "TiDB Cloud 请确认已开启 SSL 并使用正确的访问地址。"
            ) from exc
        try:
            with connection:
                with connection.cursor() as cursor:
                    for statement in _MYSQL_SCHEMA:
                        cursor.execute(statement)
                connection.commit()
        except pymysql.MySQLError as exc:
            raise DatabaseError(
                "初始化 MySQL / TiDB 数据表失败。请确认数据库账号拥有建表权限，并检查 MySQL 版本。"
            ) from exc

    def fetch_all(self, sql: str, params: Sequence[Any] = ()) -> list[dict[str, Any]]:
        try:
            with closing(self._connect()) as connection:
                with connection.cursor() as cursor:
                    cursor.execute(self._sql(sql), self._params(params))
                    return [dict(row) for row in cursor.fetchall()]
        except pymysql.MySQLError as exc:
            raise DatabaseError("读取 MySQL / TiDB 数据失败，请稍后重试。") from exc

    def fetch_one(self, sql: str, params: Sequence[Any] = ()) -> dict[str, Any] | None:
        try:
            with closing(self._connect()) as connection:
                with connection.cursor() as cursor:
                    cursor.execute(self._sql(sql), self._params(params))
                    row = cursor.fetchone()
                    return dict(row) if row is not None else None
        except pymysql.MySQLError as exc:
            raise DatabaseError("读取 MySQL / TiDB 数据失败，请稍后重试。") from exc

    def execute(self, sql: str, params: Sequence[Any] = ()) -> int:
        try:
            with closing(self._connect()) as connection:
                with connection.cursor() as cursor:
                    cursor.execute(self._sql(sql), self._params(params))
                    lastrowid = int(cursor.lastrowid or 0)
                connection.commit()
                return lastrowid
        except pymysql.MySQLError as exc:
            raise DatabaseError("写入 MySQL / TiDB 数据失败，请稍后重试。") from exc

    def executemany(self, sql: str, seq_params: Iterable[Sequence[Any]]) -> int:
        rows = [self._params(params) for params in seq_params]
        try:
            with closing(self._connect()) as connection:
                with connection.cursor() as cursor:
                    affected = cursor.executemany(self._sql(sql), rows)
                connection.commit()
                return int(affected or 0)
        except pymysql.MySQLError as exc:
            raise DatabaseError("批量写入 MySQL / TiDB 数据失败，请稍后重试。") from exc

    def execute_statements(self, statements: Sequence[tuple[str, Sequence[Any]]]) -> None:
        try:
            with closing(self._connect()) as connection:
                try:
                    with connection.cursor() as cursor:
                        for sql, params in statements:
                            cursor.execute(self._sql(sql), self._params(params))
                    connection.commit()
                except pymysql.MySQLError:
                    connection.rollback()
                    raise
        except pymysql.MySQLError as exc:
            raise DatabaseError("删除 MySQL / TiDB 数据失败，请稍后重试。") from exc


Database = SQLiteDatabase | MySQLDatabase


def build_database(settings: Settings) -> Database:
    if settings.backend == "mysql":
        assert settings.mysql is not None
        return MySQLDatabase(settings.mysql)
    return SQLiteDatabase(settings.sqlite_path)


_WORD_SELECT = """
SELECT w.id, w.word, w.phonetic, w.part_of_speech, w.meaning_zh,
       w.example_en, w.example_zh, w.category, w.difficulty,
       w.created_at, w.updated_at,
       COALESCE(s.attempts, 0) AS attempts,
       COALESCE(s.correct_count, 0) AS correct_count
FROM words w
LEFT JOIN (
    SELECT word_id, COUNT(*) AS attempts, SUM(is_correct) AS correct_count
    FROM study_records
    GROUP BY word_id
) s ON s.word_id = w.id
"""

_RECORD_SELECT = """
SELECT r.id, r.word_id, r.question_type, r.user_answer, r.is_correct, r.answered_at,
       w.word, w.phonetic, w.meaning_zh, w.part_of_speech, w.category, w.difficulty
FROM study_records r
JOIN words w ON w.id = r.word_id
"""

_WORD_FIELDS = (
    "word",
    "phonetic",
    "part_of_speech",
    "meaning_zh",
    "example_en",
    "example_zh",
    "category",
    "difficulty",
)


def _escape_like(value: str) -> str:
    return value.replace("!", "!!").replace("%", "!%").replace("_", "!_")


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _decorate_word(row: Mapping[str, Any]) -> dict[str, Any]:
    item = dict(row)
    attempts = int(item.get("attempts") or 0)
    correct = int(item.get("correct_count") or 0)
    accuracy = round(correct * 100.0 / attempts, 1) if attempts else 0.0
    item["attempts"] = attempts
    item["correct_count"] = correct
    item["accuracy"] = accuracy
    item["mastery"] = mastery_key(attempts, accuracy)
    return item


class Repository:
    """课程系统所需的全部数据操作。"""

    def __init__(self, db: Database, timezone: str = "Asia/Shanghai"):
        self.db = db
        self.timezone = timezone

    # ------------------------------------------------------------------ 初始化
    def ensure_schema(self) -> None:
        self.db.ensure_schema()

    def count_words(self) -> int:
        row = self.db.fetch_one("SELECT COUNT(*) AS total FROM words")
        return int((row or {}).get("total") or 0)

    def seed_if_empty(self, words: Iterable[Mapping[str, Any]]) -> int:
        if self.count_words() > 0:
            return 0
        rows = []
        now = now_local(self.timezone)
        for data in words:
            rows.append(self._word_values(data, now, include_created=True))
        if not rows:
            return 0
        placeholders = ", ".join("?" for _ in range(len(_WORD_FIELDS) + 2))
        columns = ", ".join(_WORD_FIELDS) + ", created_at, updated_at"
        self.db.executemany(f"INSERT INTO words ({columns}) VALUES ({placeholders})", rows)
        return len(rows)

    # ------------------------------------------------------------------ 词库 CRUD
    def list_words(
        self,
        search: str = "",
        category: str | None = None,
        difficulty: str | None = None,
    ) -> list[dict[str, Any]]:
        clauses: list[str] = []
        params: list[Any] = []
        search = (search or "").strip()
        if search:
            pattern = f"%{_escape_like(search)}%"
            clauses.append(
                "(w.word LIKE ? ESCAPE '!' OR w.meaning_zh LIKE ? ESCAPE '!' "
                "OR w.example_en LIKE ? ESCAPE '!' OR w.example_zh LIKE ? ESCAPE '!')"
            )
            params.extend([pattern, pattern, pattern, pattern])
        if category and category not in {"全部", "全部分类"}:
            clauses.append("w.category = ?")
            params.append(category)
        if difficulty and difficulty not in {"全部", "全部难度"}:
            clauses.append("w.difficulty = ?")
            params.append(difficulty)
        sql = _WORD_SELECT
        if clauses:
            sql += " WHERE " + " AND ".join(clauses)
        sql += " ORDER BY LOWER(w.word) ASC, w.id ASC"
        return [_decorate_word(row) for row in self.db.fetch_all(sql, params)]

    def get_word(self, word_id: int) -> dict[str, Any] | None:
        row = self.db.fetch_one("SELECT * FROM words WHERE id = ?", [int(word_id)])
        return dict(row) if row is not None else None

    def get_word_by_text(self, word: str) -> dict[str, Any] | None:
        row = self.db.fetch_one(
            "SELECT * FROM words WHERE LOWER(word) = LOWER(?) LIMIT 1",
            [word.strip()],
        )
        return dict(row) if row is not None else None

    def get_categories(self) -> list[str]:
        rows = self.db.fetch_all(
            "SELECT DISTINCT category FROM words WHERE category <> '' ORDER BY category ASC"
        )
        return [str(row["category"]) for row in rows]

    def create_word(self, data: Mapping[str, Any]) -> int:
        now = now_local(self.timezone)
        values = self._word_values(data, now, include_created=True)
        columns = ", ".join(_WORD_FIELDS) + ", created_at, updated_at"
        placeholders = ", ".join("?" for _ in range(len(_WORD_FIELDS) + 2))
        return self.db.execute(
            f"INSERT INTO words ({columns}) VALUES ({placeholders})", values
        )

    def update_word(self, word_id: int, data: Mapping[str, Any]) -> None:
        now = now_local(self.timezone)
        values = self._word_values(data, now, include_created=False)
        assignments = ", ".join(f"{field} = ?" for field in _WORD_FIELDS)
        self.db.execute(
            f"UPDATE words SET {assignments}, updated_at = ? WHERE id = ?",
            [*values, int(word_id)],
        )

    def delete_word(self, word_id: int) -> None:
        """删除词条及其练习记录（显式删除不依赖数据库是否强制外键级联）。"""

        self.db.execute_statements(
            [
                ("DELETE FROM study_records WHERE word_id = ?", [int(word_id)]),
                ("DELETE FROM words WHERE id = ?", [int(word_id)]),
            ]
        )

    @staticmethod
    def _word_values(
        data: Mapping[str, Any], now: datetime, *, include_created: bool
    ) -> list[Any]:
        values = [
            _clean_text(data.get("word")),
            _clean_text(data.get("phonetic")),
            _clean_text(data.get("part_of_speech")),
            _clean_text(data.get("meaning_zh")),
            _clean_text(data.get("example_en")),
            _clean_text(data.get("example_zh")),
            _clean_text(data.get("category")) or "未分类",
            _clean_text(data.get("difficulty")) or "中等",
        ]
        if include_created:
            return [*values, now, now]
        return [*values, now]

    # ------------------------------------------------------------------ 练习记录
    def create_records(self, records: Iterable[Mapping[str, Any]]) -> int:
        rows: list[list[Any]] = []
        now = now_local(self.timezone)
        for record in records:
            rows.append(
                [
                    int(record["word_id"]),
                    _clean_text(record.get("question_type")),
                    _clean_text(record.get("user_answer"))[:255],
                    1 if record.get("is_correct") else 0,
                    record.get("answered_at") or now,
                ]
            )
        if not rows:
            return 0
        self.db.executemany(
            "INSERT INTO study_records "
            "(word_id, question_type, user_answer, is_correct, answered_at) "
            "VALUES (?, ?, ?, ?, ?)",
            rows,
        )
        return len(rows)

    def list_records(self, limit: int | None = None) -> list[dict[str, Any]]:
        sql = _RECORD_SELECT + " ORDER BY r.answered_at DESC, r.id DESC"
        params: list[Any] = []
        if limit is not None:
            sql += " LIMIT ?"
            params.append(int(limit))
        records = self.db.fetch_all(sql, params)
        for record in records:
            record["is_correct"] = int(record.get("is_correct") or 0)
        return records

    # ------------------------------------------------------------------ 统计
    def get_daily_activity(self, days: int = 7) -> list[dict[str, Any]]:
        days = int(days)
        if days < 1:
            return []
        today = now_local(self.timezone).date()
        start = today - timedelta(days=days - 1)
        threshold = datetime.combine(start, time.min)
        rows = self.db.fetch_all(
            "SELECT DATE(answered_at) AS activity_date, COUNT(*) AS attempts, "
            "COALESCE(SUM(is_correct), 0) AS correct_count "
            "FROM study_records WHERE answered_at >= ? "
            "GROUP BY DATE(answered_at) ORDER BY activity_date ASC",
            [threshold],
        )
        mapped = [
            {
                "day": row["activity_date"],
                "attempts": row["attempts"],
                "correct_count": row["correct_count"],
            }
            for row in rows
        ]
        return fill_daily_series(mapped, days, today)

    def get_active_days(self) -> set[date]:
        rows = self.db.fetch_all(
            "SELECT DISTINCT DATE(answered_at) AS activity_date FROM study_records"
        )
        from .analytics import parse_date

        return {parse_date(row["activity_date"]) for row in rows}

    def get_overview(self, daily_goal: int = 20) -> dict[str, Any]:
        words = self.list_words()
        total_attempts = sum(item["attempts"] for item in words)
        total_correct = sum(item["correct_count"] for item in words)
        learned_words = sum(1 for item in words if item["attempts"] > 0)
        mastery_counts = mastery_distribution(words)
        daily = self.get_daily_activity(days=7)
        today = now_local(self.timezone).date()
        today_activity = daily[-1] if daily else {
            "attempts": 0,
            "correct": 0,
            "accuracy": 0.0,
        }
        daily_goal = max(int(daily_goal), 1)
        return {
            "total_words": len(words),
            "learned_words": learned_words,
            "mastered_words": mastery_counts["mastered"],
            "learning_words": mastery_counts["learning"],
            "new_words": mastery_counts["new"],
            "mastery_counts": mastery_counts,
            "total_attempts": total_attempts,
            "total_correct": total_correct,
            "accuracy": round(total_correct * 100.0 / total_attempts, 1)
            if total_attempts
            else 0.0,
            "today_attempts": int(today_activity["attempts"]),
            "today_correct": int(today_activity["correct"]),
            "today_accuracy": float(today_activity["accuracy"]),
            "streak": calculate_streak(self.get_active_days(), today),
            "daily_goal": daily_goal,
            "daily_progress": min(int(today_activity["attempts"]) / daily_goal, 1.0),
            "daily": daily,
        }


def create_repository(settings: Settings) -> Repository:
    """创建仓储、初始化表结构，并在空词库时写入演示词条。"""

    from .seed_data import SAMPLE_WORDS

    repository = Repository(build_database(settings), timezone=settings.timezone)
    repository.ensure_schema()
    repository.seed_if_empty(SAMPLE_WORDS)
    return repository

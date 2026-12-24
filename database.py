import sqlite3
import threading
import json
import os
from datetime import datetime

DB_PATH = "bot.db"
_local = threading.local()


def get_conn() -> sqlite3.Connection:
    if not hasattr(_local, "conn") or _local.conn is None:
        _local.conn = sqlite3.connect(DB_PATH, check_same_thread=False)
        _local.conn.row_factory = sqlite3.Row
        _local.conn.execute("PRAGMA journal_mode=WAL")
        _local.conn.execute("PRAGMA synchronous=NORMAL")
        _local.conn.execute("PRAGMA cache_size=10000")
        _local.conn.execute("PRAGMA foreign_keys=ON")
    return _local.conn

#🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
#ملف منشور مجاني للجميع ممنوع بيعه 

#  المطور : @oivxm
# القنات الاساسية : https://t.me/anankfg
 #🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
def init_db():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    cur = conn.cursor()

    cur.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        user_id     TEXT PRIMARY KEY,
        first_name  TEXT DEFAULT '',
        last_name   TEXT DEFAULT '',
        username    TEXT DEFAULT '',
        language    TEXT DEFAULT 'ar',
        status      TEXT DEFAULT 'active',
        restrict_until INTEGER DEFAULT 0,
        message_count  INTEGER DEFAULT 0,
        first_seen  TEXT,
        last_seen   TEXT,
        bio         TEXT DEFAULT '',
        chat_type   TEXT DEFAULT 'private',
        notifications INTEGER DEFAULT 1
    );

    CREATE TABLE IF NOT EXISTS groups_table (
        group_id    TEXT PRIMARY KEY,
        title       TEXT DEFAULT '',
        username    TEXT DEFAULT '',
        type        TEXT DEFAULT 'group',
        added_by    TEXT DEFAULT '',
        added_date  TEXT,
        member_count INTEGER DEFAULT 0
    );

    CREATE TABLE IF NOT EXISTS chat_history (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        chat_id     TEXT NOT NULL,
        user_id     TEXT NOT NULL,
        role        TEXT NOT NULL,
        content     TEXT NOT NULL,
        created_at  TEXT DEFAULT (datetime('now'))
    );
    CREATE INDEX IF NOT EXISTS idx_chat_history ON chat_history(chat_id, user_id);

    CREATE TABLE IF NOT EXISTS user_context (
        chat_id     TEXT NOT NULL,
        user_id     TEXT NOT NULL,
        character   TEXT DEFAULT 'default',
        model       TEXT DEFAULT 'deepseek-reasoner',
        PRIMARY KEY (chat_id, user_id)
    );

    CREATE TABLE IF NOT EXISTS sessions (
        user_id TEXT NOT NULL,
        key     TEXT NOT NULL,
        value   TEXT,
        PRIMARY KEY (user_id, key)
    );

    CREATE TABLE IF NOT EXISTS config (
        key     TEXT PRIMARY KEY,
        value   TEXT
    );

    CREATE TABLE IF NOT EXISTS ratings (
        user_id TEXT PRIMARY KEY,
        rating  INTEGER,
        rated_at TEXT DEFAULT (datetime('now'))
    );

    CREATE TABLE IF NOT EXISTS referrals (
        referrer_id TEXT NOT NULL,
        referred_id TEXT NOT NULL,
        created_at  TEXT DEFAULT (datetime('now')),
        PRIMARY KEY (referrer_id, referred_id)
    );

    CREATE TABLE IF NOT EXISTS characters (
        id          TEXT PRIMARY KEY,
        name        TEXT NOT NULL,
        system_prompt TEXT DEFAULT '',
        paid        INTEGER DEFAULT 0,
        price       INTEGER DEFAULT 0,
        description TEXT DEFAULT '',
        button_color TEXT DEFAULT 'default',
        enabled     INTEGER DEFAULT 1,
        apis        TEXT DEFAULT '[]'
    );

    CREATE TABLE IF NOT EXISTS apis (
        url TEXT PRIMARY KEY
    );

    CREATE TABLE IF NOT EXISTS force_channels (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        identifier  TEXT NOT NULL,
        title       TEXT DEFAULT '',
        invite_link TEXT DEFAULT '',
        type        TEXT DEFAULT 'public'
    );

    CREATE TABLE IF NOT EXISTS purchases (
        user_id      TEXT NOT NULL,
        character_id TEXT NOT NULL,
        purchased_at TEXT DEFAULT (datetime('now')),
        PRIMARY KEY (user_id, character_id)
    );

    CREATE TABLE IF NOT EXISTS vip (
        user_id    TEXT PRIMARY KEY,
        granted_at INTEGER,
        expires    INTEGER DEFAULT 0,
        duration   INTEGER DEFAULT 0
    );

    CREATE TABLE IF NOT EXISTS button_customization (
        key  TEXT PRIMARY KEY,
        data TEXT
    );

    CREATE TABLE IF NOT EXISTS daily_stats (
        date     TEXT PRIMARY KEY,
        messages INTEGER DEFAULT 0,
        new_users INTEGER DEFAULT 0
    );

    CREATE TABLE IF NOT EXISTS action_logs (
        id         INTEGER PRIMARY KEY AUTOINCREMENT,
        type       TEXT,
        details    TEXT,
        created_at TEXT DEFAULT (datetime('now'))
    );

    CREATE TABLE IF NOT EXISTS force_channel_stats (
        channel_id TEXT NOT NULL,
        user_id    TEXT NOT NULL,
        PRIMARY KEY (channel_id, user_id)
    );

    CREATE TABLE IF NOT EXISTS broadcast_stop (
        id INTEGER PRIMARY KEY DEFAULT 1,
        stopped INTEGER DEFAULT 0
    );
    INSERT OR IGNORE INTO broadcast_stop(id, stopped) VALUES(1, 0);
    """)

    conn.commit()
    conn.close()


def execute(sql: str, params=(), fetchone=False, fetchall=False, commit=False):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(sql, params)
    if commit:
        conn.commit()
    if fetchone:
        return cur.fetchone()
    if fetchall:
        return cur.fetchall()
    return cur


def executemany(sql: str, data, commit=True):
    conn = get_conn()
    cur = conn.cursor()
    cur.executemany(sql, data)
    if commit:
        conn.commit()


def j_load(val, default=None):
    if val is None:
        return default
    try:
        return json.loads(val)
    except Exception:
        return default
#🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
#ملف منشور مجاني للجميع ممنوع بيعه 

#  المطور : @oivxm
# القنات الاساسية : https://t.me/anankfg
 #🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️

def j_dump(val) -> str:
    return json.dumps(val, ensure_ascii=False)

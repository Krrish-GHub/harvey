"""SQLite Database Management for Harvey Local Multi-Product Sales Agent.

Handles thread-safe initialization, schema migrations, and helper queries.
"""

from __future__ import annotations

import json
import os
import shutil
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DB_DIR = Path(__file__).resolve().parent.parent / "data"
_BUNDLED_DB = DB_DIR / "harvey.db"
if os.getenv("VERCEL") and not os.getenv("HARVEY_DB_PATH"):
    DB_PATH = "/tmp/harvey.db"
    if not os.path.exists(DB_PATH) and _BUNDLED_DB.exists():
        shutil.copy2(str(_BUNDLED_DB), DB_PATH)
else:
    DB_PATH = os.getenv("HARVEY_DB_PATH", str(_BUNDLED_DB))
_lock = threading.RLock()

SCHEMA = """
CREATE TABLE IF NOT EXISTS companies (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    domain TEXT,
    industry TEXT,
    description TEXT,
    value_proposition TEXT,
    raw_context TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS products (
    id TEXT PRIMARY KEY,
    company_id TEXT NOT NULL,
    name TEXT NOT NULL,
    slug TEXT NOT NULL,
    category TEXT NOT NULL,
    tier TEXT,
    pricing_model TEXT,
    description TEXT NOT NULL,
    value_props TEXT NOT NULL DEFAULT '[]',
    benefits TEXT NOT NULL DEFAULT '[]',
    competitor_alternatives TEXT NOT NULL DEFAULT '[]',
    target_icp TEXT NOT NULL DEFAULT '{}',
    buying_signals TEXT NOT NULL DEFAULT '[]',
    problem_templates TEXT NOT NULL DEFAULT '[]',
    email_templates TEXT NOT NULL DEFAULT '{}',
    active INTEGER DEFAULT 1,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY(company_id) REFERENCES companies(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS prospects (
    id TEXT PRIMARY KEY,
    company_id TEXT NOT NULL,
    matched_product_id TEXT,
    company_name TEXT NOT NULL,
    domain TEXT NOT NULL,
    industry TEXT,
    employee_count TEXT,
    location TEXT,
    revenue_range TEXT,
    contact_name TEXT,
    contact_title TEXT,
    contact_email TEXT,
    raw_data TEXT DEFAULT '{}',
    buying_signals TEXT DEFAULT '[]',
    problem_statement TEXT DEFAULT '',
    score REAL DEFAULT 0,
    score_breakdown TEXT DEFAULT '{}',
    priority_tier TEXT DEFAULT 'UNSCORED',
    status TEXT DEFAULT 'new',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY(company_id) REFERENCES companies(id) ON DELETE CASCADE,
    FOREIGN KEY(matched_product_id) REFERENCES products(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS outreach_drafts (
    id TEXT PRIMARY KEY,
    prospect_id TEXT NOT NULL,
    product_id TEXT NOT NULL,
    sequence_step INTEGER DEFAULT 1,
    subject TEXT NOT NULL,
    body TEXT NOT NULL,
    facts_cited TEXT DEFAULT '[]',
    offer_made TEXT DEFAULT '',
    word_count INTEGER DEFAULT 0,
    status TEXT DEFAULT 'draft',
    created_at TEXT NOT NULL,
    FOREIGN KEY(prospect_id) REFERENCES prospects(id) ON DELETE CASCADE,
    FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS conversations (
    id TEXT PRIMARY KEY,
    prospect_id TEXT,
    product_id TEXT,
    contact_name TEXT,
    contact_email TEXT,
    incoming_message TEXT NOT NULL,
    classified_intent TEXT,
    sentiment TEXT,
    extracted_objection TEXT,
    suggested_action TEXT,
    draft_reply TEXT,
    status TEXT DEFAULT 'new',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS task_queue (
    id TEXT PRIMARY KEY,
    task_type TEXT NOT NULL,
    payload TEXT NOT NULL,
    status TEXT DEFAULT 'queued',
    error_message TEXT,
    created_at TEXT NOT NULL,
    completed_at TEXT
);

CREATE TABLE IF NOT EXISTS inference_logs (
    id TEXT PRIMARY KEY,
    workflow_type TEXT NOT NULL,
    model TEXT NOT NULL,
    prompt_tokens INTEGER DEFAULT 0,
    completion_tokens INTEGER DEFAULT 0,
    duration_ms REAL DEFAULT 0,
    success INTEGER DEFAULT 1,
    error_message TEXT,
    created_at TEXT NOT NULL
);
"""


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def get_connection() -> sqlite3.Connection:
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db() -> None:
    with _lock:
        conn = get_connection()
        try:
            conn.executescript(SCHEMA)
            conn.commit()
        finally:
            conn.close()


def query(sql: str, args: tuple = (), one: bool = False) -> Any:
    with _lock:
        conn = get_connection()
        try:
            cur = conn.execute(sql, args)
            rows = [dict(r) for r in cur.fetchall()]
            if one:
                return rows[0] if rows else None
            return rows
        finally:
            conn.close()


def execute(sql: str, args: tuple = ()) -> int | None:
    with _lock:
        conn = get_connection()
        try:
            cur = conn.execute(sql, args)
            conn.commit()
            return cur.lastrowid
        finally:
            conn.close()


def log_inference(
    workflow_type: str,
    model: str,
    prompt_tokens: int,
    completion_tokens: int,
    duration_ms: float,
    success: bool = True,
    error_message: str | None = None,
) -> None:
    import uuid
    log_id = str(uuid.uuid4())
    execute(
        "INSERT INTO inference_logs (id, workflow_type, model, prompt_tokens, completion_tokens, duration_ms, success, error_message, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (log_id, workflow_type, model, prompt_tokens, completion_tokens, duration_ms, 1 if success else 0, error_message, now_iso()),
    )

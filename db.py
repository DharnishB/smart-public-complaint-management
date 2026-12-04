"""
Database layer: SQLite file stored at instance/complaints.db.
On first run it creates the tables and loads the 500 sample complaints from data/.
"""
import csv
import os
import sqlite3
from datetime import timedelta

from flask import g
from werkzeug.security import generate_password_hash

import ai

BASE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE, "instance", "complaints.db")
CSV_PATH = os.path.join(BASE, "data", "complaints_synthetic_500.csv")

SCHEMA = """
CREATE TABLE users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT NOT NULL,
    email         TEXT NOT NULL UNIQUE,
    phone         TEXT UNIQUE,
    password_hash TEXT NOT NULL,
    role          TEXT NOT NULL CHECK (role IN ('citizen', 'admin')),
    created_at    TEXT NOT NULL
);

CREATE TABLE complaints (
    id            TEXT PRIMARY KEY,          -- e.g. PG-2026-0412
    user_id       INTEGER REFERENCES users(id),
    text          TEXT NOT NULL,
    lang          TEXT NOT NULL,
    category      TEXT NOT NULL,
    department    TEXT NOT NULL,
    urgency       TEXT NOT NULL,             -- High / Medium / Low
    score         INTEGER NOT NULL,          -- 0-100 danger score
    area          TEXT NOT NULL,
    zone          TEXT NOT NULL,
    lat           REAL NOT NULL,
    lon           REAL NOT NULL,
    near_place    TEXT NOT NULL,
    status        TEXT NOT NULL,
    submitted_at  TEXT NOT NULL,
    resolved_at   TEXT,
    dup_group     TEXT,                      -- e.g. DG-04 when duplicates were merged
    report_count  INTEGER NOT NULL DEFAULT 1,
    input_mode    TEXT NOT NULL,             -- Text / Voice / Photo
    photo         TEXT,
    street        TEXT,                      -- street / landmark typed by the citizen
    location_src  TEXT NOT NULL DEFAULT 'Area',  -- 'GPS' when the citizen pinned the exact spot
    gps_accuracy  REAL,                      -- metres, from the phone/browser
    photo_check   TEXT,                      -- relevant / irrelevant / not_checked
    photo_note    TEXT,                      -- what the photo AI saw, or why it was rejected
    voice_id      TEXT                       -- ElevenLabs transcription_id of a voice complaint
);

CREATE TABLE status_history (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    complaint_id  TEXT NOT NULL REFERENCES complaints(id),
    status        TEXT NOT NULL,
    changed_at    TEXT NOT NULL,
    changed_by    TEXT NOT NULL
);

CREATE INDEX idx_status ON complaints(status);
CREATE INDEX idx_user ON complaints(user_id);
CREATE INDEX idx_group ON complaints(dup_group);
"""


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def get_db():
    if "db" not in g:
        g.db = connect()
    return g.db


def close_db(_exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


NEW_COLUMNS = {  # added after the first version; older databases get them automatically
    "street": "TEXT", "location_src": "TEXT NOT NULL DEFAULT 'Area'", "gps_accuracy": "REAL",
    "photo_check": "TEXT", "photo_note": "TEXT", "voice_id": "TEXT",
}


def migrate(conn):
    have = {r[1] for r in conn.execute("PRAGMA table_info(complaints)")}
    for col, typ in NEW_COLUMNS.items():
        if col not in have:
            conn.execute(f"ALTER TABLE complaints ADD COLUMN {col} {typ}")
    conn.commit()


def ensure_db():
    """Create and fill the database the first time the app starts; upgrade an older one."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    if os.path.exists(DB_PATH):
        conn = connect()
        migrate(conn)
        conn.close()
        return False
    conn = connect()
    conn.executescript(SCHEMA)
    seed(conn)
    conn.commit()
    conn.close()
    return True


def seed(conn):
    now = ai.now_str()
    users = [
        ("Ward Officer (Admin)", "admin@ccmc.local", "9000000001", "admin123", "admin"),
        ("Demo Citizen", "citizen@demo.local", "9000000002", "citizen123", "citizen"),
    ]
    for name, email, phone, pw, role in users:
        conn.execute(
            "INSERT INTO users (name, email, phone, password_hash, role, created_at) VALUES (?,?,?,?,?,?)",
            (name, email, phone, generate_password_hash(pw), role, now),
        )

    with open(CSV_PATH, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            conn.execute(
                """INSERT INTO complaints (id, user_id, text, lang, category, department, urgency, score,
                   area, zone, lat, lon, near_place, status, submitted_at, resolved_at, dup_group,
                   report_count, input_mode) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (r["complaint_id"], None, r["complaint_text"], r["language"], r["category"],
                 r["department"], r["urgency"], int(r["urgency_score"]), r["area"], r["zone"],
                 float(r["latitude"]), float(r["longitude"]), r["near_sensitive_place"], r["status"],
                 r["submitted_at"], r["resolved_at"] or None, r["duplicate_group"] or None,
                 int(r["report_count"]), r["input_mode"]),
            )
            # Build a believable status history for the sample data
            reached = ai.STEPS.index(r["status"])
            start = ai.parse_time(r["submitted_at"])
            end = ai.parse_time(r["resolved_at"]) if r["resolved_at"] else start + timedelta(hours=reached * 3)
            for i in range(reached + 1):
                t = start + (end - start) * (i / max(reached, 1))
                conn.execute(
                    "INSERT INTO status_history (complaint_id, status, changed_at, changed_by) VALUES (?,?,?,?)",
                    (r["complaint_id"], ai.STEPS[i], t.strftime(ai.TIME_FMT), "citizen" if i == 0 else "official"),
                )

"""
Create a new official (admin) account, or reset an admin's password.

Usage:  python create_admin.py
Admins cannot sign up from the website; only someone with access to this PC can add them.
"""
import getpass
import sqlite3

from werkzeug.security import generate_password_hash

import ai
import db

db.ensure_db()
name = input("Official's name: ").strip()
email = input("Email: ").strip().lower()
pw = getpass.getpass("Password (min 6 characters): ")
if not name or "@" not in email or len(pw) < 6:
    raise SystemExit("Name, a valid email and a 6+ character password are required.")

conn = sqlite3.connect(db.DB_PATH)
existing = conn.execute("SELECT id, role FROM users WHERE email = ?", (email,)).fetchone()
if existing and existing[1] != "admin":
    raise SystemExit("That email belongs to a citizen account. Use a different email.")
if existing:
    conn.execute("UPDATE users SET name = ?, password_hash = ? WHERE id = ?", (name, generate_password_hash(pw), existing[0]))
    print("Admin password updated.")
else:
    conn.execute("INSERT INTO users (name, email, password_hash, role, created_at) VALUES (?,?,?,?,?)",
                 (name, email, generate_password_hash(pw), "admin", ai.now_str()))
    print("Admin account created.")
conn.commit()
conn.close()

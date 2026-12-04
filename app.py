"""
Smart Public Complaint Management - Team N-SG-12
Flask backend: pages for the two portals + JSON API used by the frontend.

Run:  python app.py            (this PC only:  http://127.0.0.1:5000)
      python app.py --lan      (also reachable from phones on the same Wi-Fi)
"""
import os
import random
import secrets
import sys
import uuid
from collections import Counter
from datetime import datetime
from functools import wraps

from flask import (Flask, abort, jsonify, redirect, render_template, request,
                   send_from_directory, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

import ai
import db
import i18n
import photo_ai
import speech_ai

BASE = os.path.dirname(os.path.abspath(__file__))
photo_ai.load_env(os.path.join(BASE, ".env"))
UPLOADS = os.path.join(BASE, "uploads")
ALLOWED_PHOTO = {"jpg", "jpeg", "png", "webp", "gif"}


def load_secret_key():
    """Use SECRET_KEY from the environment, or create one and keep it in instance/."""
    if os.environ.get("SECRET_KEY"):
        return os.environ["SECRET_KEY"]
    path = os.path.join(BASE, "instance", "secret_key.txt")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if not os.path.exists(path):
        with open(path, "w") as f:
            f.write(secrets.token_hex(32))
    with open(path) as f:
        return f.read().strip()


app = Flask(__name__)
app.config.update(
    SECRET_KEY=load_secret_key(),
    MAX_CONTENT_LENGTH=5 * 1024 * 1024,      # photos up to 5 MB
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
)
app.teardown_appcontext(db.close_db)
if db.ensure_db():
    print("Database created at instance/complaints.db with 500 sample complaints.")
print(f"Photo AI: {photo_ai.provider() or 'OFF (add GEMINI_API_KEY, GROQ_API_KEY or OPENROUTER_API_KEY to .env)'}")
print(f"Speech to text: {'ElevenLabs (' + speech_ai.model() + ')' if speech_ai.enabled() else 'browser only (add ELEVENLABS_API_KEY to .env)'}")


# ---------------------------------------------------------------- language
def get_lang():
    """en / ta / hi, from the "lang" cookie set by the language buttons."""
    return i18n.pick(request.cookies.get("lang", "en"))


def t(key, **values):
    return i18n.text(key, get_lang(), **values)


@app.context_processor
def inject_language():
    lang = get_lang()
    return {"t": t, "lang": lang, "lang_labels": i18n.LANG_LABELS, "i18n_js": i18n.table(lang)}


# ---------------------------------------------------------------- helpers
def current_user():
    uid = session.get("user_id")
    if not uid:
        return None
    return db.get_db().execute("SELECT id, name, email, role FROM users WHERE id = ?", (uid,)).fetchone()


def login_required(role):
    """Protect a page or API route. Pages redirect to the right login; APIs return 401/403."""
    def deco(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            user = current_user()
            is_api = request.path.startswith("/api/")
            if user is None:
                if is_api:
                    return jsonify(error=t("err_login_again")), 401
                return redirect(url_for(f"{role}_login") if role != "any" else url_for("index"))
            if role != "any" and user["role"] != role:
                if is_api:
                    return jsonify(error=t("err_not_allowed")), 403
                return redirect(url_for(f"{user['role']}_home"))
            return view(*args, **kwargs)
        return wrapped
    return deco


def complaint_json(row, now=None, include_user=False):
    d = {k: row[k] for k in row.keys() if k != "user_id" or include_user}
    d["effective_score"] = ai.effective_score(row, now)
    d["priority"] = ai.band(d["effective_score"])
    d["wait_bonus"] = ai.wait_bonus(row, now)
    due = ai.parse_time(row["submitted_at"]).timestamp() + ai.SLA_HOURS[row["urgency"]] * 3600
    d["hours_left"] = round((due - (now or datetime.now()).timestamp()) / 3600)
    d["photo_url"] = url_for("photo", name=row["photo"]) if row["photo"] else None
    d["map_url"] = f"https://www.google.com/maps?q={row['lat']},{row['lon']}"
    return d


def next_complaint_id(conn):
    n = conn.execute("SELECT MAX(CAST(SUBSTR(id, 9) AS INTEGER)) FROM complaints").fetchone()[0] or 0
    return f"PG-{datetime.now().year}-{n + 1:04d}"


def next_group_id(conn):
    n = conn.execute("SELECT MAX(CAST(SUBSTR(dup_group, 4) AS INTEGER)) FROM complaints").fetchone()[0] or 0
    return f"DG-{n + 1:02d}"


def open_rows(conn):
    return conn.execute("SELECT * FROM complaints WHERE status NOT IN ('Resolved', 'Invalid')").fetchall()


def read_gps(src):
    """Optional GPS pin from the form/JSON. Returns (lat, lon, accuracy) or None."""
    try:
        lat, lon = float(src.get("lat")), float(src.get("lon"))
    except (TypeError, ValueError):
        return None
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        return None
    try:
        acc = round(float(src.get("accuracy")), 1)
    except (TypeError, ValueError):
        acc = None
    return lat, lon, acc


def build_verdict(conn, text, area, place, gps=None):
    a = ai.analyse(text, place)
    dup = ai.find_duplicate(open_rows(conn), a, area, text, gps)
    reports = (dup["report_count"] + 1) if dup else 1
    rb = ai.report_bonus(reports)
    total = min(100, a["text_score"] + a["place_bonus"] + rb)
    level = ai.band(total)
    return a, dup, {
        **a,
        "report_bonus": rb,
        "total": total,
        "priority": level,
        "sla_hours": ai.SLA_HOURS[level],
        "action": ai.ACTION[level],
        "duplicate": {"id": dup["id"], "text": dup["text"], "count": dup["report_count"]} if dup else None,
    }


# ---------------------------------------------------------------- pages
@app.route("/")
def index():
    return render_template("index.html", user=current_user())


def do_login(role):
    error = None
    if request.method == "POST":
        ident = request.form.get("identifier", "").strip().lower()
        pw = request.form.get("password", "")
        user = db.get_db().execute(
            "SELECT * FROM users WHERE (LOWER(email) = ? OR phone = ?) AND role = ?", (ident, ident, role)
        ).fetchone()
        if user and check_password_hash(user["password_hash"], pw):
            session.clear()
            session["user_id"] = user["id"]
            return redirect(url_for(f"{role}_home"))
        error = t("err_login")
    return render_template("login.html", role=role, error=error)


@app.route("/citizen/login", methods=["GET", "POST"])
def citizen_login():
    return do_login("citizen")


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    return do_login("admin")


@app.route("/citizen/register", methods=["GET", "POST"])
def citizen_register():
    error, form = None, request.form
    if request.method == "POST":
        name = form.get("name", "").strip()
        email = form.get("email", "").strip().lower()
        phone = form.get("phone", "").strip()
        pw, pw2 = form.get("password", ""), form.get("password2", "")
        conn = db.get_db()
        if not name or not email or "@" not in email:
            error = t("err_name_email")
        elif phone and (not phone.isdigit() or len(phone) != 10):
            error = t("err_phone")
        elif len(pw) < 6:
            error = t("err_pw_len")
        elif pw != pw2:
            error = t("err_pw_match")
        elif conn.execute("SELECT 1 FROM users WHERE email = ? OR (phone = ? AND ? != '')", (email, phone, phone)).fetchone():
            error = t("err_exists")
        else:
            cur = conn.execute(
                "INSERT INTO users (name, email, phone, password_hash, role, created_at) VALUES (?,?,?,?,?,?)",
                (name, email, phone or None, generate_password_hash(pw), "citizen", ai.now_str()),
            )
            conn.commit()
            session.clear()
            session["user_id"] = cur.lastrowid
            return redirect(url_for("citizen_home"))
    return render_template("register.html", error=error, form=form)


@app.route("/logout")
def logout():
    role = (current_user() or {"role": "citizen"})["role"]
    session.clear()
    return redirect(url_for(f"{role}_login"))


@app.route("/citizen")
@login_required("citizen")
def citizen_home():
    return render_template("citizen.html", user=current_user(), areas=ai.AREAS, stt=speech_ai.enabled())


@app.route("/admin")
@login_required("admin")
def admin_home():
    return render_template("admin.html", user=current_user(), zones=sorted({z for z, _, _ in ai.AREAS.values()}),
                           categories=list(ai.DEPT), areas=ai.AREAS)


@app.route("/uploads/<path:name>")
@login_required("any")
def photo(name):
    return send_from_directory(UPLOADS, name)


# ---------------------------------------------------------------- citizen API
@app.post("/api/analyse")
@login_required("citizen")
def api_analyse():
    body = request.get_json(silent=True) or {}
    text = (body.get("text") or "").strip()
    if not text:
        return jsonify(error="No text."), 400
    gps = read_gps(body)
    _, _, verdict = build_verdict(db.get_db(), text, body.get("area", ""), body.get("place", "None"), gps)
    if gps:
        near, dist = ai.nearest_area(gps[0], gps[1])
        verdict["nearest_area"] = {"area": near, "zone": ai.AREAS[near][0], "km": round(dist / 1000, 1)}
    return jsonify(verdict)


def save_photo(file):
    """Store an uploaded photo; returns (filename, error)."""
    if not file or not file.filename:
        return None, None
    ext = file.filename.rsplit(".", 1)[-1].lower()
    if ext not in ALLOWED_PHOTO:
        return None, t("err_photo_type")
    name = f"{uuid.uuid4().hex}.{ext}"
    file.save(os.path.join(UPLOADS, name))
    return name, None


@app.post("/api/complaints")
@login_required("citizen")
def api_create_complaint():
    f = request.form
    text = (f.get("text") or "").strip()
    area = f.get("area", "")
    street = (f.get("street") or "").strip()[:150]
    place = f.get("place", "None")
    mode = f.get("mode", "Text") if f.get("mode") in ("Text", "Voice", "Photo") else "Text"
    gps = read_gps(f)
    voice_id = (f.get("voice_id") or "").strip()[:100] or None
    if len(text) < 5:
        return jsonify(error=t("err_text")), 400
    if area not in ai.AREAS:
        return jsonify(error=t("err_area")), 400
    if len(street) < 3:
        return jsonify(error=t("err_street")), 400
    if place not in ai.PLACE_BONUS:
        place = "None"

    photo_name, err = save_photo(request.files.get("photo"))
    if err:
        return jsonify(error=err), 400
    if photo_name and mode == "Text":
        mode = "Photo"

    conn = db.get_db()
    a = ai.analyse(text, place)
    cid, now = next_complaint_id(conn), ai.now_str()
    zone = ai.AREAS[area][0]
    if gps:
        lat, lon, acc, src = gps[0], gps[1], gps[2], "GPS"
    else:  # no pin: place it near the area centre (approximate)
        lat = ai.AREAS[area][1] + random.uniform(-0.006, 0.006)
        lon = ai.AREAS[area][2] + random.uniform(-0.006, 0.006)
        acc, src = None, "Area"

    # 1. Photo check first: a photo that does not show the problem sends the complaint back
    check = photo_ai.check_photo(os.path.join(UPLOADS, photo_name), text, a["category"]) if photo_name else None
    if check and check["result"] == "irrelevant":
        score = min(100, a["text_score"] + a["place_bonus"])
        conn.execute(
            """INSERT INTO complaints (id, user_id, text, lang, category, department, urgency, score, area, zone,
               lat, lon, near_place, status, submitted_at, report_count, input_mode, photo, street,
               location_src, gps_accuracy, photo_check, photo_note, voice_id)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (cid, session["user_id"], text, a["lang"], a["category"], a["department"], ai.band(score), score,
             area, zone, round(lat, 6), round(lon, 6), place, "Invalid", now, 1, mode, photo_name, street,
             src, acc, check["result"], check["note"], voice_id))
        conn.execute("INSERT INTO status_history (complaint_id, status, changed_at, changed_by) VALUES (?,?,?,?)",
                     (cid, "Invalid", now, "photo AI"))
        conn.commit()
        return jsonify(id=cid, status="Invalid", reason=check["note"]), 201

    # 2. Duplicate check: merge into an open ticket about the same problem nearby
    dup = ai.find_duplicate(open_rows(conn), a, area, text, gps)
    status, group, count = "Submitted", None, 1
    if dup:
        group = dup["dup_group"] or next_group_id(conn)
        count = dup["report_count"] + 1
        status = dup["status"]
        if not gps:
            lat, lon = dup["lat"], dup["lon"]
        members = conn.execute("SELECT * FROM complaints WHERE id = ? OR (dup_group IS NOT NULL AND dup_group = ?)",
                               (dup["id"], group)).fetchall()
        for m in members:
            new_score = min(100, m["score"] + 1)
            conn.execute("UPDATE complaints SET dup_group = ?, report_count = ?, score = ?, urgency = ? WHERE id = ?",
                         (group, count, new_score, ai.band(new_score), m["id"]))

    score = min(100, a["text_score"] + a["place_bonus"] + ai.report_bonus(count))
    conn.execute(
        """INSERT INTO complaints (id, user_id, text, lang, category, department, urgency, score, area, zone,
           lat, lon, near_place, status, submitted_at, dup_group, report_count, input_mode, photo, street,
           location_src, gps_accuracy, photo_check, photo_note, voice_id)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (cid, session["user_id"], text, a["lang"], a["category"], a["department"], ai.band(score), score,
         area, zone, round(lat, 6), round(lon, 6), place, status, now, group, count, mode, photo_name, street,
         src, acc, check["result"] if check else None, check["note"] if check else None, voice_id),
    )
    conn.execute("INSERT INTO status_history (complaint_id, status, changed_at, changed_by) VALUES (?,?,?,?)",
                 (cid, "Submitted", now, "citizen"))
    conn.commit()
    return jsonify(id=cid, status=status, priority=ai.band(score), score=score, department=a["department"],
                   merged_with=dup["id"] if dup else None, report_count=count,
                   photo_check=check["result"] if check else None, photo_note=check["note"] if check else None), 201


@app.post("/api/complaints/<cid>/resubmit")
@login_required("citizen")
def api_resubmit(cid):
    """A complaint returned as Invalid: attach a new photo (checked again) or remove the photo."""
    conn = db.get_db()
    row = conn.execute("SELECT * FROM complaints WHERE id = ? AND user_id = ?", (cid, session["user_id"])).fetchone()
    if not row:
        return jsonify(error=t("err_not_found")), 404
    if row["status"] != "Invalid":
        return jsonify(error=t("err_resub_only")), 400
    photo_name, err = save_photo(request.files.get("photo"))
    if err:
        return jsonify(error=err), 400
    if not photo_name and request.form.get("remove_photo") != "1":
        return jsonify(error=t("err_resub_need")), 400
    now = ai.now_str()
    if photo_name:
        check = photo_ai.check_photo(os.path.join(UPLOADS, photo_name), row["text"], row["category"])
        if check["result"] == "irrelevant":
            conn.execute("UPDATE complaints SET photo = ?, photo_check = ?, photo_note = ? WHERE id = ?",
                         (photo_name, check["result"], check["note"], cid))
            conn.commit()
            return jsonify(id=cid, status="Invalid", reason=check["note"])
        conn.execute("UPDATE complaints SET photo = ?, photo_check = ?, photo_note = ?, input_mode = 'Photo' WHERE id = ?",
                     (photo_name, check["result"], check["note"], cid))
    else:
        conn.execute("UPDATE complaints SET photo = NULL, photo_check = NULL, photo_note = NULL, "
                     "input_mode = CASE WHEN input_mode = 'Photo' THEN 'Text' ELSE input_mode END WHERE id = ?", (cid,))
    # back into the queue with a fresh deadline
    conn.execute("UPDATE complaints SET status = 'Submitted', submitted_at = ? WHERE id = ?", (now, cid))
    conn.execute("INSERT INTO status_history (complaint_id, status, changed_at, changed_by) VALUES (?,?,?,?)",
                 (cid, "Submitted", now, "citizen (resubmitted)"))
    conn.commit()
    return jsonify(id=cid, status="Submitted")


@app.post("/api/transcribe")
@login_required("citizen")
def api_transcribe():
    """Voice complaint: the browser sends the recording, ElevenLabs turns it into text."""
    audio = request.files.get("audio")
    if not audio:
        return jsonify(error=t("err_no_rec")), 400
    try:
        result = speech_ai.transcribe(audio.read(), audio.filename or "voice.webm",
                                      audio.mimetype or "audio/webm", request.form.get("lang", "auto"))
    except speech_ai.SpeechError as e:
        return jsonify(error=i18n.from_english(str(e), get_lang())), 502
    return jsonify(result)


@app.get("/api/my-complaints")
@login_required("citizen")
def api_my_complaints():
    rows = db.get_db().execute("SELECT * FROM complaints WHERE user_id = ? ORDER BY submitted_at DESC",
                               (session["user_id"],)).fetchall()
    return jsonify([complaint_json(r) for r in rows])


@app.get("/api/complaints/<cid>")
@login_required("any")
def api_get_complaint(cid):
    conn = db.get_db()
    row = conn.execute("SELECT * FROM complaints WHERE id = ?", (cid.upper(),)).fetchone()
    if not row:
        return jsonify(error=t("err_not_found")), 404
    hist = conn.execute("SELECT status, changed_at FROM status_history WHERE complaint_id = ? ORDER BY id",
                        (row["id"],)).fetchall()
    return jsonify(complaint=complaint_json(row), history=[dict(h) for h in hist])


# ---------------------------------------------------------------- admin API
@app.get("/api/admin/complaints")
@login_required("admin")
def api_admin_complaints():
    q = request.args.get("q", "").strip().lower()
    cat, prio, zone = request.args.get("category", ""), request.args.get("priority", ""), request.args.get("zone", "")
    area = request.args.get("area", "")
    status = request.args.get("status", "open")
    limit = min(int(request.args.get("limit", 20)), 500)
    now = datetime.now()

    rows = db.get_db().execute("SELECT * FROM complaints").fetchall()
    items = []
    for r in rows:
        if status == "open" and r["status"] in ai.CLOSED:
            continue
        if status not in ("open", "all") and r["status"] != status:
            continue
        if cat and r["category"] != cat or zone and r["zone"] != zone or area and r["area"] != area:
            continue
        if q and not any(q in (v or "").lower() for v in (r["text"], r["id"], r["street"], r["area"])):
            continue
        d = complaint_json(r, now)
        if prio and d["priority"] != prio:
            continue
        items.append(d)

    items.sort(key=lambda d: (-d["effective_score"], d["submitted_at"]))
    seen, tickets = set(), []
    for d in items:  # one row per ticket: merged duplicates show once
        key = d["dup_group"] or d["id"]
        if key not in seen:
            seen.add(key)
            tickets.append(d)
    return jsonify(total=len(tickets), items=tickets[:limit])


@app.post("/api/admin/complaints/<cid>/advance")
@login_required("admin")
def api_advance(cid):
    conn = db.get_db()
    row = conn.execute("SELECT * FROM complaints WHERE id = ?", (cid,)).fetchone()
    if not row:
        return jsonify(error="Not found."), 404
    if row["status"] in ai.CLOSED:
        return jsonify(error=f"This complaint is {row['status'].lower()}."), 400
    nxt = ai.STEPS[ai.STEPS.index(row["status"]) + 1]
    now = ai.now_str()
    members = conn.execute("SELECT id FROM complaints WHERE id = ? OR (dup_group IS NOT NULL AND dup_group = ?)",
                           (cid, row["dup_group"])).fetchall()
    for m in members:  # the whole merged ticket moves together
        conn.execute("UPDATE complaints SET status = ?, resolved_at = ? WHERE id = ?",
                     (nxt, now if nxt == "Resolved" else None, m["id"]))
        conn.execute("INSERT INTO status_history (complaint_id, status, changed_at, changed_by) VALUES (?,?,?,?)",
                     (m["id"], nxt, now, current_user()["name"]))
    conn.commit()
    return jsonify(id=cid, status=nxt, updated=len(members))


@app.get("/api/admin/transcript/<cid>")
@login_required("admin")
def api_admin_transcript(cid):
    """Fetch the original ElevenLabs transcript of a voice complaint (Get transcript API)."""
    row = db.get_db().execute("SELECT voice_id FROM complaints WHERE id = ?", (cid,)).fetchone()
    if not row or not row["voice_id"]:
        return jsonify(error="This complaint has no ElevenLabs transcript."), 404
    try:
        return jsonify(speech_ai.get_transcript(row["voice_id"]))
    except speech_ai.SpeechError as e:
        return jsonify(error=str(e)), 502


@app.get("/api/admin/stats")
@login_required("admin")
def api_stats():
    now = datetime.now()
    every = db.get_db().execute("SELECT * FROM complaints").fetchall()
    rows = [r for r in every if r["status"] != "Invalid"]          # returned complaints are not counted
    open_ = [r for r in rows if r["status"] != "Resolved"]
    tickets = {r["dup_group"] or r["id"]: r for r in sorted(open_, key=lambda r: ai.effective_score(r, now))}
    fix = {}
    for level in ("High", "Medium", "Low"):
        done = [r for r in rows if r["status"] == "Resolved" and r["resolved_at"] and r["urgency"] == level]
        hours = [(ai.parse_time(r["resolved_at"]) - ai.parse_time(r["submitted_at"])).total_seconds() / 3600 for r in done]
        fix[level] = round(sum(hours) / len(hours)) if hours else 0
    return jsonify(
        total=len(rows),
        invalid=len(every) - len(rows),
        gps_pinned=sum(1 for r in rows if r["location_src"] == "GPS"),
        resolved=len(rows) - len(open_),
        pending=len(open_),
        open_tickets=len(tickets),
        high_open=sum(1 for r in tickets.values() if ai.effective_score(r, now) >= 70),
        monthly=sorted(Counter(r["submitted_at"][:7] for r in rows).items()),
        categories=Counter(r["category"] for r in rows).most_common(),
        areas_open=Counter(r["area"] for r in open_).most_common(8),
        fix_hours=fix,
        modes=Counter(r["input_mode"] for r in rows).most_common(),
        languages=Counter(r["lang"] for r in rows).most_common(),
        map_open=[{"id": r["id"], "lat": r["lat"], "lon": r["lon"], "area": r["area"], "text": r["text"],
                   "street": r["street"], "gps": r["location_src"] == "GPS",
                   "count": r["report_count"], "score": ai.effective_score(r, now),
                   "priority": ai.band(ai.effective_score(r, now))} for r in tickets.values()],
        map_resolved=[[r["lat"], r["lon"]] for r in rows if r["status"] == "Resolved"],
        areas=ai.AREAS,
    )


@app.errorhandler(413)
def too_large(_e):
    return jsonify(error=t("err_photo_big")), 413


if __name__ == "__main__":
    lan = "--lan" in sys.argv
    print("\n  Citizen portal:  http://127.0.0.1:5000/citizen/login")
    print("  Admin portal:    http://127.0.0.1:5000/admin/login\n")
    app.run(host="0.0.0.0" if lan else "127.0.0.1", port=5000, debug=False)

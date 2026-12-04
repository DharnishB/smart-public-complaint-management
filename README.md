# Smart Public Complaint Management (N-SG-12)

**Raise • Track • Resolve.** A civic complaint platform for Coimbatore, built for the IOT YIN NIRAL 2026 24-hour hackathon.

The citizen website works in **English, தமிழ் (Tamil) and हिन्दी (Hindi)**, switched with the buttons at the top. Citizens report problems in **English, Tamil, Tanglish, Hindi or Hinglish** (text, voice or photo). An AI scoring engine reads each complaint, picks the department, and gives it a **danger score from 0 to 100**, so officials fix the most dangerous problems first, not the oldest. Duplicate reports of the same issue are merged into one ticket, and each extra report raises its priority.

## Features

| Citizen portal (blue) | Officials portal (purple) |
|---|---|
| Register and log in | Separate admin login (no public sign-up) |
| File a complaint by text, voice (Tamil/English) or photo | Priority queue ranked by danger score |
| Street/landmark + area; zone filled in automatically | Filter by zone **and** area; search by street |
| Optional GPS pin with a draggable map | "GPS pin · map" link opens the exact spot in Google Maps |
| AI checks the photo; an unrelated photo returns the complaint as **Invalid** | Sees which photos the AI verified, rejected or could not check |
| Fix a returned complaint: new photo or no photo | Returned complaints stay out of the queue until fixed |
| Live AI verdict while typing: score, category, department | Move a ticket: Submitted → Under Review → Assigned → In Progress → Resolved |
| Duplicate warning before submitting | Merged duplicates move together |
| My complaints list | Dashboard: totals, trend line, category donut |
| Live tracking with 5-step timeline and notifications | Analytics: map of open complaints, worst areas, time to fix, report channels, languages |

## Tech stack

- **Backend:** Python 3 + Flask
- **Database:** SQLite (one file, `instance/complaints.db`, created automatically)
- **Frontend:** HTML, CSS and plain JavaScript (no build step)
- **AI:** keyword rules in English, Tanglish and Tamil (`ai.py`), fully explainable
- **Voice:** ElevenLabs Scribe speech-to-text API (fallback: the browser's Web Speech API)

## Run it on your PC

You need **Python 3.10 or newer** ([python.org](https://www.python.org/downloads/); on Windows tick "Add Python to PATH" during install).

**Windows (Command Prompt or PowerShell):**
```bat
cd smart-complaint-system
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

**macOS / Linux:**
```bash
cd smart-complaint-system
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 app.py
```

Then open:
- Home: http://127.0.0.1:5000
- Citizen portal: http://127.0.0.1:5000/citizen/login
- Admin portal: http://127.0.0.1:5000/admin/login

The first run creates the database and loads 500 synthetic sample complaints.

### Turn on the photo AI (recommended)

The photo check needs a vision AI key. Without one, the app still works: photos are accepted and marked "Not checked".

1. Get at least one free key: Gemini (https://aistudio.google.com/apikey), Groq (https://console.groq.com/keys) or OpenRouter (https://openrouter.ai/settings/keys). Claude (paid) also works.
2. Save it into `.env` (same folder as `app.py`). The easy way, from Command Prompt in the project folder:
   `python -c "k=input('Key: ').strip();open('.env','a').write('\nGROQ_API_KEY='+k+'\n')"` (change `GROQ_API_KEY` to `GEMINI_API_KEY` or `OPENROUTER_API_KEY` as needed).
3. Run `python check_ai.py` to see which services and models answer right now.
4. Restart the app. The terminal shows e.g. `Photo AI: Gemini > Groq` (the order it tries them).

With more than one key, a busy service is skipped automatically. `PHOTO_AI_ORDER=Groq,Gemini` in `.env` changes which one is tried first.

`.env` is listed in `.gitignore`, so your key is never pushed to GitHub. The check needs internet.

| Photo AI result | What happens |
|---|---|
| Photo shows the problem | Complaint accepted, marked "AI verified" for officials |
| Selfie, screenshot, food, blank, or a different problem | Complaint saved as **Invalid** and returned to the citizen, who can attach a correct photo or resubmit without one |
| No key / no internet / AI error | Complaint accepted, photo marked "Not checked" |

### Languages (English, Tamil, Hindi)

Every page a citizen sees (home, login, register, file complaint, my complaints, tracking), every message, status, AI verdict, notification and error is shown in the chosen language. The choice is kept in a cookie, so it stays for the next visit.

- All texts live in **`i18n.py`**, once, as `key: (English, Tamil, Hindi)`. Templates use `{{ t('key') }}`, JavaScript uses `T('key')`.
- To change a wording, edit that one line. To add a language, add a column to every entry and a button in `templates/_lang.html`.
- The AI understands complaints written in all of them: Tamil and Hindi script, Tanglish and Hinglish.
- What the citizen types stays in their own words; officials see the original text. The officials' console stays in English.

### Voice complaints with ElevenLabs

Citizens press **Speak**, talk in Tamil, English or Tanglish (the language is detected automatically), and press **Stop**. The browser records the audio and sends it to our server, which forwards it to the **ElevenLabs Scribe** speech-to-text API (`POST https://api.elevenlabs.io/v1/speech-to-text`, model `scribe_v2`). The transcript is filled into the complaint box for the citizen to check. The API key stays on the server.

The complaint stores ElevenLabs' `transcription_id`. In the admin queue, voice complaints show an **"ElevenLabs transcript"** link that fetches the original transcript with the **Get transcript** API (`GET /v1/speech-to-text/transcripts/{transcription_id}`), so officials can compare it with what the citizen finally submitted.

1. Get a key at https://elevenlabs.io/app/settings/api-keys (give it "Speech to Text" permission).
2. Add it to `.env`: `python -c "k=input('Key: ').strip();open('.env','a').write('\nELEVENLABS_API_KEY='+k+'\n')"`
3. Run `python check_ai.py` to test it, then restart. The terminal shows `Speech to text: ElevenLabs (scribe_v2)`.

Without a key, the Speak button falls back to the browser's own speech recognition (Chrome/Edge).

### Location

Citizens type the **street or landmark** they know and pick their **area**. The **zone** (North, South, East, West, Central) comes from the area automatically, so officials can filter by zone without the citizen knowing it. The **GPS pin is optional**: it fills in the exact spot, picks the nearest area, and shows a map (needs internet) where the pin can be dragged. Browsers only share GPS on `http://127.0.0.1` or HTTPS, so on a phone over Wi-Fi (`--lan`) citizens use street and area.

### Demo accounts

| Portal | Email | Password |
|---|---|---|
| Citizen | citizen@demo.local | citizen123 |
| Admin | admin@ccmc.local | admin123 |

Citizens can also create their own account from the login page. Officials cannot sign up on the website. Add one (or change a password) from the PC:
```bash
python create_admin.py
```

### Use it from a phone on the same Wi-Fi

```bash
python app.py --lan
```
Find your PC's IP address (`ipconfig` on Windows, look for IPv4, e.g. 192.168.1.20) and open `http://192.168.1.20:5000` on the phone. Allow Python through the Windows firewall if asked. Note: browsers only allow the microphone on `localhost` or HTTPS, so use voice input on the PC itself.

### Start again with fresh sample data

Stop the server (Ctrl + C), delete the `instance` folder, and run `python app.py` again.

## Push to GitHub

1. Create an empty repository on GitHub (no README), e.g. `smart-complaint-system`.
2. In the project folder:
```bash
git init
git add .
git commit -m "Smart Public Complaint Management - first version"
git branch -M main
git remote add origin https://github.com/<your-username>/smart-complaint-system.git
git push -u origin main
```
`.gitignore` keeps out the database, the secret key, uploaded photos and the virtual environment. Anyone who clones the repo gets a fresh database on first run.

## How the danger score works

```
danger score = text score + nearby-place bonus + extra-reports bonus + waiting bonus   (max 100)
```

| Part | Points |
|---|---|
| Text: risk-to-life words (live wire, burst, accident, மின் கம்பி, விபத்து …) | 72–84 |
| Text: daily-life words (no water, garbage not collected, kuppai edukkala …) | 42–54 |
| Text: minor words (bench, faded, flicker …) | 12–20 |
| Near a school or hospital / bus stop or market | +8 / +4 |
| Each extra citizen reporting the same issue | +1 (max +10) |
| Past its deadline and still open | +2, then +1 per day (max +10) |

70–100 = **High** (fix within 24 hrs) · 35–69 = **Medium** (72 hrs) · 0–34 = **Low** (7 days)

## Project structure

```
app.py               Flask app: pages, login, JSON API
i18n.py              All citizen-facing text in English, Tamil and Hindi
ai.py                Category, language, danger score, duplicate detection, GPS distance
speech_ai.py         Voice complaints: sends the recording to ElevenLabs Scribe
photo_ai.py          Photo check with Gemini, Groq, OpenRouter or Claude (keys in .env, automatic fallback)
check_ai.py          Tests which photo-AI services and models answer right now
.env.example         Template for your API key
db.py                SQLite schema and sample-data loader
create_admin.py      Add an official / reset an admin password
data/                500 synthetic Coimbatore complaints (CSV)
templates/           HTML pages (home, logins, register, citizen, admin)
static/css, static/js  Styles and frontend logic
uploads/             Complaint photos (not committed)
instance/            Database and secret key (created on first run, not committed)
```

## API

| Method | Path | Who |
|---|---|---|
| POST | `/api/analyse` | citizen: live AI verdict for some text |
| POST | `/api/complaints` | citizen: file a complaint (form data: text, street, area, place, optional lat/lon, optional photo) |
| POST | `/api/complaints/<id>/resubmit` | citizen: fix a complaint returned as Invalid (new photo, or remove_photo=1) |
| POST | `/api/transcribe` | citizen: voice recording (form field `audio`, `lang` = ta/en/auto) → ElevenLabs transcript |
| GET | `/api/admin/transcript/<id>` | admin: original ElevenLabs transcript of a voice complaint (Get transcript API) |
| GET | `/api/my-complaints` | citizen |
| GET | `/api/complaints/<id>` | any logged-in user: complaint and status history |
| GET | `/api/admin/complaints` | admin: priority queue (filters: q, category, priority, zone, area, status) |
| POST | `/api/admin/complaints/<id>/advance` | admin: move to next status |
| GET | `/api/admin/stats` | admin: dashboard and analytics numbers |

## Notes and limits

- Sample data is **synthetic** (generated for the demo), not real citizen data. Area coordinates are approximate.
- The photo check sends the photo to the AI service (Google, Groq, OpenRouter or Anthropic) for analysis; tell users this in a real deployment.
- Existing databases from the first version are upgraded automatically (new columns are added on start).
- Before real use: change the demo passwords, serve over HTTPS, and add CSRF protection and rate limiting.

Team N-SG-12 · IOT YIN NIRAL 2026 · Sri Shakthi Institute of Engineering and Technology, Coimbatore

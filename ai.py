"""
The "AI" of the project: reads a complaint, finds its category and language,
and gives it a danger score from 0 to 100.

It uses keyword rules in English, Tanglish and Tamil, so every score can be
explained to a judge: which words were found, and how many points each part added.

    danger score = text score + nearby-place bonus + extra-reports bonus + waiting bonus
"""
import math
import re
from datetime import datetime

DEPT = {
    "Electricity": "Electricity Dept",
    "Roads": "Roads & Engineering",
    "Water": "Water Supply",
    "Sanitation": "Health & Sanitation",
    "Others": "General Administration",
}

# Area name: [zone, latitude, longitude]  (approximate centres, for the demo map)
AREAS = {
    "Gandhipuram": ["Central", 11.0168, 76.9658], "RS Puram": ["West", 11.0090, 76.9480],
    "Peelamedu": ["East", 11.0300, 77.0250], "Saibaba Colony": ["North", 11.0260, 76.9400],
    "Race Course": ["Central", 11.0005, 76.9750], "Singanallur": ["East", 11.0000, 77.0300],
    "Ukkadam": ["South", 10.9890, 76.9620], "Town Hall": ["Central", 10.9950, 76.9600],
    "Saravanampatti": ["North", 11.0780, 77.0000], "Ganapathy": ["North", 11.0400, 76.9800],
    "Vadavalli": ["West", 11.0230, 76.9020], "Kuniyamuthur": ["South", 10.9650, 76.9500],
    "Podanur": ["South", 10.9650, 76.9900], "Sundarapuram": ["South", 10.9550, 76.9750],
    "Ramanathapuram": ["East", 11.0000, 77.0050],
}

STEPS = ["Submitted", "Under Review", "Assigned", "In Progress", "Resolved"]
CLOSED = ("Resolved", "Invalid")   # Invalid = returned to the citizen (photo did not match)
SLA_HOURS = {"High": 24, "Medium": 72, "Low": 168}
ACTION = {"High": "Immediate action", "Medium": "Handled within days", "Low": "Scheduled queue"}
PLACE_BONUS = {"School": 8, "Hospital": 8, "Bus Stop": 4, "Market": 4, "None": 0}

CATEGORY_WORDS = {
    "Electricity": ["current", "wire", "eb pole", "electric", "power", "spark", "transformer",
                    "street light", "meter", "மின்", "விளக்கு",
                    "बिजली", "तार", "खंभा", "करंट", "ट्रांसफार्मर", "स्ट्रीट लाइट", "लाइट", "bijli", "taar", "khamba"],
    "Roads": ["road", "pothole", "kuzhi", "manhole", "footpath", "speed breaker", "caved",
              "பள்ளம்", "சாலை", "நடைபாதை", "குழி", "மூடி",
              "सड़क", "गड्ढा", "गड्ढे", "मैनहोल", "फुटपाथ", "sadak", "gaddha"],
    "Water": ["water", "thanni", "pipe", "tap", "drinking", "kudi", "குடிநீர்", "தண்ணீர்", "குழாய்",
              "पानी", "पाइप", "नल", "पीने", "paani", "pani", "nal"],
    "Sanitation": ["garbage", "kuppai", "drain", "saakadai", "smell", "naarudhu", "dead animal",
                   "sweep", "bin", "குப்பை", "சாக்கடை நிரம்பி", "துர்நாற்றம்", "சுத்தம்",
                   "कचरा", "कूड़ा", "नाली", "सीवर", "बदबू", "गंदगी", "सफाई", "kachra", "kooda", "naali", "gandagi"],
    "Others": ["tree", "maram", "dog", "naai", "mosquito", "kosu", "bench", "music", "noise",
               "poster", "park", "மரக்கிளை", "நாய்", "கொசு", "பூங்கா",
               "पेड़", "कुत्ते", "कुत्ता", "मच्छर", "बेंच", "पार्क", "शोर", "ped", "kutte", "machhar"],
}

# Danger words: risk to life
HIGH_WORDS = ["live wire", "wire fallen", "current wire", "spark", "transformer", "smoke", "fire",
              "accident", "fell", "caved", "manhole", "burst", "flooding", "sewage", "sick",
              "dead animal", "attack", "kadikka", "may fall", "vizhum", "danger", "electrocut",
              "udanjiduchu", "அறுந்து", "தீப்பொறி", "ஆபத்", "விபத்து", "மூடி இல்லாத",
              "பெருக்கெடு", "கழிவுநீர்", "விழலாம்",
              "गिरा", "गिरी", "चिंगारी", "करंट", "हादसा", "दुर्घटना", "खतरा", "खतरनाक", "फट", "बाढ़",
              "सीवेज", "बीमार", "काट", "आग", "धुआं", "khatra", "khatarnak", "hadsa", "gira"]
# Daily life affected
MEDIUM_WORDS = ["no water", "not working", "power cut", "current illa", "varala", "days", "naala",
                "not collected", "overflow", "leak", "damage", "pothole", "kuzhi", "stray",
                "mosquito", "fogging", "dark", "iruttaa", "edukkala", "வரவில்லை", "எரியவில்லை",
                "மின்சாரம் இல்லை", "சேதம", "அள்ளப்படவில்லை", "வீணாகிறது", "கொசு",
                "नहीं आ रहा", "नहीं आया", "नहीं आ रही", "दिनों से", "दिन से", "बंद", "लीक", "ओवरफ्लो",
                "अंधेरा", "नहीं उठाया", "आवारा", "मच्छर", "बर्बाद", "nahi aa raha", "dino se"]
# Minor issue
LOW_WORDS = ["bench", "faded", "flicker", "slightly", "konjam", "sometimes", "sweep", "dripping",
             "pressure", "poster", "music", "leaves", "cover is broken", "சற்று", "சில நேரம்",
             "சுத்தம்", "இருக்கை", "அழுத்தம்",
             "थोड़ा", "कभी-कभी", "बेंच", "फीका", "टपक", "दबाव", "थोड़ी"]
HINGLISH_WORDS = ["hai", "nahi", "bahut", "paani", "bijli", "sadak", "kachra", "gaddha", "raha", "rahi", "mein"]
TANGLISH_WORDS = ["irukku", "illa", "thanni", "romba", "aagudhu", "pannunga", "varala", "kuzhi",
                  "kuppai", "naala", "konjam", " la ", "varudhu", "kidakku", "udanj"]

TIME_FMT = "%Y-%m-%d %H:%M"


def now_str():
    return datetime.now().strftime(TIME_FMT)


def parse_time(s):
    return datetime.strptime(s, TIME_FMT)


def band(score):
    """Turn a 0-100 score into a priority level."""
    return "High" if score >= 70 else "Medium" if score >= 35 else "Low"


def _hits(text, words):
    return [w for w in words if w in text]


def analyse(raw_text, place="None"):
    """Read the complaint text. Returns language, category, text score and the words found."""
    t = " " + raw_text.lower() + " "
    if re.search("[\u0B80-\u0BFF]", raw_text):      # Tamil script
        lang = "Tamil"
    elif re.search("[\u0900-\u097F]", raw_text):    # Devanagari (Hindi) script
        lang = "Hindi"
    elif _hits(t, TANGLISH_WORDS):
        lang = "Tanglish"
    elif len(_hits(t, [f" {w} " for w in HINGLISH_WORDS])) >= 2:
        lang = "Hinglish"
    else:
        lang = "English"

    category, best = "Others", 0
    for cat, words in CATEGORY_WORDS.items():
        n = len(_hits(t, words))
        if n > best:
            category, best = cat, n

    high, med, low = _hits(t, HIGH_WORDS), _hits(t, MEDIUM_WORDS), _hits(t, LOW_WORDS)
    if high:
        text_score, why = 72 + min(len(high), 3) * 4, high
    elif med:
        text_score, why = 42 + min(len(med), 3) * 4, med
    elif low:
        text_score, why = 12 + min(len(low), 2) * 4, low
    else:
        text_score, why = 30, []

    return {
        "lang": lang,
        "category": category,
        "department": DEPT[category],
        "text_score": text_score,
        "why": [w.strip() for w in why],
        "place_bonus": PLACE_BONUS.get(place, 0),
    }


def report_bonus(report_count):
    """+1 for every extra citizen who reported the same issue, up to +10."""
    return min(report_count - 1, 10)


def wait_bonus(row, now=None):
    """Open complaints past their deadline keep gaining points (up to +10)."""
    if row["status"] in CLOSED:
        return 0
    now = now or datetime.now()
    hours_open = (now - parse_time(row["submitted_at"])).total_seconds() / 3600
    overdue = hours_open - SLA_HOURS[row["urgency"]]
    return min(10, 2 + int(overdue // 24)) if overdue > 0 else 0


def effective_score(row, now=None):
    return min(100, row["score"] + wait_bonus(row, now))


def _tokens(s):
    return {w for w in re.split(r"[\s,.!?;:()\"'\-]+", s.lower()) if len(w) > 2}


def distance_m(lat1, lon1, lat2, lon2):
    """Distance in metres between two GPS points (haversine formula)."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 6371000 * 2 * math.asin(math.sqrt(a))


def nearest_area(lat, lon):
    """Closest known area to a GPS point, and how far away its centre is (metres)."""
    name = min(AREAS, key=lambda a: distance_m(lat, lon, AREAS[a][1], AREAS[a][2]))
    return name, distance_m(lat, lon, AREAS[name][1], AREAS[name][2])


def find_duplicate(open_rows, analysis, area, raw_text, gps=None):
    """
    Look for an open complaint about the same thing nearby (last 45 days).
    Nearby = both pinned by GPS and within 150 m, otherwise the same area.
    Similarity = shared words between the two texts, plus a boost if they share a danger word.
    """
    words = _tokens(raw_text)
    best, best_score = None, 0.0
    now = datetime.now()
    for r in open_rows:
        if r["category"] != analysis["category"]:
            continue
        if gps and r["location_src"] == "GPS":
            if distance_m(gps[0], gps[1], r["lat"], r["lon"]) > 150:
                continue
        elif r["area"] != area:
            continue
        if (now - parse_time(r["submitted_at"])).days > 45:
            continue
        other = _tokens(r["text"])
        inter = len(words & other)
        union = len(words | other) or 1
        score = inter / union
        if analysis["why"] and any(w in r["text"].lower() for w in analysis["why"]):
            score += 0.3
        if score > best_score:
            best, best_score = r, score
    return best if best_score >= 0.3 else None

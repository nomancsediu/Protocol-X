import json
import os
from datetime import date

DATA_FILE = "data.json"

def _default():
    return {
        "focus_days": 60,
        "sessions": [
            {"label": "LeetCode",   "minutes": 60},
            {"label": "Codeforces", "minutes": 60},
            {"label": "DSA",        "minutes": 60},
            {"label": "React",      "minutes": 120},
        ],
        "today": {"date": None, "sessions_done": 0},
    }

def load():
    if not os.path.exists(DATA_FILE):
        return _default()
    with open(DATA_FILE) as f:
        d = json.load(f)
    for k, v in _default().items():
        d.setdefault(k, v)
    return d

def save(d):
    with open(DATA_FILE, "w") as f:
        json.dump(d, f, indent=2)

def get_sessions():
    return load()["sessions"]

def save_settings(focus_days, sessions):
    d = load()
    d["focus_days"] = focus_days
    d["sessions"]   = sessions
    save(d)

def get_today_progress():
    d = load()
    today = str(date.today())
    if d["today"]["date"] != today:
        d["today"] = {"date": today, "sessions_done": 0}
        save(d)
    return d

def complete_session():
    d = get_today_progress()
    d["today"]["sessions_done"] += 1
    save(d)
    return d

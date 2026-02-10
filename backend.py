# backend.py
import sqlite3

# ===================== DATABASE =====================
conn = sqlite3.connect("tickets.db", check_same_thread=False)
c = conn.cursor()

c.execute("""
CREATE TABLE IF NOT EXISTS tickets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    aadhaar TEXT,
    age INTEGER,
    profession TEXT,
    medical_level TEXT,
    complaint TEXT,
    problem TEXT,
    score INTEGER,
    priority TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")
conn.commit()

# ===================== RAGE ENGINE =====================
RAGE_WORD_RANK = {
    5: {"fuck","fucking","motherfucker","asshole","scam","fraud"},
    4: {"shit","shitty","bullshit","useless","pathetic","garbage"},
    3: {"idiot","stupid","unprofessional","rude"},
    2: {"angry","furious","frustrated"},
    1: {"bad service","complaint","issue"}
}

def rage_weight(text):
    text = text.lower()
    for level in sorted(RAGE_WORD_RANK.keys(), reverse=True):
        for word in RAGE_WORD_RANK[level]:
            if word in text:
                return level * 10
    return 0

# ===================== PROBLEM DETECTION =====================
PROBLEM_PRIORITY = {
    "Medical Emergency": 100,
    "Flight Cancelled": 90,
    "Flight Delay": 80,
    "Missed Connection": 75,
    "Denied Boarding": 70,
    "Lost Baggage": 65,
    "Check-in Issue": 55,
    "Refund Issue": 45,
    "Seat / Meal": 35,
    "Service / WiFi": 25
}

PROBLEM_KEYWORDS = {
    "Medical Emergency": ["medical","emergency","hospital","pregnant"],
    "Flight Cancelled": ["cancelled","canceled"],
    "Flight Delay": ["delay","late"],
    "Lost Baggage": ["lost baggage","lost bag"],
    "Refund Issue": ["refund","money back"],
}

def detect_problem(text):
    text = text.lower()
    for problem, keys in PROBLEM_KEYWORDS.items():
        if any(k in text for k in keys):
            return problem
    return "Service / WiFi"

# ===================== MEDICAL =====================
MEDICAL_LEVELS = {
    "None": 0,
    "Mild": 300,
    "Serious": 600,
    "Pregnant / Infant Critical": 750,
    "Life-threatening": 900
}

# ===================== PRIORITY ENGINE =====================
def calculate_priority(profession, age, complaint, medical_level):
    score = 0
    reasons = []

    if profession in ["VIP", "Politician"]:
        score += 1000
        reasons.append("VIP Priority")

    score += MEDICAL_LEVELS[medical_level]
    if MEDICAL_LEVELS[medical_level] > 0:
        reasons.append("Medical Priority")

    problem = detect_problem(complaint)
    score += PROBLEM_PRIORITY[problem]
    reasons.append(problem)

    if age >= 80:
        score += 200
    elif age >= 60:
        score += 120

    score += rage_weight(complaint)

    return score, problem, reasons

# ===================== PRIORITY LABEL =====================
def priority_label(score):
    if score >= 1700:
        return "🚨 VERY HIGH"
    elif score >= 1200:
        return "🔴 HIGH"
    elif score >= 700:
        return "🟠 MEDIUM"
    elif score >= 300:
        return "🔵 LOW"
    else:
        return "⚪ VERY LOW"

# ===================== SLA =====================
SLA_TIME = {
    "🚨 VERY HIGH": "Within 5 minutes",
    "🔴 HIGH": "5 – 10 minutes",
    "🟠 MEDIUM": "10 – 30 minutes",
    "🔵 LOW": "2 – 3 hours",
    "⚪ VERY LOW": "3 – 6 hours"
}

# ===================== SAVE TICKET =====================
def save_ticket(data):
    c.execute("""
    INSERT INTO tickets
    (name, aadhaar, age, profession, medical_level, complaint, problem, score, priority)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, data)
    conn.commit()

def fetch_all_tickets():
    return conn.execute("""
    SELECT name, age, profession, problem, score, priority, created_at
    FROM tickets
    ORDER BY score DESC
    """).fetchall()
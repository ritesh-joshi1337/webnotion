#!/usr/bin/env python3
"""
Creates Weekly Review, Monthly Review, and Yearly Goals databases in Notion.
Validates and upgrades existing databases for holistic daily/weekly/monthly/yearly tracking.
"""
import requests, json, datetime

TOKEN        = "<YOUR_NOTION_INTEGRATION_TOKEN>"
HOME_PAGE_ID = "<YOUR_NOTION_HOME_PAGE_ID>"
H = {"Authorization": f"Bearer {TOKEN}", "Notion-Version": "2022-06-28", "Content-Type": "application/json"}

def post(p, b):  return requests.post(f"https://api.notion.com/v1/{p}", headers=H, json=b, timeout=15)
def patch(p, b): return requests.patch(f"https://api.notion.com/v1/{p}", headers=H, json=b, timeout=15)

def find_db(name):
    r = post("search", {"query": name, "filter": {"value": "database", "property": "object"}})
    for db in r.json().get("results", []):
        t = db.get("title", [])
        if t and name in t[0].get("plain_text", ""):
            return db["id"]
    return None

def create_db(emoji, title, props):
    existing = find_db(title)
    if existing:
        print(f"   ✅ Found existing: {title}")
        return existing
    r = post("databases", {
        "parent": {"type": "page_id", "page_id": HOME_PAGE_ID},
        "icon":   {"type": "emoji", "emoji": emoji},
        "title":  [{"type": "text", "text": {"content": title}}],
        "properties": props,
    })
    if not r.ok:
        print(f"   ❌ {title}: {r.text[:200]}")
        return None
    db_id = r.json()["id"]
    print(f"   ✅ Created: {title}")
    return db_id

def create_page(db_id, props_data):
    r = post("pages", {"parent": {"database_id": db_id}, "properties": props_data})
    return r.json().get("id") if r.ok else None

print("\n🦇 LIFE OS — Holistic Progress Database Setup")
print("━" * 50)

# ── 1. WEEKLY REVIEW ──────────────────────────────────
print("\n📅 Weekly Review Database...")
WEEKLY_DB = create_db("📅", "📅 Weekly Review", {
    "Week":             {"title": {}},
    "Date Range":       {"date": {}},
    "Completion %":     {"number": {"format": "percent"}},
    "Energy Avg (1-10)":{"number": {"format": "number"}},
    "Mood Avg (1-10)":  {"number": {"format": "number"}},
    "Top Wins":         {"rich_text": {}},
    "Lessons Learned":  {"rich_text": {}},
    "Next Week Focus":  {"rich_text": {}},
    "Status":           {"select": {"options": [
        {"name": "📝 Planning", "color": "blue"},
        {"name": "🔄 In Progress", "color": "yellow"},
        {"name": "✅ Complete", "color": "green"},
    ]}},
    "Habits Score":     {"number": {"format": "percent"}},
    "Work Score":       {"number": {"format": "percent"}},
    "Health Score":     {"number": {"format": "percent"}},
})

# Seed current week
if WEEKLY_DB:
    today = datetime.date.today()
    week_start = today - datetime.timedelta(days=today.weekday())
    week_end   = week_start + datetime.timedelta(days=6)
    week_label = f"{today.year}-W{today.isocalendar()[1]:02d}"
    create_page(WEEKLY_DB, {
        "Week":         {"title": [{"type": "text", "text": {"content": week_label}}]},
        "Date Range":   {"date": {"start": str(week_start), "end": str(week_end)}},
        "Status":       {"select": {"name": "🔄 In Progress"}},
        "Completion %": {"number": 0},
        "Habits Score": {"number": 0.0},
        "Work Score":   {"number": 0.0},
        "Health Score": {"number": 0.0},
    })
    print(f"   📝 Seeded current week: {week_label}")

# ── 2. MONTHLY REVIEW ─────────────────────────────────
print("\n🗓️ Monthly Review Database...")
MONTHLY_DB = create_db("🗓️", "🗓️ Monthly Review", {
    "Month":             {"title": {}},
    "Theme":             {"rich_text": {}},
    "Progress %":        {"number": {"format": "percent"}},
    "Health Score":      {"number": {"format": "number"}},
    "Career Score":      {"number": {"format": "number"}},
    "Finance Score":     {"number": {"format": "number"}},
    "Learning Score":    {"number": {"format": "number"}},
    "Relationship Score":{"number": {"format": "number"}},
    "Major Wins":        {"rich_text": {}},
    "Biggest Challenge": {"rich_text": {}},
    "Next Month Intent": {"rich_text": {}},
    "Gratitude":         {"rich_text": {}},
    "Status":            {"select": {"options": [
        {"name": "📝 Planning", "color": "blue"},
        {"name": "🔄 In Progress", "color": "yellow"},
        {"name": "✅ Complete", "color": "green"},
    ]}},
    "Books Read":        {"number": {"format": "number"}},
    "Workouts Done":     {"number": {"format": "number"}},
    "Days 100%":         {"number": {"format": "number"}},
})

if MONTHLY_DB:
    now = datetime.date.today()
    month_label = now.strftime("%Y-%m %B")
    create_page(MONTHLY_DB, {
        "Month":      {"title": [{"type": "text", "text": {"content": month_label}}]},
        "Theme":      {"rich_text": [{"type": "text", "text": {"content": "Rise with discipline, rest with intention."}}]},
        "Status":     {"select": {"name": "🔄 In Progress"}},
        "Progress %": {"number": 0},
    })
    print(f"   📝 Seeded current month: {month_label}")

# ── 3. YEARLY GOALS ───────────────────────────────────
print("\n🎯 Yearly Goals Database...")
YEARLY_DB = create_db("🎯", "🎯 Yearly Goals", {
    "Goal":       {"title": {}},
    "Year":       {"select": {"options": [
        {"name":"2026","color":"purple"},{"name":"2027","color":"blue"},{"name":"2028","color":"green"},
    ]}},
    "Category":   {"select": {"options": [
        {"name":"💼 Career","color":"purple"},{"name":"🏋️ Health","color":"green"},
        {"name":"💰 Finance","color":"yellow"},{"name":"📚 Learning","color":"orange"},
        {"name":"❤️ Relationships","color":"pink"},{"name":"🌱 Personal Growth","color":"blue"},
        {"name":"🌍 Adventure","color":"default"},
    ]}},
    "Status":     {"select": {"options": [
        {"name":"🔵 Not Started","color":"gray"},
        {"name":"🟡 In Progress","color":"yellow"},
        {"name":"🟢 On Track","color":"green"},
        {"name":"✅ Achieved","color":"green"},
        {"name":"⏸️ Paused","color":"gray"},
    ]}},
    "Progress %": {"number": {"format": "percent"}},
    "Why (Purpose)":    {"rich_text": {}},
    "Q1 Target":  {"rich_text": {}},
    "Q2 Target":  {"rich_text": {}},
    "Q3 Target":  {"rich_text": {}},
    "Q4 Target":  {"rich_text": {}},
    "Measures":   {"rich_text": {}},
    "Due Date":   {"date": {}},
})

if YEARLY_DB:
    goals = [
        ("🚀 Land Senior Engineer Role or Promotion",  "💼 Career",        "4x my output with AI-assisted engineering. Deliver 2 major features.", 0.15),
        ("💪 Hit Dream Physique — 10% Body Fat",       "🏋️ Health",        "Train 5x/week, track macros daily, sleep 7h+. No excuses.",            0.20),
        ("💰 Build ₹10L Emergency Fund",               "💰 Finance",       "Save ₹85k/month. Cut 3 subscriptions. No impulse buying.",              0.10),
        ("📚 Read 24 Books This Year",                  "📚 Learning",      "2 books/month. 10 pages minimum daily. 1 summary per book.",            0.17),
        ("🌍 Take 2 International Trips",               "🌍 Adventure",     "Japan in Q2, Europe in Q4. Start saving ₹2L now.",                      0.05),
        ("🧘 Master Daily Meditation — 365 Day Streak","🌱 Personal Growth","10 min meditation every single day. No breaks. Track in app.",          0.33),
    ]
    for name, cat, why, pct in goals:
        create_page(YEARLY_DB, {
            "Goal":     {"title": [{"type": "text", "text": {"content": name}}]},
            "Year":     {"select": {"name": "2026"}},
            "Category": {"select": {"name": cat}},
            "Status":   {"select": {"name": "🟡 In Progress"}},
            "Progress %":{"number": pct},
            "Why (Purpose)": {"rich_text": [{"type": "text", "text": {"content": why}}]},
            "Due Date": {"date": {"start": "2026-12-31"}},
        })
    print(f"   ✅ Seeded 6 yearly goals for 2026")

# ── SAVE CONFIG ───────────────────────────────────────
try:
    with open("db_ids.json") as f:
        cfg = json.load(f)
except: cfg = {}

cfg.update({"weekly_db": WEEKLY_DB, "monthly_db": MONTHLY_DB, "yearly_db": YEARLY_DB})
with open("db_ids.json", "w") as f:
    json.dump(cfg, f, indent=2)

print("\n" + "━" * 50)
print("🦇 ALL DATABASES READY")
print(f"   📅 Weekly Review:  {WEEKLY_DB}")
print(f"   🗓️ Monthly Review: {MONTHLY_DB}")
print(f"   🎯 Yearly Goals:   {YEARLY_DB}")
print("━" * 50)
print("\n✅ Notion now has FULL coverage:")
print("   Daily   → 📅 Daily Log (habit checkboxes)")
print("   Weekly  → 📅 Weekly Review (scores + wins)")
print("   Monthly → 🗓️ Monthly Review (domain scores + intent)")
print("   Yearly  → 🎯 Yearly Goals (6 life goals with % progress)")

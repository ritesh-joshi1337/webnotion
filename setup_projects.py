#!/usr/bin/env python3
"""Creates Projects + Tasks databases in Notion for the Life OS."""
import requests, json

TOKEN        = "<YOUR_NOTION_INTEGRATION_TOKEN>"
HOME_PAGE_ID = "<YOUR_NOTION_HOME_PAGE_ID>"
H = {"Authorization": f"Bearer {TOKEN}", "Notion-Version": "2022-06-28", "Content-Type": "application/json"}

def post(path, body): return requests.post(f"https://api.notion.com/v1/{path}", headers=H, json=body, timeout=10)
def patch(path, body): return requests.patch(f"https://api.notion.com/v1/{path}", headers=H, json=body, timeout=10)

def search_db(name):
    r = post("search", {"query": name, "filter": {"value": "database", "property": "object"}})
    for db in r.json().get("results", []):
        t = db.get("title", [])
        if t and name.replace("🗂️ ","").replace("✅ ","") in t[0].get("plain_text",""):
            return db["id"]
    return None

# ── 1. PROJECTS DATABASE ────────────────────────────────────────────────────
print("📊 Creating 🗂️ Projects database...")
existing = search_db("Projects")
if existing:
    PROJECTS_DB = existing
    print(f"   ✅ Found existing: {PROJECTS_DB}")
else:
    r = post("databases", {
        "parent": {"type": "page_id", "page_id": HOME_PAGE_ID},
        "icon":   {"type": "emoji", "emoji": "🗂️"},
        "title":  [{"type": "text", "text": {"content": "🗂️ Projects"}}],
        "properties": {
            "Name":        {"title": {}},
            "Category":    {"select": {"options": [
                {"name": "💼 Work",       "color": "purple"},
                {"name": "🏠 Personal",   "color": "blue"},
                {"name": "🏋️ Health",     "color": "green"},
                {"name": "📚 Learning",   "color": "orange"},
                {"name": "💰 Finance",    "color": "yellow"},
            ]}},
            "Status":      {"select": {"options": [
                {"name": "🔵 Planning",  "color": "blue"},
                {"name": "🟡 Active",    "color": "yellow"},
                {"name": "⏸️ On Hold",   "color": "gray"},
                {"name": "✅ Done",      "color": "green"},
            ]}},
            "Progress":    {"number": {"format": "percent"}},
            "Due Date":    {"date": {}},
            "Description": {"rich_text": {}},
            "Priority":    {"select": {"options": [
                {"name": "🔥 Critical", "color": "red"},
                {"name": "⚡ High",     "color": "orange"},
                {"name": "📌 Medium",   "color": "yellow"},
                {"name": "💤 Low",      "color": "gray"},
            ]}},
        }
    })
    if not r.ok:
        print(f"   ❌ {r.text[:200]}"); exit(1)
    PROJECTS_DB = r.json()["id"]
    print(f"   ✅ Created: {PROJECTS_DB}")

# ── 2. TASKS DATABASE ───────────────────────────────────────────────────────
print("📊 Creating ✅ Tasks database...")
existing_tasks = search_db("Tasks")
if existing_tasks:
    TASKS_DB = existing_tasks
    print(f"   ✅ Found existing: {TASKS_DB}")
else:
    r = post("databases", {
        "parent": {"type": "page_id", "page_id": HOME_PAGE_ID},
        "icon":   {"type": "emoji", "emoji": "✅"},
        "title":  [{"type": "text", "text": {"content": "✅ Tasks"}}],
        "properties": {
            "Task":        {"title": {}},
            "Project":     {"relation": {"database_id": PROJECTS_DB, "single_property": {}}},
            "Status":      {"select": {"options": [
                {"name": "⬜ To Do",      "color": "gray"},
                {"name": "🔄 In Progress","color": "blue"},
                {"name": "✅ Done",       "color": "green"},
                {"name": "🔴 Blocked",    "color": "red"},
            ]}},
            "Priority":    {"select": {"options": [
                {"name": "🔥 Critical", "color": "red"},
                {"name": "⚡ High",     "color": "orange"},
                {"name": "📌 Medium",   "color": "yellow"},
                {"name": "💤 Low",      "color": "gray"},
            ]}},
            "Due Date":    {"date": {}},
            "Is Subtask":  {"checkbox": {}},
            "Parent Task": {"rich_text": {}},   # stores parent page ID
            "Notes":       {"rich_text": {}},
        }
    })
    if not r.ok:
        print(f"   ❌ {r.text[:200]}"); exit(1)
    TASKS_DB = r.json()["id"]
    print(f"   ✅ Created: {TASKS_DB}")

# ── 3. SEED SAMPLE PROJECTS ─────────────────────────────────────────────────
print("\n🌱 Seeding sample projects & tasks...")

def create_project(name, cat, status, priority, desc, due=None):
    body = {
        "parent": {"database_id": PROJECTS_DB},
        "properties": {
            "Name":        {"title": [{"type": "text", "text": {"content": name}}]},
            "Category":    {"select": {"name": cat}},
            "Status":      {"select": {"name": status}},
            "Priority":    {"select": {"name": priority}},
            "Progress":    {"number": 0},
            "Description": {"rich_text": [{"type": "text", "text": {"content": desc}}]},
        }
    }
    if due: body["properties"]["Due Date"] = {"date": {"start": due}}
    r = post("pages", body)
    return r.json()["id"] if r.ok else None

def create_task(name, proj_id, status, priority, due=None, is_sub=False, parent_id=None, notes=""):
    body = {
        "parent": {"database_id": TASKS_DB},
        "properties": {
            "Task":       {"title": [{"type": "text", "text": {"content": name}}]},
            "Project":    {"relation": [{"id": proj_id}]},
            "Status":     {"select": {"name": status}},
            "Priority":   {"select": {"name": priority}},
            "Is Subtask": {"checkbox": is_sub},
        }
    }
    if due:       body["properties"]["Due Date"]    = {"date": {"start": due}}
    if parent_id: body["properties"]["Parent Task"] = {"rich_text": [{"type": "text", "text": {"content": parent_id}}]}
    if notes:     body["properties"]["Notes"]       = {"rich_text": [{"type": "text", "text": {"content": notes}}]}
    r = post("pages", body)
    return r.json()["id"] if r.ok else None

def update_progress(proj_id, pct):
    patch(f"pages/{proj_id}", {"properties": {"Progress": {"number": pct}}})

# Project 1: Work
p1 = create_project("🚀 Q2 Feature Roadmap", "💼 Work", "🟡 Active", "🔥 Critical",
                     "Ship the Q2 product features on time with quality.", "2026-06-30")
if p1:
    t1 = create_task("Design system audit",        p1, "✅ Done",       "⚡ High",    "2026-04-10")
    t2 = create_task("API v2 architecture",        p1, "🔄 In Progress","🔥 Critical","2026-04-20")
    t3 = create_task("Write OpenAPI spec",         p1, "⬜ To Do",      "📌 Medium",  "2026-04-22", True, t2)
    t4 = create_task("Set up CI/CD pipeline",     p1, "⬜ To Do",      "⚡ High",    "2026-04-25")
    t5 = create_task("Write integration tests",   p1, "⬜ To Do",      "📌 Medium",  "2026-04-28", True, t4)
    t6 = create_task("Frontend feature build",    p1, "⬜ To Do",      "🔥 Critical","2026-05-15")
    t7 = create_task("User testing & QA",         p1, "⬜ To Do",      "⚡ High",    "2026-06-01")
    update_progress(p1, 0.14)
    print(f"   ✅ Project 1 + tasks")

# Project 2: Health
p2 = create_project("💪 90-Day Body Transformation", "🏋️ Health", "🟡 Active", "⚡ High",
                     "Lose 5kg, build muscle, hit consistent 10k steps daily.", "2026-07-04")
if p2:
    create_task("Set up gym membership",          p2, "✅ Done",        "📌 Medium",  "2026-04-05")
    create_task("Track macros daily",             p2, "🔄 In Progress", "⚡ High",    "2026-07-04")
    create_task("Buy protein & supplements",      p2, "✅ Done",        "📌 Medium",  "2026-04-06")
    create_task("Hire a PT / follow program",     p2, "⬜ To Do",       "⚡ High",    "2026-04-15")
    create_task("Monthly progress photo",         p2, "⬜ To Do",       "💤 Low",     "2026-05-01")
    create_task("Reach 75kg goal weight",         p2, "⬜ To Do",       "🔥 Critical","2026-07-04")
    update_progress(p2, 0.33)
    print(f"   ✅ Project 2 + tasks")

# Project 3: Learning
p3 = create_project("📚 System Design Mastery", "📚 Learning", "🟡 Active", "⚡ High",
                     "Become an expert in distributed systems and architecture.", "2026-06-01")
if p3:
    create_task("Read 'Designing Data-Intensive Apps'", p3, "🔄 In Progress","🔥 Critical","2026-04-30")
    create_task("Complete chapter 1-4 notes",     p3, "✅ Done",        "📌 Medium",  "2026-04-10", True)
    create_task("Complete chapter 5-8 notes",     p3, "🔄 In Progress", "📌 Medium",  "2026-04-30", True)
    create_task("Build a distributed cache demo", p3, "⬜ To Do",       "⚡ High",    "2026-05-15")
    create_task("Mock system design interview",   p3, "⬜ To Do",       "🔥 Critical","2026-06-01")
    update_progress(p3, 0.25)
    print(f"   ✅ Project 3 + tasks")

# ── 4. SAVE IDS to config file ──────────────────────────────────────────────
config = {"projects_db": PROJECTS_DB, "tasks_db": TASKS_DB}
with open("db_ids.json", "w") as f:
    json.dump(config, f, indent=2)

print(f"\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
print(f"✅ DONE — Database IDs saved to db_ids.json")
print(f"   🗂️  Projects DB: {PROJECTS_DB}")
print(f"   ✅  Tasks DB:    {TASKS_DB}")
print(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")

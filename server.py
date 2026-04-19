#!/usr/bin/env python3
"""
🌑 LIFE OS — Local Server
Syncs all checklist state with Notion. Serves the web app locally.
100% free — Python, Flask, Notion API. Zero cost.

Usage:  python3 server.py
Open:   http://localhost:5001
"""

import sys, subprocess, json, os, datetime, threading, time, requests

DEPS = ['flask', 'flask-cors']
for dep in DEPS:
    try: __import__(dep.replace('-','_'))
    except ImportError:
        print(f"📦 Installing {dep}...")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', dep, '-q'])

from flask import Flask, jsonify, request, send_from_directory, send_file
from flask_cors import CORS

# ── CONFIG ──────────────────────────────────────────────────────────────────
TOKEN        = "<YOUR_NOTION_INTEGRATION_TOKEN>"
HOME_PAGE_ID = "<YOUR_NOTION_HOME_PAGE_ID>"
PORT         = 5001
SERVE_DIR    = os.path.dirname(os.path.abspath(__file__))
STATE_FILE   = os.path.join(SERVE_DIR, "state.json")

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Notion-Version": "2022-06-28",
    "Content-Type": "application/json",
}

app = Flask(__name__)
CORS(app)

# ── PERIOD HELPERS ───────────────────────────────────────────────────────────
def today_str():   return str(datetime.date.today())
def week_str():
    d = datetime.date.today()
    return f"{d.year}-W{d.isocalendar()[1]:02d}"
def month_str():   return datetime.date.today().strftime("%Y-%m")

WEEKLY_KEYS  = {'w-wk-1','w-wk-2','w-wk-3','w-wk-4',
                'w-lrn-1','w-lrn-2','w-lrn-3','w-lrn-4',
                'mh-1','mh-2','mh-3','mh-4'}
MONTHLY_KEYS = {'g-h-1','g-h-2','g-h-3','g-h-4',
                'g-c-1','g-c-2','g-c-3','g-c-4',
                'g-f-1','g-f-2','g-f-3','g-f-4'}

def period_of(key):
    if key in MONTHLY_KEYS: return 'monthly'
    if key in WEEKLY_KEYS:  return 'weekly'
    return 'daily'

# ── LOCAL STATE & DB_IDS ─────────────────────────────────────────────────────
_db_ids = {}
_db_ids_file = os.path.join(SERVE_DIR, "db_ids.json")
if os.path.exists(_db_ids_file):
    with open(_db_ids_file) as f:
        _db_ids = json.load(f)

def load_state():
    blank = {"_daily": today_str(), "_week": week_str(), "_month": month_str()}
    if not os.path.exists(STATE_FILE):
        return blank
    try:
        with open(STATE_FILE) as f:
            data = json.load(f)
    except Exception:
        return blank

    # Auto-reset daily keys if new day
    daily_keys_all = set()
    for k in list(data.keys()):
        if not k.startswith('_') and period_of(k) == 'daily':
            daily_keys_all.add(k)

    if data.get("_daily") != today_str():
        for k in daily_keys_all:
            data[k] = False
        data["_daily"] = today_str()

    if data.get("_week") != week_str():
        for k in WEEKLY_KEYS:
            data[k] = False
        data["_week"] = week_str()

    if data.get("_month") != month_str():
        for k in MONTHLY_KEYS:
            data[k] = False
        data["_month"] = month_str()

    return data

def save_state(data):
    with open(STATE_FILE, 'w') as f:
        json.dump(data, f, indent=2)

state = load_state()

# ── NOTION DAILY LOG DB ──────────────────────────────────────────────────────
# We create/find a "📅 Daily Log" database for visibility in Notion
_notion_db_id  = None
_notion_row_id = None   # today's row id

DAILY_PROP_MAP = {
    "m-rise-1":"💧 Water","m-rise-2":"🚫 No Phone","m-rise-3":"🪟 Sunlight",
    "m-rise-4":"🌬️ Breathing","m-rise-5":"🧊 Cold Shower",
    "m-gnd-1":"🧘 Meditate","m-gnd-2":"📓 Journaling","m-gnd-3":"🙏 Gratitude","m-gnd-4":"💭 Intention",
    "m-ign-1":"🏃 Exercise","m-ign-2":"🥗 Breakfast","m-ign-3":"📚 Read","m-ign-4":"🎵 Podcast",
    "m-pln-1":"📅 Calendar","m-pln-2":"📋 Top 3","m-pln-3":"✉️ Email","m-pln-4":"🎯 Power Statement",
    "top3-1":"🥇 P1 Done","top3-2":"🥈 P2 Done","top3-3":"🥉 P3 Done",
    "w-std-1":"✅ Standup","w-std-2":"🔨 Plan Set","w-std-3":"🚧 Blockers","w-std-4":"📣 Team Update",
    "w-dw-1":"⚡ Deep Work 1","w-dw-2":"⚡ Deep Work 2","w-dw-3":"⚡ Deep Work 3","w-dw-4":"💡 Creative",
    "h-1":"🏋️ Workout","h-2":"💧 3L Water","h-3":"🥗 Clean Eating","h-4":"😴 Sleep 7h+","h-5":"🚶 Steps",
    "e-s-1":"✅ Top3 Done","e-s-2":"📝 Wins","e-s-3":"🎯 Tomorrow","e-s-4":"💻 Shutdown",
    "e-w-1":"📱 DND","e-w-2":"📖 Reading","e-w-3":"🧘 Wind Down","e-w-4":"😴 Lights Out",
}

def notion_get(path):
    return requests.get(f"https://api.notion.com/v1/{path}", headers=HEADERS, timeout=8)

def notion_post(path, body):
    return requests.post(f"https://api.notion.com/v1/{path}", headers=HEADERS, json=body, timeout=8)

def notion_patch(path, body):
    return requests.patch(f"https://api.notion.com/v1/{path}", headers=HEADERS, json=body, timeout=8)

def get_or_create_db():
    global _notion_db_id
    if _notion_db_id: return _notion_db_id

    # Search for existing "📅 Daily Log"
    r = notion_post("search", {"query": "📅 Daily Log", "filter": {"value": "database", "property": "object"}})
    if r.ok:
        for db in r.json().get("results", []):
            t = db.get("title", [])
            if t and "Daily Log" in t[0].get("plain_text", ""):
                _notion_db_id = db["id"]
                return _notion_db_id

    # Create
    props = {"Day": {"title": {}}, "Date": {"date": {}}}
    for label in DAILY_PROP_MAP.values():
        props[label] = {"checkbox": {}}
    r = notion_post("databases", {
        "parent": {"type": "page_id", "page_id": HOME_PAGE_ID},
        "icon":   {"type": "emoji", "emoji": "📅"},
        "title":  [{"type": "text", "text": {"content": "📅 Daily Log"}}],
        "properties": props,
    })
    if r.ok:
        _notion_db_id = r.json()["id"]
        print(f"   ✅ Created Daily Log DB")
    else:
        print(f"   ⚠️  DB create failed: {r.text[:100]}")
    return _notion_db_id

def get_or_create_today_row():
    global _notion_row_id
    if _notion_row_id: return _notion_row_id

    db_id = get_or_create_db()
    if not db_id: return None

    today = today_str()
    # Query for today
    r = notion_post(f"databases/{db_id}/query", {
        "filter": {"property": "Date", "date": {"equals": today}}
    })
    if r.ok and r.json().get("results"):
        _notion_row_id = r.json()["results"][0]["id"]
        return _notion_row_id

    # Create today's row
    r = notion_post("pages", {
        "parent": {"database_id": db_id},
        "properties": {
            "Day":  {"title": [{"type": "text", "text": {"content": today}}]},
            "Date": {"date": {"start": today}},
        }
    })
    if r.ok:
        _notion_row_id = r.json()["id"]
        print(f"   ✅ New daily row: {today}")
    else:
        print(f"   ⚠️  Row create failed: {r.text[:100]}")
    return _notion_row_id

def sync_check_to_notion(key, checked):
    period = period_of(key)
    
    if period == 'daily':
        label = DAILY_PROP_MAP.get(key)
        if not label: return
        row_id = get_or_create_today_row()
        if not row_id: return
        notion_patch(f"pages/{row_id}", {"properties": {label: {"checkbox": checked}}})
        
    elif period == 'weekly':
        if not _db_ids.get("weekly_db"): return
        w_db = _db_ids["weekly_db"]
        wk = week_str()
        r = notion_post(f"databases/{w_db}/query", {"filter": {"property": "Week", "title": {"equals": wk}}})
        if r.ok and r.json().get("results"):
            row = r.json()["results"][0]["id"]
            # count total checked weekly
            c = sum(1 for k in WEEKLY_KEYS if state.get(k))
            pct = c / len(WEEKLY_KEYS)
            notion_patch(f"pages/{row}", {"properties": {"Completion %": {"number": pct}}})
            
    elif period == 'monthly':
        if not _db_ids.get("monthly_db"): return
        m_db = _db_ids["monthly_db"]
        mo = month_str()
        # Find row by contains date (Month label)
        r = notion_post(f"databases/{m_db}/query", {})
        target_row = None
        if r.ok:
            for res in r.json().get("results", []):
                prop_month = res["properties"].get("Month", {})
                title_arr = prop_month.get("title", [])
                t = title_arr[0].get("plain_text", "") if title_arr else ""
                if mo[:7] in t:
                    target_row = res["id"]
                    break
        if target_row:
            c = sum(1 for k in MONTHLY_KEYS if state.get(k))
            pct = c / len(MONTHLY_KEYS)
            notion_patch(f"pages/{target_row}", {"properties": {"Progress %": {"number": pct}}})

# ── BACKGROUND NOTION SYNC ───────────────────────────────────────────────────
_sync_queue = []
_sync_lock  = threading.Lock()

def sync_worker():
    while True:
        time.sleep(0.5)
        with _sync_lock:
            items = _sync_queue[:]
            _sync_queue.clear()
        for key, checked in items:
            try: sync_check_to_notion(key, checked)
            except Exception as e: print(f"   ⚠️  Sync err: {e}")

threading.Thread(target=sync_worker, daemon=True).start()

# ── ROUTES ───────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return send_file(os.path.join(SERVE_DIR, "index.html"))

@app.route("/<path:filename>")
def static_files(filename):
    return send_from_directory(SERVE_DIR, filename)

@app.route("/api/ping")
def ping():
    return jsonify({"ok": True, "time": str(datetime.datetime.now()), "cost": "$0"})

@app.route("/api/state")
def get_state():
    s = load_state()
    clean = {k: v for k, v in s.items() if not k.startswith('_')}
    return jsonify({
        "ok": True,
        "state": clean,
        "periods": {"daily": today_str(), "week": week_str(), "month": month_str()},
    })

@app.route("/api/check", methods=["POST"])
def check_item():
    global state
    data    = request.get_json()
    key     = data.get("key", "")
    checked = bool(data.get("checked", False))
    state[key] = checked
    save_state(state)
    with _sync_lock:
        _sync_queue.append((key, checked))
    return jsonify({"ok": True, "key": key, "checked": checked})

@app.route("/api/text", methods=["POST"])
def save_text():
    data  = request.get_json()
    key   = data.get("key", "")
    value = data.get("value", "")
    state[f"text:{key}"] = value
    save_state(state)
    return jsonify({"ok": True})

# ── PROJECT / TASK DB MAP ────────────────────────────────────────────────────
PROJECTS_DB = _db_ids.get("projects_db")
TASKS_DB    = _db_ids.get("tasks_db")

# ── PROJECTS API ─────────────────────────────────────────────────────────────
def parse_select(prop): return prop.get("select", {}).get("name", "") if prop else ""
def parse_title(prop):  return prop.get("title", [{}])[0].get("plain_text", "") if prop else ""
def parse_rt(prop):     return prop.get("rich_text", [{}])[0].get("plain_text", "") if prop and prop.get("rich_text") else ""
def parse_num(prop):    return prop.get("number") if prop else None
def parse_date(prop):   return prop.get("date", {}).get("start", "") if prop and prop.get("date") else ""
def parse_check(prop):  return prop.get("checkbox", False) if prop else False

@app.route("/api/projects")
def list_projects():
    if not PROJECTS_DB:
        return jsonify({"ok": False, "error": "Run setup_projects.py first"}), 400
    r = notion_post(f"databases/{PROJECTS_DB}/query", {"sorts": [{"property": "Status", "direction": "ascending"}]})
    if not r.ok:
        return jsonify({"ok": False, "error": r.text[:200]}), 500
    projects = []
    for p in r.json().get("results", []):
        props = p.get("properties", {})
        progress = parse_num(props.get("Progress")) or 0
        projects.append({
            "id":          p["id"],
            "name":        parse_title(props.get("Name")),
            "category":    parse_select(props.get("Category")),
            "status":      parse_select(props.get("Status")),
            "priority":    parse_select(props.get("Priority")),
            "progress":    round(progress * 100) if progress <= 1 else round(progress),
            "due":         parse_date(props.get("Due Date")),
            "description": parse_rt(props.get("Description")),
            "url":         p.get("url", ""),
        })
    return jsonify({"ok": True, "projects": projects})

@app.route("/api/projects", methods=["POST"])
def create_project():
    if not PROJECTS_DB: return jsonify({"ok": False}), 400
    d = request.get_json()
    props = {
        "Name":     {"title": [{"type": "text", "text": {"content": d.get("name","New Project")}}]},
        "Category": {"select": {"name": d.get("category","💼 Work")}},
        "Status":   {"select": {"name": d.get("status","🔵 Planning")}},
        "Priority": {"select": {"name": d.get("priority","📌 Medium")}},
        "Progress": {"number": 0},
    }
    if d.get("due"):         props["Due Date"]    = {"date": {"start": d["due"]}}
    if d.get("description"): props["Description"] = {"rich_text": [{"type": "text", "text": {"content": d["description"]}}]}
    r = notion_post("pages", {"parent": {"database_id": PROJECTS_DB}, "properties": props})
    if not r.ok: return jsonify({"ok": False, "error": r.text[:200]}), 500
    p = r.json()
    return jsonify({"ok": True, "id": p["id"]})

@app.route("/api/projects/<project_id>", methods=["PATCH"])
def update_project(project_id):
    d = request.get_json()
    props = {}
    if "status"   in d: props["Status"]   = {"select": {"name": d["status"]}}
    if "progress" in d: props["Progress"] = {"number": d["progress"] / 100.0}
    if "name"     in d: props["Name"]     = {"title": [{"type": "text", "text": {"content": d["name"]}}]}
    r = notion_patch(f"pages/{project_id}", {"properties": props})
    return jsonify({"ok": r.ok})

# ── TASKS API ────────────────────────────────────────────────────────────────
def recalc_project_progress(project_id):
    """Recalculate and update progress % for a project based on done tasks."""
    if not TASKS_DB: return
    r = notion_post(f"databases/{TASKS_DB}/query", {
        "filter": {"property": "Project", "relation": {"contains": project_id}}
    })
    if not r.ok: return
    results = r.json().get("results", [])
    total = len([t for t in results if not parse_check(t["properties"].get("Is Subtask"))])
    done  = len([t for t in results if not parse_check(t["properties"].get("Is Subtask"))
                 and parse_select(t["properties"].get("Status")) == "✅ Done"])
    pct = (done / total) if total > 0 else 0
    notion_patch(f"pages/{project_id}", {"properties": {"Progress": {"number": pct}}})
    return round(pct * 100)

@app.route("/api/tasks/<project_id>")
def list_tasks(project_id):
    if not TASKS_DB: return jsonify({"ok": False}), 400
    r = notion_post(f"databases/{TASKS_DB}/query", {
        "filter": {"property": "Project", "relation": {"contains": project_id}},
        "sorts":  [{"property": "Is Subtask", "direction": "ascending"},
                   {"property": "Priority",   "direction": "ascending"}]
    })
    if not r.ok: return jsonify({"ok": False, "error": r.text[:100]}), 500
    tasks = []
    for t in r.json().get("results", []):
        props = t.get("properties", {})
        tasks.append({
            "id":         t["id"],
            "name":       parse_title(props.get("Task")),
            "status":     parse_select(props.get("Status")),
            "priority":   parse_select(props.get("Priority")),
            "due":        parse_date(props.get("Due Date")),
            "is_subtask": parse_check(props.get("Is Subtask")),
            "parent_id":  parse_rt(props.get("Parent Task")),
            "notes":      parse_rt(props.get("Notes")),
            "done":       parse_select(props.get("Status")) == "✅ Done",
            "url":        t.get("url", ""),
        })
    return jsonify({"ok": True, "tasks": tasks})

@app.route("/api/tasks", methods=["POST"])
def create_task():
    if not TASKS_DB: return jsonify({"ok": False}), 400
    d = request.get_json()
    is_sub = bool(d.get("parent_id"))
    props = {
        "Task":       {"title": [{"type": "text", "text": {"content": d.get("name","New Task")}}]},
        "Status":     {"select": {"name": "⬜ To Do"}},
        "Priority":   {"select": {"name": d.get("priority","📌 Medium")}},
        "Is Subtask": {"checkbox": is_sub},
    }
    if d.get("project_id"): props["Project"]     = {"relation": [{"id": d["project_id"]}]}
    if d.get("due"):        props["Due Date"]    = {"date": {"start": d["due"]}}
    if d.get("parent_id"):  props["Parent Task"] = {"rich_text": [{"type": "text", "text": {"content": d["parent_id"]}}]}
    r = notion_post("pages", {"parent": {"database_id": TASKS_DB}, "properties": props})
    if not r.ok: return jsonify({"ok": False, "error": r.text[:200]}), 500
    task = r.json()
    if d.get("project_id"):
        pct = recalc_project_progress(d["project_id"])
        return jsonify({"ok": True, "id": task["id"], "progress": pct})
    return jsonify({"ok": True, "id": task["id"]})

@app.route("/api/tasks/<task_id>", methods=["PATCH"])
def update_task(task_id):
    d      = request.get_json()
    props  = {}
    done   = d.get("done")
    if done is not None:
        props["Status"] = {"select": {"name": "✅ Done" if done else "⬜ To Do"}}
    if "name"     in d: props["Task"]     = {"title": [{"type": "text", "text": {"content": d["name"]}}]}
    if "priority" in d: props["Priority"] = {"select": {"name": d["priority"]}}
    if "status"   in d: props["Status"]   = {"select": {"name": d["status"]}}
    r = notion_patch(f"pages/{task_id}", {"properties": props})
    project_id = d.get("project_id")
    pct = recalc_project_progress(project_id) if project_id else None
    return jsonify({"ok": r.ok, "progress": pct})

@app.route("/api/tasks/<task_id>", methods=["DELETE"])
def delete_task(task_id):
    r = notion_patch(f"pages/{task_id}", {"archived": True})
    project_id = request.args.get("project_id")
    pct = recalc_project_progress(project_id) if project_id else None
    return jsonify({"ok": r.ok, "progress": pct})

# ── YEARLY GOALS API ─────────────────────────────────────────────────────────
@app.route("/api/yearly")
def get_yearly_goals():
    YEARLY_DB = _db_ids.get("yearly_db")
    if not YEARLY_DB:
        return jsonify({"ok": False, "error": "Run setup_periods.py first"}), 400
    r = notion_post(f"databases/{YEARLY_DB}/query", {
        "sorts": [{"property": "Category", "direction": "ascending"}]
    })
    if not r.ok:
        return jsonify({"ok": False, "error": r.text[:200]}), 500
    goals = []
    for g in r.json().get("results", []):
        props = g.get("properties", {})
        pct   = parse_num(props.get("Progress")) or 0
        goals.append({
            "id":       g["id"],
            "name":     parse_title(props.get("Goal")),
            "category": parse_select(props.get("Category")),
            "status":   parse_select(props.get("Status")),
            "progress": pct,
            "why":      parse_rt(props.get("Why (Purpose)")),
            "url":      g.get("url", ""),
        })
    return jsonify({"ok": True, "goals": goals})

# ── STARTUP ──────────────────────────────────────────────────────────────────
def open_browser():
    time.sleep(1.2)
    import webbrowser
    webbrowser.open(f"http://localhost:{PORT}")

if __name__ == "__main__":
    print("\n🌑  LIFE OS — LOCAL SERVER")
    print("━" * 44)
    print(f"🌐  App:    http://localhost:{PORT}")
    print(f"💰  Cost:   $0 — completely free")
    print(f"📊  Notion: syncing in background")
    print("━" * 44)
    print("⚙️   Pre-connecting to Notion...")
    try:
        get_or_create_db()
        get_or_create_today_row()
        print("✅  Notion ready!\n")
    except Exception as e:
        print(f"⚠️  Notion init: {e} — will retry on first check\n")

    print(f"🚀  Opening http://localhost:{PORT}...")
    threading.Thread(target=open_browser, daemon=True).start()
    print("   CTRL+C to stop\n")
    app.run(host="0.0.0.0", port=PORT, debug=False, use_reloader=False)

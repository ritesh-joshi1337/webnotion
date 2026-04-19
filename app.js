/* =====================================================
   🦇 LIFE OS — GOTHAM EDITION
   Darkness is not the absence of light.
   It is the presence of Batman.
   ===================================================== */

const API = "http://localhost:5001/api";
let SERVER_ONLINE = false;

// ── BATMAN WISDOM ────────────────────────────────────
const BATMAN_QUOTES = {
  hero: [
    "I am the Dark Knight.\nThis is your mission briefing, soldier.",
    "Gotham never sleeps.\nNeither should your ambitions.",
    "It's not who I am underneath\nbut what I DO that defines me.",
    "The night belongs to the prepared.\nAre you prepared?",
  ],
  morning: [
    "Rise before the city does.\nThat is how you stay one step ahead.",
    "No excuses. No delays. Rise.\nThe mission begins at dawn.",
    "A detective's edge is discipline.\nNot talent. Not luck. Discipline.",
    "Every morning is a second chance.\nDon't waste the gift.",
  ],
  work: [
    "Batman always has a plan.\nAlways. Do you have yours?",
    "The mission doesn't end\nuntil the work is done.",
    "Efficiency is the weapon\nof the truly prepared.",
    "Focus like your city\ndepends on it. It does.",
  ],
  personal: [
    "A weak body cannot house\na disciplined mind. Train it.",
    "The bat-suit only fits the dedicated.\nEarn it. Every single day.",
    "Rest is not weakness.\nIt is tactical recovery.",
  ],
  evening: [
    "Review the mission.\nLearn. Adapt. Prepare for tomorrow.",
    "The night is for reflection.\nWhat did today teach you?",
    "A detective never stops\nanalysing. Even in rest.",
    "Log your wins. Acknowledge\nyour losses. Become better.",
  ],
  goals: [
    "Batman always has contingency plans.\nThese are yours.",
    "Goals without systems are wishes.\nBuild the system. Execute.",
    "The city needs its guardian.\nBe yours.",
    "I don't believe in coincidences.\nI believe in cause and effect.",
  ],
  yearly: [
    "One year. Six pillars.\nOne legendary outcome.",
    "Gotham was not saved in a day.\nNeither are great lives.",
    "Your yearly goals are your oath.\nKeep them. Break them for no one.",
  ],
  projects: [
    "Every villain underestimated me.\nDon't underestimate your work.",
    "Projects are open cases.\nClose them. All of them.",
    "The Bat-computer runs 24/7.\nSo should your focus.",
    "Plan the mission. Work the plan.\nAdjust. Never quit.",
  ],
};

// Legacy quotes array (used by daily quote)
const quotes = [
  "I am the Dark Knight. This is your daily mission. Execute without fear.",
  "It's not who I am underneath — it's what I do that defines me.",
  "Gotham needed a hero. You need a system. Build one.",
  "A detective never stops learning. What will you master today?",
  "The night is darkest just before the dawn. Keep going.",
  "Every villain underestimated Batman. Don't underestimate yourself.",
  "I don't wait for inspiration. I train, prepare, and act.",
];



// ── LOCAL STORAGE FALLBACK ───────────────────────────
const TODAY    = new Date().toISOString().slice(0, 10);
const WEEKNUM  = (() => {
  const d = new Date(); const day = d.getDay() || 7;
  d.setDate(d.getDate() + 4 - day);
  const y = new Date(Date.UTC(d.getFullYear(), 0, 1));
  return `${d.getFullYear()}-W${Math.ceil((((d - y) / 864e5) + 1) / 7)}`;
})();
const MONTHNUM = new Date().toISOString().slice(0, 7);

const WEEKLY_KEYS  = new Set(['w-wk-1','w-wk-2','w-wk-3','w-wk-4','w-lrn-1','w-lrn-2','w-lrn-3','w-lrn-4','mh-1','mh-2','mh-3','mh-4']);
const MONTHLY_KEYS = new Set(['g-h-1','g-h-2','g-h-3','g-h-4','g-c-1','g-c-2','g-c-3','g-c-4','g-f-1','g-f-2','g-f-3','g-f-4']);

function periodPrefix(key) {
  if (MONTHLY_KEYS.has(key)) return MONTHNUM;
  if (WEEKLY_KEYS.has(key))  return WEEKNUM;
  return TODAY;
}
function localKey(key)     { return `${periodPrefix(key)}:${key}`; }
function saveLocal(k, v)   { localStorage.setItem(localKey(k), v ? '1' : '0'); }
function loadLocal(k)      { return localStorage.getItem(localKey(k)) === '1'; }
function saveText(k, v)    { localStorage.setItem(`text:${k}`, v); }
function loadText(k)       { return localStorage.getItem(`text:${k}`) || ''; }

// ── TOAST ────────────────────────────────────────────
function showToast(msg, type = 'default') {
  const t = document.getElementById('toast');
  t.textContent = msg;
  t.style.borderColor = type === 'success' ? 'rgba(16,185,129,0.4)' :
                        type === 'notion'  ? 'rgba(168,85,247,0.4)' :
                        'rgba(255,255,255,0.15)';
  t.classList.add('show');
  clearTimeout(t._tid);
  t._tid = setTimeout(() => t.classList.remove('show'), 2800);
}

// ── SERVER STATUS INDICATOR ──────────────────────────
function setServerStatus(online) {
  SERVER_ONLINE = online;
  const dot = document.getElementById('serverDot');
  const lbl = document.getElementById('serverLabel');
  if (!dot) return;
  dot.style.background = online ? '#10b981' : '#f59e0b';
  lbl.textContent = online ? 'Notion Live' : 'Offline (local)';
  lbl.style.color  = online ? '#10b981' : '#f59e0b';
}

// ── NOTION API CALLS ─────────────────────────────────
async function fetchNotionState() {
  try {
    const res = await fetch(`${API}/state`, { signal: AbortSignal.timeout(4000) });
    if (!res.ok) throw new Error('bad response');
    const data = await res.json();
    setServerStatus(true);
    return data.state || {};
  } catch {
    setServerStatus(false);
    return null;
  }
}

async function pushCheck(key, checked) {
  if (!SERVER_ONLINE) return;
  try {
    await fetch(`${API}/check`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ key, checked }),
      signal: AbortSignal.timeout(5000),
    });
  } catch {
    // Silent fail — local state already saved
  }
}

// ── CONFETTI ─────────────────────────────────────────
const COLORS = ['#a855f7','#7c3aed','#f59e0b','#10b981','#ec4899','#60a5fa'];
function launchConfetti(count = 60) {
  const container = document.getElementById('confetti-container');
  for (let i = 0; i < count; i++) {
    const el = document.createElement('div');
    el.className = 'confetti-piece';
    const size = Math.random() * 10 + 6;
    el.style.cssText = `
      left:${Math.random()*100}%;width:${size}px;height:${size}px;
      background:${COLORS[Math.floor(Math.random()*COLORS.length)]};
      border-radius:${Math.random()>0.5?'50%':'2px'};
      animation-duration:${Math.random()*2.5+1.5}s;
      animation-delay:${Math.random()*0.8}s;`;
    container.appendChild(el);
    el.addEventListener('animationend', () => el.remove());
  }
}

// ── PROGRESS BARS ────────────────────────────────────
function updateGroupBar(groupId) {
  const group = document.querySelector(`[data-group="${groupId}"]`);
  if (!group) return;
  const total   = group.querySelectorAll('input[type="checkbox"]').length;
  const checked = group.querySelectorAll('input[type="checkbox"]:checked').length;
  const pct     = total ? (checked / total) * 100 : 0;
  const bar     = document.getElementById(`bar-${groupId}`);
  if (bar) bar.style.width = pct + '%';
  if (pct === 100 && total > 0) {
    launchConfetti(40);
    showToast('🔥 Section complete! Unstoppable!', 'success');
  }
  return { checked, total };
}

// ── OVERALL PROGRESS RINGS ───────────────────────────
const DAILY_GROUPS   = ['morning-rise','morning-ground','morning-ignite','morning-plan','work-standup','work-deep','health-daily','evening-shut','evening-wind'];
const WEEKLY_GROUPS  = ['work-weekly','work-learn','mental-weekly'];
const MONTHLY_GROUPS = ['goal-health','goal-career','goal-finance'];

function updateRings() {
  const CIRC = 2 * Math.PI * 50;
  function calcPct(groups) {
    let total = 0, checked = 0;
    groups.forEach(g => {
      const el = document.querySelector(`[data-group="${g}"]`);
      if (!el) return;
      total   += el.querySelectorAll('input[type="checkbox"]').length;
      checked += el.querySelectorAll('input[type="checkbox"]:checked').length;
    });
    return total ? Math.round((checked / total) * 100) : 0;
  }

  function setRing(circId, pctId, pct) {
    const c = document.getElementById(circId);
    const l = document.getElementById(pctId);
    if (c) c.style.strokeDashoffset = CIRC * (1 - pct / 100);
    if (l) l.textContent = pct + '%';
  }

  setRing('dailyRingCircle',   'dailyPct',   calcPct(DAILY_GROUPS));
  setRing('weeklyRingCircle',  'weeklyPct',  calcPct(WEEKLY_GROUPS));
  setRing('monthlyRingCircle', 'monthlyPct', calcPct(MONTHLY_GROUPS));

  // Mission bars
  [['goal-health','mb-health','mb-health-pct'],
   ['goal-career','mb-career','mb-career-pct'],
   ['goal-finance','mb-finance','mb-finance-pct']].forEach(([gid, barId, lblId]) => {
    const g = document.querySelector(`[data-group="${gid}"]`);
    if (!g) return;
    const tot = g.querySelectorAll('input').length;
    const chk = g.querySelectorAll('input:checked').length;
    const pct = tot ? Math.round((chk/tot)*100) : 0;
    const bar = document.getElementById(barId);
    const lbl = document.getElementById(lblId);
    if (bar) bar.style.width = pct + '%';
    if (lbl) lbl.textContent = pct + '%';
  });
}

// ── APPLY STATE TO CHECKBOXES ────────────────────────
function applyState(state) {
  Object.entries(state).forEach(([key, checked]) => {
    const box = document.querySelector(`input[data-key="${key}"]`);
    if (box && box.checked !== checked) {
      box.checked = checked;
      saveLocal(key, checked);
    }
  });
  document.querySelectorAll('.checklist').forEach(g => updateGroupBar(g.dataset.group));
  updateRings();
}

// ── INIT CHECKBOXES ──────────────────────────────────
function initCheckboxes() {
  document.querySelectorAll('.checklist').forEach(group => {
    const groupId = group.dataset.group;
    group.querySelectorAll('input[type="checkbox"]').forEach(box => {
      const key = box.dataset.key;
      box.checked = loadLocal(key);   // start from localStorage
      box.addEventListener('change', () => {
        saveLocal(key, box.checked);
        updateGroupBar(groupId);
        updateRings();
        pushCheck(key, box.checked);  // async Notion sync
        if (SERVER_ONLINE && box.checked) showToast('✅ Saved to Notion', 'notion');

        // Card glow effect
        if (box.checked) {
          const card = box.closest('.phase-card,.glass-card,.top3-card');
          if (card) {
            card.style.boxShadow = '0 0 36px rgba(168,85,247,0.35)';
            setTimeout(() => card.style.boxShadow = '', 500);
          }
        }
      });
    });
    updateGroupBar(groupId);
  });
}

// ── EDITABLE TEXT ────────────────────────────────────
function initEditableTexts() {
  document.querySelectorAll('[contenteditable="true"][data-key]').forEach(el => {
    const key = el.dataset.key;
    const saved = loadText(key);
    if (saved) el.textContent = saved;
    el.addEventListener('input', () => saveText(key, el.textContent));
  });
}

// ── GOTHAM ANIMATION ENGINE ───────────────────────────
function initParticles() {
  // Removed unoptimized canvas engine causing UI hangs.
  // Graphics are now handled efficiently via CSS & HTML5 Video Live Wallpaper.
}



// ── CLICK BAT RIPPLE ─────────────────────────────────
function initClickEffects() {
  document.addEventListener('click', e => {
    // Skip if clicking on interactive elements
    if (e.target.matches('input,button,a,select,textarea,[contenteditable]')) return;
    const ripple = document.createElement('div');
    ripple.className = 'bat-ripple';
    ripple.style.left = e.clientX + 'px';
    ripple.style.top  = e.clientY + 'px';
    document.body.appendChild(ripple);
    ripple.addEventListener('animationend', () => ripple.remove());

    // Second larger ripple
    const r2 = document.createElement('div');
    r2.className = 'bat-ripple';
    r2.style.left = e.clientX + 'px';
    r2.style.top  = e.clientY + 'px';
    r2.style.animationDelay = '0.1s';
    r2.style.borderColor = 'rgba(255,255,255,0.3)';
    document.body.appendChild(r2);
    r2.addEventListener('animationend', () => r2.remove());
  });
}

// ── BATMAN AI GUIDE ───────────────────────────────────
let guideHidden = false;
let currentSection = 'hero';
let typewriterTimeout = null;

function initBatmanGuide() {
  const panel = document.getElementById('batman-guide');
  if (!panel) return;

  // Section detection for context-aware quotes
  const sectionObs = new IntersectionObserver(entries => {
    entries.forEach(e => {
      if (e.isIntersecting && e.intersectionRatio > 0.3) {
        const id = e.target.id;
        if (BATMAN_QUOTES[id]) {
          currentSection = id;
          speakBatman(id);
        }
      }
    });
  }, { threshold: 0.3 });

  document.querySelectorAll('section[id]').forEach(s => sectionObs.observe(s));

  // Initial quote after 2.5s
  setTimeout(() => speakBatman('hero'), 2500);

  // Avatar click: new quote
  const avatar = document.getElementById('batman-avatar');
  if (avatar) avatar.addEventListener('click', () => speakBatman(currentSection, true));

  // Toggle
  const toggle = document.getElementById('guide-toggle');
  if (toggle) toggle.addEventListener('click', e => {
    e.stopPropagation();
    guideHidden = !guideHidden;
    const speech = document.getElementById('batman-speech');
    if (speech) speech.style.display = guideHidden ? 'none' : 'block';
    toggle.textContent = guideHidden ? '[show]' : '[hide]';
  });
}

function speakBatman(section, forceNew = false) {
  const pool = BATMAN_QUOTES[section] || BATMAN_QUOTES.hero;
  const pick = pool[Math.floor(Math.random() * pool.length)];
  typewriteQuote(pick);
}

function typewriteQuote(text) {
  const el = document.getElementById('batman-quote-text');
  if (!el) return;
  if (typewriterTimeout) clearTimeout(typewriterTimeout);
  el.textContent = '';
  let i = 0;
  const chars = text.split('');
  const type = () => {
    if (i < chars.length) {
      el.textContent += chars[i] === '\n' ? '\n' : chars[i];
      if (chars[i] === '\n') {
        const br = document.createElement('br');
        el.appendChild(br);
        el.textContent = el.textContent;
      }
      el.innerHTML = text.substring(0, i + 1).replace(/\n/g, '<br>');
      i++;
      typewriterTimeout = setTimeout(type, chars[i - 1] === '.' ? 80 : chars[i-1] === ',' ? 60 : 28);
    }
  };
  type();
}

// ── SCROLL REVEAL ─────────────────────────────────────
function initScrollReveal() {
  const items = document.querySelectorAll('.reveal');
  const obs = new IntersectionObserver(entries => {
    entries.forEach((e, i) => {
      if (e.isIntersecting) {
        setTimeout(() => e.target.classList.add('visible'), i * 60);
        obs.unobserve(e.target);
      }
    });
  }, { threshold: 0.05, rootMargin: '0px 0px -50px 0px' });
  items.forEach(el => obs.observe(el));
  setTimeout(() => items.forEach((el, i) => { if (!el.classList.contains('visible')) setTimeout(() => el.classList.add('visible'), i * 40); }), 500);
}

// ── NAV ACTIVE ────────────────────────────────────────
function initNavActive() {
  const links = document.querySelectorAll('.nav-link');
  const obs = new IntersectionObserver(entries => {
    entries.forEach(e => {
      if (e.isIntersecting) {
        links.forEach(l => l.classList.remove('active'));
        const l = document.querySelector(`.nav-link[href="#${e.target.id}"]`);
        if (l) l.classList.add('active');
      }
    });
  }, { threshold: 0.3 });
  document.querySelectorAll('section[id]').forEach(s => obs.observe(s));
}

// ── GLITCH HEADINGS ───────────────────────────────────
function initGlitch() {
  const title = document.querySelector('.gradient-text');
  if (!title) return;
  setInterval(() => {
    title.style.textShadow = `${Math.random()*6-3}px 0 rgba(255,255,255,0.5), ${Math.random()*4-2}px 0 rgba(200,200,200,0.3)`;
    setTimeout(() => title.style.textShadow = '', 80);
  }, Math.random() * 4000 + 2000);
}

// ── DATES ─────────────────────────────────────────────
function initDates() {
  const now = new Date();
  const ds = now.toLocaleDateString('en-IN', { weekday:'long', year:'numeric', month:'long', day:'numeric' });
  const navDate = document.getElementById('navDate');
  const footer  = document.getElementById('footerDate');
  if (navDate) navDate.textContent = ds;
  if (footer)  footer.textContent  = ds;
  const qEl = document.getElementById('dailyQuote');
  if (qEl) qEl.textContent = quotes[now.getDate() % quotes.length];
}

// ── AUTO-REFRESH FROM NOTION ──────────────────────────
async function syncFromNotion() {
  const state = await fetchNotionState();
  if (state) { applyState(state); showToast('🦇 Synced from Notion'); }
}



// ── PROJECTS ─────────────────────────────────────────
const CAT_COLORS = {
  '💼 Work':     '#FFFFFF',
  '🏠 Personal': '#CCCCCC',
  '🏋️ Health':   '#AAAAAA',
  '📚 Learning': '#EEEEEE',
  '💰 Finance':  '#888888',
};
const PRI_CLASS = {
  '🔥 Critical':'badge-priority-critical',
  '⚡ High':    'badge-priority-high',
  '📌 Medium':  'badge-priority-medium',
  '💤 Low':     'badge-priority-low',
};

async function loadProjects() {
  const loading = document.getElementById('projects-loading');
  const grid    = document.getElementById('projects-grid');
  if (loading) loading.style.display = 'block';
  if (grid)    grid.innerHTML = '';
  try {
    const res  = await fetch(`${API}/projects`, { signal: AbortSignal.timeout(8000) });
    const data = await res.json();
    if (!data.ok || !data.projects.length) {
      if (loading) loading.innerHTML = '<p style="color:var(--text-muted)">No projects yet. Click + New Project!</p>';
      return;
    }
    if (loading) loading.style.display = 'none';
    data.projects.forEach(p => grid.appendChild(buildProjectCard(p)));
  } catch(e) {
    if (loading) loading.innerHTML = '<p style="color:var(--text-muted)">⚠️ Could not load — is the server running?</p>';
  }
}

function buildProjectCard(p) {
  const color   = CAT_COLORS[p.category] || '#a855f7';
  const CIRC    = 2 * Math.PI * 26; // r=26
  const offset  = CIRC * (1 - (p.progress || 0) / 100);
  const priCls  = PRI_CLASS[p.priority] || 'badge-priority-medium';
  const dueStr  = p.due ? `📅 Due ${new Date(p.due).toLocaleDateString('en-IN',{day:'numeric',month:'short',year:'numeric'})}` : '';

  const card = document.createElement('div');
  card.className = 'project-card reveal';
  card.dataset.id = p.id;
  card.innerHTML = `
    <div class="project-card-top">
      <div class="project-card-header">
        <div class="project-ring-wrap">
          <svg class="project-ring" width="64" height="64" viewBox="0 0 64 64">
            <circle class="project-ring-bg"   cx="32" cy="32" r="26"/>
            <circle class="project-ring-fill" cx="32" cy="32" r="26"
              style="stroke:${color};stroke-dashoffset:${CIRC};filter:drop-shadow(0 0 4px ${color})"
              data-target="${offset}" data-circ="${CIRC}"/>
          </svg>
          <div class="project-ring-pct">
            <span>${p.progress}%</span>
            <small>done</small>
          </div>
        </div>
        <div class="project-info">
          <div class="project-name" title="${p.name}">${p.name}</div>
          <div class="project-badges">
            <span class="badge badge-cat">${p.category}</span>
            <span class="badge badge-status">${p.status}</span>
            <span class="badge ${priCls}">${p.priority}</span>
          </div>
        </div>
      </div>
      ${p.description ? `<p class="project-desc">${p.description}</p>` : ''}
      ${dueStr ? `<p class="project-due">${dueStr}</p>` : ''}
    </div>
    <div class="project-actions">
      <button class="btn-expand" onclick="toggleTasks('${p.id}',this)">📋 Show Tasks</button>
      <button class="btn-add-task" onclick="openAddTask('${p.id}')">＋ Task</button>
      ${p.url ? `<a class="btn-open-notion" href="${p.url}" target="_blank">↗</a>` : ''}
    </div>
    <div class="task-list" id="tasks-${p.id}"></div>`;

  // Animate ring after render
  setTimeout(() => {
    const fill = card.querySelector('.project-ring-fill');
    if (fill) fill.style.strokeDashoffset = offset;
  }, 200);

  return card;
}

async function toggleTasks(projectId, btn) {
  const list = document.getElementById(`tasks-${projectId}`);
  if (!list) return;
  if (list.classList.contains('open')) {
    list.classList.remove('open');
    btn.textContent = '📋 Show Tasks';
    return;
  }
  btn.textContent = '⏳ Loading…';
  try {
    const res  = await fetch(`${API}/tasks/${projectId}`, { signal: AbortSignal.timeout(8000) });
    const data = await res.json();
    if (data.ok) renderTaskList(list, data.tasks, projectId);
  } catch { list.innerHTML = '<p style="padding:16px;color:var(--text-muted);font-size:.8rem">⚠️ Failed to load tasks</p>'; }
  list.classList.add('open');
  btn.textContent = '📋 Hide Tasks';
}

function renderTaskList(container, tasks, projectId) {
  const parents = tasks.filter(t => !t.is_subtask);
  const subs    = tasks.filter(t => t.is_subtask);
  let html = '';
  parents.forEach(t => {
    html += taskHTML(t, projectId, false);
    subs.filter(s => s.parent_id === t.id).forEach(s => { html += taskHTML(s, projectId, true); });
  });
  html += `<div class="task-list-footer">
    <button class="btn-add-subtask" onclick="openAddTask('${projectId}')">＋ Add task…</button>
  </div>`;
  container.innerHTML = html;
}

function taskHTML(t, projectId, isSub) {
  const done    = t.done;
  const dueStr  = t.due ? new Date(t.due).toLocaleDateString('en-IN',{day:'numeric',month:'short'}) : '';
  const priCols = {'🔥 Critical':'#ef4444','⚡ High':'#f59e0b','📌 Medium':'#818cf8','💤 Low':'#6b7280'};
  const priColor = priCols[t.priority] || '#6b7280';
  return `
    <div class="task-item ${isSub?'subtask':''} ${done?'done':''}" data-id="${t.id}" data-project="${projectId}">
      <div class="task-check ${done?'done':''}" onclick="toggleTask('${t.id}','${projectId}',this)"></div>
      <span class="task-name">${t.name}</span>
      <span class="task-pri" style="color:${priColor};border:1px solid ${priColor}44;background:${priColor}11">${t.priority?.split(' ')[0]||''}</span>
      ${dueStr ? `<span class="task-due">${dueStr}</span>` : ''}
      ${!isSub ? `<span class="task-add-sub" onclick="openAddTask('${projectId}','${t.id}')">+ sub</span>` : ''}
    </div>`;
}

async function toggleTask(taskId, projectId, el) {
  const isDone = !el.classList.contains('done');
  el.classList.toggle('done', isDone);
  const row = el.closest('.task-item');
  if (row) row.classList.toggle('done', isDone);
  try {
    const res  = await fetch(`${API}/tasks/${taskId}`, {
      method: 'PATCH', headers: {'Content-Type':'application/json'},
      body: JSON.stringify({ done: isDone, project_id: projectId }),
      signal: AbortSignal.timeout(8000),
    });
    const data = await res.json();
    if (data.progress !== null && data.progress !== undefined) {
      updateProjectRing(projectId, data.progress);
    }
    if (isDone) { showToast('✅ Task done — Notion updated!', 'notion'); launchConfetti(25); }
    else          showToast('↩️ Task reopened', 'default');
  } catch { showToast('⚠️ Sync failed — will retry', 'default'); }
}

function updateProjectRing(projectId, pct) {
  const card = document.querySelector(`.project-card[data-id="${projectId}"]`);
  if (!card) return;
  const fill  = card.querySelector('.project-ring-fill');
  const label = card.querySelector('.project-ring-pct span');
  if (fill) {
    const CIRC = parseFloat(fill.dataset.circ);
    fill.style.strokeDashoffset = CIRC * (1 - pct / 100);
  }
  if (label) label.textContent = pct + '%';
}

// ── MODALS ────────────────────────────────────────────
function openModal(id)  { document.getElementById(id)?.classList.add('show'); }
function closeModal(id) { document.getElementById(id)?.classList.remove('show'); }
document.addEventListener('keydown', e => { if(e.key==='Escape') { closeModal('modal-project'); closeModal('modal-task'); } });

function openAddProject() { openModal('modal-project'); document.getElementById('pj-name')?.focus(); }

function openAddTask(projectId, parentId='') {
  document.getElementById('tk-project-id').value = projectId;
  document.getElementById('tk-parent-id').value  = parentId;
  const title = document.getElementById('modal-task-title');
  if (title) title.textContent = parentId ? '↳ New Subtask' : '✅ New Task';
  openModal('modal-task');
  document.getElementById('tk-name')?.focus();
}

async function submitProject() {
  const name     = document.getElementById('pj-name').value.trim();
  if (!name) return;
  const category = document.getElementById('pj-cat').value;
  const priority = document.getElementById('pj-priority').value;
  const due      = document.getElementById('pj-due').value;
  const desc     = document.getElementById('pj-desc').value.trim();
  const btn      = document.querySelector('#modal-project .btn-modal-submit');
  btn.textContent = 'Creating…';
  try {
    const res  = await fetch(`${API}/projects`, {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({ name, category, priority, due, description: desc }),
    });
    const data = await res.json();
    if (data.ok) {
      closeModal('modal-project');
      showToast('🎉 Project created in Notion!', 'notion');
      loadProjects();
    }
  } catch { showToast('⚠️ Failed to create project', 'default'); }
  btn.textContent = 'Create Project →';
}

async function submitTask() {
  const name      = document.getElementById('tk-name').value.trim();
  if (!name) return;
  const projectId = document.getElementById('tk-project-id').value;
  const parentId  = document.getElementById('tk-parent-id').value;
  const priority  = document.getElementById('tk-priority').value;
  const due       = document.getElementById('tk-due').value;
  const btn       = document.querySelector('#modal-task .btn-modal-submit');
  btn.textContent = 'Adding…';
  try {
    const res = await fetch(`${API}/tasks`, {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({ name, project_id: projectId, parent_id: parentId, priority, due }),
    });
    const data = await res.json();
    if (data.ok) {
      closeModal('modal-task');
      showToast('✅ Task added to Notion!', 'notion');
      // Refresh task list for this project
      const list = document.getElementById(`tasks-${projectId}`);
      if (list?.classList.contains('open')) {
        const res2 = await fetch(`${API}/tasks/${projectId}`);
        const d2   = await res2.json();
        if (d2.ok) renderTaskList(list, d2.tasks, projectId);
      }
      if (data.progress !== null && data.progress !== undefined) {
        updateProjectRing(projectId, data.progress);
      }
    }
  } catch { showToast('⚠️ Failed to add task', 'default'); }
  btn.textContent = 'Add Task →';
}

// ── YEARLY GOALS ─────────────────────────────────────
const YEAR_CAT_COLORS = {
  '💼 Career':        '#a855f7',
  '🏋️ Health':        '#10b981',
  '💰 Finance':       '#FFE500',
  '📚 Learning':      '#f59e0b',
  '❤️ Relationships': '#ec4899',
  '🌱 Personal Growth':'#60a5fa',
  '🌍 Adventure':     '#34d399',
};

async function loadYearlyGoals() {
  const grid = document.getElementById('yearly-goals-grid');
  if (!grid) return;
  try {
    const res  = await fetch(`${API}/yearly`, { signal: AbortSignal.timeout(8000) });
    const data = await res.json();
    if (!data.ok || !data.goals?.length) { grid.innerHTML = '<p style="color:var(--text-muted);padding:24px">No yearly goals found.</p>'; return; }
    grid.innerHTML = '';
    data.goals.forEach(g => {
      const color   = YEAR_CAT_COLORS[g.category] || '#FFE500';
      const CIRC    = 2 * Math.PI * 26;
      const pct     = Math.round((g.progress || 0) * 100);
      const offset  = CIRC * (1 - pct / 100);
      const card    = document.createElement('div');
      card.className = 'project-card reveal';
      card.innerHTML = `
        <div class="project-card-top">
          <div class="project-card-header">
            <div class="project-ring-wrap">
              <svg class="project-ring" width="64" height="64" viewBox="0 0 64 64">
                <circle class="project-ring-bg" cx="32" cy="32" r="26"/>
                <circle class="project-ring-fill" cx="32" cy="32" r="26"
                  style="stroke:${color};stroke-dashoffset:${CIRC};filter:drop-shadow(0 0 5px ${color})"
                  data-circ="${CIRC}"/>
              </svg>
              <div class="project-ring-pct"><span>${pct}%</span><small>done</small></div>
            </div>
            <div class="project-info">
              <div class="project-name">${g.name}</div>
              <div class="project-badges">
                <span class="badge badge-cat" style="border-color:${color}44;color:${color};background:${color}11">${g.category}</span>
                <span class="badge badge-status">${g.status}</span>
              </div>
            </div>
          </div>
          ${g.why ? `<p class="project-desc">${g.why}</p>` : ''}
          <p class="project-due">📅 Target: 31 Dec 2026</p>
        </div>
        <div class="project-actions" style="border-top:1px solid rgba(255,229,0,0.08)">
          <div style="flex:1;height:4px;background:rgba(255,255,255,.06);border-radius:4px;overflow:hidden">
            <div style="height:100%;width:${pct}%;background:${color};transition:width 1s ease;border-radius:4px;box-shadow:0 0 8px ${color}66"></div>
          </div>
        </div>`;
      setTimeout(() => {
        const fill = card.querySelector('.project-ring-fill');
        if (fill) fill.style.strokeDashoffset = offset;
      }, 300);
      grid.appendChild(card);
    });
    // trigger reveal
    setTimeout(() => grid.querySelectorAll('.reveal').forEach(e => e.classList.add('visible')), 100);
  } catch(e) {
    grid.innerHTML = '<p style="color:var(--text-muted);padding:24px">⚠️ Could not load goals.</p>';
  }
}

// ── BOOT ─────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', async () => {
  initDates();
  initParticles();
  initScrollReveal();
  initCheckboxes();
  initEditableTexts();
  initNavActive();
  updateRings();
  setTimeout(updateRings, 300);
  initClickEffects();
  initBatmanGuide();
  initGlitch();

  syncFromNotion();
  setInterval(syncFromNotion, 20 * 60 * 1000);
  loadProjects();
  loadYearlyGoals();
});


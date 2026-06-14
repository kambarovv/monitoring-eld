import { useState, useEffect, createContext, useContext, useRef } from "react";

const API = import.meta.env.VITE_API_URL || "";
const AuthContext = createContext(null);
const useAuth = () => useContext(AuthContext);

async function apiFetch(path, opts = {}, token) {
  const res = await fetch(`${API}/api${path}`, {
    ...opts,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(opts.headers || {}),
    },
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

// ── Icons (inline SVG) ───────────────────────────────────────────────────────
const Icon = ({ d, size = 18 }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d={d} />
  </svg>
);
const icons = {
  dashboard: "M3 9l9-7 9 7v11a2 2 0 01-2 2H5a2 2 0 01-2-2z M9 22V12h6v10",
  companies: "M3 21h18 M9 21V5l7-2v18 M3 7l6-2 M3 7v14",
  workers: "M17 21v-2a4 4 0 00-4-4H5a4 4 0 00-4 4v2 M23 21v-2a4 4 0 00-3-3.87 M16 3.13a4 4 0 010 7.75 M9 7a4 4 0 100 8 4 4 0 000-8z",
  schedule: "M8 6h13 M8 12h13 M8 18h13 M3 6h.01 M3 12h.01 M3 18h.01",
  templates: "M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z M14 2v6h6 M16 13H8 M16 17H8 M10 9H8",
  settings: "M12 15a3 3 0 100-6 3 3 0 000 6z M19.4 15a1.65 1.65 0 00.33 1.82l.06.06a2 2 0 010 2.83 2 2 0 01-2.83 0l-.06-.06a1.65 1.65 0 00-1.82-.33 1.65 1.65 0 00-1 1.51V21a2 2 0 01-4 0v-.09A1.65 1.65 0 009 19.4a1.65 1.65 0 00-1.82.33l-.06.06a2 2 0 01-2.83-2.83l.06-.06A1.65 1.65 0 004.68 15a1.65 1.65 0 00-1.51-1H3a2 2 0 010-4h.09A1.65 1.65 0 004.6 9a1.65 1.65 0 00-.33-1.82l-.06-.06a2 2 0 012.83-2.83l.06.06A1.65 1.65 0 009 4.68a1.65 1.65 0 001-1.51V3a2 2 0 014 0v.09a1.65 1.65 0 001 1.51 1.65 1.65 0 001.82-.33l.06-.06a2 2 0 012.83 2.83l-.06.06A1.65 1.65 0 0019.4 9a1.65 1.65 0 001.51 1H21a2 2 0 010 4h-.09a1.65 1.65 0 00-1.51 1z",
  alerts: "M18 8A6 6 0 006 8c0 7-3 9-3 9h18s-3-2-3-9 M13.73 21a2 2 0 01-3.46 0",
  logout: "M9 21H5a2 2 0 01-2-2V5a2 2 0 012-2h4 M16 17l5-5-5-5 M21 12H9",
  plus: "M12 5v14 M5 12h14",
  edit: "M11 4H4a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2v-7 M18.5 2.5a2.121 2.121 0 013 3L12 15l-4 1 1-4 9.5-9.5z",
  trash: "M3 6h18 M19 6v14a2 2 0 01-2 2H7a2 2 0 01-2-2V6m3 0V4a1 1 0 011-1h4a1 1 0 011 1v2",
  check: "M20 6L9 17l-5-5",
  x: "M18 6L6 18 M6 6l12 12",
  save: "M19 21H5a2 2 0 01-2-2V5a2 2 0 012-2h11l5 5v11a2 2 0 01-2 2z M17 21v-8H7v8 M7 3v5h8",
  truck: "M1 3h15v13H1z M16 8h4l3 3v5h-7V8z M5.5 21a2.5 2.5 0 100-5 2.5 2.5 0 000 5z M18.5 21a2.5 2.5 0 100-5 2.5 2.5 0 000 5z",
};

// ── Login ────────────────────────────────────────────────────────────────────
function Login({ onLogin }) {
  const [u, setU] = useState("admin");
  const [p, setP] = useState("");
  const [err, setErr] = useState("");
  const [loading, setLoading] = useState(false);

  async function submit(e) {
    e.preventDefault(); setLoading(true); setErr("");
    try {
      const form = new URLSearchParams({ username: u, password: p });
      const res = await fetch(`${API}/api/auth/token`, { method: "POST", body: form, headers: { "Content-Type": "application/x-www-form-urlencoded" } });
      if (!res.ok) throw new Error("Invalid credentials");
      const data = await res.json();
      onLogin(data.access_token);
    } catch (e) { setErr(e.message); }
    finally { setLoading(false); }
  }

  return (
    <div className="login-bg">
      <div className="login-card">
        <div className="login-icon"><Icon d={icons.truck} size={32} /></div>
        <h1 className="login-title">ELD Monitor</h1>
        <p className="login-sub">Admin Panel — Sign in to continue</p>
        <form onSubmit={submit} className="login-form">
          <div className="field-group">
            <label>Username</label>
            <input value={u} onChange={e => setU(e.target.value)} placeholder="admin" />
          </div>
          <div className="field-group">
            <label>Password</label>
            <input type="password" value={p} onChange={e => setP(e.target.value)} placeholder="••••••••" />
          </div>
          {err && <div className="error-box">{err}</div>}
          <button className="btn-primary w-full" disabled={loading}>
            {loading ? "Signing in…" : "Sign In →"}
          </button>
        </form>
      </div>
    </div>
  );
}

// ── Sidebar ───────────────────────────────────────────────────────────────────
const TABS = [
  { id: "dashboard", label: "Dashboard", icon: "dashboard" },
  { id: "companies", label: "Companies", icon: "companies" },
  { id: "workers", label: "Workers", icon: "workers" },
  { id: "schedule", label: "Schedule", icon: "schedule" },
  { id: "templates", label: "Templates", icon: "templates" },
  { id: "settings", label: "Settings", icon: "settings" },
  { id: "alerts", label: "Alert History", icon: "alerts" },
];

function Sidebar({ tab, setTab, onLogout }) {
  return (
    <aside className="sidebar">
      <div className="sidebar-brand">
        <div className="brand-icon"><Icon d={icons.truck} size={22} /></div>
        <div>
          <div className="brand-name">ELD Monitor</div>
          <div className="brand-sub">Admin Panel</div>
        </div>
      </div>
      <nav className="sidebar-nav">
        {TABS.map(t => (
          <button key={t.id} className={`nav-item ${tab === t.id ? "active" : ""}`} onClick={() => setTab(t.id)}>
            <Icon d={icons[t.icon]} size={18} />
            <span>{t.label}</span>
          </button>
        ))}
      </nav>
      <button className="nav-item logout-btn" onClick={onLogout}>
        <Icon d={icons.logout} size={18} />
        <span>Logout</span>
      </button>
    </aside>
  );
}

// ── Dashboard ─────────────────────────────────────────────────────────────────
function Dashboard() {
  const { token } = useAuth();
  const [alerts, setAlerts] = useState([]);
  const [companies, setCompanies] = useState([]);
  const [workers, setWorkers] = useState([]);

  useEffect(() => {
    apiFetch("/alerts?limit=50", {}, token).then(setAlerts).catch(() => {});
    apiFetch("/companies", {}, token).then(setCompanies).catch(() => {});
    apiFetch("/workers", {}, token).then(setWorkers).catch(() => {});
  }, []);

  const open = alerts.filter(a => !a.is_fixed);
  const fixed = alerts.filter(a => a.is_fixed);
  const active = companies.filter(c => c.is_active);
  const critical = alerts.filter(a => !a.is_fixed && a.alert_type === "0min");

  const workerMap = Object.fromEntries(workers.map(w => [w.id, w.name]));

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h1 className="page-title">Dashboard</h1>
          <p className="page-sub">Fleet monitoring overview</p>
        </div>
        <div className="live-badge"><span className="live-dot" />Live</div>
      </div>

      <div className="stat-grid">
        <StatCard label="Active Companies" value={active.length} icon="companies" color="blue" trend="+0" />
        <StatCard label="Open Alerts" value={open.length} icon="alerts" color="yellow" trend="Active" />
        <StatCard label="Critical (0 min)" value={critical.length} icon="alerts" color="red" trend="Urgent" />
        <StatCard label="Fixed Today" value={fixed.length} icon="check" color="green" trend="Resolved" />
      </div>

      <div className="section-header">
        <h2 className="section-title">Recent Alerts</h2>
        <span className="badge-count">{alerts.length} total</span>
      </div>
      <div className="card">
        <table className="data-table">
          <thead>
            <tr>
              <th>Driver</th>
              <th>Type</th>
              <th>Field</th>
              <th>Status</th>
              <th>Fixed By</th>
              <th>Time</th>
            </tr>
          </thead>
          <tbody>
            {alerts.slice(0, 20).map(a => (
              <tr key={a.id}>
                <td><span className="mono">{a.driver_id.slice(0, 8)}…</span></td>
                <td><AlertBadge type={a.alert_type} /></td>
                <td><span className={`field-badge field-${a.status_field}`}>{a.status_field}</span></td>
                <td>{a.is_fixed ? <span className="status-fixed">✓ Fixed</span> : <span className="status-open">● Open</span>}</td>
                <td>{a.fixed_by_worker_id ? workerMap[a.fixed_by_worker_id] || `#${a.fixed_by_worker_id}` : "—"}</td>
                <td className="time-cell">{new Date(a.first_sent_at).toLocaleString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
        {!alerts.length && <div className="empty-state"><p>No alerts yet</p></div>}
      </div>
    </div>
  );
}

function StatCard({ label, value, icon, color, trend }) {
  return (
    <div className={`stat-card stat-${color}`}>
      <div className="stat-icon"><Icon d={icons[icon]} size={20} /></div>
      <div className="stat-value">{value}</div>
      <div className="stat-label">{label}</div>
      <div className="stat-trend">{trend}</div>
    </div>
  );
}

function AlertBadge({ type }) {
  return <span className={`alert-badge ${type === "0min" ? "badge-red" : "badge-yellow"}`}>{type}</span>;
}

// ── Modal ─────────────────────────────────────────────────────────────────────
function Modal({ title, onClose, children }) {
  return (
    <div className="modal-overlay" onClick={e => e.target === e.currentTarget && onClose()}>
      <div className="modal">
        <div className="modal-header">
          <h3>{title}</h3>
          <button className="modal-close" onClick={onClose}><Icon d={icons.x} size={18} /></button>
        </div>
        <div className="modal-body">{children}</div>
      </div>
    </div>
  );
}

// ── Companies ─────────────────────────────────────────────────────────────────
function Companies() {
  const { token } = useAuth();
  const [list, setList] = useState([]);
  const [modal, setModal] = useState(null);
  const [form, setForm] = useState({ name: "", company_key: "", eld_provider: "factor", is_active: true });
  const [saving, setSaving] = useState(false);

  const load = () => apiFetch("/companies", {}, token).then(setList).catch(() => {});
  useEffect(() => { load(); }, []);

  function openAdd() { setForm({ name: "", company_key: "", eld_provider: "factor", is_active: true }); setModal("add"); }
  function openEdit(c) { setForm({ name: c.name, company_key: c.company_key, eld_provider: c.eld_provider, is_active: c.is_active }); setModal(c.id); }

  async function save() {
    setSaving(true);
    try {
      if (modal === "add") await apiFetch("/companies", { method: "POST", body: JSON.stringify(form) }, token);
      else await apiFetch(`/companies/${modal}`, { method: "PUT", body: JSON.stringify(form) }, token);
      setModal(null); load();
    } finally { setSaving(false); }
  }

  async function del(id) {
    if (!confirm("Delete this company?")) return;
    await apiFetch(`/companies/${id}`, { method: "DELETE" }, token); load();
  }

  async function toggle(c) {
    await apiFetch(`/companies/${c.id}`, { method: "PUT", body: JSON.stringify({ ...c, is_active: !c.is_active }) }, token); load();
  }

  return (
    <div className="page">
      <div className="page-header">
        <div><h1 className="page-title">Companies</h1><p className="page-sub">Manage ELD company connections</p></div>
        <button className="btn-primary" onClick={openAdd}><Icon d={icons.plus} size={16} /> Add Company</button>
      </div>
      <div className="card">
        <table className="data-table">
          <thead><tr><th>Name</th><th>Company Key</th><th>Provider</th><th>Status</th><th>Actions</th></tr></thead>
          <tbody>
            {list.map(c => (
              <tr key={c.id}>
                <td><strong>{c.name}</strong></td>
                <td><span className="mono key-cell">{c.company_key.slice(0, 24)}…</span></td>
                <td><span className="provider-badge">{c.eld_provider}</span></td>
                <td>
                  <button className={`toggle-btn ${c.is_active ? "on" : "off"}`} onClick={() => toggle(c)}>
                    {c.is_active ? "● Active" : "○ Inactive"}
                  </button>
                </td>
                <td className="actions-cell">
                  <button className="btn-icon" onClick={() => openEdit(c)}><Icon d={icons.edit} size={15} /></button>
                  <button className="btn-icon danger" onClick={() => del(c.id)}><Icon d={icons.trash} size={15} /></button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {!list.length && <div className="empty-state"><p>No companies added yet</p></div>}
      </div>

      {modal && (
        <Modal title={modal === "add" ? "Add Company" : "Edit Company"} onClose={() => setModal(null)}>
          <div className="field-group"><label>Company Name</label><input value={form.name} onChange={e => setForm({...form, name: e.target.value})} placeholder="BA EXPRESS INC" /></div>
          <div className="field-group"><label>Company Key</label><input value={form.company_key} onChange={e => setForm({...form, company_key: e.target.value})} placeholder="Paste company key from ELD provider" /></div>
          <div className="field-group"><label>ELD Provider</label>
            <select value={form.eld_provider} onChange={e => setForm({...form, eld_provider: e.target.value})}>
              <option value="leader">Leader ELD</option>
              <option value="factor">Factor ELD</option>
              <option value="tt">TT ELD</option>
            </select>
          </div>
          <div className="field-group row"><label><input type="checkbox" checked={form.is_active} onChange={e => setForm({...form, is_active: e.target.checked})} /> Enable monitoring</label></div>
          <div className="modal-footer">
            <button className="btn-ghost" onClick={() => setModal(null)}>Cancel</button>
            <button className="btn-primary" onClick={save} disabled={saving}>{saving ? "Saving…" : "Save"}</button>
          </div>
        </Modal>
      )}
    </div>
  );
}

// ── Workers ───────────────────────────────────────────────────────────────────
function Workers() {
  const { token } = useAuth();
  const [list, setList] = useState([]);
  const [modal, setModal] = useState(null);
  const [form, setForm] = useState({ name: "", telegram_id: "", telegram_username: "", is_active: true });

  const load = () => apiFetch("/workers", {}, token).then(setList).catch(() => {});
  useEffect(() => { load(); }, []);

  function openAdd() { setForm({ name: "", telegram_id: "", telegram_username: "", is_active: true }); setModal("add"); }
  function openEdit(w) { setForm({ name: w.name, telegram_id: w.telegram_id || "", telegram_username: w.telegram_username || "", is_active: w.is_active }); setModal(w.id); }

  async function save() {
    if (modal === "add") await apiFetch("/workers", { method: "POST", body: JSON.stringify(form) }, token);
    else await apiFetch(`/workers/${modal}`, { method: "PUT", body: JSON.stringify(form) }, token);
    setModal(null); load();
  }

  async function del(id) {
    if (!confirm("Delete worker?")) return;
    await apiFetch(`/workers/${id}`, { method: "DELETE" }, token); load();
  }

  return (
    <div className="page">
      <div className="page-header">
        <div><h1 className="page-title">Workers</h1><p className="page-sub">Dispatch team members</p></div>
        <button className="btn-primary" onClick={openAdd}><Icon d={icons.plus} size={16} /> Add Worker</button>
      </div>
      <div className="card">
        <table className="data-table">
          <thead><tr><th>#</th><th>Name</th><th>Telegram ID</th><th>Username</th><th>Status</th><th>Actions</th></tr></thead>
          <tbody>
            {list.map((w, i) => (
              <tr key={w.id}>
                <td className="mono">{i + 1}</td>
                <td><strong>{w.name}</strong></td>
                <td><span className="mono">{w.telegram_id || "—"}</span></td>
                <td>{w.telegram_username ? <span className="tg-username">@{w.telegram_username.replace(/^@/, "")}</span> : "—"}</td>
                <td><span className={w.is_active ? "status-fixed" : "status-off"}>{w.is_active ? "Active" : "Inactive"}</span></td>
                <td className="actions-cell">
                  <button className="btn-icon" onClick={() => openEdit(w)}><Icon d={icons.edit} size={15} /></button>
                  <button className="btn-icon danger" onClick={() => del(w.id)}><Icon d={icons.trash} size={15} /></button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {!list.length && <div className="empty-state"><p>No workers added yet</p></div>}
      </div>

      {modal && (
        <Modal title={modal === "add" ? "Add Worker" : "Edit Worker"} onClose={() => setModal(null)}>
          <div className="field-group"><label>Full Name</label><input value={form.name} onChange={e => setForm({...form, name: e.target.value})} placeholder="John Smith" /></div>
          <div className="field-group"><label>Telegram Numeric ID</label><input value={form.telegram_id} onChange={e => setForm({...form, telegram_id: e.target.value})} placeholder="123456789" /><span className="field-hint">Get it from @userinfobot in Telegram</span></div>
          <div className="field-group"><label>Telegram Username</label><input value={form.telegram_username} onChange={e => setForm({...form, telegram_username: e.target.value})} placeholder="@username" /></div>
          <div className="field-group row"><label><input type="checkbox" checked={form.is_active} onChange={e => setForm({...form, is_active: e.target.checked})} /> Active</label></div>
          <div className="modal-footer">
            <button className="btn-ghost" onClick={() => setModal(null)}>Cancel</button>
            <button className="btn-primary" onClick={save}>Save</button>
          </div>
        </Modal>
      )}
    </div>
  );
}

// ── Schedule ──────────────────────────────────────────────────────────────────
const DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
const SHIFT_TYPES = ["day", "main", "night"];
const SHIFT_COLORS = { day: "#f59e0b", main: "#3b82f6", night: "#8b5cf6" };

function Schedule() {
  const { token } = useAuth();
  const [shifts, setShifts] = useState([]);
  const [workers, setWorkers] = useState([]);
  const [modal, setModal] = useState(false);
  const [form, setForm] = useState({ worker_id: "", shift_type: "day", day_of_week: 0, worker_id_2: "" });

  const load = async () => {
    const [s, w] = await Promise.all([apiFetch("/shifts", {}, token), apiFetch("/workers", {}, token)]);
    setShifts(s); setWorkers(w);
  };
  useEffect(() => { load(); }, []);

  const wName = id => workers.find(w => w.id === id)?.name || "?";

  async function save() {
    await apiFetch("/shifts", { method: "POST", body: JSON.stringify({ worker_id: +form.worker_id, shift_type: form.shift_type, day_of_week: +form.day_of_week, worker_id_2: form.worker_id_2 ? +form.worker_id_2 : null }) }, token);
    setModal(false); load();
  }

  async function del(id) {
    await apiFetch(`/shifts/${id}`, { method: "DELETE" }, token); load();
  }

  return (
    <div className="page">
      <div className="page-header">
        <div><h1 className="page-title">Schedule</h1><p className="page-sub">Worker shift assignments by day</p></div>
        <button className="btn-primary" onClick={() => setModal(true)}><Icon d={icons.plus} size={16} /> Add Shift</button>
      </div>
      <div className="card schedule-card">
        <div className="schedule-grid" style={{ gridTemplateColumns: `120px repeat(7, 1fr)` }}>
          <div className="sch-header-cell">Shift</div>
          {DAYS.map(d => <div key={d} className="sch-header-cell">{d}</div>)}
          {SHIFT_TYPES.map(st => (
            <>
              <div key={st} className="sch-shift-label" style={{ borderLeft: `3px solid ${SHIFT_COLORS[st]}` }}>
                {st.charAt(0).toUpperCase() + st.slice(1)} Shift
              </div>
              {DAYS.map((_, di) => {
                const cells = shifts.filter(s => s.shift_type === st && s.day_of_week === di);
                return (
                  <div key={di} className="sch-cell">
                    {cells.map(s => (
                      <div key={s.id} className="sch-tag" style={{ background: SHIFT_COLORS[st] + "22", borderLeft: `2px solid ${SHIFT_COLORS[st]}` }}>
                        <span style={{ color: SHIFT_COLORS[st] }}>{wName(s.worker_id)}{s.worker_id_2 ? ` / ${wName(s.worker_id_2)}` : ""}</span>
                        <button className="sch-del" onClick={() => del(s.id)}>×</button>
                      </div>
                    ))}
                  </div>
                );
              })}
            </>
          ))}
        </div>
      </div>

      {modal && (
        <Modal title="Add Shift" onClose={() => setModal(false)}>
          <div className="field-group"><label>Shift Type</label>
            <select value={form.shift_type} onChange={e => setForm({...form, shift_type: e.target.value})}>
              {SHIFT_TYPES.map(s => <option key={s} value={s}>{s.charAt(0).toUpperCase() + s.slice(1)} Shift</option>)}
            </select>
          </div>
          <div className="field-group"><label>Day of Week</label>
            <select value={form.day_of_week} onChange={e => setForm({...form, day_of_week: e.target.value})}>
              {["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"].map((d, i) => <option key={i} value={i}>{d}</option>)}
            </select>
          </div>
          <div className="field-group"><label>Worker</label>
            <select value={form.worker_id} onChange={e => setForm({...form, worker_id: e.target.value})}>
              <option value="">— Select Worker —</option>
              {workers.map(w => <option key={w.id} value={w.id}>{w.name}</option>)}
            </select>
          </div>
          <div className="field-group"><label>2nd Worker (optional)</label>
            <select value={form.worker_id_2} onChange={e => setForm({...form, worker_id_2: e.target.value})}>
              <option value="">— None —</option>
              {workers.map(w => <option key={w.id} value={w.id}>{w.name}</option>)}
            </select>
          </div>
          <div className="modal-footer">
            <button className="btn-ghost" onClick={() => setModal(false)}>Cancel</button>
            <button className="btn-primary" onClick={save}>Save</button>
          </div>
        </Modal>
      )}
    </div>
  );
}

// ── Templates ─────────────────────────────────────────────────────────────────
function Templates() {
  const { token } = useAuth();
  const [list, setList] = useState([]);
  const [editing, setEditing] = useState(null);
  const [saved, setSaved] = useState(false);

  const load = () => apiFetch("/templates", {}, token).then(setList).catch(() => {});
  useEffect(() => { load(); }, []);

  function startEdit(t) { setEditing({ ...t }); }

  async function save() {
    await apiFetch(`/templates/${editing.id}`, { method: "PUT", body: JSON.stringify({ label: editing.label, template: editing.template, is_active: editing.is_active }) }, token);
    setEditing(null); setSaved(true); setTimeout(() => setSaved(false), 2000); load();
  }

  return (
    <div className="page">
      <div className="page-header">
        <div><h1 className="page-title">Message Templates</h1><p className="page-sub">Customize alert message format</p></div>
        {saved && <div className="saved-toast">✓ Saved!</div>}
      </div>

      <div className="info-box">
        <strong>Available variables:</strong>
        <div className="var-list">
          {["{driver_name}", "{company_name}", "{warning_line}", "{date}", "{tags}", "{logbook_url}"].map(v => (
            <code key={v} className="var-chip">{v}</code>
          ))}
        </div>
      </div>

      {list.map(t => (
        <div key={t.id} className="card template-card">
          <div className="template-header">
            <div>
              <div className="template-name">{t.label}</div>
              <div className="template-key mono">name: {t.name}</div>
            </div>
            <div className="template-actions">
              <button className={`toggle-btn ${t.is_active ? "on" : "off"}`} onClick={() => {
                apiFetch(`/templates/${t.id}`, { method: "PUT", body: JSON.stringify({ label: t.label, template: t.template, is_active: !t.is_active }) }, token).then(load);
              }}>{t.is_active ? "Active" : "Inactive"}</button>
              <button className="btn-icon" onClick={() => startEdit(t)}><Icon d={icons.edit} size={15} /></button>
            </div>
          </div>
          <pre className="template-preview">{t.template}</pre>
        </div>
      ))}

      {editing && (
        <Modal title={`Edit: ${editing.label}`} onClose={() => setEditing(null)}>
          <div className="field-group"><label>Label</label><input value={editing.label} onChange={e => setEditing({...editing, label: e.target.value})} /></div>
          <div className="field-group"><label>Template</label>
            <textarea className="template-editor" value={editing.template} onChange={e => setEditing({...editing, template: e.target.value})} rows={12} />
          </div>
          <div className="modal-footer">
            <button className="btn-ghost" onClick={() => setEditing(null)}>Cancel</button>
            <button className="btn-primary" onClick={save}><Icon d={icons.save} size={15} /> Save Template</button>
          </div>
        </Modal>
      )}
    </div>
  );
}

// ── Settings ──────────────────────────────────────────────────────────────────
function SettingsPage() {
  const { token } = useAuth();
  const [s, setS] = useState({});
  const [saved, setSaved] = useState("");

  useEffect(() => { apiFetch("/settings", {}, token).then(setS).catch(() => {}); }, []);

  async function saveSetting(key, value) {
    await apiFetch(`/settings/${key}`, { method: "PUT", body: JSON.stringify({ value: String(value) }) }, token);
    setSaved(key); setTimeout(() => setSaved(""), 2000);
  }

  function SettingRow({ k, label, desc, unit = "min" }) {
    return (
      <div className="setting-row">
        <div>
          <div className="setting-label">{label}</div>
          <div className="setting-desc">{desc}</div>
        </div>
        <div className="setting-control">
          <div className="setting-input-wrap">
            <input type="number" min="1" value={s[k] || ""} onChange={e => setS({...s, [k]: e.target.value})} />
            <span className="setting-unit">{unit}</span>
          </div>
          <button className={`btn-save ${saved === k ? "saved" : ""}`} onClick={() => saveSetting(k, s[k])}>
            {saved === k ? "✓ Saved" : "Save"}
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="page">
      <div className="page-header">
        <div><h1 className="page-title">Settings</h1><p className="page-sub">Timers, thresholds and bot configuration</p></div>
      </div>

      <div className="card settings-card">
        <div className="settings-section-title">🤖 Bot Check Interval</div>
        <SettingRow
          k="check_interval_min"
          label="Check Interval"
          desc="How often the bot checks all drivers (restart bot after changing)"
          unit="min"
        />
      </div>

      <div className="card settings-card">
        <div className="settings-section-title">⏱ Alert Thresholds</div>
        <SettingRow
          k="warn_threshold_min"
          label="Warning Threshold"
          desc="Send first alert when remaining time drops below this value"
          unit="min"
        />
        <SettingRow
          k="zero_repeat_interval_min"
          label="Repeat Interval at 0 min"
          desc="When driver has 0 minutes, resend alert every N minutes until time recovers above threshold"
          unit="min"
        />
      </div>

      <div className="info-box" style={{marginTop: 0}}>
        <strong>ℹ️ How alerts work</strong>
        <div style={{color: "var(--text2)", fontSize: 13, lineHeight: 1.7, marginTop: 4}}>
          • Bot checks every <strong style={{color:"var(--blue)"}}>Check Interval</strong> minutes<br/>
          • If a driver has &lt; <strong style={{color:"var(--yellow)"}}>Warning Threshold</strong> min → sends 1 alert<br/>
          • If a driver has 0 min → resends every <strong style={{color:"var(--red)"}}>Repeat Interval</strong> min until time recovers<br/>
          • Alert auto-clears when driver time goes back above threshold<br/>
          • If multiple fields are at 0/low — sends one combined message
        </div>
      </div>
    </div>
  );
}

// ── Alert History ─────────────────────────────────────────────────────────────
function AlertHistory() {
  const { token } = useAuth();
  const [alerts, setAlerts] = useState([]);
  const [workers, setWorkers] = useState([]);
  const [filter, setFilter] = useState("all");

  useEffect(() => {
    apiFetch("/alerts?limit=500", {}, token).then(setAlerts).catch(() => {});
    apiFetch("/workers", {}, token).then(setWorkers).catch(() => {});
  }, []);

  const wMap = Object.fromEntries(workers.map(w => [w.id, w.name]));
  const filtered = filter === "all" ? alerts : filter === "open" ? alerts.filter(a => !a.is_fixed) : alerts.filter(a => a.is_fixed);

  return (
    <div className="page">
      <div className="page-header">
        <div><h1 className="page-title">Alert History</h1><p className="page-sub">{alerts.length} total alerts</p></div>
        <div className="filter-tabs">
          {["all", "open", "fixed"].map(f => <button key={f} className={`filter-tab ${filter === f ? "active" : ""}`} onClick={() => setFilter(f)}>{f.charAt(0).toUpperCase() + f.slice(1)}</button>)}
        </div>
      </div>
      <div className="card">
        <table className="data-table">
          <thead><tr><th>Driver ID</th><th>Type</th><th>Field</th><th>Status</th><th>Fixed By</th><th>First Sent</th><th>Last Sent</th></tr></thead>
          <tbody>
            {filtered.map(a => (
              <tr key={a.id}>
                <td><span className="mono">{a.driver_id.slice(0, 12)}…</span></td>
                <td><AlertBadge type={a.alert_type} /></td>
                <td><span className={`field-badge field-${a.status_field}`}>{a.status_field}</span></td>
                <td>{a.is_fixed ? <span className="status-fixed">✓ Fixed</span> : <span className="status-open">● Open</span>}</td>
                <td>{a.fixed_by_worker_id ? wMap[a.fixed_by_worker_id] || `#${a.fixed_by_worker_id}` : "—"}</td>
                <td className="time-cell">{new Date(a.first_sent_at).toLocaleString()}</td>
                <td className="time-cell">{new Date(a.last_sent_at).toLocaleString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
        {!filtered.length && <div className="empty-state"><p>No alerts found</p></div>}
      </div>
    </div>
  );
}

// ── App Root ──────────────────────────────────────────────────────────────────
export default function App() {
  const [token, setToken] = useState(() => localStorage.getItem("eld_token") || "");
  const [tab, setTab] = useState("dashboard");

  const login = t => { setToken(t); localStorage.setItem("eld_token", t); };
  const logout = () => { setToken(""); localStorage.removeItem("eld_token"); };

  if (!token) return <Login onLogin={login} />;

  const pages = { dashboard: <Dashboard />, companies: <Companies />, workers: <Workers />, schedule: <Schedule />, templates: <Templates />, settings: <SettingsPage />, alerts: <AlertHistory /> };

  return (
    <AuthContext.Provider value={{ token }}>
      <div className="app-layout">
        <Sidebar tab={tab} setTab={setTab} onLogout={logout} />
        <main className="app-main">{pages[tab]}</main>
      </div>
    </AuthContext.Provider>
  );
}

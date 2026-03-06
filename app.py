/* ─── MalariaNet · Main Stylesheet ─────────────────────────────────────────── */

@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=JetBrains+Mono:wght@300;400;500&display=swap');

:root {
  --bg:        #03080f;
  --surface:   #080f1a;
  --surface2:  #0d1824;
  --border:    rgba(0,200,160,0.14);
  --accent:    #00c8a0;
  --accent2:   #00e5ff;
  --danger:    #ff4d6d;
  --warn:      #ffd166;
  --text:      #e8f4f0;
  --dim:       #6b8f85;
  --glow:      0 0 24px rgba(0,200,160,0.25);
  --radius:    14px;
  --mono:      'JetBrains Mono', monospace;
}

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
html { scroll-behavior: smooth; }

body {
  background: var(--bg);
  color: var(--text);
  font-family: 'Syne', sans-serif;
  min-height: 100vh;
  overflow-x: hidden;
}

/* Grid bg */
body::before {
  content: '';
  position: fixed; inset: 0; z-index: 0;
  background-image:
    linear-gradient(rgba(0,200,160,0.025) 1px, transparent 1px),
    linear-gradient(90deg, rgba(0,200,160,0.025) 1px, transparent 1px);
  background-size: 48px 48px;
  pointer-events: none;
}

/* Radial glow */
body::after {
  content: '';
  position: fixed; inset: 0; z-index: 0;
  background:
    radial-gradient(ellipse 80% 50% at 50% -5%, rgba(0,200,160,0.07) 0%, transparent 70%),
    radial-gradient(ellipse 50% 40% at 85% 90%, rgba(0,229,255,0.04) 0%, transparent 60%);
  pointer-events: none;
}

main { position: relative; z-index: 1; }

/* ── Container ───────────────────────────────────────────────────────────── */
.container { max-width: 1180px; margin: 0 auto; padding: 0 24px; }

/* ── Navbar ──────────────────────────────────────────────────────────────── */
.navbar {
  position: sticky; top: 0; z-index: 200;
  background: rgba(3,8,15,0.88);
  backdrop-filter: blur(24px);
  border-bottom: 1px solid var(--border);
}
.nav-inner {
  max-width: 1180px; margin: 0 auto; padding: 0 24px;
  height: 60px; display: flex; align-items: center; gap: 32px;
}
.nav-logo {
  display: flex; align-items: center; gap: 10px;
  text-decoration: none; color: var(--text);
  font-size: 18px; font-weight: 800; letter-spacing: -0.4px;
}
.nav-logo em { color: var(--accent); font-style: normal; }
.logo-icon { font-size: 20px; }
.nav-links { display: flex; gap: 4px; flex: 1; }
.nav-link {
  padding: 7px 14px; border-radius: 7px;
  text-decoration: none; color: var(--dim);
  font-size: 13px; font-weight: 600; transition: all 0.2s;
}
.nav-link:hover { color: var(--text); background: var(--surface2); }
.nav-link.active { color: var(--accent); background: rgba(0,200,160,0.09); }
.nav-badge {
  display: flex; align-items: center; gap: 6px;
  padding: 5px 12px; border-radius: 20px;
  background: rgba(0,200,160,0.09); border: 1px solid var(--border);
  font-size: 11px; font-weight: 700; color: var(--accent);
  font-family: var(--mono); letter-spacing: 1px;
}
.pulse-dot {
  width: 6px; height: 6px; border-radius: 50%;
  background: var(--accent); animation: pulse 2s infinite;
}
@keyframes pulse { 0%,100%{opacity:1;transform:scale(1)} 50%{opacity:0.4;transform:scale(0.8)} }

/* ── Hero ─────────────────────────────────────────────────────────────────── */
.hero { padding: 80px 0 56px; text-align: center; position: relative; z-index: 1; }
.hero-eyebrow {
  display: inline-block; padding: 5px 16px; border-radius: 20px;
  background: rgba(0,200,160,0.08); border: 1px solid rgba(0,200,160,0.18);
  font-size: 11px; font-weight: 700; color: var(--accent);
  letter-spacing: 2px; font-family: var(--mono); margin-bottom: 24px;
}
.hero-title {
  font-size: clamp(36px, 6vw, 68px); font-weight: 800;
  letter-spacing: -2px; line-height: 1.05; margin-bottom: 18px;
}
.hero-title span {
  background: linear-gradient(90deg, var(--accent), var(--accent2));
  -webkit-background-clip: text; -webkit-text-fill-color: transparent;
}
.hero-sub {
  font-size: 16px; color: var(--dim); max-width: 540px;
  margin: 0 auto 40px; line-height: 1.7;
}
.hero-stats {
  display: flex; align-items: center; justify-content: center; gap: 0;
  flex-wrap: wrap;
}
.stat { padding: 0 28px; text-align: center; }
.stat-v { font-size: 26px; font-weight: 800; color: var(--accent); }
.stat-l { font-size: 10px; color: var(--dim); font-family: var(--mono); letter-spacing: 1.5px; }
.stat-div { width: 1px; height: 36px; background: var(--border); }

/* ── Section ─────────────────────────────────────────────────────────────── */
.section { padding: 56px 0; position: relative; z-index: 1; }
.section-eyebrow {
  font-family: var(--mono); font-size: 11px; font-weight: 500;
  color: var(--accent); letter-spacing: 2.5px; margin-bottom: 10px;
}
.section-title { font-size: 28px; font-weight: 800; letter-spacing: -0.5px; margin-bottom: 32px; }

/* ── Panel ───────────────────────────────────────────────────────────────── */
.panel {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius); padding: 28px;
}
.panel-header { display: flex; align-items: flex-start; gap: 14px; margin-bottom: 22px; }
.panel-label {
  width: 32px; height: 32px; border-radius: 8px;
  background: rgba(0,200,160,0.12); border: 1px solid var(--border);
  display: flex; align-items: center; justify-content: center;
  font-size: 12px; font-weight: 800; color: var(--accent);
  font-family: var(--mono); flex-shrink: 0;
}
.panel-title { font-size: 16px; font-weight: 700; }
.panel-sub { font-size: 12px; color: var(--dim); margin-top: 2px; font-family: var(--mono); }

/* ── Two / Three col ─────────────────────────────────────────────────────── */
.two-col   { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
.three-col { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 20px; }

/* ── Upload zone ─────────────────────────────────────────────────────────── */
.upload-zone {
  border: 2px dashed rgba(0,200,160,0.28);
  border-radius: 12px; padding: 40px 24px; text-align: center;
  cursor: pointer; transition: all 0.25s; position: relative;
  background: rgba(0,200,160,0.02); margin-bottom: 16px;
  min-height: 160px; display: flex; align-items: center; justify-content: center;
}
.upload-zone:hover, .upload-zone.drag-over {
  border-color: var(--accent); background: rgba(0,200,160,0.06);
}
.upload-zone input {
  position: absolute; inset: 0; opacity: 0; cursor: pointer; width: 100%;
}
.upload-icon { font-size: 42px; margin-bottom: 12px; }
.upload-title { font-size: 16px; font-weight: 700; }
.upload-hint { font-size: 12px; color: var(--dim); margin-top: 4px; font-family: var(--mono); }

/* ── Segment control ─────────────────────────────────────────────────────── */
.model-select-row { display: flex; align-items: center; gap: 12px; margin-bottom: 14px; }
.field-label { font-size: 11px; color: var(--dim); font-family: var(--mono); letter-spacing: 1px; white-space: nowrap; }
.seg-control { display: flex; gap: 4px; }
.seg-btn {
  padding: 6px 12px; border-radius: 6px; border: 1px solid var(--border);
  background: transparent; color: var(--dim); font-size: 12px; font-weight: 700;
  cursor: pointer; font-family: 'Syne', sans-serif; transition: all 0.2s;
}
.seg-btn:hover { color: var(--text); }
.seg-btn.active { color: var(--accent); border-color: var(--accent); background: rgba(0,200,160,0.09); }

/* ── Samples ─────────────────────────────────────────────────────────────── */
.samples-section { margin-bottom: 16px; }
.sample-grid { display: flex; gap: 8px; flex-wrap: wrap; margin-top: 8px; }
.sample-cell {
  width: 68px; height: 68px; border-radius: 8px;
  overflow: hidden; cursor: pointer; border: 2px solid transparent;
  transition: all 0.2s; position: relative; background: var(--surface2);
}
.sample-cell:hover { border-color: var(--accent); transform: scale(1.06); }
.sample-cell.selected { border-color: var(--accent); box-shadow: var(--glow); }
.sample-cell canvas { width: 100%; height: 100%; display: block; }
.sample-tag {
  position: absolute; bottom: 0; left: 0; right: 0;
  font-size: 7px; font-weight: 700; text-align: center;
  padding: 2px; font-family: var(--mono); letter-spacing: 0.5px;
}
.sample-tag.p { background: rgba(255,77,109,0.85); }
.sample-tag.u { background: rgba(0,200,160,0.85); }

/* ── Buttons ─────────────────────────────────────────────────────────────── */
.btn-primary {
  width: 100%; padding: 14px; border-radius: 10px;
  background: linear-gradient(135deg, var(--accent), var(--accent2));
  border: none; color: #03080f; font-family: 'Syne', sans-serif;
  font-size: 14px; font-weight: 800; cursor: pointer;
  transition: all 0.2s; display: flex; align-items: center; justify-content: center; gap: 10px;
  letter-spacing: 0.3px;
}
.btn-primary:hover:not(:disabled) { transform: translateY(-2px); box-shadow: var(--glow); }
.btn-primary:disabled { opacity: 0.4; cursor: not-allowed; }
.btn-outline {
  padding: 10px 18px; border-radius: 8px;
  border: 1px solid var(--border); background: transparent;
  color: var(--text); font-family: 'Syne', sans-serif;
  font-size: 13px; font-weight: 700; cursor: pointer; transition: all 0.2s;
}
.btn-outline:hover { border-color: var(--accent); color: var(--accent); }

.btn-spinner {
  width: 18px; height: 18px; border: 2px solid rgba(3,8,15,0.3);
  border-top-color: #03080f; border-radius: 50%;
  animation: spin 0.7s linear infinite; display: none;
}
@keyframes spin { to { transform: rotate(360deg); } }

/* ── Result panel ────────────────────────────────────────────────────────── */
.result-panel { animation: fadeUp 0.4s ease; }
@keyframes fadeUp { from{opacity:0;transform:translateY(16px)} to{opacity:1;transform:translateY(0)} }

.verdict-banner {
  display: flex; align-items: center; gap: 16px;
  padding: 16px; border-radius: 10px; margin-bottom: 20px;
  border: 1px solid;
}
.verdict-banner.parasitized { background: rgba(255,77,109,0.1); border-color: rgba(255,77,109,0.3); }
.verdict-banner.uninfected  { background: rgba(0,200,160,0.1);  border-color: rgba(0,200,160,0.3);  }
.verdict-icon { font-size: 28px; }
.verdict-label { font-size: 18px; font-weight: 800; letter-spacing: 0.5px; }
.verdict-conf  { font-size: 12px; font-family: var(--mono); opacity: 0.7; margin-top: 2px; }
.verdict-time  { margin-left: auto; font-size: 12px; font-family: var(--mono); color: var(--dim); }

.prob-section { margin-bottom: 20px; display: flex; flex-direction: column; gap: 10px; }
.prob-row { display: flex; align-items: center; gap: 10px; }
.prob-name { font-size: 12px; font-weight: 700; width: 90px; flex-shrink: 0; }
.prob-name.danger { color: var(--danger); }
.prob-name.safe   { color: var(--accent); }
.prob-track { flex: 1; height: 8px; background: rgba(255,255,255,0.05); border-radius: 4px; overflow: hidden; }
.prob-fill { height: 100%; border-radius: 4px; width: 0; transition: width 1s cubic-bezier(0.4,0,0.2,1); }
.prob-fill.danger { background: linear-gradient(90deg, #ff4d6d, #ff6b35); }
.prob-fill.safe   { background: linear-gradient(90deg, #00c8a0, #00e5ff); }
.prob-pct { font-size: 12px; font-family: var(--mono); width: 44px; text-align: right; color: var(--dim); }

/* ── Gemini section ──────────────────────────────────────────────────────── */
.gemini-section { margin-bottom: 18px; }
.gemini-header {
  display: flex; align-items: center; gap: 8px;
  font-size: 13px; font-weight: 700; margin-bottom: 12px; color: var(--dim);
}
.gemini-badge {
  padding: 3px 10px; border-radius: 20px;
  background: linear-gradient(135deg, rgba(0,200,160,0.15), rgba(0,229,255,0.15));
  border: 1px solid rgba(0,200,160,0.3);
  font-size: 10px; font-weight: 800; color: var(--accent);
  font-family: var(--mono); letter-spacing: 1px;
}
.gemini-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
.gemini-card {
  background: rgba(255,255,255,0.03); border: 1px solid var(--border);
  border-radius: 8px; padding: 10px 12px;
}
.gemini-card.loading { grid-column: 1/-1; text-align: center; color: var(--dim); font-size: 12px; font-family: var(--mono); }
.gem-key { font-size: 9px; color: var(--dim); font-family: var(--mono); letter-spacing: 1.5px; margin-bottom: 4px; }
.gem-val { font-size: 12px; font-weight: 600; line-height: 1.4; }

.action-row { display: flex; gap: 10px; align-items: center; }
.scenario-select {
  padding: 10px 14px; border-radius: 8px; border: 1px solid var(--border);
  background: var(--surface2); color: var(--text); font-family: 'Syne', sans-serif;
  font-size: 12px; cursor: pointer;
}

.deep-report {
  margin-top: 16px; padding: 16px; border-radius: 10px;
  background: rgba(0,200,160,0.04); border: 1px solid rgba(0,200,160,0.15);
  font-size: 12px; line-height: 1.7;
  animation: fadeUp 0.4s ease;
}
.deep-report .rep-title { font-size: 13px; font-weight: 700; color: var(--accent); margin-bottom: 10px; }
.deep-report .rep-row { display: flex; gap: 8px; margin-bottom: 6px; }
.deep-report .rep-key { font-family: var(--mono); color: var(--dim); font-size: 10px; width: 130px; flex-shrink: 0; padding-top: 1px; letter-spacing: 0.5px; }
.deep-report .rep-val { flex: 1; }

/* ── QA box ──────────────────────────────────────────────────────────────── */
.qa-box {
  background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius);
  overflow: hidden;
}
.qa-messages { max-height: 260px; overflow-y: auto; padding: 20px; display: flex; flex-direction: column; gap: 12px; }
.qa-msg { font-size: 14px; line-height: 1.6; padding: 12px 16px; border-radius: 8px; }
.qa-msg.assistant { background: rgba(0,200,160,0.06); border: 1px solid rgba(0,200,160,0.15); }
.qa-msg.user { background: rgba(255,255,255,0.04); border: 1px solid var(--border); align-self: flex-end; max-width: 80%; }
.qa-input-row { display: flex; gap: 0; border-top: 1px solid var(--border); }
.qa-input {
  flex: 1; padding: 14px 18px; background: transparent;
  border: none; color: var(--text); font-family: 'Syne', sans-serif; font-size: 14px;
  outline: none;
}
.qa-input::placeholder { color: var(--dim); }

/* ── Dashboard ───────────────────────────────────────────────────────────── */
.dash-tabs { display: flex; gap: 6px; margin-bottom: 24px; }
.dash-tab {
  padding: 10px 20px; border-radius: 8px; border: 1px solid var(--border);
  background: var(--surface); color: var(--dim); font-family: 'Syne', sans-serif;
  font-size: 13px; font-weight: 700; cursor: pointer; transition: all 0.2s;
}
.dash-tab:hover { color: var(--text); }
.dash-tab.active { color: var(--accent); border-color: var(--accent); background: rgba(0,200,160,0.08); }

.kpi-row { display: flex; gap: 16px; margin-bottom: 24px; flex-wrap: wrap; }
.kpi {
  flex: 1; min-width: 120px; background: var(--surface);
  border: 1px solid var(--border); border-radius: 12px; padding: 20px;
  text-align: center;
}
.kpi-v { font-size: 28px; font-weight: 800; color: var(--accent); }
.kpi-l { font-size: 10px; color: var(--dim); font-family: var(--mono); letter-spacing: 1.5px; margin-top: 4px; }

.chart-row { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
.chart-panel {
  background: var(--surface); border: 1px solid var(--border);
  border-radius: var(--radius); padding: 24px;
}
.chart-title { font-size: 14px; font-weight: 700; margin-bottom: 14px; }

/* ── Compare table ───────────────────────────────────────────────────────── */
.compare-table { width: 100%; border-collapse: collapse; }
.compare-table th {
  font-size: 10px; font-family: var(--mono); letter-spacing: 1.5px;
  color: var(--dim); padding: 10px 14px; text-align: left;
  border-bottom: 1px solid var(--border);
}
.compare-table td {
  padding: 14px; font-size: 13px;
  border-bottom: 1px solid rgba(255,255,255,0.03);
}
.compare-table tr:hover td { background: rgba(255,255,255,0.02); }
.model-status {
  display: inline-flex; align-items: center; gap: 5px;
  padding: 3px 10px; border-radius: 4px;
  font-size: 10px; font-weight: 800; font-family: var(--mono); letter-spacing: 0.5px;
}
.model-status.best { background: rgba(0,200,160,0.12); color: var(--accent); border: 1px solid rgba(0,200,160,0.25); }
.model-status.good { background: rgba(0,229,255,0.08); color: var(--accent2); border: 1px solid rgba(0,229,255,0.2); }
.model-status.base { background: rgba(255,209,102,0.08); color: var(--warn); border: 1px solid rgba(255,209,102,0.2); }

/* ── Confusion matrix ────────────────────────────────────────────────────── */
.cm-wrap { display: flex; flex-direction: column; align-items: center; gap: 6px; }
.cm-row { display: flex; gap: 6px; }
.cm-cell {
  width: 110px; height: 88px; border-radius: 8px;
  display: flex; flex-direction: column; align-items: center; justify-content: center;
}
.cm-cell.tp, .cm-cell.tn { background: rgba(0,200,160,0.12); border: 1px solid rgba(0,200,160,0.25); }
.cm-cell.fp, .cm-cell.fn { background: rgba(255,77,109,0.10); border: 1px solid rgba(255,77,109,0.2); }
.cm-num { font-size: 26px; font-weight: 800; font-family: var(--mono); }
.cm-lbl { font-size: 9px; color: var(--dim); letter-spacing: 1.5px; font-family: var(--mono); margin-top: 2px; }
.cm-axis-lbl { font-size: 10px; color: var(--dim); font-family: var(--mono); letter-spacing: 1px; }

/* ── Metric bars ─────────────────────────────────────────────────────────── */
.metric-bar-row { margin-bottom: 14px; }
.mb-header { display: flex; justify-content: space-between; margin-bottom: 6px; }
.mb-name { font-size: 13px; font-weight: 600; }
.mb-value { font-size: 13px; font-family: var(--mono); color: var(--accent); }
.mb-track { height: 6px; background: rgba(255,255,255,0.05); border-radius: 3px; overflow: hidden; }
.mb-fill { height: 100%; border-radius: 3px; background: linear-gradient(90deg, var(--accent), var(--accent2)); transition: width 1s cubic-bezier(0.4,0,0.2,1); }

/* ── Pipeline ────────────────────────────────────────────────────────────── */
.pipeline-flow {
  display: flex; align-items: center; gap: 0;
  overflow-x: auto; padding: 28px 0; flex-wrap: nowrap;
}
.pipe-node {
  flex-shrink: 0; width: 120px; padding: 18px 14px; text-align: center;
  background: var(--surface); border: 1px solid var(--border); border-radius: 12px;
  transition: all 0.25s; cursor: default;
}
.pipe-node:hover {
  border-color: var(--accent); transform: translateY(-4px);
  box-shadow: var(--glow);
}
.pipe-icon { font-size: 26px; margin-bottom: 8px; }
.pipe-name { font-size: 11px; font-weight: 700; color: var(--accent); }
.pipe-desc { font-size: 9px; color: var(--dim); margin-top: 3px; font-family: var(--mono); }
.pipe-arrow { flex-shrink: 0; padding: 0 8px; color: var(--dim); font-size: 16px; }

/* ── Architecture layers ─────────────────────────────────────────────────── */
.arch-layers { display: flex; flex-direction: column; gap: 6px; margin-bottom: 14px; }
.arch-layer {
  padding: 8px 12px; border-radius: 6px; font-size: 11px;
  font-family: var(--mono);
}
.arch-layer.input  { background: rgba(0,200,160,0.1);  border-left: 3px solid var(--accent); }
.arch-layer.conv   { background: rgba(0,200,160,0.05); border-left: 3px solid rgba(0,200,160,0.35); }
.arch-layer.pool   { background: rgba(0,229,255,0.08); border-left: 3px solid var(--accent2); }
.arch-layer.dense  { background: rgba(0,229,255,0.04); border-left: 3px solid rgba(0,229,255,0.3); }
.arch-layer.output { background: rgba(255,209,102,0.08); border-left: 3px solid var(--warn); }
.arch-meta { font-size: 11px; color: var(--dim); font-family: var(--mono); }

/* ── Info list ───────────────────────────────────────────────────────────── */
.info-list { display: flex; flex-direction: column; gap: 8px; }
.info-row {
  display: flex; justify-content: space-between;
  padding: 9px 12px; border-radius: 6px;
  background: rgba(255,255,255,0.03); font-size: 13px;
}
.info-row span:first-child { color: var(--dim); }
.info-row span:last-child  { font-weight: 700; font-family: var(--mono); }

/* ── Scenario cards ──────────────────────────────────────────────────────── */
.scenario { position: relative; overflow: hidden; }
.scenario::before {
  content: ''; position: absolute; top: 0; left: 0; right: 0; height: 3px;
  background: linear-gradient(90deg, var(--accent), var(--accent2));
  transform: scaleX(0); transition: transform 0.3s; transform-origin: left;
}
.scenario:hover::before { transform: scaleX(1); }
.scenario-icon { font-size: 28px; margin-bottom: 12px; }
.scenario p { font-size: 13px; color: var(--dim); line-height: 1.65; margin: 8px 0 16px; }
.scenario-stats { display: flex; gap: 24px; }
.sc-v { font-size: 18px; font-weight: 800; color: var(--accent); }
.sc-l { font-size: 9px; color: var(--dim); font-family: var(--mono); letter-spacing: 1px; }

/* ── Footer ──────────────────────────────────────────────────────────────── */
.footer {
  border-top: 1px solid var(--border); padding: 32px 0;
  text-align: center; position: relative; z-index: 1; margin-top: 60px;
}
.footer-inner { max-width: 1180px; margin: 0 auto; padding: 0 24px; }
.footer-brand { font-size: 14px; font-weight: 700; }
.footer-brand em { color: var(--accent); font-style: normal; }
.footer-sub { font-size: 11px; color: var(--dim); font-family: var(--mono); margin-top: 6px; }

/* ── Scrollbar ───────────────────────────────────────────────────────────── */
::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: var(--bg); }
::-webkit-scrollbar-thumb { background: rgba(0,200,160,0.25); border-radius: 3px; }

/* ── Responsive ──────────────────────────────────────────────────────────── */
@media (max-width: 900px) {
  .two-col   { grid-template-columns: 1fr; }
  .three-col { grid-template-columns: 1fr; }
  .chart-row { grid-template-columns: 1fr; }
  .hero-stats .stat-div { display: none; }
  .kpi-row { flex-wrap: wrap; }
  .kpi { min-width: 100px; }
}
@media (max-width: 640px) {
  .seg-control { flex-wrap: wrap; }
  .nav-links { display: none; }
  .pipeline-flow { gap: 6px; }
  .pipe-node { width: 90px; padding: 12px 8px; }
}

/**
 * dashboard.js — fetches metrics from API, renders training charts,
 *                ROC curves, confusion matrix, comparison table.
 */

// ── State ─────────────────────────────────────────────────────────────────
let currentModel = "efficientnetb0";
let compareData  = null;
let trainChart   = null;
let rocChart     = null;

// ── Init ──────────────────────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", async () => {
  // Load comparison (for ROC + table)
  compareData = await fetchJSON("/api/analysis/compare");
  renderCompareTable(compareData);
  drawROCChart(compareData);

  // Load default model
  await loadModel("efficientnetb0");

  // Tab switching
  document.querySelectorAll(".dash-tab").forEach(btn => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".dash-tab").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      loadModel(btn.dataset.model);
    });
  });
});

// ── Load model metrics + history ──────────────────────────────────────────
async function loadModel(model) {
  currentModel = model;

  const [metrics, history] = await Promise.all([
    fetchJSON(`/api/analysis/metrics?model=${model}`),
    fetchJSON(`/api/analysis/training-history?model=${model}`),
  ]);

  renderKPIs(metrics);
  renderMetricBars(metrics);
  renderConfusionMatrix(metrics);
  drawTrainChart(history);
}

// ── KPIs ──────────────────────────────────────────────────────────────────
function renderKPIs(m) {
  const fmt = v => (v * 100).toFixed(1) + "%";
  animateTo("kpiAcc",  m.accuracy,   v => (v * 100).toFixed(1) + "%");
  animateTo("kpiPrec", m.precision,  v => (v * 100).toFixed(1) + "%");
  animateTo("kpiRec",  m.recall,     v => (v * 100).toFixed(1) + "%");
  animateTo("kpiF1",   m.f1,         v => (v * 100).toFixed(1) + "%");
  animateTo("kpiAuc",  m.roc_auc,    v => v.toFixed(3));
}

function animateTo(id, target, format = v => v.toFixed(2)) {
  const el = document.getElementById(id);
  if (!el) return;
  const start = performance.now();
  function frame(now) {
    const p    = Math.min((now - start) / 900, 1);
    const ease = 1 - Math.pow(1 - p, 3);
    el.textContent = format(target * ease);
    if (p < 1) requestAnimationFrame(frame);
    else el.textContent = format(target);
  }
  requestAnimationFrame(frame);
}

// ── Metric bars ───────────────────────────────────────────────────────────
function renderMetricBars(m) {
  const container = document.getElementById("metricBars");
  if (!container) return;

  const metrics = [
    { name: "Accuracy",    value: m.accuracy },
    { name: "Precision",   value: m.precision },
    { name: "Recall",      value: m.recall },
    { name: "F1 Score",    value: m.f1 },
    { name: "Specificity", value: m.specificity },
    { name: "ROC AUC",     value: m.roc_auc },
  ];

  container.innerHTML = metrics.map(({ name, value }) => `
    <div class="metric-bar-row">
      <div class="mb-header">
        <span class="mb-name">${name}</span>
        <span class="mb-value">${(value * 100).toFixed(1)}%</span>
      </div>
      <div class="mb-track">
        <div class="mb-fill" style="width:0%" data-target="${value * 100}"></div>
      </div>
    </div>
  `).join("");

  setTimeout(() => {
    container.querySelectorAll(".mb-fill").forEach(el => {
      el.style.width = el.dataset.target + "%";
    });
  }, 80);
}

// ── Confusion matrix ──────────────────────────────────────────────────────
function renderConfusionMatrix(m) {
  const wrap = document.getElementById("cmWrap");
  if (!wrap) return;

  wrap.innerHTML = `
    <div style="display:flex;gap:6px;margin-bottom:4px;margin-left:92px;">
      <div style="width:110px;text-align:center;" class="cm-axis-lbl">PRED: POS</div>
      <div style="width:110px;text-align:center;" class="cm-axis-lbl">PRED: NEG</div>
    </div>
    <div style="display:flex;align-items:center;gap:6px;">
      <div style="writing-mode:vertical-lr;transform:rotate(180deg);width:20px;" class="cm-axis-lbl">ACTUAL: POS</div>
      <div class="cm-row">
        <div class="cm-cell tp">
          <div class="cm-num" style="color:var(--accent)">${m.tp.toLocaleString()}</div>
          <div class="cm-lbl">TRUE POS</div>
        </div>
        <div class="cm-cell fn">
          <div class="cm-num" style="color:var(--danger)">${m.fn.toLocaleString()}</div>
          <div class="cm-lbl">FALSE NEG</div>
        </div>
      </div>
    </div>
    <div style="display:flex;align-items:center;gap:6px;">
      <div style="writing-mode:vertical-lr;transform:rotate(180deg);width:20px;" class="cm-axis-lbl">ACTUAL: NEG</div>
      <div class="cm-row">
        <div class="cm-cell fp">
          <div class="cm-num" style="color:var(--danger)">${m.fp.toLocaleString()}</div>
          <div class="cm-lbl">FALSE POS</div>
        </div>
        <div class="cm-cell tn">
          <div class="cm-num" style="color:var(--accent)">${m.tn.toLocaleString()}</div>
          <div class="cm-lbl">TRUE NEG</div>
        </div>
      </div>
    </div>
    <div style="margin-top:12px;font-size:11px;font-family:var(--mono);display:flex;gap:16px;">
      <span style="color:var(--accent)">■ Correct: ${(m.tp + m.tn).toLocaleString()}</span>
      <span style="color:var(--danger)">■ Wrong: ${(m.fp + m.fn).toLocaleString()}</span>
    </div>
  `;
}

// ── Training curve (Canvas) ───────────────────────────────────────────────
function drawTrainChart(history) {
  const canvas = document.getElementById("trainChart");
  if (!canvas) return;

  const W = canvas.offsetWidth || 480;
  const H = 220;
  canvas.width = W; canvas.height = H;
  const ctx = canvas.getContext("2d");

  const pad  = { t: 28, b: 40, l: 44, r: 20 };
  const cW   = W - pad.l - pad.r;
  const cH   = H - pad.t - pad.b;
  const epochs = history.epochs.length;

  ctx.clearRect(0, 0, W, H);

  // Grid
  ctx.strokeStyle = "rgba(255,255,255,0.05)";
  ctx.lineWidth   = 1;
  for (let i = 0; i <= 4; i++) {
    const y = pad.t + cH * (i / 4);
    ctx.beginPath(); ctx.moveTo(pad.l, y); ctx.lineTo(pad.l + cW, y); ctx.stroke();
  }

  const drawLine = (data, color, minV, maxV, dashed = false) => {
    ctx.beginPath();
    ctx.strokeStyle = color; ctx.lineWidth = 2;
    if (dashed) ctx.setLineDash([4, 4]); else ctx.setLineDash([]);
    data.forEach((v, i) => {
      const x = pad.l + cW * (i / (epochs - 1));
      const y = pad.t + cH * (1 - (v - minV) / (maxV - minV));
      i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
    });
    ctx.stroke();
    ctx.setLineDash([]);
  };

  drawLine(history.train_accuracy, "#00c8a0", 0.55, 1.0);
  drawLine(history.val_accuracy,   "#00e5ff", 0.55, 1.0, true);

  // Axis labels
  ctx.fillStyle = "rgba(107,143,133,0.7)";
  ctx.font      = "10px JetBrains Mono";
  ["1.0", "0.85", "0.7", "0.55"].forEach((v, i) => {
    ctx.fillText(v, 4, pad.t + cH * (i / 3) + 4);
  });
  ctx.fillText("1", pad.l, H - 8);
  ctx.fillText(epochs.toString(), pad.l + cW - 10, H - 8);

  // Legend
  ctx.fillStyle = "#00c8a0"; ctx.fillRect(pad.l, pad.t - 18, 16, 3);
  ctx.fillStyle = "rgba(200,220,215,0.6)"; ctx.font = "10px Syne";
  ctx.fillText("Train Acc", pad.l + 20, pad.t - 14);
  ctx.fillStyle = "#00e5ff"; ctx.fillRect(pad.l + 96, pad.t - 18, 16, 3);
  ctx.fillStyle = "rgba(200,220,215,0.6)";
  ctx.fillText("Val Acc", pad.l + 116, pad.t - 14);

  // Best epoch marker
  const bestIdx = history.epochs.indexOf(history.best_epoch);
  if (bestIdx >= 0) {
    const bx = pad.l + cW * (bestIdx / (epochs - 1));
    ctx.strokeStyle = "rgba(255,209,102,0.6)"; ctx.lineWidth = 1; ctx.setLineDash([3, 3]);
    ctx.beginPath(); ctx.moveTo(bx, pad.t); ctx.lineTo(bx, pad.t + cH); ctx.stroke();
    ctx.setLineDash([]);
    ctx.fillStyle = "rgba(255,209,102,0.7)"; ctx.font = "9px JetBrains Mono";
    ctx.fillText(`Best:${history.best_epoch}`, bx + 3, pad.t + 12);
  }
}

// ── ROC curves ────────────────────────────────────────────────────────────
function drawROCChart(compare) {
  const canvas = document.getElementById("rocChart");
  if (!canvas || !compare) return;

  const W = canvas.offsetWidth || 480;
  const H = 220;
  canvas.width = W; canvas.height = H;
  const ctx    = canvas.getContext("2d");
  const pad    = { t: 28, b: 40, l: 44, r: 20 };
  const cW     = W - pad.l - pad.r;
  const cH     = H - pad.t - pad.b;

  ctx.clearRect(0, 0, W, H);

  // Grid
  ctx.strokeStyle = "rgba(255,255,255,0.05)"; ctx.lineWidth = 1;
  for (let i = 0; i <= 4; i++) {
    const v = pad.t + cH * (i / 4);
    const h = pad.l + cW * (i / 4);
    ctx.beginPath(); ctx.moveTo(pad.l, v); ctx.lineTo(pad.l + cW, v); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(h, pad.t); ctx.lineTo(h, pad.t + cH); ctx.stroke();
  }

  // Diagonal
  ctx.strokeStyle = "rgba(255,255,255,0.08)"; ctx.setLineDash([4, 4]);
  ctx.beginPath(); ctx.moveTo(pad.l, pad.t + cH); ctx.lineTo(pad.l + cW, pad.t); ctx.stroke();
  ctx.setLineDash([]);

  // Curves
  const models = [
    { name: "efficientnetb0", color: "#00c8a0", label: "EfficientNetB0" },
    { name: "mobilenetv2",    color: "#00e5ff", label: "MobileNetV2" },
    { name: "custom_cnn",     color: "#ffd166", label: "Custom CNN" },
  ];

  models.forEach(({ name, color, label }) => {
    const auc = compare.models[name]?.roc_auc || 0.95;
    const pts = [{ x: 0, y: 0 }];
    for (let i = 1; i <= 50; i++) {
      const fpr = i / 50;
      const tpr = 1 - (1 - fpr) ** (1 / (1 + (1 - auc) * 3));
      pts.push({ x: fpr, y: tpr });
    }
    pts.push({ x: 1, y: 1 });

    ctx.beginPath();
    ctx.strokeStyle = color;
    ctx.lineWidth   = name === "efficientnetb0" ? 2.5 : 1.5;
    pts.forEach((p, i) => {
      const x = pad.l + p.x * cW;
      const y = pad.t + (1 - p.y) * cH;
      i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
    });
    ctx.stroke();
  });

  // Legend
  let ly = pad.t + 8;
  models.forEach(({ color, label, name }) => {
    const auc = compare.models[name]?.roc_auc || 0;
    ctx.fillStyle = color; ctx.fillRect(pad.l + cW - 96, ly - 5, 14, 3);
    ctx.fillStyle = "rgba(200,220,215,0.65)"; ctx.font = "9px JetBrains Mono";
    ctx.fillText(`${label.slice(0,3)} AUC ${auc.toFixed(3)}`, pad.l + cW - 78, ly);
    ly += 14;
  });

  // Axis labels
  ctx.fillStyle = "rgba(107,143,133,0.7)"; ctx.font = "10px JetBrains Mono";
  ctx.fillText("FPR →", pad.l + cW / 2 - 16, H - 6);
  ctx.save(); ctx.translate(12, pad.t + cH / 2);
  ctx.rotate(-Math.PI / 2); ctx.fillText("TPR →", -16, 0); ctx.restore();
}

// ── Compare table ─────────────────────────────────────────────────────────
function renderCompareTable(data) {
  const tbody = document.getElementById("compareBody");
  if (!tbody || !data) return;

  const rows = [
    { key: "efficientnetb0", status: "best", label: "EfficientNetB0 ★" },
    { key: "mobilenetv2",    status: "good", label: "MobileNetV2" },
    { key: "custom_cnn",     status: "base", label: "Custom CNN" },
  ];

  tbody.innerHTML = rows.map(({ key, status, label }) => {
    const m = data.models[key] || {};
    const pct = v => (v * 100).toFixed(1) + "%";
    const highlight = status === "best" ? "style='color:var(--accent)'" : "";
    return `
      <tr>
        <td style="font-weight:700">${label}</td>
        <td ${highlight}>${pct(m.accuracy  || 0)}</td>
        <td>${pct(m.precision  || 0)}</td>
        <td>${pct(m.recall     || 0)}</td>
        <td>${pct(m.f1         || 0)}</td>
        <td ${highlight}>${(m.roc_auc || 0).toFixed(3)}</td>
        <td style="font-family:var(--mono)">${m.inference_time_ms || "—"}ms</td>
        <td><div class="model-status ${status}">${status === "best" ? "✓ Selected" : status === "good" ? "Strong" : "Baseline"}</div></td>
      </tr>
    `;
  }).join("");
}

// ── Helpers ───────────────────────────────────────────────────────────────
async function fetchJSON(url) {
  try {
    const res = await fetch(url);
    return await res.json();
  } catch (e) {
    console.error("Fetch failed:", url, e);
    return null;
  }
}

window.addEventListener("resize", () => {
  if (compareData) drawROCChart(compareData);
});

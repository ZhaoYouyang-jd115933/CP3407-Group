let priceChart = null;
const HISTORY_KEY = "ai_predict_run_history_v1";

function $(id){ return document.getElementById(id); }
function setStatus(msg){ $("status").textContent = msg || ""; }

function fmt2(x){
  if (x === null || x === undefined || Number.isNaN(x)) return "—";
  return Number(x).toFixed(2);
}
function fmtPct(x){
  if (x === null || x === undefined || Number.isNaN(x)) return "—";
  return (Number(x) * 100).toFixed(2) + "%";
}

function loadRuns(){
  try{
    const raw = localStorage.getItem(HISTORY_KEY);
    return raw ? JSON.parse(raw) : [];
  }catch{ return []; }
}
function saveRuns(runs){
  localStorage.setItem(HISTORY_KEY, JSON.stringify(runs.slice(0, 15)));
}
function addRun(item){
  const runs = loadRuns();
  runs.unshift(item);
  saveRuns(runs);
  renderRuns();
}
function renderRuns(){
  const runs = loadRuns();
  const el = $("runHistory");
  if (!runs.length){
    el.innerHTML = `<div class="mutedSmall">No runs yet.</div>`;
    return;
  }
  el.innerHTML = runs.map(r => `
    <div class="runItem">
      <div class="runTop">
        <div class="runTicker">${r.ticker}</div>
        <div class="runTime mutedSmall">${r.time}</div>
      </div>
      <div class="runMeta">
        <span class="pill ${r.direction === "UP" ? "pillUp" : "pillDown"}">${r.direction}</span>
        <span class="mutedSmall">Up: ${fmtPct(r.up_probability)} · Conf: ${fmtPct(r.confidence)}</span>
      </div>
    </div>
  `).join("");
}

function renderPriceChart(points){
  const labels = points.map(p => p.Date.slice(0,10));
  const close = points.map(p => p.Close);

  const ctx = $("priceChart").getContext("2d");
  if (priceChart) priceChart.destroy();

  priceChart = new Chart(ctx, {
    type: "line",
    data: {
      labels,
      datasets: [{ label: "Close", data: close, tension: 0.18 }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      scales: { x: { display: false } }
    }
  });
}

function setBar(id, value01){
  const v = Math.max(0, Math.min(1, value01));
  $(id).style.width = `${Math.round(v * 100)}%`;
}

function renderExplain(items, elId){
  const el = $(elId);
  el.innerHTML = (items || []).map(x => `<li>${x}</li>`).join("");
}

function renderKPI(pred){
  const p = pred.prediction;
  $("kpiDirection").textContent = p.direction || "—";
  $("kpiDirection").className = "cardValue " + (p.direction === "UP" ? "good" : "bad");

  $("kpiHorizon").textContent = p.horizon || "—";

  $("kpiUp").textContent = fmtPct(p.up_probability);
  setBar("barUp", p.up_probability);

  $("kpiConf").textContent = fmtPct(p.confidence);
  setBar("barConf", p.confidence);

  $("kpiBand").textContent = `${fmt2(p.target_price_low)} ~ ${fmt2(p.target_price_high)}`;
  $("kpiLast").textContent = `Last: ${fmt2(pred.last_close)} (${pred.last_date})`;
}

function renderDetails(pred){
  const p = pred.prediction;
  $("dTicker").textContent = pred.ticker || "—";
  $("dModel").textContent = pred.model?.name || "—";
  $("dVersion").textContent = pred.model?.version || "—";
  $("dLastClose").textContent = fmt2(pred.last_close);
  $("dLastDate").textContent = pred.last_date || "—";
  $("dExpReturn").textContent = fmtPct(p.expected_return);
  $("dTargetMid").textContent = fmt2(p.target_price_mid);
  $("dTargetRange").textContent = `${fmt2(p.target_price_low)} / ${fmt2(p.target_price_high)}`;

  renderExplain(pred.explain?.highlights || [], "highlights");
  renderExplain(pred.explain?.risk_notes || [], "risks");
}

async function runPrediction(){
  const ticker = $("ticker").value.trim().toUpperCase();
  const period = $("period").value;
  const interval = $("interval").value;
  if (!ticker) return;

  setStatus("Loading history & running prediction...");
  try{
    // Price history
    const h = await fetch(`/api/history?ticker=${encodeURIComponent(ticker)}&period=${encodeURIComponent(period)}&interval=${encodeURIComponent(interval)}`);
    const hj = await h.json();
    if (!h.ok) throw new Error(hj.detail || "History request failed");
    renderPriceChart(hj.data);
    $("chartMeta").textContent = `${ticker} · ${period} · ${interval} · ${hj.stats.start} → ${hj.stats.end} (${hj.stats.rows} bars)`;

    // Prediction
    const r = await fetch(`/api/predict?ticker=${encodeURIComponent(ticker)}&period=${encodeURIComponent(period)}&interval=${encodeURIComponent(interval)}`);
    const pj = await r.json();
    if (!r.ok) throw new Error(pj.detail || "Prediction request failed");

    renderKPI(pj);
    renderDetails(pj);

    addRun({
      ticker,
      time: new Date().toLocaleString(),
      direction: pj.prediction.direction,
      up_probability: pj.prediction.up_probability,
      confidence: pj.prediction.confidence,
    });

    setStatus("Done.");
  }catch(e){
    setStatus("Error: " + e.message);
  }
}

document.addEventListener("DOMContentLoaded", () => {
  $("btnPredict").addEventListener("click", runPrediction);
  $("btnRefresh").addEventListener("click", runPrediction);
  renderRuns();
  runPrediction();
});

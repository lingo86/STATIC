/* === LEFT PANEL RENDERER === */
import { getData } from '../api/content-api.js';

const PILL_COLORS = ['var(--signal)', 'var(--moss)', 'var(--sage)', 'var(--rust)', 'var(--charcoal)'];

function renderLeftPanel() {
  const data = getData();

  // Secondary profile pills
  const pillsEl = document.getElementById('secPills');
  pillsEl.innerHTML = data.secondaryProfiles.map((s, i) => {
    const color = PILL_COLORS[i % PILL_COLORS.length];
    return `<span class="sec-pill" style="background:${color};color:var(--white);border-color:${color}">${s.title}<span class="pill-pct">${s.pct}</span></span>`;
  }).join('');

  // Auxiliary role bars — all same rust color
  const auxEl = document.getElementById('auxList');
  const maxAux = data.auxiliaryRoles[0].pct;
  auxEl.innerHTML = data.auxiliaryRoles.map(a =>
    `<div class="aux-row">
      <div class="aux-row-label">${a.title}</div>
      <div class="aux-row-track"><div class="aux-row-fill" style="width:${(a.pct / maxAux) * 100}%;background:var(--rust)"></div></div>
      <div class="aux-row-pct">${a.pct}%</div>
    </div>`
  ).join('');
}

export { renderLeftPanel };

/* === PROFESSIONAL KNOWLEDGE RENDERER === */
import { getData } from '../api/content-api.js';

const PALETTE = ['var(--signal)', 'var(--moss)', 'var(--rust)', 'var(--sage)', 'var(--gold)'];

function renderProfessional() {
  const data = getData();
  const el = document.getElementById('profList');
  const maxPct = data.professional[0].pct;

  el.innerHTML = data.professional.map((p, i) => {
    const color = PALETTE[Math.min(Math.floor(i / 4), PALETTE.length - 1)];
    return `
      <div class="prof-row" data-prof-idx="${i}">
        <div class="prof-row-name">${p.name}</div>
        <div class="prof-row-track"><div class="prof-row-fill" style="width:${(p.pct / maxPct) * 100}%;background:${color}"></div></div>
        <div class="prof-row-pct">${p.pct}%</div>
      </div>
      <div class="prof-row-detail" data-prof-detail="${i}">
        <div class="prof-detail-tags">
          ${p.details.map(d => `<span class="skill-tag">${d}</span>`).join('')}
        </div>
      </div>`;
  }).join('');
}

export { renderProfessional };

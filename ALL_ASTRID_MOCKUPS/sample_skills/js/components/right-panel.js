/* === RIGHT PANEL RENDERER — ALL CONTENT STACKED === */
import { getData } from '../api/content-api.js';

function renderRightPanel() {
  const data = getData();
  const el = document.getElementById('rightPanel');

  let html = '';

  // 1. Foundation Technologies
  html += `<div class="right-content-block">
    <div class="right-content-block-label">Foundation Technologies</div>
    <div class="right-content-block-pct">77% of postings</div>
    <h3>Universal Skills</h3>
    <p>The shared bedrock across all AI specializations — languages, cloud platforms, databases, and containers that underpin every AI application.</p>
    ${data.foundation.map(f => `
      <div class="found-category">
        <div class="found-category-label">${f.name}</div>
        <div class="found-tags">${f.tags.map(t => `<span class="skill-tag ${f.tagClass}">${t}</span>`).join('')}</div>
      </div>
    `).join('')}
    <div class="divider"></div>
  </div>`;

  // 2. Each Secondary Profile
  data.secondaryProfiles.forEach(prof => {
    html += `<div class="right-content-block">
      <div class="right-content-block-label">${prof.title}</div>
      <div class="right-content-block-pct">${prof.pct} of postings</div>
      <h3>${prof.title}</h3>
      <p>${prof.desc}</p>
      ${prof.categories.map(c => `
        <div class="detail-subcategory">
          <div class="detail-sub-label">${c.name}</div>
          <div class="found-tags">${c.tags.map(t => `<span class="skill-tag ${prof.tagClass}">${t}</span>`).join('')}</div>
        </div>
      `).join('')}
      <div class="divider"></div>
    </div>`;
  });

  // 3. Each Auxiliary Role
  data.auxiliaryRoles.forEach(role => {
    html += `<div class="right-content-block">
      <div class="right-content-block-label">${role.title}</div>
      <div class="right-content-block-pct">${role.pct}% of postings</div>
      <h3>${role.title}</h3>
      <p>${role.desc}</p>
      ${role.categories.map(c => `
        <div class="detail-subcategory">
          <div class="detail-sub-label">${c.name}</div>
          <div class="found-tags">${c.tags.map(t => `<span class="skill-tag ${role.tagClass}">${t}</span>`).join('')}</div>
        </div>
      `).join('')}
      <div class="divider"></div>
    </div>`;
  });

  el.innerHTML = html;
}

export { renderRightPanel };

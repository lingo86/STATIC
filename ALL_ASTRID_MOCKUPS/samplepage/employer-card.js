/* EMPLOYER CARD COMPONENT */

const EmployerCard = {
  render(employer, index) {
    let rolesHTML = '';
    
    if (employer.isCombined && employer.subgroups && employer.subgroups.length > 0) {
      rolesHTML = employer.subgroups.map(sg => `
        <div style="margin-bottom:0.6rem">
          <div class="snr-employer-card-dual-header">${sg.label}:</div>
          <div class="snr-employer-card-roles">
            ${sg.roles.map(r => `<span class="snr-role-tag"><span>${r.n}</span> <span class="snr-role-tag-pct">${r.p}</span></span>`).join('')}
          </div>
        </div>
      `).join('');
    } else if (employer.roles && employer.roles.length > 0) {
      rolesHTML = `<div class="snr-employer-card-roles">
        ${employer.roles.map(r => `<span class="snr-role-tag"><span>${r.n}</span> <span class="snr-role-tag-pct">${r.p}</span></span>`).join('')}
      </div>`;
    }

    return `
    <div class="snr-employer-card snr-reveal" style="transition-delay: ${index * CONFIG.ANIMATION_DELAY_INCREMENT}ms">
      <div class="snr-employer-card-header">
        <span class="snr-employer-card-name">${employer.name}</span>
        <span class="snr-employer-card-share">${employer.share}</span>
      </div>
      ${employer.examples ? `<div class="snr-employer-card-examples">${employer.examples}</div>` : ''}
      ${employer.signal ? `<div class="snr-employer-card-signal snr-signal-${employer.signalDir}">${employer.signal}</div>` : ''}
      ${rolesHTML}
      <div class="snr-employer-card-insight">${employer.insight}</div>
    </div>`;
  }
};

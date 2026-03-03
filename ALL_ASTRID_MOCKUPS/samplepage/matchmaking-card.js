/* MATCHMAKING CARD COMPONENT */

const MatchmakingCard = {
  render(matchmaking, index) {
    let rows = '';
    
    if (matchmaking.strong) {
      rows += `<div class="snr-matchmaking-row">
        <div class="snr-matchmaking-row-label">Strong fit</div>
        <div class="snr-matchmaking-row-text">${matchmaking.strong}</div>
        ${matchmaking.strongHighlight ? `<div class="snr-matchmaking-row-text" style="margin-top:0.4rem"><strong>${matchmaking.strongHighlight}</strong></div>` : ''}
      </div>`;
    }
    
    if (matchmaking.note) {
      rows += `<div class="snr-matchmaking-card-note">${matchmaking.note}</div>`;
    }

    return `
    <div class="snr-matchmaking-card snr-reveal" style="transition-delay: ${index * 50}ms">
      <div class="snr-matchmaking-card-role">${matchmaking.role}</div>
      <div class="snr-matchmaking-card-share">${matchmaking.share}</div>
      ${rows}
    </div>`;
  }
};

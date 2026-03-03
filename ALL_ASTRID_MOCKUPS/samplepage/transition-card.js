/* TRANSITION CARD COMPONENT */

const TransitionCard = {
  render(card, index) {
    return `
    <div class="snr-transition-card snr-reveal" style="transition-delay: ${index * 80}ms">
      <div class="snr-transition-card-label">${card.label}</div>
      <div class="snr-transition-card-title">${card.title}</div>
      ${card.items.map(item => `<div class="snr-transition-item">${item}</div>`).join('')}
    </div>`;
  }
};

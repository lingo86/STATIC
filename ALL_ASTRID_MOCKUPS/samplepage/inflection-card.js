/* INFLECTION CARD COMPONENT */

const InflectionCard = {
  render(inflection, index) {
    return `
    <div class="snr-inflection-card snr-reveal" style="transition-delay: ${index * 80}ms">
      <div class="snr-inflection-card-label">${inflection.label}</div>
      <div class="snr-inflection-card-title">${inflection.title}</div>
      <div class="snr-inflection-card-body">${inflection.body}</div>
      ${inflection.highlight ? `<div class="snr-inflection-highlight">${inflection.highlight}</div>` : ''}
    </div>`;
  }
};

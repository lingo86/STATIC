/* === MAIN APPLICATION === */
import { loadContent } from './api/content-api.js';
import { renderLeftPanel } from './components/left-panel.js';
import { renderRightPanel } from './components/right-panel.js';
import { renderProfessional } from './components/professional.js';

/* --- EVENT HANDLERS --- */
function initEvents() {
  // Professional knowledge accordion
  document.getElementById('profList').addEventListener('click', (e) => {
    const row = e.target.closest('.prof-row');
    if (!row) return;
    const idx = row.dataset.profIdx;

    document.querySelectorAll('.prof-row-detail.expanded').forEach(el => {
      if (el.dataset.profDetail !== idx) el.classList.remove('expanded');
    });
    document.querySelectorAll('.prof-row.active').forEach(el => {
      if (el.dataset.profIdx !== idx) el.classList.remove('active');
    });

    document.querySelector(`[data-prof-detail="${idx}"]`).classList.toggle('expanded');
    row.classList.toggle('active');
  });

  // Scroll reveal
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.08, rootMargin: '0px 0px -40px 0px' });
  document.querySelectorAll('.reveal').forEach(el => observer.observe(el));

  // Header shrink on scroll
  window.addEventListener('scroll', () => {
    document.getElementById('siteHeader').classList.toggle('scrolled', window.scrollY > 50);
  });
}

/* --- BOOT --- */
async function init() {
  await loadContent();
  renderLeftPanel();
  renderRightPanel();
  renderProfessional();
  initEvents();
}

init();

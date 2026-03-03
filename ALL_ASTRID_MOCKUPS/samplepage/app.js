/* MAIN APPLICATION */

const App = {
  async init() {
    try {
      await ContentAPI.load();
      this.renderHero();
      this.renderRoleLandscape();
      this.renderEmployers();
      this.renderMatchmaking();
      this.renderInflection();
      this.renderTransition();
      this.renderFooter();
      this.initScrollReveal();
      this.initHeaderScroll();
    } catch (error) {
      console.error('Failed to initialize app:', error);
    }
  },

  renderHero() {
    const hero = ContentAPI.getHero();
    document.getElementById('heroLabel').textContent = hero.label || '';
    document.getElementById('heroTitle').textContent = hero.title || '';
    document.getElementById('heroSubtitle').textContent = hero.subtitle || '';
    document.getElementById('heroBody').textContent = hero.body || '';
  },

  renderRoleLandscape() {
    const roleLandscape = ContentAPI.getRoleLandscape();
    document.getElementById('roleLandscapeLabel').textContent = roleLandscape.label || '';
    document.getElementById('roleLandscapeHeading').textContent = roleLandscape.heading || '';
    document.getElementById('roleLandscapeIntro').textContent = roleLandscape.intro || '';
    document.getElementById('snrRoleLandscapeContent').innerHTML = roleLandscape.content || '';
  },

  renderEmployers() {
    const employers = ContentAPI.getEmployers();
    const employerSection = ContentAPI.data.employerLandscape;
    
    document.getElementById('employerLabel').textContent = employerSection.label || '';
    document.getElementById('employerHeading').textContent = employerSection.heading || '';
    document.getElementById('employerIntro').textContent = employerSection.intro || '';
    
    const stack = document.getElementById('snrEmployerStack');
    stack.innerHTML = employers.map((employer, index) => 
      EmployerCard.render(employer, index)
    ).join('');
  },

  renderMatchmaking() {
    const matchmaking = ContentAPI.getMatchmaking();
    const matchmakingSection = ContentAPI.data.matchmakingSection;
    
    document.getElementById('matchmakingLabel').textContent = matchmakingSection.label || '';
    document.getElementById('matchmakingHeading').textContent = matchmakingSection.heading || '';
    document.getElementById('matchmakingIntro').textContent = matchmakingSection.intro || '';
    
    const grid = document.getElementById('snrMatchmakingGrid');
    grid.innerHTML = matchmaking.map((item, index) => 
      MatchmakingCard.render(item, index)
    ).join('');
  },

  renderInflection() {
    const inflection = ContentAPI.getInflection();
    const inflectionSection = ContentAPI.data.inflectionSection;
    
    document.getElementById('inflectionLabel').textContent = inflectionSection.label || '';
    document.getElementById('inflectionHeading').textContent = inflectionSection.heading || '';
    document.getElementById('inflectionIntro').textContent = inflectionSection.intro || '';
    
    const stack = document.getElementById('snrInflectionStack');
    stack.innerHTML = inflection.map((item, index) => 
      InflectionCard.render(item, index)
    ).join('');
  },

  renderTransition() {
    const transition = ContentAPI.getTransition();
    const transitionSection = ContentAPI.data.transitionSection;
    
    document.getElementById('transitionLabel').textContent = transitionSection.label || '';
    document.getElementById('transitionHeading').textContent = transitionSection.heading || '';
    document.getElementById('transitionIntro').textContent = transitionSection.intro || '';
    
    const grid = document.getElementById('snrTransitionGrid');
    grid.innerHTML = transition.map((card, index) => 
      TransitionCard.render(card, index)
    ).join('');
  },

  renderFooter() {
    const footer = ContentAPI.getFooter();
    document.getElementById('footerLine1').textContent = footer.line1 || '';
    document.getElementById('footerLine2').textContent = footer.line2 || '';
  },

  initScrollReveal() {
    const observer = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('snr-visible');
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.08, rootMargin: '0px 0px -40px 0px' });

    document.querySelectorAll('.snr-reveal').forEach(el => observer.observe(el));
  },

  initHeaderScroll() {
    window.addEventListener('scroll', () => {
      const header = document.getElementById('snrSiteHeader');
      header.classList.toggle('snr-scrolled', window.scrollY > 50);
    });
  }
};

// Initialize app when DOM is ready
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', () => App.init());
} else {
  App.init();
}

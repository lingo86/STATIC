/* CONTENT API - Handles data fetching and management */

const ContentAPI = {
  data: null,

  async load() {
    try {
      const response = await fetch(CONFIG.DATA_PATH);
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      this.data = await response.json();
      return this.data;
    } catch (error) {
      console.error('Error loading content:', error);
      throw error;
    }
  },

  getHero() {
    return this.data?.hero || {};
  },

  getRoleLandscape() {
    return this.data?.roleLandscape || {};
  },

  getEmployers() {
    return this.data?.employers || [];
  },

  getMatchmaking() {
    return this.data?.matchmaking || [];
  },

  getInflection() {
    return this.data?.inflection || [];
  },

  getTransition() {
    return this.data?.transition || [];
  },

  getFooter() {
    return this.data?.footer || {};
  }
};

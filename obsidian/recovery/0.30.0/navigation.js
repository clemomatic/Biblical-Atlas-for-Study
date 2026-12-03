/* First stage of JWSD UX rebuild. Original plugin stays responsible for all study and atlas data. */
;(() => {
  'use strict';
  const { Notice, setIcon } = require('obsidian');
  const StablePlugin = module.exports;
  if (typeof StablePlugin !== 'function') throw new Error('JWSD: base stable absente');
  const STUDY = 'bible-lab-sidebar', ATLAS = 'atlas-biblique';
  class StudyDeskUX extends StablePlugin {
    async onload() {
      await super.onload();
      this._uxRoots = new Map();
      const ws = this.app.workspace;
      const sync = () => this._uxSync();
      this.registerEvent(ws.on('layout-change', sync));
      this.registerEvent(ws.on('active-leaf-change', sync));
      ws.onLayoutReady(sync);
    }
    _uxOpen(kind) {
      const method = kind === ATLAS ? this.openAtlas : this.openBibleLab;
      if (typeof method !== 'function') return new Notice('Cet espace est indisponible.');
      Promise.resolve().then(() => method.call(this)).catch(error => {
        console.error('JWSD navigation', error);
        new Notice('Impossible d’ouvrir cet espace.');
      });
    }
    _uxMount(root, kind) {
      if (root.querySelector(':scope > .jwsd-ux-nav')) return;
      const doc = root.ownerDocument;
      const nav = doc.createElement('nav');
      nav.className = 'jwsd-ux-nav';
      nav.setAttribute('aria-label', 'Espaces d’étude');
      for (const [type, label, icon] of [[STUDY, 'Étude', 'book-open'], [ATLAS, 'Atlas biblique', 'map']]) {
        const button = doc.createElement('button');
        button.type = 'button';
        button.className = 'jwsd-ux-destination';
        if (type === kind) { button.setAttribute('aria-current', 'page'); button.disabled = true; }
        const glyph = doc.createElement('span');
        glyph.setAttribute('aria-hidden', 'true');
        setIcon(glyph, icon);
        const title = doc.createElement('span');
        title.textContent = label;
        button.append(glyph, title);
        button.addEventListener('click', () => this._uxOpen(type));
        nav.append(button);
      }
      root.classList.add('jwsd-ux-root');
      if (kind === ATLAS) root.classList.add('jwsd-ux-atlas');
      root.prepend(nav);
    }
    _uxSync() {
      if (!this._uxRoots) return;
      const ws = this.app.workspace, next = new Map();
      for (const kind of [STUDY, ATLAS]) {
        for (const leaf of ws.getLeavesOfType(kind)) {
          const root = leaf.view?.contentEl;
          if (!root || !root.firstElementChild) continue;
          next.set(root, kind);
          try {
            this._uxMount(root, kind);
            if (!this._uxRoots.has(root)) {
              const Observer = root.ownerDocument.defaultView?.MutationObserver;
              if (Observer) {
                const observer = new Observer(() => {
                  if (root.isConnected && root.firstElementChild) this._uxMount(root, kind);
                });
                observer.observe(root, {childList:true});
                this._uxRoots.set(root, observer);
              }
            }
          } catch(error) { console.warn('JWSD navigation facultative', error); }
        }
      }
      for (const [root, observer] of this._uxRoots) {
        if (!next.has(root)) { observer.disconnect(); this._uxRoots.delete(root); this._uxClear(root); }
      }
    }
    _uxClear(root) {
      root.querySelector(':scope > .jwsd-ux-nav')?.remove();
      root.classList.remove('jwsd-ux-root', 'jwsd-ux-atlas');
    }
    onunload() {
      for (const [root, observer] of this._uxRoots || []) { observer.disconnect(); this._uxClear(root); }
      this._uxRoots?.clear();
      return super.onunload?.();
    }
  }
  module.exports = StudyDeskUX;
})();

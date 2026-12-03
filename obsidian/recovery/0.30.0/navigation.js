/* First stage of JWSD UX rebuild. Original plugin stays responsible for all study and atlas data. */
;(() => {
  'use strict';
  const { Notice, setIcon } = require('obsidian');
  const StablePlugin = module.exports;
  if (typeof StablePlugin !== 'function') throw new Error('JWSD: base stable absente');
  const STUDY = 'bible-lab-sidebar', ATLAS = 'atlas-biblique';
  // This stylesheet lives inside the Atlas shadow DOM.
  const ATLAS_STYLE = "\n/* Scoped to the actual Atlas shadow root, never the Obsidian vault. */\n:host([data-jwsd-atlas-ux]) .atlas-vault-toolbar {\n  padding: 6px 10px; gap: 8px; flex-wrap: wrap;\n  background: var(--color-paper); border-bottom: 1px solid var(--color-stone);\n}\n:host([data-jwsd-atlas-ux]) .atlas-vault-context { gap: 7px; flex: 1 1 140px; min-width: 0; }\n:host([data-jwsd-atlas-ux]) .atlas-vault-monogram { width: 30px; height: 30px; border-radius: 6px; }\n:host([data-jwsd-atlas-ux]) .atlas-vault-context p { margin: 0; font-size: 12px; }\n:host([data-jwsd-atlas-ux]) .atlas-vault-toolbar .atlas-vault-actions { flex: 0 1 auto; gap: 4px; flex-wrap: wrap; }\n:host([data-jwsd-atlas-ux]) .atlas-vault-toolbar .atlas-vault-button { min-height: 32px; padding: 4px 8px; font-size: 12px; }\n:host([data-jwsd-atlas-ux]) .atlas-plugin-workspace nav[aria-label=\"Vue principale\"] { margin-left: 8px; padding: 2px; }\n:host([data-jwsd-atlas-ux]) .atlas-plugin-workspace nav[aria-label=\"Vue principale\"] button { padding-inline: 9px; min-height: 32px; }\n:host([data-jwsd-atlas-ux]) .atlas-plugin-workspace header:has(> nav[aria-label=\"Vue principale\"]) { height: 48px; }\n:host([data-jwsd-atlas-ux]) .atlas-plugin-workspace header:has(> nav[aria-label=\"Vue principale\"]) h1 + p { display: none; }\n:host([data-jwsd-atlas-ux]) .atlas-plugin-workspace header:has(> nav[aria-label=\"Vue principale\"]) button[aria-label=\"Ouvrir la recherche globale\"] { width: clamp(36px, 22cqw, 230px); height: 34px; min-width: 36px; }\n:host([data-jwsd-atlas-ux]) .atlas-age-probe { padding: 4px 10px; }\n:host([data-jwsd-atlas-ux]) .atlas-age-bar button { min-height: 30px; padding: 4px 7px; }\n:host([data-jwsd-atlas-ux]) .atlas-selection-bar { padding: 3px 8px; gap: 6px; flex-wrap: wrap; }\n:host([data-jwsd-atlas-ux]) .atlas-selection-bar button { min-height: 32px; padding: 4px 7px; }\n:host([data-jwsd-atlas-ux]) .atlas-plugin-shell button:focus-visible { outline: 2px solid var(--interactive-accent, var(--color-primary)); outline-offset: -2px; }\n:host([data-jwsd-atlas-focus]) .atlas-vault-toolbar,\n:host([data-jwsd-atlas-focus]) .atlas-age-probe,\n:host([data-jwsd-atlas-focus]) .atlas-selection-bar { display:none !important; }\n@container atlas (max-width: 560px) {\n  :host([data-jwsd-atlas-ux]) .atlas-vault-toolbar .atlas-vault-actions { flex:1 1 100%; }\n  :host([data-jwsd-atlas-ux]) .atlas-vault-context { flex:1 1 100%; }\n  :host([data-jwsd-atlas-ux]) .atlas-plugin-workspace header:has(> nav[aria-label=\"Vue principale\"]) button[aria-label=\"Ouvrir la recherche globale\"] { width:36px; padding:6px; }\n  :host([data-jwsd-atlas-ux]) .atlas-plugin-workspace header:has(> nav[aria-label=\"Vue principale\"]) button[aria-label=\"Ouvrir la recherche globale\"] span { display:none; }\n  :host([data-jwsd-atlas-ux]) .atlas-age-grid { grid-template-columns: minmax(0,1fr); }\n  :host([data-jwsd-atlas-ux]) .atlas-selection-bar > div { flex-wrap:wrap; }\n}\n";
  const focusStates = new WeakMap();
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
      if (kind === ATLAS) this._uxAtlas(root);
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
      if (kind === ATLAS) {
        const focus = doc.createElement('button');
        focus.type = 'button';
        focus.className = 'jwsd-ux-focus';
        const paint = () => {
          const enabled = focusStates.get(root) === true;
          focus.setAttribute('aria-pressed', String(enabled));
          focus.textContent = enabled ? 'Quitter le mode concentration' : 'Concentration';
          focus.title = enabled ? 'Rétablir les outils d’étude' : 'Agrandir la zone de consultation';
        };
        paint();
        focus.addEventListener('click', () => {
          focusStates.set(root, focusStates.get(root) !== true);
          this._uxAtlas(root);
          paint();
        });
        nav.append(focus);
      }
      root.classList.add('jwsd-ux-root');
      if (kind === ATLAS) root.classList.add('jwsd-ux-atlas');
      root.prepend(nav);
    }
    _uxAtlas(root) {
      const host = root.querySelector('.atlas-obsidian-surface');
      const shadow = host?.shadowRoot;
      if (!shadow) return;
      if (!shadow.querySelector('style[data-jwsd-atlas-style]')) {
        const style = root.ownerDocument.createElement('style');
        style.setAttribute('data-jwsd-atlas-style', '');
        style.textContent = ATLAS_STYLE;
        shadow.append(style);
      }
      host.setAttribute('data-jwsd-atlas-ux', '');
      host.toggleAttribute('data-jwsd-atlas-focus', focusStates.get(root) === true);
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
      const host = root.querySelector('.atlas-obsidian-surface');
      host?.shadowRoot?.querySelector('style[data-jwsd-atlas-style]')?.remove();
      host?.removeAttribute('data-jwsd-atlas-ux');
      host?.removeAttribute('data-jwsd-atlas-focus');
      focusStates.delete(root);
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

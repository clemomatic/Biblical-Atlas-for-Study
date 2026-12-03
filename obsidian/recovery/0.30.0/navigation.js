/* First stage of JWSD UX rebuild. Original plugin stays responsible for all study and atlas data. */
;(() => {
  'use strict';
  const { Notice, setIcon } = require('obsidian');
  const StablePlugin = module.exports;
  if (typeof StablePlugin !== 'function') throw new Error('JWSD: base stable absente');
  const STUDY = 'bible-lab-sidebar', ATLAS = 'atlas-biblique';
  // This stylesheet lives inside the Atlas shadow DOM.
  const ATLAS_STYLE = "\n/* Scoped to the actual Atlas shadow root, never the Obsidian vault. */\n:host([data-jwsd-atlas-ux]) .atlas-vault-toolbar {\n  padding: 6px 10px; gap: 8px; flex-wrap: wrap;\n  background: var(--color-paper); border-bottom: 1px solid var(--color-stone);\n}\n:host([data-jwsd-atlas-ux]) .atlas-vault-context { gap: 7px; flex: 1 1 140px; min-width: 0; }\n:host([data-jwsd-atlas-ux]) .atlas-vault-monogram { width: 30px; height: 30px; border-radius: 6px; }\n:host([data-jwsd-atlas-ux]) .atlas-vault-context p { margin: 0; font-size: 12px; }\n:host([data-jwsd-atlas-ux]) .atlas-vault-toolbar .atlas-vault-actions { flex: 0 1 auto; gap: 4px; flex-wrap: wrap; }\n:host([data-jwsd-atlas-ux]) .atlas-vault-toolbar .atlas-vault-button { min-height: 32px; padding: 4px 8px; font-size: 12px; }\n:host([data-jwsd-atlas-ux]) .atlas-plugin-workspace nav[aria-label=\"Vue principale\"] { margin-left: 8px; padding: 2px; }\n:host([data-jwsd-atlas-ux]) .atlas-plugin-workspace nav[aria-label=\"Vue principale\"] button { padding-inline: 9px; min-height: 32px; }\n:host([data-jwsd-atlas-ux]) .atlas-plugin-workspace header:has(> nav[aria-label=\"Vue principale\"]) { height: 48px; }\n:host([data-jwsd-atlas-ux]) .atlas-plugin-workspace header:has(> nav[aria-label=\"Vue principale\"]) h1 + p { display: none; }\n:host([data-jwsd-atlas-ux]) .atlas-plugin-workspace header:has(> nav[aria-label=\"Vue principale\"]) button[aria-label=\"Ouvrir la recherche globale\"] { width: clamp(36px, 22cqw, 230px); height: 34px; min-width: 36px; }\n:host([data-jwsd-atlas-ux]) .atlas-age-probe { padding: 4px 10px; }\n:host([data-jwsd-atlas-ux]) .atlas-age-bar button { min-height: 30px; padding: 4px 7px; }\n:host([data-jwsd-atlas-ux]) .atlas-selection-bar { padding: 3px 8px; gap: 6px; flex-wrap: wrap; }\n:host([data-jwsd-atlas-ux]) .atlas-selection-bar button { min-height: 32px; padding: 4px 7px; }\n:host([data-jwsd-atlas-ux]) .atlas-plugin-shell button:focus-visible { outline: 2px solid var(--interactive-accent, var(--color-primary)); outline-offset: -2px; }\n:host([data-jwsd-atlas-focus]) .atlas-vault-toolbar,\n:host([data-jwsd-atlas-focus]) .atlas-age-probe,\n:host([data-jwsd-atlas-focus]) .atlas-selection-bar { display:none !important; }\n@container atlas (max-width: 560px) {\n  :host([data-jwsd-atlas-ux]) .atlas-vault-toolbar .atlas-vault-actions { flex:1 1 100%; }\n  :host([data-jwsd-atlas-ux]) .atlas-vault-context { flex:1 1 100%; }\n  :host([data-jwsd-atlas-ux]) .atlas-plugin-workspace header:has(> nav[aria-label=\"Vue principale\"]) button[aria-label=\"Ouvrir la recherche globale\"] { width:36px; padding:6px; }\n  :host([data-jwsd-atlas-ux]) .atlas-plugin-workspace header:has(> nav[aria-label=\"Vue principale\"]) button[aria-label=\"Ouvrir la recherche globale\"] span { display:none; }\n  :host([data-jwsd-atlas-ux]) .atlas-age-grid { grid-template-columns: minmax(0,1fr); }\n  :host([data-jwsd-atlas-ux]) .atlas-selection-bar > div { flex-wrap:wrap; }\n}\n\n/* Alpha 3: prioritize the existing consultation controls, without duplicating React state. */\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] button[aria-label=\"À ce moment-là\"] {\n  background:var(--color-primary-soft); color:var(--color-primary-dark); border:1px solid var(--color-stone);\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] button[aria-label=\"À ce moment-là\"] span { display:inline; white-space:normal; }\n:host([data-jwsd-atlas-ux]) [data-testid=\"detail-panel\"] [role=\"tablist\"] { padding:4px; gap:3px; }\n:host([data-jwsd-atlas-ux]) [data-testid=\"detail-panel\"] [role=\"tab\"] { min-height:36px; }\n:host([data-jwsd-atlas-ux]) [data-testid=\"detail-panel\"] [role=\"tabpanel\"] { padding:14px; }\n:host([data-jwsd-atlas-ux]) [data-testid=\"detail-panel\"] > div:last-child { padding:8px; }\n@container atlas (min-width:1024px) {\n  :host([data-jwsd-atlas-ux]) [data-testid=\"detail-panel\"] { width:clamp(310px,32cqw,430px); }\n}\n@container atlas (max-width:560px) {\n  :host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] > div:first-child { flex-wrap:wrap; gap:4px; }\n  :host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] button[aria-label=\"À ce moment-là\"] { min-height:32px; font-size:11px; }\n}\n\n/* Only suppress duplicates after all replacement targets have been found. */\n:host([data-jwsd-shortcuts-ready]) .atlas-plugin-workspace nav[aria-label=\"Vue principale\"],\n:host([data-jwsd-shortcuts-ready]) .atlas-plugin-workspace header:has(> nav[aria-label=\"Vue principale\"]) button[aria-label=\"Ouvrir la recherche globale\"],\n:host([data-jwsd-shortcuts-ready]) .atlas-plugin-workspace nav:not([aria-label]):has(> button[aria-label=\"Ouvrir la recherche globale\"]) { display:none !important; }\n";
  const focusStates = new WeakMap();
  // The original controls remain the only source of truth. No new historical data or view state.
  const shortcuts = [
    {id:'timeline',label:'Frise',icon:'clock',tab:'Frise'},
    {id:'map',label:'Carte',icon:'map',tab:'Carte'},
    {id:'search',label:'Rechercher',icon:'search',selector:'button[aria-label="Ouvrir la recherche globale"]'},
    {id:'moment',label:'À ce moment-là',icon:'calendar-range',selector:'[data-testid="timeline-view"] button[aria-label="À ce moment-là"]'}
  ];
  const atlasShadow = root => root.querySelector('.atlas-obsidian-surface')?.shadowRoot;
  function nativeControl(root, action) {
    const shadow = atlasShadow(root);
    if (!shadow) return null;
    if (action.tab) {
      return Array.from(shadow.querySelectorAll('nav[aria-label="Vue principale"] button'))
        .find(button => button.textContent.trim() === action.tab) || null;
    }
    return shadow.querySelector(action.selector);
  }
  // Primary modules use the verified 0.22.9 plugin entry points.
  const studyModules = [
    {id:'home',label:'Accueil',icon:'house',method:'openStudyDesk',args:['home']},
    {id:'search',label:'Recherche',icon:'search',method:'openDeskPanel'},
    {id:'bible',label:'Bible',icon:'book-open',method:'openStudyDesk',args:['bible']},
    {id:'library',label:'Bibliothèque',icon:'library-big',method:'openVisualLibrary'},
    {id:'atlas',label:'Atlas biblique',icon:'map',method:'openAtlas'},
    {id:'talk',label:'Atelier discours',icon:'presentation',method:'openTalkStudio'}
  ];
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
      if (root.querySelector(':scope > .jwsd-ux-nav') && !(kind===STUDY && root.querySelector('.biblelab-side-header') && !root.querySelector(':scope > .jwsd-ux-module-nav'))) return;
      if(kind===STUDY) root.querySelector(':scope > .jwsd-ux-nav')?.remove();
      if (kind === STUDY && root.querySelector('.biblelab-side-header')) {
        this._uxStudy(root);
        return;
      }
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
        const tools = doc.createElement('div');
        tools.className = 'jwsd-ux-shortcuts';
        tools.setAttribute('role','group');
        tools.setAttribute('aria-label','Navigation rapide de l’Atlas');
        for (const action of shortcuts) {
          const button = doc.createElement('button');
          button.type = 'button';
          button.className = 'jwsd-ux-shortcut';
          button.setAttribute('data-jwsd-action', action.id);
          const glyph = doc.createElement('span');
          glyph.setAttribute('aria-hidden','true');
          setIcon(glyph,action.icon);
          const title = doc.createElement('span');
          title.textContent = action.label;
          button.append(glyph,title);
          if(action.id==='moment') button.title='Explorer la période visible de la frise';
          button.addEventListener('click', () => this._uxActivate(root,action.id));
          tools.append(button);
        }
        nav.append(tools);
      }
      root.classList.add('jwsd-ux-root');
      if (kind === ATLAS) root.classList.add('jwsd-ux-atlas');
      root.prepend(nav);
      if (kind === ATLAS) this._uxRefresh(root);
    }
    _uxModule(action) {
      const module=studyModules.find(item=>item.id===action);
      if(!module || typeof this[module.method]!=='function') {
        new Notice('Cet espace est indisponible.'); return Promise.resolve(false);
      }
      return Promise.resolve().then(async()=>{
        if(action==='search') {
          await this.openDeskPanel(view=>{
            if(typeof view.setTab!=='function') throw new Error('Recherche stable indisponible');
            view.setTab('wol');
          });
        } else await this[module.method](...(module.args||[]));
        return true;
      }).catch(error=>{
        console.warn('JWSD: accès au module',action,error);
        new Notice('Impossible d’ouvrir cet espace. Les commandes d’origine restent accessibles.');
        return false;
      });
    }
    _uxStudy(root) {
      const header=root.querySelector('.biblelab-side-header');
      if(!header) return;
      const nav=root.ownerDocument.createElement('nav');
      nav.className='jwsd-ux-nav jwsd-ux-module-nav';
      nav.setAttribute('aria-label','Modules de JW Study Desk');
      for(const module of studyModules) {
        if(typeof this[module.method]!=='function') continue;
        const button=root.ownerDocument.createElement('button');
        button.type='button';
        button.className='jwsd-ux-module';
        button.setAttribute('data-jwsd-module',module.id);
        const glyph=root.ownerDocument.createElement('span');
        glyph.setAttribute('aria-hidden','true');
        setIcon(glyph,module.icon);
        const title=root.ownerDocument.createElement('span');
        title.textContent=module.label;
        button.append(glyph,title);
        button.addEventListener('click',()=>this._uxModule(module.id));
        nav.append(button);
      }
      if(!nav.children.length) return;
      root.classList.add('jwsd-ux-root','jwsd-ux-study');
      // Keep native contextual tabs, header and actions intact; nav is a sibling, not inside their renderer.
      header.after(nav);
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
    _uxActivate(root,id) {
      const action=shortcuts.find(item=>item.id===id);
      const target=action && nativeControl(root,action);
      if (!target || target.disabled) {
        new Notice('Commande indisponible dans cette vue.'); return false;
      }
      target.click();
      return true;
    }
    _uxRefresh(root) {
      const nav = root.querySelector(':scope > .jwsd-ux-nav');
      const tools = nav?.querySelector('.jwsd-ux-shortcuts');
      if(!tools) return;
      let ready=true;
      for(const action of shortcuts) {
        const button=tools.querySelector('[data-jwsd-action="'+action.id+'"]');
        if(!button){ready=false;continue;}
        const native=nativeControl(root,action);
        button.disabled=!native || native.disabled;
        if(action.id!=='moment' && button.disabled) ready=false;
        if(action.tab) button.setAttribute('aria-pressed',String(native?.getAttribute('aria-pressed')==='true'));
      }
      root.querySelector('.atlas-obsidian-surface')?.toggleAttribute('data-jwsd-shortcuts-ready',ready);
    }
    _uxWatchShadow(root, entry) {
      const shadow=atlasShadow(root);
      if(entry.shadow===shadow) return;
      entry.inner?.disconnect();
      entry.shadow=shadow;
      entry.inner=null;
      if(!shadow) return;
      const win=root.ownerDocument.defaultView;
      const refresh=()=>{
        if(entry.frame!=null) return;
        entry.frame=win.requestAnimationFrame(()=>{
          entry.frame=null;
          if(root.isConnected) this._uxRefresh(root);
        });
      };
      entry.inner=new win.MutationObserver(refresh);
      entry.inner.observe(shadow,{childList:true,subtree:true,attributes:true,attributeFilter:['aria-pressed','disabled']});
      this._uxRefresh(root);
    }
    _uxDisconnect(root,entry) {
      entry.outer.disconnect();
      entry.inner?.disconnect();
      if(entry.frame!=null) root.ownerDocument.defaultView?.cancelAnimationFrame(entry.frame);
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
                const entry={outer:null,inner:null,shadow:null,frame:null};
                entry.outer = new Observer(() => {
                  if (root.isConnected && root.firstElementChild) {
                    this._uxMount(root, kind);
                    if(kind===ATLAS) this._uxWatchShadow(root,entry);
                  }
                });
                entry.outer.observe(root, {childList:true});
                this._uxRoots.set(root, entry);
              }
            }
            if(kind===ATLAS && this._uxRoots.has(root)) this._uxWatchShadow(root,this._uxRoots.get(root));
          } catch(error) { console.warn('JWSD navigation facultative', error); }
        }
      }
      for (const [root, entry] of this._uxRoots) {
        if (!next.has(root)) { this._uxDisconnect(root,entry); this._uxRoots.delete(root); this._uxClear(root); }
      }
    }
    _uxClear(root) {
      const host = root.querySelector('.atlas-obsidian-surface');
      host?.shadowRoot?.querySelector('style[data-jwsd-atlas-style]')?.remove();
      host?.removeAttribute('data-jwsd-atlas-ux');
      host?.removeAttribute('data-jwsd-atlas-focus');
      host?.removeAttribute('data-jwsd-shortcuts-ready');
      focusStates.delete(root);
      root.querySelector(':scope > .jwsd-ux-nav')?.remove();
      root.classList.remove('jwsd-ux-root', 'jwsd-ux-atlas', 'jwsd-ux-study');
    }
    onunload() {
      for (const [root, entry] of this._uxRoots || []) { this._uxDisconnect(root,entry); this._uxClear(root); }
      this._uxRoots?.clear();
      return super.onunload?.();
    }
  }
  module.exports = StudyDeskUX;
})();

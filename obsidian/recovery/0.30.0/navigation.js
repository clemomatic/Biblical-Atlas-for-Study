/* First stage of JWSD UX rebuild. Original plugin stays responsible for all study and atlas data. */
;(() => {
  'use strict';
  const { Notice, setIcon } = require('obsidian');
  const StablePlugin = module.exports;
  if (typeof StablePlugin !== 'function') throw new Error('JWSD: base stable absente');
  const STUDY = 'bible-lab-sidebar', ATLAS = 'atlas-biblique';
  // This stylesheet lives inside the Atlas shadow DOM.
  const ATLAS_STYLE = "\n/* Scoped to the actual Atlas shadow root, never the Obsidian vault. */\n:host([data-jwsd-atlas-ux]) .atlas-vault-toolbar {\n  padding: 6px 10px; gap: 8px; flex-wrap: wrap;\n  background: var(--color-paper); border-bottom: 1px solid var(--color-stone);\n}\n:host([data-jwsd-atlas-ux]) .atlas-vault-context { gap: 7px; flex: 1 1 140px; min-width: 0; }\n:host([data-jwsd-atlas-ux]) .atlas-vault-monogram { width: 30px; height: 30px; border-radius: 6px; }\n:host([data-jwsd-atlas-ux]) .atlas-vault-context p { margin: 0; font-size: 12px; }\n:host([data-jwsd-atlas-ux]) .atlas-vault-toolbar .atlas-vault-actions { flex: 0 1 auto; gap: 4px; flex-wrap: wrap; }\n:host([data-jwsd-atlas-ux]) .atlas-vault-toolbar .atlas-vault-button { min-height: 32px; padding: 4px 8px; font-size: 12px; }\n:host([data-jwsd-atlas-ux]) .atlas-plugin-workspace nav[aria-label=\"Vue principale\"] { margin-left: 8px; padding: 2px; }\n:host([data-jwsd-atlas-ux]) .atlas-plugin-workspace nav[aria-label=\"Vue principale\"] button { padding-inline: 9px; min-height: 32px; }\n:host([data-jwsd-atlas-ux]) .atlas-plugin-workspace header:has(> nav[aria-label=\"Vue principale\"]) { height: 48px; }\n:host([data-jwsd-atlas-ux]) .atlas-plugin-workspace header:has(> nav[aria-label=\"Vue principale\"]) h1 + p { display: none; }\n:host([data-jwsd-atlas-ux]) .atlas-plugin-workspace header:has(> nav[aria-label=\"Vue principale\"]) button[aria-label=\"Ouvrir la recherche globale\"] { width: clamp(36px, 22cqw, 230px); height: 34px; min-width: 36px; }\n:host([data-jwsd-atlas-ux]) .atlas-age-probe { padding: 4px 10px; }\n:host([data-jwsd-atlas-ux]) .atlas-age-bar button { min-height: 30px; padding: 4px 7px; }\n:host([data-jwsd-atlas-ux]) .atlas-selection-bar { padding: 3px 8px; gap: 6px; flex-wrap: wrap; }\n:host([data-jwsd-atlas-ux]) .atlas-selection-bar button { min-height: 32px; padding: 4px 7px; }\n:host([data-jwsd-atlas-ux]) .atlas-plugin-shell button:focus-visible { outline: 2px solid var(--interactive-accent, var(--color-primary)); outline-offset: -2px; }\n:host([data-jwsd-atlas-focus]) .atlas-vault-toolbar,\n:host([data-jwsd-atlas-focus]) .atlas-age-probe,\n:host([data-jwsd-atlas-focus]) .atlas-selection-bar { display:none !important; }\n@container atlas (max-width: 560px) {\n  :host([data-jwsd-atlas-ux]) .atlas-vault-toolbar .atlas-vault-actions { flex:1 1 100%; }\n  :host([data-jwsd-atlas-ux]) .atlas-vault-context { flex:1 1 100%; }\n  :host([data-jwsd-atlas-ux]) .atlas-plugin-workspace header:has(> nav[aria-label=\"Vue principale\"]) button[aria-label=\"Ouvrir la recherche globale\"] { width:36px; padding:6px; }\n  :host([data-jwsd-atlas-ux]) .atlas-plugin-workspace header:has(> nav[aria-label=\"Vue principale\"]) button[aria-label=\"Ouvrir la recherche globale\"] span { display:none; }\n  :host([data-jwsd-atlas-ux]) .atlas-age-grid { grid-template-columns: minmax(0,1fr); }\n  :host([data-jwsd-atlas-ux]) .atlas-selection-bar > div { flex-wrap:wrap; }\n}\n\n/* Alpha 3: prioritize the existing consultation controls, without duplicating React state. */\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] button[aria-label=\"À ce moment-là\"] {\n  background:var(--color-primary-soft); color:var(--color-primary-dark); border:1px solid var(--color-stone);\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] button[aria-label=\"À ce moment-là\"] span { display:inline; white-space:normal; }\n:host([data-jwsd-atlas-ux]) [data-testid=\"detail-panel\"] [role=\"tablist\"] { padding:4px; gap:3px; }\n:host([data-jwsd-atlas-ux]) [data-testid=\"detail-panel\"] [role=\"tab\"] { min-height:36px; }\n:host([data-jwsd-atlas-ux]) [data-testid=\"detail-panel\"] [role=\"tabpanel\"] { padding:14px; }\n:host([data-jwsd-atlas-ux]) [data-testid=\"detail-panel\"] > div:last-child { padding:8px; }\n@container atlas (min-width:1024px) {\n  :host([data-jwsd-atlas-ux]) [data-testid=\"detail-panel\"] { width:clamp(310px,32cqw,430px); }\n}\n@container atlas (max-width:560px) {\n  :host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] > div:first-child { flex-wrap:wrap; gap:4px; }\n  :host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] button[aria-label=\"À ce moment-là\"] { min-height:32px; font-size:11px; }\n}\n\n/* Only suppress duplicates after all replacement targets have been found. */\n:host([data-jwsd-shortcuts-ready]) .atlas-plugin-workspace nav[aria-label=\"Vue principale\"],\n:host([data-jwsd-shortcuts-ready]) .atlas-plugin-workspace header:has(> nav[aria-label=\"Vue principale\"]) button[aria-label=\"Ouvrir la recherche globale\"],\n:host([data-jwsd-shortcuts-ready]) .atlas-plugin-workspace nav:not([aria-label]):has(> button[aria-label=\"Ouvrir la recherche globale\"]) { display:none !important; }\n\n/* Alpha 6: one native zoom scale, responsive tool strip and filter access. */\n:host([data-jwsd-atlas-ux]) .jwsd-atlas-scale { display:flex; align-items:center; gap:5px; font-size:11px; font-weight:600; color:var(--color-ink-soft); }\n:host([data-jwsd-atlas-ux]) .jwsd-atlas-scale select { min-height:32px; max-width:130px; padding:4px 6px; border:1px solid var(--color-stone); border-radius:6px; color:var(--color-ink); background:var(--color-paper); font:inherit; }\n:host([data-jwsd-atlas-ux]) .jwsd-atlas-display span { display:inline; }\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] > div:first-child { flex-wrap:wrap; gap:5px; }\n:host([data-jwsd-atlas-ux]) [data-testid=\"map-view\"] button[aria-controls=\"atlas-map-layer-menu\"] { min-height:36px; padding:6px 10px; }\n:host([data-jwsd-atlas-ux]) [data-testid=\"map-view\"] #atlas-map-layer-menu { max-width:calc(100% - 12px); padding:14px; }\n:host([data-jwsd-atlas-ux]) aside[aria-label=\"Légende et filtres de consultation\"] > div:first-child { height:46px; }\n@container atlas (max-width:560px) {\n  :host([data-jwsd-atlas-ux]) .jwsd-atlas-scale span { display:none; }\n  :host([data-jwsd-atlas-ux]) .jwsd-atlas-scale select { max-width:108px; }\n  :host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] input[aria-label=\"Niveau de zoom de la frise\"] { width:52px; }\n}\n\n/* Alpha 7: exact-year navigation and linked event actions. */\n:host([data-jwsd-atlas-ux]) .jwsd-atlas-year { display:flex; align-items:center; gap:4px; flex-wrap:wrap; margin:0; }\n:host([data-jwsd-atlas-ux]) .jwsd-atlas-year input, :host([data-jwsd-atlas-ux]) .jwsd-atlas-year select { min-height:32px; border:1px solid var(--color-stone); border-radius:6px; background:var(--color-paper); color:var(--color-ink); padding:4px 6px; font-size:12px; }\n:host([data-jwsd-atlas-ux]) .jwsd-atlas-year input { width:80px; }\n:host([data-jwsd-atlas-ux]) .jwsd-atlas-year button { min-height:32px; padding:4px 8px; }\n:host([data-jwsd-atlas-ux]) .jwsd-atlas-event-actions { display:grid; gap:6px; }\n:host([data-jwsd-atlas-ux]) .jwsd-atlas-event-map { min-height:38px; justify-content:center; padding:6px 10px; }\n\n/* Alpha 8: historical context and quick section index. */\n:host([data-jwsd-atlas-ux]) [data-testid=\"at-this-moment-panel\"] > header { padding:12px 14px; }\n:host([data-jwsd-atlas-ux]) .jwsd-atlas-context-modes, :host([data-jwsd-atlas-ux]) .jwsd-atlas-context-index { display:flex; flex-wrap:wrap; gap:5px; margin-top:8px; }\n:host([data-jwsd-atlas-ux]) .jwsd-atlas-context-modes button, :host([data-jwsd-atlas-ux]) .jwsd-atlas-context-index button { min-height:32px; padding:4px 8px; font-size:11px; }\n:host([data-jwsd-atlas-ux]) .jwsd-atlas-context-modes button[aria-pressed=\"true\"] { background:var(--color-primary-soft); color:var(--color-primary-dark); font-weight:700; }\n:host([data-jwsd-atlas-ux]) .jwsd-atlas-context-origin { margin-top:8px; border-left:3px solid var(--color-primary); padding:6px 9px; background:var(--color-paper-muted); }\n:host([data-jwsd-atlas-ux]) .jwsd-atlas-context-origin p { margin:4px 0 0; font-size:11px; }\n:host([data-jwsd-atlas-ux]) [data-testid=\"at-this-moment-panel\"] section { scroll-margin-top:12px; }\n\n/* Alpha 9: use the native toolbar's remaining space without repeating controls. */\n:host([data-jwsd-shortcuts-ready][data-jwsd-moment-ready]) [data-testid=\"timeline-view\"] button[aria-label=\"À ce moment-là\"] { display:none !important; }\n:host([data-jwsd-shortcuts-ready]) .atlas-plugin-workspace header:has(> nav[aria-label=\"Vue principale\"]) > div { flex:1 1 auto; }\n:host([data-jwsd-shortcuts-ready]) .atlas-plugin-workspace header:has(> nav[aria-label=\"Vue principale\"]) { justify-content:space-between; }\n:host([data-jwsd-atlas-ux]) .jwsd-atlas-year input, :host([data-jwsd-atlas-ux]) .jwsd-atlas-year select, :host([data-jwsd-atlas-ux]) .jwsd-atlas-scale select { box-sizing:border-box; }\n:host([data-jwsd-atlas-ux]) .jwsd-atlas-context-index button:focus-visible { outline:2px solid var(--color-primary); outline-offset:-2px; }\n\n/* Alpha 13: discovery first; editing and age calculation are optional disclosures. */\n:host([data-jwsd-shortcuts-ready]) .atlas-vault-context[data-jwsd-selection=\"no\"],\n:host([data-jwsd-shortcuts-ready]) .atlas-vault-context .atlas-vault-monogram,\n:host([data-jwsd-shortcuts-ready]) .atlas-vault-context .atlas-vault-eyebrow,\n:host([data-jwsd-shortcuts-ready]) .atlas-vault-research { display:none !important; }\n:host([data-jwsd-shortcuts-ready]) .atlas-vault-actions { flex:1 1 auto; justify-content:flex-start; }\n:host([data-jwsd-atlas-ux]) .jwsd-atlas-advanced { flex:0 1 auto; min-width:0; }\n:host([data-jwsd-atlas-ux]) .jwsd-atlas-advanced[open] { flex:1 1 100%; }\n:host([data-jwsd-atlas-ux]) .jwsd-atlas-advanced summary,\n:host([data-jwsd-atlas-ux]) .jwsd-atlas-age-disclosure > summary { cursor:pointer; font-size:12px; font-weight:600; color:var(--color-ink-soft); padding:7px 9px; }\n:host([data-jwsd-atlas-ux]) .jwsd-atlas-advanced summary { border:1px solid var(--color-stone); border-radius:6px; min-height:32px; box-sizing:border-box; }\n:host([data-jwsd-atlas-ux]) .jwsd-atlas-advanced[open] summary { color:var(--color-primary-dark); background:var(--color-paper-muted); }\n:host([data-jwsd-atlas-ux]) .jwsd-atlas-advanced-list { display:flex; flex-wrap:wrap; gap:5px; padding:6px 0 2px; }\n:host([data-jwsd-atlas-ux]) .jwsd-atlas-advanced-list button { flex:1 1 140px; justify-content:flex-start; }\n:host([data-jwsd-atlas-ux]) .jwsd-atlas-age-disclosure { flex:none; background:var(--color-paper); border-bottom:1px solid var(--color-stone); }\n:host([data-jwsd-atlas-ux]) .jwsd-atlas-age-disclosure[open] > summary { color:var(--color-primary-dark); }\n:host([data-jwsd-atlas-focus]) .jwsd-atlas-age-disclosure { display:none !important; }\n:host([data-jwsd-atlas-ux]) .jwsd-atlas-age-disclosure > summary:focus-visible,\n:host([data-jwsd-atlas-ux]) .jwsd-atlas-advanced > summary:focus-visible { outline:2px solid var(--color-primary); outline-offset:-2px; }\n\n/* Alpha 14 — timeline-specific tokens. No changes to the surrounding map or reader. */\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] {\n  --color-paper:#faf9f6; --color-paper-muted:#efede8; --color-canvas:#faf9f6;\n  --color-ink:#24303c; --color-ink-soft:#455361; --color-ink-muted:#586575;\n  --color-stone:#b9c0c6; --color-stone-light:#dedbd5;\n  --color-primary:#28638e; --color-primary-dark:#184b70; --color-primary-soft:#dcebf6;\n  --color-bronze:#87551e; --color-bronze-soft:#f2dfc2;\n  --color-mineral:#39746d; --color-mineral-soft:#d9e8e2;\n  --color-olive:#52653c; --color-olive-soft:#e4e9d8;\n  --color-warning:#87551e; --color-danger:#a33d39;\n  --tl-accent:#586e81; --tl-fill:#dbe4f3; --tl-grid:#d8dce0;\n  --tl-selection:#28638e; --tl-tip:#24303c; --tl-tip-text:#faf9f6;\n  background:var(--color-paper); color:var(--color-ink);\n  color-scheme:light;\n}\n:host-context(.theme-dark):host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] {\n  --color-paper:#15191f; --color-paper-muted:#242a33; --color-canvas:#15191f;\n  --color-ink:#eff2f7; --color-ink-soft:#cbd4e0; --color-ink-muted:#aab7c8;\n  --color-stone:#566474; --color-stone-light:#353d49;\n  --color-primary:#a4d5ff; --color-primary-dark:#c4e3ff; --color-primary-soft:#263e55;\n  --color-bronze:#e9b879; --color-bronze-soft:#47392b;\n  --color-mineral:#9acbc1; --color-mineral-soft:#263d42;\n  --color-olive:#b6c99b; --color-olive-soft:#313d2e;\n  --color-warning:#e9b879; --color-danger:#f1a49b;\n  --tl-accent:#adc0d6; --tl-fill:#2b394c; --tl-grid:#353d49;\n  --tl-selection:#a4d5ff; --tl-tip:#e4ecf7; --tl-tip-text:#17212b;\n  color-scheme:dark;\n}\n/* Semantic palette uses existing lane identifiers, never names or inferred chronology. */\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] :is([data-timeline-lane=\"period-context\"],[data-pinned-timeline-lane=\"period-context\"],[data-timeline-lane=\"point-history\"],[data-timeline-lane=\"period-writing\"],[data-pinned-timeline-lane=\"period-writing\"],[data-timeline-lane=\"point-writing\"],[data-person-subcategory=\"prophets\"]) {--tl-accent:#536f9a;--tl-fill:#dbe4f3;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] :is([data-timeline-lane=\"period-reigns\"],[data-pinned-timeline-lane=\"period-reigns\"],[data-person-subcategory=\"judah-kings\"],[data-person-subcategory=\"united-monarchy\"],[data-person-subcategory=\"israel-kings\"]) {--tl-accent:#9b5654;--tl-fill:#efd9d5;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] :is([data-timeline-kind=\"point\"],[data-timeline-lane=\"period-covenants\"],[data-pinned-timeline-lane=\"period-covenants\"]) {--tl-accent:#956020;--tl-fill:#f2dfc2;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] :is([data-timeline-lane=\"period-journeys\"],[data-pinned-timeline-lane=\"period-journeys\"]) {--tl-accent:#83619a;--tl-fill:#e6dced;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] :is([data-timeline-kind=\"biography\"],[data-person-subcategory=\"people\"]) {--tl-accent:#39746d;--tl-fill:#d9e8e2;}\n:host-context(.theme-dark):host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] :is([data-timeline-lane=\"period-context\"],[data-pinned-timeline-lane=\"period-context\"],[data-timeline-lane=\"period-writing\"],[data-pinned-timeline-lane=\"period-writing\"],[data-person-subcategory=\"prophets\"]) {--tl-accent:#a4b9da;--tl-fill:#2b394c;}\n:host-context(.theme-dark):host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] :is([data-timeline-lane=\"period-reigns\"],[data-pinned-timeline-lane=\"period-reigns\"],[data-person-subcategory=\"judah-kings\"],[data-person-subcategory=\"united-monarchy\"],[data-person-subcategory=\"israel-kings\"]) {--tl-accent:#e2a39b;--tl-fill:#493233;}\n:host-context(.theme-dark):host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] :is([data-timeline-kind=\"point\"],[data-timeline-lane=\"period-covenants\"],[data-pinned-timeline-lane=\"period-covenants\"]) {--tl-accent:#e9b879;--tl-fill:#47392b;}\n:host-context(.theme-dark):host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] :is([data-timeline-lane=\"period-journeys\"],[data-pinned-timeline-lane=\"period-journeys\"]) {--tl-accent:#c6a3d8;--tl-fill:#3f334b;}\n:host-context(.theme-dark):host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] :is([data-timeline-kind=\"biography\"],[data-person-subcategory=\"people\"]) {--tl-accent:#9acbc1;--tl-fill:#263d42;}\n/* A biography ribbon can carry a more specific subcategory than its containing lane. */\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [data-person-subcategory=\"prophets\"] {--tl-accent:#536f9a;--tl-fill:#dbe4f3;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] :is([data-person-subcategory=\"judah-kings\"],[data-person-subcategory=\"united-monarchy\"],[data-person-subcategory=\"israel-kings\"]) {--tl-accent:#9b5654;--tl-fill:#efd9d5;}\n:host-context(.theme-dark):host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [data-person-subcategory=\"prophets\"] {--tl-accent:#a4b9da;--tl-fill:#2b394c;}\n:host-context(.theme-dark):host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] :is([data-person-subcategory=\"judah-kings\"],[data-person-subcategory=\"united-monarchy\"],[data-person-subcategory=\"israel-kings\"]) {--tl-accent:#e2a39b;--tl-fill:#493233;}\n/* Ruler and context surfaces. Never obscure underlying historical positions. */\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [aria-label=\"Règle chronologique\"] {background:var(--color-paper-muted)!important;border-bottom:1px solid var(--color-stone)!important;box-shadow:none;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [aria-label=\"Règle chronologique\"] span {font-family:var(--font-ui,system-ui,sans-serif);font-size:12px;font-weight:650;color:var(--color-ink)!important;font-variant-numeric:tabular-nums;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-timeline-grid {border-color:var(--tl-grid)!important;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-timeline-center {background:var(--color-bronze)!important;opacity:.65;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [data-testid=\"selected-event-marker\"] {background:var(--tl-selection)!important;width:2px!important;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [data-timeline-lane] {background-color:color-mix(in srgb,var(--tl-fill) 24%,var(--color-paper))!important;border-color:var(--color-stone-light)!important;box-shadow:inset 3px 0 0 var(--tl-accent)!important;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [data-timeline-lane] > button:first-child {background:var(--color-paper-muted)!important;border-color:var(--tl-accent)!important;color:var(--color-ink)!important;box-shadow:none;font-size:12px;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [data-timeline-lane] > button:first-child svg {color:var(--tl-accent)!important;}\n/* Original event fills/gradients remain intact, including custom colours and fuzzy dates.\n   A theme-aware label surface provides predictable contrast even over light colours. */\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-timeline-period-label {color:var(--color-ink)!important;background:var(--color-paper-muted);text-shadow:none!important;filter:none!important;border-radius:3px;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-timeline-period-label span {color:var(--color-ink)!important;font-weight:650;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-timeline-period {outline-color:var(--tl-accent)!important;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-timeline-point {background-color:var(--tl-accent)!important;border-color:var(--color-paper)!important;outline-color:var(--tl-accent)!important;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [data-testid=\"biographical-label\"] {background:var(--color-paper-muted)!important;color:var(--color-ink)!important;border-color:var(--tl-accent)!important;box-shadow:none!important;text-shadow:none!important;font-size:12px;font-weight:650;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-timeline-life {background-color:var(--tl-fill)!important;border-color:var(--tl-accent)!important;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [data-testid=\"participant-intersection\"],\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-timeline-item div[class*=\"bottom-full\"][class*=\"text-white\"] {background:var(--tl-tip)!important;color:var(--tl-tip-text)!important;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-timeline-item div[class*=\"bottom-full\"][class*=\"text-white\"] span {color:var(--tl-tip-text)!important;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [data-pinned-timeline-lane] button {color:var(--color-ink)!important;background-color:var(--tl-fill)!important;border-color:var(--tl-accent)!important;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-timeline-item:focus-visible {outline:2px solid var(--tl-selection)!important;outline-offset:3px;}\n\n/* Alpha 15 — Distinguish objects by form, not colour alone.\n   All positions, widths, hit targets, activity tracks and uncertainty masks remain native. */\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-timeline-point {\n  border-radius:2px!important;rotate:45deg;box-sizing:border-box;\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [data-jwsd-custom-color=\"yes\"] .jwsd-timeline-point {\n  background-color:var(--tl-custom-point, var(--tl-accent))!important;\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-timeline-period {\n  border-radius:3px!important;\n  box-sizing:border-box;\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-timeline-period::after {\n  content:\"\";position:absolute;inset:0;pointer-events:none;border:1px solid var(--tl-accent);border-radius:inherit;opacity:.85;\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [data-jwsd-object=\"journey\"] .jwsd-timeline-period::after {\n  border-style:dashed;border-width:1px 2px;\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [data-jwsd-object=\"journey\"] .jwsd-timeline-period {border-radius:1px!important;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] :is([data-jwsd-fuzzy-start=\"yes\"],[data-jwsd-fuzzy-end=\"yes\"]) .jwsd-timeline-period::after {\n  border-style:dashed;\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [data-jwsd-fuzzy-start=\"yes\"] .jwsd-timeline-period::after {border-left-color:transparent;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [data-jwsd-fuzzy-end=\"yes\"] .jwsd-timeline-period::after {border-right-color:transparent;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] :is([data-jwsd-certainty=\"possible\"],[data-jwsd-certainty=\"unknown\"]) .jwsd-timeline-period::after {border-style:dashed;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [data-jwsd-certainty=\"probable\"] .jwsd-timeline-period::after {border-style:dotted;}\n/* Keep the underlying coloured bar visible above and below the readable label. */\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-timeline-period-label {\n  top:2px!important;bottom:2px!important;background:var(--color-paper)!important;\n  border-radius:2px;box-shadow:none;\n}\n/* Life is a rounded continuous ribbon; an activity-only span is angular.\n   Overlay segments retain their original patterns and uncertainty masks. */\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [data-jwsd-span=\"life\"] .jwsd-timeline-life {border-radius:999px!important;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [data-jwsd-span=\"activity\"] .jwsd-timeline-life {border-radius:2px!important;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-timeline-activity {border-radius:1px!important;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [data-jwsd-certainty=\"probable\"] .jwsd-timeline-life {border-style:dotted!important;}\n/* Viewport proximity is not selection. Keep the existing z-order but tone down its ring. */\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [data-jwsd-state=\"nearby\"] :is(.jwsd-timeline-period,.jwsd-timeline-point,[data-testid=\"biographical-ribbon\"]) {box-shadow:0 0 0 1px var(--tl-accent)!important;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [data-jwsd-state=\"selected\"] :is(.jwsd-timeline-period,.jwsd-timeline-point,[data-testid=\"biographical-ribbon\"]) {box-shadow:0 0 0 2px var(--color-paper),0 0 0 4px var(--tl-selection)!important;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [data-jwsd-state=\"selected\"] :is(.jwsd-timeline-point-label,[data-testid=\"biographical-label\"],.jwsd-timeline-period-label) {font-weight:750!important;}\n/* Native collapsible key, no additional permanent toolbar. */\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-timeline-object-legend {font-size:11px;color:var(--color-ink-soft);margin-top:4px;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-timeline-object-legend summary {cursor:pointer;font-weight:650;min-height:22px;display:list-item;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-timeline-object-key {display:flex;flex-wrap:wrap;gap:6px 15px;padding:5px 0;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-timeline-object-key > span {display:inline-flex;align-items:center;gap:7px;white-space:nowrap;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [data-jwsd-symbol] {display:inline-block;width:25px;height:10px;box-sizing:border-box;flex:none;border:1px solid var(--tl-accent);background:var(--tl-fill);border-radius:2px;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [data-jwsd-symbol=\"point\"] {width:9px;height:9px;margin-inline:8px;rotate:45deg;background:var(--color-bronze);border-color:var(--color-bronze);}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [data-jwsd-symbol=\"life\"] {border-radius:999px;background:var(--color-mineral-soft);border-color:var(--color-mineral);}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [data-jwsd-symbol=\"activity\"] {height:5px;background:var(--color-mineral);border-color:var(--color-mineral);}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [data-jwsd-symbol=\"journey\"] {border-style:dashed;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [data-jwsd-symbol=\"uncertain\"] {border-style:dashed;background:linear-gradient(to right,transparent,var(--tl-fill),transparent);}\n\n/* Alpha 15.1 — editorial typography. Names and titles are primary; metadata is secondary. */\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] {\n  --tl-font:var(--font-interface,system-ui,sans-serif);\n  font-family:var(--tl-font);\n  font-variant-numeric:tabular-nums;\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-glyph {\n  display:block;width:14px;height:14px;min-width:14px;flex:none;color:var(--color-ink-soft);\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-lane-heading {\n  gap:8px;min-height:32px;padding:4px 10px;letter-spacing:0;border-radius:0 6px 6px 0;\n  background:var(--color-paper)!important;box-shadow:none!important;\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-lane-heading .jwsd-tl-glyph {width:17px;height:17px;min-width:17px;color:var(--tl-accent)!important;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-lane-heading .jwsd-tl-lane-name {\n  font-size:14px;font-weight:700;letter-spacing:-.015em;line-height:1.3;\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-lane-heading > span:not(.jwsd-tl-lane-name) {font-size:10px;font-weight:450;color:var(--color-ink-muted)!important;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-timeline-point-label,\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-timeline-period-label,\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [data-testid=\"biographical-label\"] {\n  font-family:var(--tl-font);font-size:12px;line-height:1.25;letter-spacing:0;\n  gap:5px;min-width:0;box-sizing:border-box;\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-timeline-point-label > span:not(.jwsd-tl-date),\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-timeline-period-label > span:not(.jwsd-tl-date) {\n  font-size:12px;font-weight:600;line-height:1.25;text-shadow:none!important;\n  min-width:0;flex:0 1 auto;\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [data-testid=\"biographical-label\"] {\n  display:flex;align-items:center;padding-inline:5px;box-shadow:none!important;\n  border-radius:0 3px 3px 0;gap:5px;\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-person-name {\n  font-size:13px;font-weight:700;min-width:0;flex:0 1 auto;letter-spacing:-.015em;\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-date,\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-timeline-period-label .jwsd-tl-date {\n  color:var(--color-ink-muted)!important;font-size:10px!important;font-weight:450!important;\n  font-variant-numeric:tabular-nums;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;\n  min-width:0;max-width:38%;flex:0 3 auto;padding-inline-start:5px;\n  border-inline-start:1px solid var(--color-stone-light);line-height:1.2;\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [data-jwsd-state=\"selected\"] :is(.jwsd-tl-person-name,.jwsd-timeline-point-label > span:not(.jwsd-tl-date),.jwsd-timeline-period-label > span:not(.jwsd-tl-date)) {font-weight:750!important;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [data-jwsd-state=\"selected\"] .jwsd-tl-glyph {color:var(--tl-selection);}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [aria-label=\"Règle chronologique\"] span {font-size:12px;font-weight:700;letter-spacing:.015em;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] [aria-label=\"Ères historiques\"] span[class*=\"font-serif\"] {font-family:var(--tl-font);font-weight:700;font-size:15px;letter-spacing:-.02em;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-timeline-object-legend {font-family:var(--tl-font);}\n\n/* Alpha 15.2 — one editorial canvas, not a series of independent coloured cards.\n   The native horizontal date origin is shared by the ruler, marks and guides. */\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-canvas-lanes {\n  padding:0!important;margin:0!important;display:block;\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-lane {\n  margin:0!important;padding:5px 0 7px!important;\n  background:transparent!important;box-shadow:none!important;border:0!important;\n  border-bottom:1px solid var(--color-stone-light)!important;\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-lane[data-jwsd-collapsed=\"yes\"] {padding-bottom:2px!important;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-lane > .jwsd-tl-lane-heading {\n  margin-block:0 6px;padding:4px 10px 4px 0;left:12px;\n  min-height:30px;border:0!important;border-radius:4px;\n  background:var(--color-paper)!important;box-shadow:none!important;\n  text-align:left;\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-lane > .jwsd-tl-lane-heading:hover {\n  background:var(--color-paper-muted)!important;\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-lane .jwsd-tl-lane-name {\n  font-size:14px;font-weight:700;letter-spacing:-.02em;\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-lane-body {margin:0;padding:0;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-ruler-tick {transform:translateX(-50%);}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-ruler-tick > span {white-space:nowrap;line-height:1.25;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-lane .jwsd-timeline-point {translate:-50% 0;}\n/* Calm context bands, with the original era and book positions unchanged. */\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-era {filter:saturate(.6);}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-book-frame {opacity:.55;}\n/* For default, certain bars the fill itself becomes the label surface.\n   Keep the neutral background for user colours or uncertain gradients. */\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-lane [data-jwsd-custom-color=\"no\"][data-jwsd-fuzzy-start=\"no\"][data-jwsd-fuzzy-end=\"no\"] .jwsd-timeline-period-label {\n  background:transparent!important;\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-lane .jwsd-timeline-period-label {\n  padding-inline:5px;max-width:100%;\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-lane [data-testid=\"biographical-label\"] {\n  border-inline-start:0!important;background:var(--color-paper)!important;\n  padding-inline:2px 6px;border-radius:3px;box-shadow:none!important;\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-lane [data-testid=\"biographical-label\"] .jwsd-tl-glyph {color:var(--tl-accent);}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-lane .jwsd-timeline-point-label {\n  background:var(--color-paper);border-radius:3px;padding-inline:2px;\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-lane [data-jwsd-state=\"selected\"] .jwsd-timeline-point-label {\n  background:var(--color-primary-soft);\n}\n/* Footer information is useful on demand, not a permanent second dashboard. */\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-footer {\n  padding:0 10px!important;max-height:min(34vh,240px);overflow:auto;\n  background:var(--color-paper-muted);color:var(--color-ink-soft);\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-footer-summary {\n  cursor:pointer;display:flex;align-items:center;gap:7px;min-height:30px;\n  font-size:11px;font-weight:650;list-style:none;\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-footer-summary::-webkit-details-marker {display:none;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-footer-summary::after {content:\"+\";font-size:16px;margin-inline-start:auto;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-footer[open] .jwsd-tl-footer-summary::after {content:\"−\";}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-footer-count {font-weight:450;color:var(--color-ink-muted);}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-context-key {border-top:1px solid var(--color-stone-light);padding-top:4px;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-footer[open] {padding-bottom:8px!important;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-footer-summary:focus-visible {outline:2px solid var(--tl-selection);outline-offset:-2px;}\n@media (pointer:coarse) {\n  :host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-footer-summary {min-height:40px;}\n}\n\n/* Alpha 16 — understated discovery markers on their own temporal rail. */\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-discovery-rail {\n  position:relative;box-sizing:border-box;background:var(--color-paper);\n  border-bottom:1px solid var(--color-stone-light);isolation:isolate;\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-discovery-group {position:absolute;inset:0;pointer-events:none;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-discovery-range {\n  position:absolute;bottom:4px;height:4px;border:1px solid var(--tl-accent);border-top:0;\n  opacity:.65;box-sizing:border-box;\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-discovery-count {\n  position:absolute;top:3px;transform:translateX(-50%);pointer-events:auto;\n  height:24px;min-width:30px;max-width:36px;padding:0 4px;box-sizing:border-box;\n  background:var(--color-paper-muted);color:var(--color-ink-soft);border:1px solid var(--tl-accent);\n  border-radius:12px;font:600 11px/1 var(--tl-font,system-ui,sans-serif);\n  font-variant-numeric:tabular-nums;cursor:zoom-in;white-space:nowrap;z-index:1;\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-discovery-count:hover,\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-discovery-count:focus-visible {\n  color:var(--color-primary-dark);background:var(--color-primary-soft);border-color:var(--tl-selection);\n  outline:2px solid var(--tl-selection);outline-offset:1px;z-index:3;\n}\n\n/* Alpha 16.1 — the same quiet vocabulary for discovery and actual overlapping records. */\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-coincident-count {\n  position:absolute;transform:translateX(-50%);z-index:45;\n  display:inline-grid;place-items:center;min-width:24px;height:24px;padding:0 5px;\n  border:1px solid var(--tl-accent);border-radius:8px;\n  background:var(--color-paper);color:var(--color-ink);\n  font:650 11px/1 var(--tl-font,system-ui,sans-serif);\n  font-variant-numeric:tabular-nums;cursor:pointer;box-sizing:border-box;\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] :is(.jwsd-tl-coincident-count,.jwsd-tl-discovery-count):is(:hover,:focus-visible) {\n  background:var(--color-primary-soft);color:var(--color-primary-dark);border-color:var(--tl-selection);\n  outline:2px solid var(--tl-selection);outline-offset:2px;\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-discovery-dialog {\n  box-sizing:border-box;width:min(440px,calc(100vw - 32px));max-height:min(65vh,480px);\n  margin:auto;padding:0;border:1px solid var(--color-stone);border-radius:12px;\n  background:var(--color-paper);color:var(--color-ink);box-shadow:0 16px 48px #0005;\n  font-family:var(--tl-font,system-ui,sans-serif);overflow:auto;\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-discovery-dialog::backdrop {background:#11182766;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-discovery-header {\n  position:sticky;top:0;display:flex;justify-content:space-between;align-items:flex-start;gap:12px;\n  background:var(--color-paper);border-bottom:1px solid var(--color-stone-light);padding:16px;z-index:1;\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-discovery-header h2 {margin:0;font-size:17px;font-weight:700;letter-spacing:-.02em;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-discovery-header p {margin:4px 0 0;font-size:12px;color:var(--color-ink-muted);}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-discovery-list {padding:4px 12px 12px;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-discovery-entry {\n  display:flex;align-items:center;gap:10px;width:100%;min-height:44px;padding:9px 5px;\n  border:0;border-bottom:1px solid var(--color-stone-light);background:transparent;\n  color:var(--color-ink);text-align:left;cursor:pointer;\n}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-discovery-entry > span:nth-child(2) {flex:1;min-width:0;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-discovery-entry strong {display:block;font-size:13px;font-weight:650;line-height:1.35;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-discovery-entry small {display:block;font-size:11px;color:var(--color-ink-muted);margin-top:3px;}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-discovery-entry:hover {background:var(--color-paper-muted);}\n:host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] .jwsd-tl-discovery-entry:focus-visible {outline:2px solid var(--tl-selection);outline-offset:-2px;border-radius:4px;}\n@media (prefers-reduced-motion:reduce) {\n  :host([data-jwsd-atlas-ux]) [data-testid=\"timeline-view\"] :is(.jwsd-timeline-item,.jwsd-tl-lane,.jwsd-tl-lane-body,.jwsd-timeline-point,.jwsd-timeline-period,.jwsd-timeline-period-label) {transition:none!important;}\n}\n";
  const focusStates = new WeakMap();
  // The original controls remain the only source of truth. No new historical data or view state.
  const shortcuts = [
    {id:'timeline',label:'Frise',icon:'clock',tab:'Frise'},
    {id:'map',label:'Carte',icon:'map',tab:'Carte'},
    {id:'search',label:'Rechercher',icon:'search',selector:'button[aria-label="Ouvrir la recherche globale"]'},
    {id:'moment',label:'À ce moment-là',icon:'calendar-range',selector:'[data-testid="timeline-view"] button[aria-label="À ce moment-là"]'},
    {id:'filters',label:'Filtres',icon:'list-filter',selector:'button[aria-label="Ouvrir les filtres"]'},
    {id:'layers',label:'Couches',icon:'layers',selector:'[data-testid="map-view"] button[aria-controls="atlas-map-layer-menu"]'}
  ];
  const atlasShadow = root => root.querySelector('.atlas-obsidian-surface')?.shadowRoot;
  function nativeControl(root, action) {
    const shadow = atlasShadow(root);
    if (!shadow) return null;
    if (action.tab) {
      return Array.from(shadow.querySelectorAll('nav[aria-label="Vue principale"] button'))
        .find(button => button.textContent.trim() === action.tab) || null;
    }
    if(action.id==='filters') {
      // Desktop sidebar toggle and mobile overlay are the original controls.
      const options=['button[aria-label="Déployer la légende"]','button[aria-label="Replier la légende"]',action.selector];
      for(const selector of options) {
        const candidate=shadow.querySelector(selector);
        if(candidate && (typeof candidate.getClientRects!=='function'||candidate.getClientRects().length)) return candidate;
      }
      return null;
    }
    if(action.id==='layers') {
      const current=nativeControl(root,shortcuts[1]);
      if(current?.getAttribute('aria-pressed')!=='true') return null;
    }
    return shadow.querySelector(action.selector);
  }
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
      const existing = root.querySelector(':scope > .jwsd-ux-nav');
      if (kind===STUDY && root.querySelector('.biblelab-side-header')) existing?.remove();
      else if(existing) { if(kind===ATLAS) this._uxRefresh(root); return; }
      if (kind === STUDY && root.querySelector('.biblelab-side-header')) {
        // Alpha 5: sidebar destinations are rendered by the native view itself.
        root.classList.add('jwsd-ux-root','jwsd-ux-study');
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
      if(atlasShadow(root)?.querySelector('[role="dialog"][aria-modal="true"]')) return false;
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
      let ready=true, momentReady=false;
      const shadow=atlasShadow(root);
      const dialog=Boolean(shadow?.querySelector('[role="dialog"][aria-modal="true"]'));
      for(const action of shortcuts) {
        const button=tools.querySelector('[data-jwsd-action="'+action.id+'"]');
        if(!button){ready=false;continue;}
        const native=nativeControl(root,action);
        button.disabled=!native || Boolean(native.disabled);
        if(['timeline','map','search'].includes(action.id) && button.disabled) ready=false;
        if(action.id==='moment') momentReady=!button.disabled;
        // Context-only actions disappear when their native target is not relevant.
        if(action.id==='layers') button.hidden=!native;
        // A modal must own keyboard focus; avoid invoking other views behind it.
        if(dialog) button.disabled=true;
        if(action.tab) button.setAttribute('aria-pressed',String(native?.getAttribute('aria-pressed')==='true'));
      }
      const host=root.querySelector('.atlas-obsidian-surface');
      host?.toggleAttribute('data-jwsd-shortcuts-ready',ready);
      host?.toggleAttribute('data-jwsd-moment-ready',momentReady);
      for(const button of nav.querySelectorAll('.jwsd-ux-destination, .jwsd-ux-focus')) {
        button.disabled=dialog || button.getAttribute('aria-current')==='page';
      }
    }
    _uxWatchShadow(root, entry) {
      const shadow=atlasShadow(root);
      if(entry.shadow===shadow) return;
      entry.inner?.disconnect();
      entry.resize?.disconnect();
      entry.resize=null;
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
      if(win.ResizeObserver) {
        entry.resize=new win.ResizeObserver(refresh);
        entry.resize.observe(root);
      }
      entry.inner.observe(shadow,{childList:true,subtree:true,attributes:true,attributeFilter:['aria-pressed','aria-expanded','aria-label','disabled']});
      this._uxRefresh(root);
    }
    _uxDisconnect(root,entry) {
      entry.outer.disconnect();
      entry.inner?.disconnect();
      entry.resize?.disconnect();
      if(entry.frame!=null) root.ownerDocument.defaultView?.cancelAnimationFrame(entry.frame);
    }
    _uxSync() {
      if (!this._uxRoots) return;
      const ws = this.app.workspace, next = new Map();
      for (const kind of [STUDY, ATLAS]) {
        for (const leaf of ws.getLeavesOfType(kind)) {
          const root = leaf.view?.contentEl;
          if (!root) continue;
          next.set(root, kind);
          try {
            if(root.firstElementChild) this._uxMount(root, kind);
            if (!this._uxRoots.has(root)) {
              const Observer = root.ownerDocument.defaultView?.MutationObserver;
              if (Observer) {
                const entry={outer:null,inner:null,resize:null,shadow:null,frame:null};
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
      host?.removeAttribute('data-jwsd-moment-ready');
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

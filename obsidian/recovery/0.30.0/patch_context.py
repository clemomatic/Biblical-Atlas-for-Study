"""Alpha 8: contextual historical exploration. Use the existing reviewed snapshot engine."""
CONTEXT_HELPER = """function jwsdEventContext(event) {
    if (!event) return null;
    const label = String(event.text || 'Événement');
    // Preserve the actual documentary span, including its precision and uncertainty.
    if (event.temporalSpan && event.temporalSpan.start) return {label,span:event.temporalSpan,period:null,approximate:false};
    if (!Number.isFinite(event.startPos)) return null;
    const start = event.startPos;
    const end = event.isPoint ? start : event.endPos;
    if (!Number.isFinite(end) || end < start || event.historicalOpenStart || event.historicalOpenEnd) return null;
    return {label,span:null,period:{startYear:start,endYear:end},approximate:true};
}"""

def patch_context(bundle: bytes) -> bytes:
    s=bundle.decode()
    def once(old,new):
        nonlocal s
        if s.count(old)!=1:
            raise ValueError(f'Context anchor count {s.count(old)}: {old[:120]}')
        s=s.replace(old,new,1)
    # Pass a context-only callback through the existing detail panel.
    once('onSelectPerson:B,onSwitchTab:Q,hideOnMobile:w=!1,renderMarkdown:f',
         'onSelectPerson:B,onSwitchTab:Q,onExplorePeriod:jwsdExplore,hideOnMobile:w=!1,renderMarkdown:f')
    once('children:"Voir les lieux sur la carte"})]}):i?',
         'children:"Voir les lieux sur la carte"}),jwsdExplore&&jwsdEventContext(t)&&I.jsx("button",{type:"button",className:"atlas-control jwsd-atlas-event-map",onClick:()=>jwsdExplore(t),children:"Explorer cette période"})]}):i?')
    once('onSelectPerson:We,onSwitchTab:l,hideOnMobile:',
         'onSelectPerson:We,onSwitchTab:l,onExplorePeriod:jwsdEvent=>{const context=jwsdEventContext(jwsdEvent);if(context)V(context)},hideOnMobile:')
    # The existing open flag accepts either true (frise) or an explicit event context.
    once('isOpen:ee,period:h,onClose:()=>V(!1),onSelectPerson:We',
         'isOpen:!!ee,period:h,context:typeof ee==="object"?ee:null,onClose:()=>V(!1),onSelectPerson:We')
    once('function d8({isOpen:t,period:e,onClose:a,onSelectPerson:i,onSelectEvent:n,onSelectPlace:o,snapshotForPeriod:l,placeNames:d})',
         'function d8({isOpen:t,period:e,context:jwsdContext,onClose:a,onSelectPerson:i,onSelectEvent:n,onSelectPlace:o,snapshotForPeriod:l,placeNames:d})')
    once('[h,y]=$.useState(null),B=$.useMemo(()=>e?Math.round((e.startYear+e.endYear)/2):null,[e]),Q=$.useMemo(()=>B===null?null:{startYear:B,endYear:B},[B]),w=$.useMemo(()=>Q?l?l(mE(Q)):Qf(Tv,mE(Q)):null,[Q,l]),f=$.useMemo(()=>w?c8(w):{},[w])',
         '[h,y]=$.useState(null),[jwsdWhole,jwsdSetWhole]=$.useState(!1),B=$.useMemo(()=>e?Math.floor((e.startYear+e.endYear)/2):null,[e]),Q=$.useMemo(()=>jwsdContext?jwsdContext.period:jwsdWhole?e:B===null?null:{startYear:B,endYear:B},[B,e,jwsdWhole,jwsdContext]),w=$.useMemo(()=>{if(!t)return null;const span=jwsdContext?.span??(Q?mE(Q):null);return span?(l?l(span):Qf(Tv,span)):null},[t,Q,l,jwsdContext]),f=$.useMemo(()=>w?c8(w):{},[w])')
    once('$.useEffect(()=>{t&&y(null)},[B,t]),!t)return null;',
         '$.useEffect(()=>{t&&y(null);if(!t)jwsdSetWhole(!1)},[B,t,jwsdWhole,jwsdContext]),!t)return null;')
    once('children:"Année centrale de la frise"',
         'children:jwsdContext?"Période de l’événement":jwsdWhole?"Période visible de la frise":"Année centrale de la frise"')
    once('children:"La synthèse porte sur l’année située au centre de la frise et reflète uniquement les données validées. Une personne vivante n’est pas nécessairement localisée, et une contemporanéité ne prouve jamais une rencontre."})',
         'children:"Une contemporanéité ne prouve jamais une rencontre. Les résultats reflètent uniquement les données disponibles dans le corpus."}),jwsdContext?I.jsxs("div",{className:"jwsd-atlas-context-origin",children:[I.jsx("strong",{children:jwsdContext.label}),jwsdContext.approximate&&I.jsx("p",{children:"Période issue des repères de la frise ; précision documentaire non établie."})]}):I.jsx("div",{className:"jwsd-atlas-context-modes",role:"group","aria-label":"Étendue de la synthèse",children:[["Année centrale",!1],["Période visible",!0]].map(([label,whole])=>I.jsx("button",{type:"button",className:"atlas-control","aria-pressed":jwsdWhole===whole,onClick:()=>jwsdSetWhole(whole),children:label},label))})')
    # The existing focus trap reads the document, which is not the active element inside Obsidian's shadow root.
    once('z.shiftKey&&document.activeElement===U?(z.preventDefault(),O.focus()):!z.shiftKey&&document.activeElement===O',
         'z.shiftKey&&(p.current.getRootNode().activeElement??document.activeElement)===U?(z.preventDefault(),O.focus()):!z.shiftKey&&(p.current.getRootNode().activeElement??document.activeElement)===O')
    # A concise index jumps to the already rendered native sections. No duplicated historical data.
    once('children:w?I.jsxs("div",{className:"space-y-8","aria-live":"polite",children:[w.isBroadPeriod',
         'children:w?I.jsxs("div",{className:"space-y-8","aria-live":"polite",children:[I.jsx("nav",{className:"jwsd-atlas-context-index","aria-label":"Sommaire historique",children:[["Personnes vivantes",w.peopleLiving.length],["Personnes actives",w.peopleActive.length],["Événements",w.events.length],["Présences documentées",w.presences.reduce((count,group)=>count+group.people.length,0)],["Connexions remarquables",w.connections.length]].map(([label,count])=>I.jsxs("button",{type:"button",className:"atlas-control",onClick:()=>{const section=Array.from(p.current?.querySelectorAll("section[aria-labelledby]")??[]).find(el=>el.getAttribute("aria-labelledby")==="snapshot-"+label.replace(/\\s/g,"-"));section?.scrollIntoView({block:"start"})},children:[label," · ",count]},label))}),w.isBroadPeriod')
    # Escape in the historical dialog must not also close the underlying detail panel.
    once('const re=ge=>{ge.key==="Escape"&&p()};return window.addEventListener("keydown",re)',
         'const re=ge=>{if(ge.key!=="Escape")return;const root=R.current?.getRootNode();if(root?.querySelector(\'[role="dialog"][aria-modal="true"]\'))return;if(root?.host&&!ge.composedPath().includes(root.host))return;p()};return window.addEventListener("keydown",re)')
    # Capture and restore the actual focused element, rather than its shadow host.
    once('v.current=document.activeElement;const D=window.requestAnimationFrame(()=>g.current?.focus())',
         'v.current=p.current?.getRootNode().activeElement??document.activeElement;const D=window.requestAnimationFrame(()=>g.current?.focus())')
    # The close action is the same setter for the lifetime of the dialog, avoid resetting focus on every render.
    once('v.current?.focus()}},[t,a]),$.useEffect(()=>{t&&y(null);',
         'v.current?.focus()}},[t]),$.useEffect(()=>{t&&y(null);')
    return (s+'\n'+CONTEXT_HELPER+'\n').encode()

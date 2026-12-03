"""Guarded native Atlas UX edits to the recovered stable bundle."""
def patch_atlas(bundle: bytes) -> bytes:
    s=bundle.decode()
    def once(old,new):
        nonlocal s
        count=s.count(old)
        if count!=1:
            raise ValueError(f'Atlas UX anchor count {count}: {old[:120]}')
        s=s.replace(old,new,1)
    # Scope the replacement to the recovered timeline preset expression.
    old='I.jsx("div",{className:"hidden items-center rounded-[var(--radius-md)] bg-[var(--color-paper-muted)] p-0.5 sm:flex",children:[{label:"Global",scale:NA,active:vt==="overview"},{label:"Étude",scale:2.4,active:vt==="study"},{label:"Détail",scale:36,active:vt==="detail"&&z<360},{label:"1 an",scale:Jd,active:z>=360}].map(T=>I.jsx("button",{type:"button",onClick:()=>ur(T.scale,(U.current?.clientWidth||0)/2),"aria-pressed":T.active,className:\x60min-h-9 rounded-[7px] px-3 text-xs font-semibold \x24{T.active?"bg-[var(--color-paper)] text-[var(--color-primary-dark)] shadow-[var(--shadow-low)]":"text-[var(--color-ink-muted)] hover:text-[var(--color-ink)]"}\x60,children:T.label},T.label))})'
    new='I.jsxs("label",{className:"jwsd-atlas-scale",children:[I.jsx("span",{children:"Échelle"}),I.jsxs("select",{"aria-label":"Échelle chronologique",value:vt==="overview"?"overview":vt==="study"?"study":z>=360?"year":"detail",onChange:T=>{const scale={overview:NA,study:2.4,detail:36,year:Jd}[T.target.value];if(Number.isFinite(scale))ur(scale,(U.current?.clientWidth||0)/2)},children:[I.jsx("option",{value:"overview",children:"Vue globale"}),I.jsx("option",{value:"study",children:"Étude"}),I.jsx("option",{value:"detail",children:"Détail"}),I.jsx("option",{value:"year",children:"Année"})]})]})'
    once(old,new)
    # The display control and map layers have explicit accessible labels.
    once('onClick:()=>je(T=>!T),"aria-expanded":he,className:"atlas-control ml-auto flex items-center gap-2 px-3 lg:ml-0"',
         'onClick:()=>je(T=>!T),"aria-expanded":he,"aria-label":"Affichage de la frise",className:"atlas-control jwsd-atlas-display flex items-center gap-2 px-2"')
    once('type:"button","aria-expanded":he,"aria-controls":"atlas-map-layer-menu",onClick:()=>je(oe=>!oe)',
         'type:"button","aria-expanded":he,"aria-label":"Couches de la carte","aria-controls":"atlas-map-layer-menu",onClick:()=>je(oe=>!oe)')
    # Explicit distinction between the time window and a selected route.
    once('children:"Itinéraire sélectionné"}),I.jsxs("span",{className:"tabular-nums",children:[Ea(Math.round(n.startYear))',
         'children:"Période de l’itinéraire"}),I.jsxs("span",{className:"tabular-nums",children:[Ea(Math.round(n.startYear))')
    once('children:"Période visible"})," ",I.jsxs("span",{className:"tabular-nums",children:[Ea(Math.round(o.startYear))',
         'children:"Période de la frise"})," ",I.jsxs("span",{className:"tabular-nums",children:[Ea(Math.round(o.startYear))')
    return s.encode()

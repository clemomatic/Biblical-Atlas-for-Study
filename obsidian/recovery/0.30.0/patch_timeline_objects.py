"""Alpha 15: native graphic vocabulary, preserving all date positions and activity geometry."""
def patch_timeline_objects(bundle: bytes) -> bytes:
    s=bundle.decode()
    def once(old,new):
        nonlocal s
        if s.count(old)!=1:
            raise ValueError(f'Timeline objects anchor count {s.count(old)}: {old[:120]}')
        s=s.replace(old,new,1)
    # Native selection is distinct from merely being close to the viewport centre.
    once('className:\x60jwsd-timeline-item group pointer-events-auto',
         '"data-jwsd-object":si?"biography":Je.isPoint?"point":T.semanticLaneId==="period-journeys"?"journey":"period","data-jwsd-state":Ia?"selected":Da?"hovered":gt?"nearby":"normal","data-jwsd-certainty":Je.certainty??"unspecified","data-jwsd-fuzzy-start":Je.fuzzyStart?"yes":"no","data-jwsd-fuzzy-end":Je.fuzzyEnd?"yes":"no","data-jwsd-custom-color":Je.defaultColor?"yes":"no","aria-pressed":Ia,className:\x60jwsd-timeline-item group pointer-events-auto')
    # Mark biography spans and activities explicitly; keep native position, mask, pattern and certainty.
    once('"data-person-subcategory":v?.id??"people",children:',
         '"data-person-subcategory":v?.id??"people","data-jwsd-span":B?"life":"activity","data-jwsd-certainty":t.certainty??"unspecified",children:')
    once('className:"absolute min-w-1 rounded-[2px] border",title:\x60\x24{w.activity.label}',
         'className:"jwsd-timeline-activity absolute min-w-1 rounded-[2px] border","data-jwsd-activity":w.activity.type,title:\x60\x24{w.activity.label}')
    once('className:"flex min-w-0 items-center gap-1 pointer-events-none",children:[Je.icon',
         'className:"jwsd-timeline-point-label flex min-w-0 items-center gap-1 pointer-events-none",children:[Je.icon')
    # Use native semantic accent for default periods, with a precise gradient using the original direction.
    # Custom colours stay in nr (the native bar style), including any fuzzy endpoints.
    once('style:{width:\x60\x24{Fa}px\x60,...nr},className:\x60jwsd-timeline-period',
         'style:{width:\x60\x24{Fa}px\x60,...nr,...(!Je.defaultColor?{backgroundColor:Je.fuzzyStart||Je.fuzzyEnd?"transparent":"var(--tl-fill)",backgroundImage:Je.fuzzyStart&&Je.fuzzyEnd?"linear-gradient(to right,transparent 0%,var(--tl-fill) 30%,var(--tl-fill) 70%,transparent 100%)":Je.fuzzyStart?"linear-gradient(to right,transparent 0%,var(--tl-fill) 35%)":Je.fuzzyEnd?"linear-gradient(to right,var(--tl-fill) 65%,transparent 100%)":void 0}:{})},className:\x60jwsd-timeline-period')
    # Retain user-defined point colours as an explicit custom property; no CSS fallback ambiguity.
    once('style:nr,title:\x60\x24{Je.text} (\x24{Ea(Je.startYear)})\x60',
         'style:{...nr,"--tl-custom-point":Je.defaultColor?nr.backgroundColor:void 0},title:\x60\x24{Je.text} (\x24{Ea(Je.startYear)})\x60')
    # A compact graphic key complements, rather than replaces, the detailed native legend.
    once('Ri.length>0&&I.jsxs("div",{className:"mt-1.5 flex items-center gap-3 overflow-x-auto',
         'I.jsx("details",{className:"jwsd-timeline-object-legend",children:[I.jsx("summary",{children:"Comprendre les symboles"}),I.jsx("div",{className:"jwsd-timeline-object-key",children:[["point","Événement"],["period","Période"],["life","Vie connue"],["activity","Activité"],["journey","Déplacement"],["uncertain","Datation incertaine"]].map(([kind,label])=>I.jsxs("span",{children:[I.jsx("i",{"aria-hidden":"true","data-jwsd-symbol":kind}),label]},kind))})]}),Ri.length>0&&I.jsxs("div",{className:"mt-1.5 flex items-center gap-3 overflow-x-auto')
    # Multiple children must use jsxs.
    once('I.jsx("details",{className:"jwsd-timeline-object-legend",children:[',
         'I.jsxs("details",{className:"jwsd-timeline-object-legend",children:[')
    return s.encode()

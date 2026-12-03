"""Alpha 15.2: shared timeline canvas and editorial composition.
No changes to dates, zoom calculations, event layout tracks or selection callbacks."""
def patch_timeline_composition(bundle: bytes) -> bytes:
    s=bundle.decode()
    def once(old,new):
        nonlocal s
        if s.count(old)!=1:
            raise ValueError(f'Timeline composition anchor count {s.count(old)}: {old[:120]}')
        s=s.replace(old,new,1)
    # The ruler, books, guides and events use the same horizontal date coordinates.
    # Remove the old 12px horizontal padding from the lane wrapper only.
    once('className:"relative z-20 mt-2 space-y-1 px-3",children:Xe.map',
         'className:"jwsd-tl-canvas-lanes relative z-20",children:Xe.map')
    once('className:"relative my-1 border-b py-1 transition-[opacity,background-color] duration-200",children:[I.jsxs("button"',
         'className:"jwsd-tl-lane relative transition-[opacity,background-color] duration-200","data-jwsd-collapsed":Oe?"yes":"no",children:[I.jsxs("button"')
    once('!Oe&&I.jsx("div",{className:"relative transition-all duration-200",style:{height:',
         '!Oe&&I.jsx("div",{className:"jwsd-tl-lane-body relative transition-all duration-200",style:{height:')
    # Centre the ruler tick on its date rather than placing its label's left edge there.
    once('className:"absolute inset-y-0 flex flex-col items-center justify-between"',
         'className:"jwsd-tl-ruler-tick absolute inset-y-0 flex flex-col items-center justify-between"')
    # Treat chapter colours and biblical-book frames as background context, not competing cards.
    once('className:"absolute inset-y-0 overflow-hidden transition-[filter,box-shadow] duration-200"',
         'className:"jwsd-tl-era absolute inset-y-0 overflow-hidden transition-[filter,box-shadow] duration-200"')
    once('className:"absolute rounded-b-2xl transition-all duration-200"',
         'className:"jwsd-tl-book-frame absolute transition-all duration-200"')
    # Preserve the detailed native legend but keep it out of the default reading area.
    once('I.jsxs("div",{className:"z-30 shrink-0 border-t border-[var(--color-stone-light)] bg-[var(--color-paper-muted)] px-4 py-2 text-xs",children:[I.jsxs("div",{className:"flex items-center gap-2 overflow-x-auto py-0.5"',
         'I.jsxs("details",{className:"jwsd-tl-footer z-30 shrink-0 border-t border-[var(--color-stone-light)] bg-[var(--color-paper-muted)] text-xs",children:[I.jsxs("summary",{className:"jwsd-tl-footer-summary",children:[jwsdTimelineIcon("book"),I.jsx("span",{children:"Légende et repères"}),I.jsx("span",{className:"jwsd-tl-footer-count",children:(Ri.length+Kt.length)+" catégories visibles"})]}),I.jsxs("div",{className:"jwsd-tl-context-key flex items-center gap-2 overflow-x-auto py-0.5"')
    return s.encode()

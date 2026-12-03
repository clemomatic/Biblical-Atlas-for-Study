"""Visual-only timeline anchors. No date, geometry, event selection or dataset changes."""
def patch_timeline_theme(bundle: bytes) -> bytes:
    s=bundle.decode()
    def once(old,new):
        nonlocal s
        if s.count(old)!=1:
            raise ValueError(f'Timeline theme anchor count {s.count(old)}: {old[:120]}')
        s=s.replace(old,new,1)
    for marker in ('data-timeline-lane','data-timeline-kind','data-person-subcategory','data-pinned-timeline-lane','biographical-label','biographical-ribbon','selected-event-marker','Règle chronologique','Ères historiques'):
        assert marker in s, 'Missing native timeline anchor: '+marker
    # Stable class prefixes on the original timeline objects, not generic button rules.
    once('group pointer-events-auto absolute cursor-pointer touch-manipulation transition-opacity duration-200',
         'jwsd-timeline-item group pointer-events-auto absolute cursor-pointer touch-manipulation transition-opacity duration-200')
    once('relative flex h-5 items-center overflow-hidden rounded-[3px] transition-[opacity,box-shadow] duration-200',
         'jwsd-timeline-period relative flex h-5 items-center overflow-hidden rounded-[3px] transition-[opacity,box-shadow] duration-200')
    once('size-3.5 shrink-0 rounded-full border-2 transition-[transform,box-shadow] duration-200',
         'jwsd-timeline-point size-3.5 shrink-0 rounded-full border-2 transition-[transform,box-shadow] duration-200')
    once('pointer-events-none absolute inset-y-0 left-0 flex min-w-0 items-center gap-1 overflow-hidden px-1.5 text-xs font-semibold text-white',
         'jwsd-timeline-period-label pointer-events-none absolute inset-y-0 left-0 flex min-w-0 items-center gap-1 overflow-hidden px-1.5 text-xs font-semibold text-white')
    once('absolute inset-x-0 top-[22px] h-3 rounded-[3px] border',
         'jwsd-timeline-life absolute inset-x-0 top-[22px] h-3 rounded-[3px] border')
    once('absolute inset-y-0 w-px border-r border-dashed border-[var(--color-stone-light)]',
         'jwsd-timeline-grid absolute inset-y-0 w-px border-r border-dashed border-[var(--color-stone-light)]')
    once('pointer-events-none absolute inset-y-0 z-30 w-px bg-[var(--color-bronze)]/55',
         'jwsd-timeline-center pointer-events-none absolute inset-y-0 z-30 w-px bg-[var(--color-bronze)]/55')
    return s.encode()

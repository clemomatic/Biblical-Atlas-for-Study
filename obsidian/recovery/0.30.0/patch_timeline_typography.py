"""Editorial typography and semantic iconography, based only on native lane/role metadata."""
TYPOGRAPHY_HELPER = """function jwsdTimelineIcon(kind){
  const paths={
    person:"M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2 M16 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0Z",
    crown:"M2 7l5 4 5-7 5 7 5-4-3 12H5L2 7Z M5 22h14",
    scroll:"M6 3h12a3 3 0 0 1 3 3v2h-4 M6 3a3 3 0 0 0-3 3v12h14v-12 M3 18a3 3 0 0 0 3 3h12a3 3 0 0 0 3-3v-2 M7 8h6 M7 12h6",
    route:"M5 5a2 2 0 1 0 0 4 2 2 0 0 0 0-4Z M19 15a2 2 0 1 0 0 4 2 2 0 0 0 0-4Z M7 7h8a4 4 0 0 1 0 8H9a4 4 0 0 0 0 8",
    book:"M12 5v15 M3 4h4a5 5 0 0 1 5 3 5 5 0 0 1 5-3h4v15h-4a5 5 0 0 0-5 2 5 5 0 0 0-5-2H3Z",
    landmark:"M3 9l9-6 9 6H3Z M5 11v7 M10 11v7 M14 11v7 M19 11v7 M3 21h18",
    calendar:"M4 5h16v16H4Z M4 10h16 M8 3v4 M16 3v4 M9 15h6",
    flag:"M5 21V4 M5 4c5-4 9 4 14 0v10c-5 4-9-4-14 0",
    link:"M10 13a4 4 0 0 0 6 0l3-3a4 4 0 0 0-6-6l-2 2 M14 11a4 4 0 0 0-6 0l-3 3a4 4 0 0 0 6 6l2-2"
  };
  return I.jsx("svg",{viewBox:"0 0 24 24",className:"jwsd-tl-glyph",fill:"none",stroke:"currentColor",strokeWidth:1.75,strokeLinecap:"round",strokeLinejoin:"round","aria-hidden":"true",focusable:"false",children:I.jsx("path",{d:paths[kind]||paths.flag})});
}
function jwsdTimelineKind(lane,biography){
  if(biography)return biography==="prophets"?"scroll":["united-monarchy","judah-kings","israel-kings"].includes(biography)?"crown":"person";
  return ({"period-context":"landmark","period-reigns":"crown","period-covenants":"link","period-journeys":"route","period-writing":"book","period-other":"calendar","point-writing":"book","point-history":"landmark","point-first-century":"flag","point-jesus":"flag","point-biblical":"flag"})[lane]||"flag";
}
function jwsdTimelineDate(event){
  const source=event.temporalSpan?.displayLabel;
  if(typeof source==="string"&&source.trim())return source;
  if(event.fuzzyStart||event.fuzzyEnd||event.historicalOpenStart||event.historicalOpenEnd||["possible","probable","unknown"].includes(event.certainty))return "Datation incertaine";
  if(!Number.isFinite(event.startYear)||!Number.isFinite(event.endYear))return "";
  return event.isPoint||event.startYear===event.endYear?Ea(event.startYear):Ea(event.startYear)+" – "+Ea(event.endYear);
}
"""
def patch_timeline_typography(bundle: bytes) -> bytes:
    s=bundle.decode()
    def once(old,new):
        nonlocal s
        if s.count(old)!=1:
            raise ValueError(f'Timeline typography anchor count {s.count(old)}: {old[:120]}')
        s=s.replace(old,new,1)
    # Native lane heading uses the same semantic family as the labels.
    once('I.jsx(Ba,{className:"size-3.5 shrink-0",style:{color:T.catColor}}),I.jsx("span",{className:"text-[var(--color-ink)]",children:T.categoryName})',
         'jwsdTimelineIcon(jwsdTimelineKind(T.semanticLaneId,T.biographyLaneId)),I.jsx("span",{className:"jwsd-tl-lane-name text-[var(--color-ink)]",children:T.categoryName})')
    once('className:"group/badge sticky left-2 z-35 mb-1 inline-flex',
         '"aria-expanded":!Oe,className:"jwsd-tl-lane-heading group/badge sticky left-2 z-35 mb-1 inline-flex')
    # The heading's native count and expand/collapse behaviour are untouched.
    # The visual label always prioritises the title. Metadata only appears when room exists.
    once('children:Lg(Je,La.labelWidth,Ia||gt||Da)})]}),Nt&&Da',
         'children:Lg(Je,La.labelWidth,Ia||gt||Da)}),!Nt&&(Ia||Da)&&La.labelWidth>=180&&I.jsx("span",{className:"jwsd-tl-date",children:jwsdTimelineDate(Je)})]}),Nt&&Da')
    once('jwsd-timeline-point-label flex min-w-0 items-center gap-1 pointer-events-none",children:[Je.icon&&I.jsx',
         'jwsd-timeline-point-label flex min-w-0 items-center gap-1 pointer-events-none",children:[!Je.icon&&!Nt&&La.labelWidth>=125&&jwsdTimelineIcon(jwsdTimelineKind(T.semanticLaneId)),Je.icon&&I.jsx')
    once('jwsd-timeline-period-label pointer-events-none absolute inset-y-0 left-0 flex min-w-0 items-center gap-1 overflow-hidden px-1.5 text-xs font-semibold text-white drop-shadow-[0_1px_1px_rgba(0,0,0,0.6)] transition-transform duration-75",children:[Je.icon&&I.jsx',
         'jwsd-timeline-period-label pointer-events-none absolute inset-y-0 left-0 flex min-w-0 items-center gap-1 overflow-hidden px-1.5 text-xs font-semibold text-white drop-shadow-[0_1px_1px_rgba(0,0,0,0.6)] transition-transform duration-75",children:[!Je.icon&&!Nt&&Fa-Gr>=135&&jwsdTimelineIcon(jwsdTimelineKind(T.semanticLaneId)),Je.icon&&I.jsx')
    once('children:Lg(Je,La.labelWidth,Ia||gt||Da)})]}),Ur&&',
         'children:Lg(Je,La.labelWidth,Ia||gt||Da)}),!Nt&&(Ia||Da)&&Fa-Gr>=260&&I.jsx("span",{className:"jwsd-tl-date",children:jwsdTimelineDate(Je)})]}),Ur&&')
    once('"data-testid":"biographical-label",children:I.jsx("span",{className:"truncate",children:i})',
         '"data-testid":"biographical-label",children:[o>=100&&jwsdTimelineIcon(jwsdTimelineKind(null,v?.id??"people")),I.jsx("span",{className:"jwsd-tl-person-name truncate",children:i}),a&&o>=220&&I.jsx("span",{className:"jwsd-tl-date",children:jwsdTimelineDate(t)})]')
    # Correct React's children convention for the modified biography label.
    once('I.jsx("span",{style:{left:\x60\x24{Math.max(2,n)}px\x60,width:\x60\x24{o}px\x60,borderColor:v?.color??"var(--color-ink-muted)"}',
         'I.jsxs("span",{style:{left:\x60\x24{Math.max(2,n)}px\x60,width:\x60\x24{o}px\x60,borderColor:v?.color??"var(--color-ink-muted)"}')
    # Match the native category legend's glyphs with those of the lane headings.
    once('children:I.jsx(se,{className:"size-3",style:{color:T.color}})}),I.jsx("span",{children:T.shortLabel}),I.jsx("span",{className:"tabular-nums',
         'children:jwsdTimelineIcon(jwsdTimelineKind(null,T.id))}),I.jsx("span",{children:T.shortLabel}),I.jsx("span",{className:"tabular-nums')
    once('children:I.jsx(se,{className:"size-3",style:{color:T.color}})}),I.jsx("span",{children:T.shortLabel}),I.jsx("span",{className:"text-[10px]',
         'children:jwsdTimelineIcon(jwsdTimelineKind(T.id))}),I.jsx("span",{children:T.shortLabel}),I.jsx("span",{className:"text-[10px]')
    once('style:{transform:\x60translateX(\x24{Gr}px)\x60},className:"jwsd-timeline-period-label',
         'style:{transform:\x60translateX(\x24{Gr}px)\x60,maxWidth:Math.max(0,Fa-Gr)},className:"jwsd-timeline-period-label')
    # Date and icon remain secondary to the main label; no new timeline tracks.
    return (s+'\n'+TYPOGRAPHY_HELPER+'\n').encode()

"""Alpha 7: guarded interactions using the recovered Atlas coordinate system."""
import re

YEAR_HELPER = """function jwsdYearPosition(value, era, min, span) {
    if (!/^[0-9]+$/.test(value.trim()) || !['bce','ce'].includes(era)) return null;
    const year = Number(value);
    if (!Number.isSafeInteger(year) || year < 1 || !Number.isFinite(min) || !Number.isFinite(span) || span <= 0) return null;
    const position = (era === 'bce' ? -year : year-1) + 0.5;
    return position >= min && position <= min+span ? (position-min)/span : null;
}"""

def patch_interactions(bundle: bytes) -> bytes:
    s=bundle.decode()
    def once(old,new):
        nonlocal s
        if s.count(old)!=1:
            raise ValueError(f'Interaction anchor count {s.count(old)}: {old[:120]}')
        s=s.replace(old,new,1)
    # ta / Ve are the exact min and span used in the original overview bar.
    assert 'Math.round(ta+' in s or 'T.startYear-ta)/Ve' in s
    # The original zoom handler accepts an explicit anchor ratio, so panning and scaling stay synchronized.
    anchor='I.jsxs("button",{type:"button",onClick:h,"aria-label":"À ce moment-là"'
    form='I.jsxs("form",{className:"jwsd-atlas-year",onSubmit:T=>{T.preventDefault();const input=T.currentTarget.elements.namedItem("year"),era=T.currentTarget.elements.namedItem("era");const ratio=jwsdYearPosition(input.value,era.value,ta,Ve);input.setCustomValidity(ratio===null?"Saisis une année comprise dans la chronologie, sans année zéro.":"");if(ratio===null){input.reportValidity();return}if(U.current)ur(Math.max(z,2.4),U.current.clientWidth/2,ratio)},children:[I.jsx("input",{type:"number",name:"year",min:"1",step:"1",required:!0,placeholder:"Année","aria-label":"Année à rejoindre",onInput:T=>T.currentTarget.setCustomValidity("")}),I.jsxs("select",{name:"era","aria-label":"Ère de l’année",defaultValue:"bce",onChange:T=>T.currentTarget.form?.elements.namedItem("year")?.setCustomValidity(""),children:[I.jsx("option",{value:"bce",children:"av. n. è."}),I.jsx("option",{value:"ce",children:"n. è."})]}),I.jsx("button",{type:"submit",className:"atlas-control",children:"Aller"})]}),'
    once(anchor,form+anchor)
    # Preserve the event selection by using its existing onSwitchTab callback.
    # Restrict match to the footer's original action, and fail closed on ambiguity.
    pattern=r'I\.jsxs\("button",\{onClick:\(\)=>([A-Za-z_$][\w$]*)\("timeline"\),className:"[^"]+",children:\[I\.jsx\([A-Za-z_$][\w$]*,\{className:"size-4"\}\),"Voir dans la frise"\]\}\)'
    matches=list(re.finditer(pattern,s))
    if len(matches)!=1:
        raise ValueError(f'Event footer anchor count {len(matches)}')
    m=matches[0]
    action=m.group(1)
    extra='I.jsx("button",{type:"button",className:"atlas-control jwsd-atlas-event-map",onClick:()=>'+action+'("map"),children:"Voir les lieux sur la carte"})'
    # Only show when the existing event declares a documented place or itinerary.
    once(m.group(0),'I.jsxs("div",{className:"jwsd-atlas-event-actions",children:['+m.group(0)+',((t.associatedLocationIds?.length||t.associatedRouteIds?.length||t.authoritativeItineraryIds?.length)>0)&&'+extra+']})')
    return (s+'\n'+YEAR_HELPER+'\n').encode()

"""Urgent speaker-only patch, shared by stable hotfix and 0.30 alpha."""
SPEAKER_HELPER = """async function jwsdSpeakerNotes(service, ranges, existing, toText) {
    const notes = new Map(), seen = new Set();
    const key = text => String(text || '').normalize('NFKC').replace(/\\s+/g,' ').trim();
    const add = (text, verse, id) => {
        text = key(text);
        if (!text || seen.has(text)) return;
        seen.add(text);
        notes.set(id || text,{text,verse:verse || ''});
    };
    for(const line of existing || []) add(line.text,line.source,'existing:'+key(line.text));
    let failures=0,next=0;
    const batches=new Array(ranges.length);
    await Promise.all(Array.from({length:Math.min(3,ranges.length)},async()=>{
        while(next<ranges.length){
            const index=next++;
            try { batches[index]=await service.fetchNotes('fr',ranges[index]); }
            catch { failures++; }
        }
    }));
    // Preserve reference order regardless of network response order.
    for(const batch of batches) for(const note of batch || []) {
        try { add(toText(note.html),jwsdVerseIndicator(note.verse),note.id); }
        catch { failures++; }
    }
    return {notes:[...notes.values()],failures};
}
function jwsdSpeakerStudy(reader,parent,ref,existing) {
    const ranges=gN(ref.label);
    // Existing study lines must never disappear when a label cannot be parsed.
    const section=parent.createEl('details',{cls:'jwsd-talk-reader-study'});
    const summary=section.createEl('summary',{text:'Notes d’étude · chargement…'});
    const body=section.createDiv({cls:'jwsd-talk-reader-study-body'});
    // Keep the passage first and the study apparatus clearly separated.
    const extras=parent.querySelector('.jwsd-talk-reader-extras');
    if(extras)parent.insertBefore(section,extras);
    const service=reader.jwsdStudyService??(reader.jwsdStudyService=new vN(()=>({englishNotes:false})));
    const run=async()=>{
        body.empty();
        body.createEl('p',{text:'Recherche des notes françaises…',attr:{role:'status'}});
        summary.textContent='Notes d’étude · chargement…';
        const result=await jwsdSpeakerNotes(service,ranges,existing,html=>rc(html,'note'));
        // A replaced reference removes this section. Never render an old response into a new passage.
        if(!section.isConnected)return;
        body.empty();
        summary.textContent='Notes d’étude'+(result.notes.length?' ('+result.notes.length+')':'')+(result.failures?' · source partielle ou indisponible':'');
        for(const note of result.notes){
            const item=body.createDiv({cls:'jwsd-talk-reader-study-note'});
            if(note.verse)item.createEl('strong',{text:note.verse});
            item.createEl('p',{text:note.text,attr:{lang:'fr'}});
        }
        if(!ranges.length){
            body.createEl('p',{text:'Référence non reconnue pour la récupération automatique des notes. Vérifie la Bible d’étude sur WOL.',attr:{role:'status'}});
        }else if(result.failures){
            body.createEl('p',{text:'Certaines notes n’ont pas pu être vérifiées. Le texte biblique reste accessible.',attr:{role:'status'}});
            Be(body,'Réessayer','refresh-cw',()=>void run());
        }else if(!result.notes.length)body.createEl('p',{text:'Aucune note d’étude trouvée pour cette référence.'});
        const url=la(ref.url);
        if(url)body.createEl('a',{text:'Consulter la Bible d’étude sur WOL',cls:'jwsd-button',attr:{href:url,target:'_blank',rel:'noopener noreferrer'}});
    };
    void run();
}
"""
SPEAKER_CSS = """
/* Study Bible apparatus in the speaker reader, including fullscreen. */
.jwsd-talk-reader-study { margin-block:14px; border:1px solid var(--jwsd-border,var(--background-modifier-border)); border-radius:8px; background:var(--jwsd-bg,var(--background-secondary)); color:var(--jwsd-ink,var(--text-normal)); }
.jwsd-talk-reader-study > summary { cursor:pointer; padding:10px 12px; font-size:clamp(15px,3.8cqi,20px); font-weight:650; color:var(--talk-main,var(--text-accent)); }
.jwsd-talk-reader-study > summary:focus-visible { outline:2px solid var(--interactive-accent); outline-offset:-2px; }
.jwsd-talk-reader-study-body { display:grid; gap:9px; padding:0 12px 12px; font-size:clamp(15px,3.8cqi,20px); line-height:1.55; }
.jwsd-talk-reader-study-note { padding:9px 10px; border-inline-start:3px solid var(--talk-main,var(--interactive-accent)); border-radius:5px; background:var(--jwsd-surface,var(--background-primary)); overflow-wrap:anywhere; }
.jwsd-talk-reader-study-note strong { display:block; font-size:.8em; color:var(--jwsd-muted,var(--text-muted)); }
.jwsd-talk-reader-study-note p { margin:0!important; white-space:pre-wrap; }
.jwsd-talk-reader-study-body .jwsd-button { justify-self:start; white-space:normal; }
.jwsd-talk-reader-fullscreen .jwsd-talk-reader-study-body { font-size:clamp(18px,2.4vw,27px); }
"""
def patch_speaker(bundle: bytes) -> bytes:
    s=bundle.decode()
    def once(old,new):
        nonlocal s
        if s.count(old)!=1:
            raise ValueError(f'Speaker anchor count {s.count(old)}: {old[:120]}')
        s=s.replace(old,new,1)
    # The Orateur reader is the only consumer of this draw method. Reuse its original verse rendering.
    once('this.draw(w,U,R,O=>{const Z=AQ(O);Z&&(D(Z),B.focus({preventScroll:!0}))})||N(la(U.sourceUrl)??R.url)',
         'this.draw(w,U,R,O=>{const Z=AQ(O);Z&&(D(Z),B.focus({preventScroll:!0}))})||N(la(U.sourceUrl)??R.url),R.kind==="scripture"&&jwsdSpeakerStudy(this,w,R,U.lines.filter(line=>line.type==="study"))')
    once('sR(R).then(U=>{z!==f||!l.isConnected||',
         'sR(R).then(U=>{z!==f||!l.isConnected||')
    once('z!==f||!l.isConnected||(w.empty(),N(R.url))})};this.load=R=>',
         'z!==f||!l.isConnected||(w.empty(),N(R.url),R.kind==="scripture"&&jwsdSpeakerStudy(this,w,R,[]))})};this.load=R=>')
    once('const p=o?a.lines.filter(h=>h.type==="note"||h.type==="study"||h.type==="crossref"):[],v=a.links.filter(h=>la(h.url))',
         'const p=o?a.lines.filter(h=>h.type==="note"||h.type==="crossref"):[],v=a.links.filter(h=>la(h.url))')
    once('h.createEl("summary",{text:p.length?"Notes et renvois":"Renvois"})',
         'h.createEl("summary",{text:p.length?"Notes de traduction et renvois":"Renvois"})')
    return (s+'\n'+SPEAKER_HELPER+'\n').encode()

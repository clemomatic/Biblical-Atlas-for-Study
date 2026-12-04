"""Alpha 53–54 foundation: safe display equivalence and avoid rebuilding the atlas for prose edits."""
CONSOLIDATION_HELPER=r"""const jwsdAtlasProjectionCache=new WeakMap();
function jwsdAtlasInputs(notes){
  return notes.filter(n=>n.edit||n.uid&&n.kind!=="research").map(n=>({
    path:n.path,title:n.title,keys:n.keys,kind:n.kind,uid:n.uid,startYear:n.startYear,endYear:n.endYear,
    coordinates:n.coordinates,references:n.references,warnings:n.warnings,edit:n.edit
  }));
}
function jwsdCachedAtlas(host,notes,build=LE){
  const inputs=jwsdAtlasInputs(notes),key=JSON.stringify(inputs),previous=jwsdAtlasProjectionCache.get(host);
  if(previous?.key===key)return previous.atlas;
  const atlas=build(inputs);jwsdAtlasProjectionCache.set(host,{key,atlas});return atlas;
}
"""
def patch_consolidation(bundle:bytes)->bytes:
    s=bundle.decode()
    def once(a,b):
        nonlocal s
        assert s.count(a)==1,'Consolidation anchor '+a[:150]
        s=s.replace(a,b,1)
    once('n=LE(i);const notes=i.map','n=jwsdCachedAtlas(this,i);const notes=i.map')
    once('return jwsdLayoutEvents.filter(se=>se.id===o||!(se.historicalPersonSpanKind==="activity"&&se.historicalPersonId&&T.has(se.historicalPersonId)))','return jwsdDisplayEvents(jwsdLayoutEvents.filter(se=>se.id===o||!(se.historicalPersonSpanKind==="activity"&&se.historicalPersonId&&T.has(se.historicalPersonId))),o)')
    # Explicit routing when source provenance is known by the caller.
    once('insertMarkdownText(e){this.host._uxInsertDiscovery(e,this.host._uxNoteTargetPath||this.lastMarkdownPath)}','insertMarkdownText(e,kind){this.host._uxInsertDiscovery(e,this.host._uxNoteTargetPath||this.lastMarkdownPath,kind)}')
    once('insertMarkdownLink(e,a){const text=jwsdDiscoveryLink(e,a);if(text)this.insertMarkdownText(text);','insertMarkdownLink(e,a){const text=jwsdDiscoveryLink(e,a);if(text)this.insertMarkdownText(text,/^obsidian:\\/\\//i.test(a)?"research":"references");')
    once('onInsertEvidence:text=>t._uxInsertDiscovery(text,t._uxNoteTargetPath),','onInsertEvidence:text=>t._uxInsertDiscovery(text,t._uxNoteTargetPath,"references"),')
    return (s+'\n'+CONSOLIDATION_HELPER+'\n').encode()

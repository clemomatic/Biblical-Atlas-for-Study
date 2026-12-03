"""Alpha 23 — connect editor context to existing native study and Atlas search."""
NOTE_STUDY_HELPER = """function jwsdNoteSelection(value){
  const text=typeof value==="string"?value.trim():"";
  if(!text)return {text:"",reference:false,searchable:false};
  if(text.length>240)return {text:"",reference:false,searchable:false};
  return {text,reference:Boolean(Va(text)||la(text)),searchable:true};
}
EN.prototype._uxNoteSelection=jwsdNoteSelection;
EN.prototype._uxReadNoteReference=async function(text,file){
  const item=jwsdNoteSelection(text);
  if(!item.reference)return false;
  await this.openBibleLab(la(item.text)||item.text,item.text,file);
  return true;
};
EN.prototype._uxPrepareNoteSearch=async function(text,file){
  const item=jwsdNoteSelection(text);if(!item.searchable)return false;
  await this.openBibleLab(undefined,undefined,file);
  const view=this.app.workspace.getLeavesOfType(Ar)[0]?.view;
  if(!(view instanceof ln))return false;
  view.query=item.text;view.searchScope="all";
  if(view.tab==="wol")view.render();else view.setTab("wol");
  view.scroller?.querySelector('input[type="search"],input[type="text"]')?.focus();
  return true;
};
"""
def patch_note_study(bundle: bytes) -> bytes:
    s=bundle.decode()
    def once(old,new):
        nonlocal s
        assert s.count(old)==1, 'Note study anchor missing or ambiguous: '+old[:160]
        s=s.replace(old,new,1)
    # Capture the originating Markdown file before switching panes.
    once('async openBibleLab(e,a){await this.ready;let i=this.app.workspace.getLeavesOfType(Ar)[0]',
         'async openBibleLab(e,a,jwsdSource){const jwsdNote=jwsdSource??this.app.workspace.getActiveFile();await this.ready;let i=this.app.workspace.getLeavesOfType(Ar)[0]')
    once('await i.view.updateActiveNote(this.app.workspace.getActiveFile()),e?.trim()&&i.view.focusReference(e.trim(),a?.trim())',
         'await i.view.updateActiveNote(jwsdNote),e?.trim()&&i.view.focusReference(e.trim(),a?.trim())')
    # Feed the exact native search state instead of simulating DOM keyboard events.
    once('function F8({host:t,initialState:e,navigation:a,onNavigate:i})',
         'function F8({host:t,initialState:e,navigation:a,onNavigate:i,studySearch:jwsdStudySearch})')
    once('initialState:e,navigation:a,dataset:n.atlas.dataset,categories:N8',
         'initialState:e,navigation:a,studySearch:jwsdStudySearch,dataset:n.atlas.dataset,categories:N8')
    once('[e,a,n.atlas,n.settings.allowOnlineMaps,_,V,t,D,f,ee,W,K]',
         '[e,a,jwsdStudySearch,n.atlas,n.settings.allowOnlineMaps,_,V,t,D,f,ee,W,K]')
    once('const ta=$.useMemo(()=>we?{type:"place",key:',
         '$.useEffect(()=>{const request=t?.studySearch;if(!request)return;_(request.query),be(!0)},[t?.studySearch]);const ta=$.useMemo(()=>we?{type:"place",key:')
    # Extend the real floating bridge with a transient search request; never alter saved navigation.
    once('let current=initial,request,sequence=0,disposed=false;',
         'let current=initial,request,studySearch,sequence=0,disposed=false;')
    once('initialState:initial,navigation:request,onNavigate:changed',
         'initialState:initial,navigation:request,onNavigate:changed,studySearch')
    once('    navigateKey(key){const item=ru(plugin.snapshot.atlas.catalog,key);',
         '    search(query){if(disposed)return;studySearch={query,sequence:++sequence};render()},\n    navigateKey(key){const item=ru(plugin.snapshot.atlas.catalog,key);')
    return (s+'\n'+NOTE_STUDY_HELPER+'\n').encode()

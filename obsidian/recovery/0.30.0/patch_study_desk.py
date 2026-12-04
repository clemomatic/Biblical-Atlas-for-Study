"""Alpha 55–62: one explicit study context, native note-first workspace and contextual discovery.
Existing reader, sources, research archive, talk studio and Atlas remain intact."""
STUDY_DESK_HELPER=r"""const jwsdDeskEmpty=Object.freeze({path:null,recent:[],query:"",entity:null,tab:"home"});
const jwsdDeskTabs=new Set(["home","refs","wol","collect","archive","maps","library","studio"]);
function jwsdDeskPath(path){return typeof path==="string"&&path.length<=1000&&path.endsWith(".md")&&!path.startsWith("/")&&!path.split("/").includes("..")?path:null}
function jwsdDeskState(raw){
  const r=raw||{},path=jwsdDeskPath(r.path);
  return {path,recent:[...new Set((Array.isArray(r.recent)?r.recent:[]).map(jwsdDeskPath).filter(Boolean))].slice(0,12),query:typeof r.query==="string"?r.query.slice(0,240):"",entity:typeof r.entity==="string"?r.entity.slice(0,200):null,tab:jwsdDeskTabs.has(r.tab)?r.tab:"home"};
}
function jwsdDeskRelocate(state,oldPath,newPath){
  const change=p=>p===oldPath?newPath:p&&p.startsWith(oldPath+"/")?newPath?newPath+p.slice(oldPath.length):null:p;
  return jwsdDeskState({...state,path:change(state.path),recent:state.recent.map(change)});
}
const jwsdDeskStores=new WeakMap();
function jwsdDeskStore(host){
  let store=jwsdDeskStores.get(host);if(store)return store;
  let state=jwsdDeskState(host.jwsdDeskContext),listeners=new Set();
  store={get:()=>state,subscribe:fn=>{listeners.add(fn);return()=>listeners.delete(fn)},set(patch){
    const next=jwsdDeskState({...state,...patch});
    if(JSON.stringify(next)===JSON.stringify(state))return;
    state=next;host.jwsdDeskContext=next;if(next.path)host._uxNoteTargetPath=next.path;else if("path" in patch)host._uxNoteTargetPath=null;for(const fn of [...listeners])fn();
    // Existing serialized data queue; never write a second private knowledge base.
    Promise.resolve().then(()=>host.enqueuePluginData?.()).catch(error=>{console.error("JWSD context",error);new Y.Notice("Le contexte d’étude n’a pas pu être sauvegardé.")});
  }};
  jwsdDeskStores.set(host,store);return store;
}
function jwsdDeskFile(host,path){const file=path&&host.app?.vault.getAbstractFileByPath(path);return file instanceof Y.TFile&&file.extension==="md"?file:null}
function jwsdDeskActive(host){return jwsdDeskFile(host,jwsdDeskStore(host).get().path)}
EN.prototype.jwsdActivateStudy=function(file){
  if(!(file instanceof Y.TFile)||file.extension!=="md")return false;
  const store=jwsdDeskStore(this),state=store.get();
  store.set({path:file.path,recent:[file.path,...state.recent.filter(p=>p!==file.path)],entity:state.path===file.path?state.entity:null});
  this._uxNoteTargetPath=file.path;return true;
};
EN.prototype.jwsdResumeStudy=async function(path){
  const file=jwsdDeskFile(this,path||jwsdDeskStore(this).get().path);
  if(!file){new Y.Notice("Note d’étude introuvable. Choisis une autre note.");return false}
  this.jwsdActivateStudy(file);
  await this.storage.open(file.path);return true;
};
class JwsdDeskPicker extends Y.FuzzySuggestModal{
  constructor(host){super(host.app);this.host=host;this.setPlaceholder("Choisir la note de l’étude en cours…")}
  getItems(){return this.app.vault.getMarkdownFiles()}
  getItemText(file){return file.basename+" · "+file.path}
  onChooseItem(file){this.host.run(this.host.jwsdResumeStudy(file.path))}
}
EN.prototype.jwsdChooseStudy=function(){new JwsdDeskPicker(this).open()};
EN.prototype.jwsdShowDesk=async function(tab="home"){
  await this.openBibleLab(undefined,undefined,jwsdDeskActive(this)||undefined);
  const view=this.app.workspace.getLeavesOfType(Ar)[0]?.view;
  if(view instanceof ln){if(view.tab===tab)view.render();else view.setTab(tab)}
};
function jwsdDeskScore(query,title,body=""){
  const q=jwsdSearchFold(query),t=jwsdSearchFold(title),b=jwsdSearchFold(body);
  if(!q)return 0;
  if(t===q)return 100;if(t.includes(q))return 60;if(b.includes(q))return 25;
  const words=q.split(/\s+/).filter(Boolean);
  return words.length>1&&words.every(w=>t.includes(w)||b.includes(w))?10:0;
}
function jwsdDeskFind(snapshot,query){
  const result={entities:[],notes:[]};if(!query.trim()||!snapshot?.atlas)return result;
  for(const item of snapshot.atlas.catalog.values()){
    const score=jwsdDeskScore(query,item.title,[...(item.entity?.aliases||[]),...(item.entity?.biblicalReferences||[])].join(" "));
    if(score)result.entities.push({item,score});
  }
  for(const note of snapshot.notes||[]){
    const score=jwsdDeskScore(query,note.title,[note.path,...Object.values(note.sections||{})].join(" "));
    if(score)result.notes.push({note,score});
  }
  for(const key of ["entities","notes"])result[key]=result[key].sort((a,b)=>b.score-a.score).slice(0,12);
  return result;
}
function jwsdDeskConnections(snapshot,key,path){
  const note=snapshot?.notes?.find(n=>n.path===path),catalog=snapshot?.atlas?.catalog;
  if(!catalog)return {items:[],notes:[]};
  const item=catalog.get(key),connections=new Map();
  const add=(id,reason)=>{if(id===key||!catalog.has(id))return;const row=connections.get(id)||{item:catalog.get(id),reasons:[]};if(!row.reasons.includes(reason))row.reasons.push(reason);connections.set(id,row)};
  if(item)for(const other of oL(item,catalog))add(other.key,"Relation du corpus");
  for(const id of note?.studyKeys||note?.keys||[])add(id,"Note active");
  for(const [id,paths] of snapshot.studyGraph?.edges?.get(key)||[])add(id,paths.size+" note(s) commune(s)");
  const relevant=new Map();
  for(const id of [key,...connections.keys()].filter(Boolean).slice(0,20))for(const n of snapshot.studyGraph?.byKey?.get(id)||[]){
    if(n.path===path)continue;const row=relevant.get(n.path)||{note:n,keys:new Set()};row.keys.add(id);relevant.set(n.path,row);
  }
  return {items:[...connections.values()].slice(0,18),notes:[...relevant.values()].sort((a,b)=>b.keys.size-a.keys.size).slice(0,5)};
}
function jwsdDeskGraph(view,parent,context,state){
  const host=view.host,store=jwsdDeskStore(host),snapshot=host.getSnapshot(),center=snapshot.atlas.catalog.get(state.entity),note=snapshot.notes.find(n=>n.path===state.path);
  if(!context.items.length)return;
  const graph=parent.createDiv({cls:"jwsd-desk-graph",attr:{role:"group","aria-label":"Graphe des connexions de l’étude"}});
  const hub=graph.createDiv({cls:"jwsd-desk-graph-hub"});
  hub.createSpan({text:center?"Fiche explorée":"Étude active"});
  hub.createEl("strong",{text:center?.title||note?.title||"Ma recherche"});
  const nodes=graph.createDiv({cls:"jwsd-desk-graph-nodes"});
  for(const row of context.items.slice(0,6)){
    const b=nodes.createEl("button",{cls:"jwsd-desk-graph-node",attr:{type:"button",title:row.reasons.join(" · ")}});
    b.createEl("strong",{text:row.item.title});
    b.createSpan({text:row.reasons.includes("Note active")?"Note active":row.reasons.includes("Relation du corpus")?"Corpus":"Notes communes"});
    b.onclick=()=>{store.set({entity:row.item.key});host.openEntity(row.item.key)};
  }
  if(context.items.length>6)graph.createEl("small",{text:context.items.length+" connexions · autres pistes ci-dessous"});
}
function jwsdDeskContextLine(view,root){
  root.empty();
  const host=view.host,store=jwsdDeskStore(host),state=store.get(),file=jwsdDeskActive(host);
  const label=root.createDiv({cls:"jwsd-desk-context-copy"});
  label.createSpan({cls:"jwsd-desk-kicker",text:"ÉTUDE EN COURS"});
  label.createEl("strong",{text:file?.basename||"Recherche libre"});
  if(file)label.createSpan({cls:"jwsd-desk-path",text:file.path});
  const actions=root.createDiv({cls:"jwsd-desk-actions"});
  if(file)He(actions,"Ma note","file-text",()=>host.run(host.jwsdResumeStudy(file.path)));
  He(actions,file?"Changer":"Choisir une note","folder-open",()=>host.jwsdChooseStudy());
  if(file)He(actions,"Libérer","x",()=>{store.set({path:null,entity:null});host._uxNoteTargetPath=null});
}
function jwsdDeskHeader(view){
  const root=view.tabs.createDiv({cls:"jwsd-desk-context"});jwsdDeskContextLine(view,root);
  view.jwsdContextUnsub?.();view.jwsdContextUnsub=jwsdDeskStore(view.host).subscribe(()=>{if(!root.isConnected)return;jwsdDeskContextLine(view,root);if(view.tab==="home"&&view.jwsdRenderedPath!==jwsdDeskStore(view.host).get().path)view.render()});
}
function jwsdDeskHome(view){
  const host=view.host,store=jwsdDeskStore(host),state=store.get(),file=jwsdDeskActive(host),snapshot=host.getSnapshot(),note=snapshot.notes.find(n=>n.path===state.path);
  view.jwsdRenderedPath=state.path;
  const root=view.scroller.createDiv({cls:"jwsd-desk-home"});
  const heading=root.createDiv({cls:"jwsd-desk-heading"});
  heading.createEl("h2",{text:"Que veux-tu étudier ?"});
  heading.createEl("p",{text:"Une question, un verset, une personne ou un lieu."});
  const form=root.createEl("form",{cls:"jwsd-desk-query",attr:{role:"search"}});
  const input=form.createEl("input",{attr:{type:"search","aria-label":"Recherche transversale",placeholder:"Ex. David, patience, Jean 3:16",maxlength:"240"}});
  input.value=state.query;
  form.createEl("button",{text:"Chercher",attr:{type:"submit"}});
  const result=root.createDiv({cls:"jwsd-desk-results",attr:{"aria-live":"polite"}});
  const query=()=>input.value.trim();
  function showResults(){
    result.empty();const q=query();if(!q)return;
    let intent;try{intent=jwsdSearchIntent(q,"all")}catch{}
    const direct=intent?.kind==="reference";
    const tools=result.createDiv({cls:"jwsd-desk-actions"});
    if(direct)He(tools,"Lire la référence","book-open-text",()=>{store.set({query:q,tab:"refs"});view.focusReference(intent.url,q)});
    He(tools,"Rechercher sur WOL","search",()=>{store.set({query:q,tab:"wol"});view.query=q;view.setTab("wol");view.openSearch()});
    He(tools,"Chercher dans tout le coffre","file-search",()=>{store.set({query:q,tab:"wol"});view.query=q;view.setTab("wol");void jwsdSearchLocal(view,q)});
    const found=jwsdDeskFind(host.getSnapshot(),q);
    for(const [title,rows,kind] of [["Atlas",found.entities,"entity"],["Mes études",found.notes,"note"]]){
      const group=result.createDiv({cls:"jwsd-desk-result-group"});group.createEl("h3",{text:title});
      if(!rows.length)group.createEl("p",{cls:"jwsd-desk-muted",text:kind==="note"?"Aucune étude indexée correspondante. La recherche intégrale reste disponible.":"Aucun titre ou référence correspondant."});
      for(const row of rows){
        const item=row.item||row.note;
        const btn=group.createEl("button",{cls:"jwsd-desk-result",attr:{type:"button"}});
        btn.createEl("strong",{text:item.title});btn.createSpan({text:kind==="entity"?({person:"Personnage",event:"Événement",place:"Lieu",route:"Trajet"}[item.type]||item.type):item.path});
        btn.onclick=()=>kind==="entity"?(store.set({entity:item.key,query:q}),host.openEntity(item.key)):host.openNote(item.path);
      }
    }
  }
  form.onsubmit=e=>{e.preventDefault();store.set({query:query()});showResults()};
  if(state.query)showResults();
  const work=root.createDiv({cls:"jwsd-desk-card"});
  work.createEl("h3",{text:file?file.basename:"Commencer une étude"});
  if(note?.sections?.questions)work.createEl("p",{cls:"jwsd-desk-question",text:note.sections.questions.slice(0,600)});
  else work.createEl("p",{cls:"jwsd-desk-muted",text:file?"Écris ta question dans la note pour garder le fil de ta recherche.":"Choisis une note existante ou crée une étude Markdown."});
  const actions=work.createDiv({cls:"jwsd-desk-actions"});
  if(file)He(actions,"Reprendre ma note","file-text",()=>host.run(host.jwsdResumeStudy(file.path)),true);
  else He(actions,"Choisir une note","folder-open",()=>host.jwsdChooseStudy(),true);
  He(actions,"Nouvelle étude","plus",()=>host.newResearch([]));
  if(note){
    const progress=work.createDiv({cls:"jwsd-desk-progress"});
    for(const p of jwsdStudyProgress(note))progress.createSpan({text:(p.filled?"✓ ":"○ ")+p.label,cls:p.filled?"is-filled":""});
    const filled=jwsdStudySections.filter(([k])=>note.sections?.[k]&&k!=="questions");
    if(filled.length){const more=work.createEl("details");more.createEl("summary",{text:"Relire mes observations et conclusions"});
      for(const [k,label] of filled){more.createEl("h4",{text:label});more.createEl("p",{text:note.sections[k].slice(0,800)})}}
  }
  const quick=root.createDiv({cls:"jwsd-desk-actions jwsd-desk-tools"});
  He(quick,"Lire","book-open-text",()=>view.setTab("refs"));
  He(quick,"Rechercher","search",()=>view.setTab("wol"));
  He(quick,"Explorer l’Atlas","compass",()=>host.run(host.openStudyAtlas?host.openStudyAtlas(undefined,file):host.openAtlas()));
  const context=jwsdDeskConnections(snapshot,state.entity,state.path);
  if(context.items.length||context.notes.length){
    const discover=root.createDiv({cls:"jwsd-desk-card"});discover.createEl("h3",{text:"Pistes à explorer"});
    discover.createEl("p",{cls:"jwsd-desk-muted",text:"Relations du corpus et liens de tes notes, pas des conclusions automatiques."});
    jwsdDeskGraph(view,discover,context,state);
    const all=discover.createEl("details");all.createEl("summary",{text:"Toutes les pistes · "+context.items.length});
    for(const row of context.items){const b=all.createEl("button",{cls:"jwsd-desk-result",attr:{type:"button"}});b.createEl("strong",{text:row.item.title});b.createSpan({text:row.reasons.join(" · ")});b.onclick=()=>{store.set({entity:row.item.key});host.openEntity(row.item.key)}}
    if(context.notes.length)discover.createEl("h4",{text:"Retrouver mes anciennes recherches"});
    for(const row of context.notes){const b=discover.createEl("button",{cls:"jwsd-desk-result",attr:{type:"button"}});b.createEl("strong",{text:row.note.title});b.createSpan({text:row.note.sections?.conclusions?.slice(0,140)||row.note.path});b.onclick=()=>host.openNote(row.note.path)}
  }
  const recent=state.recent.filter(p=>p!==state.path&&jwsdDeskFile(host,p));
  if(recent.length){const box=root.createDiv({cls:"jwsd-desk-card"});box.createEl("h3",{text:"Reprendre une étude"});for(const path of recent.slice(0,5))He(box,jwsdDeskFile(host,path).basename,"history",()=>host.run(host.jwsdResumeStudy(path)))}
  const saved=root.createEl("details",{cls:"jwsd-desk-card"});
  saved.createEl("summary",{text:"Mes sources conservées · "+view.inboxItems().length});
  saved.createEl("p",{cls:"jwsd-desk-muted",text:"Les anciennes collectes restent disponibles. Ajoute les sources utiles directement à ta note."});
  for(const capture of view.inboxItems().slice(0,5)){
    const row=saved.createDiv({cls:"jwsd-desk-capture"});row.createEl("strong",{text:capture.label||"Source"});
    const link=jwsdDiscoveryLink(capture.label,capture.url);
    if(link)He(row,"Ajouter à ma note","file-plus",()=>host._uxInsertDiscovery(link,state.path,"references"));
  }
  He(saved,"Ouvrir les sources conservées","inbox",()=>view.setTab("collect"));
  He(saved,"Historique des recherches","history",()=>view.setTab("archive"));
  const advanced=root.createEl("details",{cls:"jwsd-desk-card"});
  advanced.createEl("summary",{text:"Outils et plans de recherche"});
  He(advanced,"Bibliothèque","library-big",()=>host.run(host.openVisualLibrary()));
  He(advanced,"Atelier discours","presentation",()=>host.run(host.openTalkStudio()));
  He(advanced,"Bible complète","book-open",()=>host.run(host.openStudyDesk("bible")));
  He(advanced,"Réglages","settings",()=>host.run(host.openStudyDesk("settings")));
  view.renderResearchPlan(advanced);
  const today=root.createEl("details",{cls:"jwsd-desk-card"});
  today.createEl("summary",{text:"Texte du jour et réunion de semaine"});
  const inner=today.createDiv();view.renderTodayPanel(inner);
  today.ontoggle=()=>{if(today.open){if(!view.homeTodayOpen){view.homeTodayOpen=true;void view.loadLive()}}else view.homeTodayOpen=false};
  today.open=view.homeTodayOpen;
}
function jwsdDeskQuickInsert(host,text,kind){
  const file=jwsdDeskActive(host);if(!file)return false;
  const target=jwsdDiscoveryTargets(host.app.workspace,file.path).find(t=>t.path===file.path);
  if(!target)return false;
  try{if(!jwsdInsertDiscoveryText(target.view.editor,text,jwsdDiscoveryKind(text,kind)))return false}catch(error){console.error("JWSD insertion",error);return false}
  new Y.Notice("Ajouté à "+file.basename+" · "+(jwsdDiscoveryKind(text,kind)==="references"?"Références":"Recherches"));
  return true;
}
function jwsdAtlasStudyContext({host,selection}){
  const store=$.useMemo(()=>host.app?jwsdDeskStore(host):null,[host]);
  const ctx=$.useSyncExternalStore(store?.subscribe||(()=>()=>{}),store?.get||(()=>jwsdDeskEmpty));
  $.useEffect(()=>{if(store&&selection?.key&&store.get().entity!==selection.key)store.set({entity:selection.key})},[store,selection?.key]);
  if(!store)return null;
  const file=jwsdDeskActive(host);
  return I.jsxs("div",{className:"jwsd-atlas-study-context",children:[
    I.jsx("span",{children:"Étude · "+(file?.basename||"Recherche libre")}),
    I.jsx("button",{type:"button",className:"atlas-control",onClick:()=>file?host.run(host.jwsdResumeStudy(file.path)):host.jwsdChooseStudy(),children:file?"Ma note":"Choisir une note"}),
    I.jsx("button",{type:"button",className:"atlas-control",onClick:()=>host.run(host.jwsdShowDesk("home")),children:"Retour à l’étude"}),
    selection&&I.jsx("button",{type:"button",className:"atlas-control",onClick:()=>{store.set({entity:selection.key});host._uxInsertAtlasSelection(selection)},children:"Relier à ma recherche"})
  ]});
}
"""
def patch_study_desk(bundle:bytes)->bytes:
    s=bundle.decode()
    def once(a,b):
        nonlocal s
        assert s.count(a)==1,'Desk anchor '+str(s.count(a))+': '+a[:150]
        s=s.replace(a,b,1)
    once('const a=await this.loadData();this.jwsdReviews=', 'const a=await this.loadData();this.jwsdDeskContext=jwsdDeskState(a?.jwsdDeskContext);this.jwsdReviews=')
    once('jwsdChronologyReviews:this.jwsdReviews||{}};return this.dataWriteQueue=', 'jwsdChronologyReviews:this.jwsdReviews||{},jwsdDeskContext:this.jwsdDeskContext||jwsdDeskEmpty};return this.dataWriteQueue=')
    once('this.registerEvent(this.app.vault.on("rename",(p,v)=>{o(p),o({path:v})})),','this.registerEvent(this.app.vault.on("rename",(p,v)=>{o(p),o({path:v})})),this.registerEvent(this.app.vault.on("rename",(file,old)=>jwsdDeskStore(this).set(jwsdDeskRelocate(jwsdDeskStore(this).get(),old,file.path)))),this.registerEvent(this.app.vault.on("delete",file=>jwsdDeskStore(this).set(jwsdDeskRelocate(jwsdDeskStore(this).get(),file.path,null)))),')
    once('this.addCommand({id:"atlas-connected-note",','this.addCommand({id:"jwsd-pin-study",name:"Définir la note active comme étude en cours",callback:()=>{if(!this.jwsdActivateStudy(this.app.workspace.getActiveFile()))new Y.Notice("Ouvre une note Markdown.")}}),this.addCommand({id:"jwsd-resume-study",name:"Reprendre mon étude",callback:()=>this.run(this.jwsdShowDesk())}),this.addCommand({id:"atlas-connected-note",')
    once('this.openStudyDesk=async(e="home")=>{if(e==="library")','this.openStudyDesk=async(e="home")=>{if(e==="home"){await this.jwsdShowDesk();return}if(e==="library")')
    once('async updateActiveNote(e){const a=++this.sequence;','async updateActiveNote(e){e=jwsdDeskActive(this.host)||e;const a=++this.sequence;')
    once('const jwsdNote=jwsdSource??this.app.workspace.getActiveFile();','const jwsdNote=jwsdSource??jwsdDeskActive(this)??this.app.workspace.getActiveFile();')
    once('await this.indexFile(i),await this.storage.open(i.path)}).open()},this.newInvestigation=','await this.indexFile(i),this.jwsdActivateStudy(i),await this.storage.open(i.path)}).open()},this.newInvestigation=')
    once('this.storage.ensureEntityNote(e).then(async a=>(await this.indexFile(a),this.storage.open(a.path)))','this.storage.ensureEntityNote(e).then(async a=>(await this.indexFile(a),!jwsdDeskActive(this)&&this.jwsdActivateStudy(a),this.storage.open(a.path)))')
    once('this.tabs.empty();const a=this.tabs.createDiv({cls:"biblelab-focus-nav"','this.tabs.empty();jwsdDeskHeader(this);const a=this.tabs.createDiv({cls:"biblelab-focus-nav"')
    # One main navigation; old modules remain accessible from the home disclosure.
    start=s.index('for(const o of[{key:"wol",label:"Recherche"')
    end=s.index(']){const l=a.createEl("button"',start)
    s=s[:start]+'''for(const o of[{key:"home",label:"Étude",icon:"notebook-pen",aria:"Mon étude",tone:"bible",run:()=>this.setTab("home")},{key:"refs",label:"Lire",icon:"book-open-text",aria:"Lire une référence",tone:"bible",run:()=>this.setTab("refs")},{key:"wol",label:"Chercher",icon:"search",aria:"Recherche WOL",tone:"search",run:()=>this.setTab("wol")},{key:"maps",label:"Explorer",icon:"map",aria:"Ouvrir l’Atlas biblique",tone:"bible",run:()=>void (this.host.openStudyAtlas?this.host.openStudyAtlas():this.host.openAtlas())}'''+s[end:]
    start=s.index('switch(He(i,"Accueil","house",')
    end=s.index('this.scroller.empty(),this.scroller.classList.toggle',start)
    s=s[:start]+'switch(i.hidden=!0,'+s[end:]
    start=s.index('renderHome(){const e=this.scroller.createDiv')
    end=s.index('renderTodayPanel(e){',start)
    s=s[:start]+'renderHome(){jwsdDeskHome(this)}'+s[end:]
    once('this.syncVisibleReferences(),this.liveViewOpen=!0}','this.syncVisibleReferences(),this.liveViewOpen=!0;this.jwsdSnapshotUnsub=this.host.subscribe(()=>{if(this.tab==="home"&&!this.scroller.contains(this.scroller.ownerDocument.activeElement))this.render()})}')
    once('async onClose(){const jwsdSession=jwsdSearchSession(this);','async onClose(){this.jwsdContextUnsub?.();this.jwsdSnapshotUnsub?.();const jwsdSession=jwsdSearchSession(this);')
    once('this.tab=e,this.render(),e==="home"&&this.homeTodayOpen','this.tab=e,jwsdDeskStore(this.host).set({tab:e}),this.render(),e==="home"&&this.homeTodayOpen')
    # Keep one-click capture explicit: only a user-selected pinned destination in an open editor.
    # Maintain a stable context in the Atlas; the original notebook remains available.
    once('children:[I.jsxs("header",{className:"atlas-vault-toolbar"','children:[I.jsx(jwsdAtlasStudyContext,{host:t,selection:l}),I.jsxs("header",{className:"atlas-vault-toolbar"')
    once('onClick:()=>void t.openBibleLab(),children:[I.jsx(Go,{size:16}),I.jsx("span",{children:"Explorer"})]','onClick:()=>void (t.jwsdShowDesk?t.jwsdShowDesk("home"):t.openBibleLab()),children:[I.jsx(Go,{size:16}),I.jsx("span",{children:"Étude"})]')
    once('children:"Mon carnet"','children:"Études liées"')
    # Do not rewrite extracted helpers after append. The discovery helper is updated in its own patch.
    return (s+'\n'+STUDY_DESK_HELPER+'\n').encode()

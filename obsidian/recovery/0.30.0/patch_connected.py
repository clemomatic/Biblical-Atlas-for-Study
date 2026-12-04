"""Alpha 44–52: extend the existing Markdown index and native personal entities.
No migration of user notes; no inferred historical facts from study links."""
CONNECTED_HELPER=r"""const jwsdStudySections=[
 ["questions","Questions"],["recherches","Recherches"],["references","Références notées"],["conclusions","Conclusions"],["applications","Applications"]
];
function jwsdStudyFold(text){return String(text||"").normalize("NFD").replace(/\p{M}/gu,"").toLowerCase().trim()}
function jwsdStudyRead(text,legacySnapshot=false){
  const sections=Object.fromEntries(jwsdStudySections.map(([k])=>[k,[]]));let current=null,fence=null,front=false,comment=false;
  const lines=String(text||"").slice(0,200000).split(/\r?\n/);
  for(let i=0;i<lines.length;i++){
    const line=lines[i],trim=line.trim();
    if(i===0&&trim==="---"){front=true;continue}
    if(front){if(trim==="---"||trim==="...")front=false;continue}
    const marker=trim.match(/^(\x60{3,}|~{3,})/);
    if(marker){if(!fence)fence=marker[1];else if(marker[1][0]===fence[0]&&marker[1].length>=fence.length&&trim===marker[1])fence=null;continue}
    if(fence)continue;
    if(comment){if(trim.includes("-->"))comment=false;continue}
    if(trim.startsWith("<!--")){if(!trim.includes("-->"))comment=true;continue}
    const heading=line.match(/^#{1,6}\s+(.+?)\s*#*\s*$/);
    if(heading){
      const h=jwsdStudyFold(heading[1]);
      current=/corpus/.test(h)||legacySnapshot&&/^(references bibliques|sources)$/.test(h)?null:/question/.test(h)?"questions":/observation|recherche|contexte/.test(h)?"recherches":/reference|source|verset/.test(h)?"references":/conclusion|retiens|meditation/.test(h)?"conclusions":/application/.test(h)?"applications":null;
      continue;
    }
    if(!current||!trim||/^<!--|^>\s*\[!|^>\s*Cette fiche/.test(trim)||/^(?:[-*]\s*)?(?:a completer[.!]?|qu.est-ce que je souhaite comprendre\s*\?|que m.apprend cette recherche sur jehovah\s*\?\s*comment agir\s*\?|consulter .+ dans la fiche atlas[.!]?)$/i.test(jwsdStudyFold(trim)))continue;
    if((current==="applications"||current==="conclusions")&&/^(?:[-*]\s*)?\[[^\]]+\]\((?:https?:\/\/|obsidian:\/\/|jwlibrary:\/\/)[^)]+\)\s*$/i.test(trim))continue;
    sections[current].push(trim);
  }
  return Object.fromEntries(jwsdStudySections.map(([k])=>[k,sections[k].join("\n").slice(0,4000)]));
}
function jwsdStudyKey(key){
  const normalized=_d(key);if(!normalized)return null;
  const {type,id}=Xd(normalized);return type==="person"?"person:"+vi(id):normalized;
}
function jwsdStudyDirectKeys(body,vault){
  const keys=new Set();let fence=null,front=false,comment=false;
  for(const [i,line] of String(body||"").split(/\r?\n/).entries()){
    const trim=line.trim();
    if(i===0&&trim==="---"){front=true;continue}
    if(front){if(trim==="---"||trim==="...")front=false;continue}
    const marker=trim.match(/^(\x60{3,}|~{3,})/);
    if(marker){if(!fence)fence=marker[1];else if(marker[1][0]===fence[0]&&marker[1].length>=fence.length&&trim===marker[1])fence=null;continue}
    if(fence)continue;
    let clean=line;
    if(comment){const end=clean.indexOf("-->");if(end<0)continue;clean=clean.slice(end+3);comment=false}
    clean=clean.replace(/<!--.*?-->/g,"");
    if(clean.includes("<!--")){clean=clean.split("<!--")[0];comment=true}
    clean=clean.replace(/\x60+[^\x60]*\x60+/g,"");
    for(const match of clean.matchAll(/\]\(<?(obsidian:\/\/atlas-biblique\?[^>\s)]+)>?\)/g)){
      try{const u=new URL(match[1]);if(u.searchParams.get("vault")!==vault)continue;const key=jwsdStudyKey(u.searchParams.get("entity"));if(key)keys.add(key)}catch{}
      if(keys.size>=100)return [...keys];
    }
  }
  return [...keys];
}
function jwsdStudyInfo(note,front,body,cache,vault){
  const sections=jwsdStudyRead(body,front?.atlas_origin==="corpus-snapshot"&&!front?.atlas_primary);
  const links=[...new Set((cache?.links||[]).map(l=>l.link).filter(l=>typeof l==="string"))].slice(0,100);
  const primary=jwsdStudyKey(front?.atlas_primary),directKeys=jwsdStudyDirectKeys(body,vault);
  return {...note,directKeys,keys:[...new Set(note.keys.map(jwsdStudyKey).filter(Boolean))],primary:primary&&note.keys.map(jwsdStudyKey).includes(primary)?primary:null,origin:front?.atlas_origin||"",sections,wikiLinks:links,studyTruncated:String(body||"").length>200000};
}
function jwsdStudyCandidate(note,front,body,cache,vault,path,title){
  const base=note||{path,title,keys:[],kind:"research",references:[],warnings:[],studyCandidate:true};
  const info=jwsdStudyInfo(base,front,body,cache,vault);
  return note||info.directKeys.length||info.wikiLinks.length?info:null;
}
// Native Atlas data depends only on note-owned entities and explicit edits, not prose.
const jwsdCatalogCache=new WeakMap();
function jwsdCatalogFor(host,notes,build=LE){
  const relevant=notes.filter(n=>n.uid||n.edit).map(n=>({path:n.path,title:n.title,kind:n.kind,uid:n.uid,startYear:n.startYear,endYear:n.endYear,coordinates:n.coordinates,keys:n.keys,references:n.references,warnings:n.warnings,edit:n.edit}));
  const signature=JSON.stringify(relevant),old=jwsdCatalogCache.get(host);
  if(old&&old.signature===signature)return old.atlas;
  const atlas=build(notes);jwsdCatalogCache.set(host,{signature,atlas});return atlas;
}
function jwsdStudyGraph(notes,catalog,resolve){
  const byPath=new Map(notes.map(n=>[n.path,n])),byKey=new Map(),edges=new Map(),enriched=[];
  for(const note of notes){
    const explicit=[...new Set([...note.keys,...note.directKeys||[]].map(jwsdStudyKey).filter(Boolean))];
    const linked=new Map();
    for(const link of note.wikiLinks||[]){
      const path=resolve(link,note.path),target=byPath.get(path);
      if(!target||target.path===note.path)continue;
      for(const key of [...target.keys,...target.directKeys||[]].map(jwsdStudyKey).filter(Boolean))if(catalog.has(key)&&!explicit.includes(key))linked.set(key,target.path);
    }
    const keys=[...new Set([...explicit,...linked.keys()])],data={...note,studyKeys:keys,studyLinks:[...linked].map(([key,path])=>({key,path}))};
    if(!note.studyCandidate||keys.length)enriched.push(data);else continue;
    for(const key of keys){
      if(!catalog.has(key))continue;
      const group=byKey.get(key)||[];group.push(data);byKey.set(key,group);
    }
  }
  for(const [key,group] of byKey)group.sort((a,b)=>Number(b.primary===key)-Number(a.primary===key)||a.path.localeCompare(b.path,"fr"));
  // Compute co-occurrence only for the entity currently consulted. A dense note
  // no longer allocates all ordered pairs at every metadata update.
  const lazyEdges={get(key){
    if(edges.has(key))return edges.get(key);
    const related=new Map();
    for(const note of byKey.get(key)||[]){
      const keys=note.studyKeys.slice(0,40);
      if(!keys.includes(key))continue;
      for(const other of keys){
        if(other===key||!catalog.has(other))continue;
        const paths=related.get(other)||new Set();paths.add(note.path);related.set(other,paths);
      }
    }
    edges.set(key,related);
    while(edges.size>24)edges.delete(edges.keys().next().value);
    return related;
  }};
  return {notes:enriched,byKey,edges:lazyEdges};
}
function jwsdStudyTemplate(selection,vault,version){
  const e=selection.entity,kind=selection.type,refs=e.biblicalReferences||[],sources=[...(e.sources||[]).map(r=>w1(r.label,r.url)),...(e.encyclopediaReferences||[]).map(r=>w1(r.articleTitle,r.url))];
  const prompt={person:"Quels choix, qualités et relations éclairent ce personnage ?",place:"Que révèle la géographie de ce lieu sur les récits ?",event:"Quel contexte explique cet événement ?",route:"Que révèlent les étapes et la géographie de ce déplacement ?"}[kind]||"";
  return Zh({atlas_schema:1,atlas_kind:"research",atlas_primary:selection.key,atlas_entities:[selection.key],atlas_origin:"corpus-snapshot",atlas_corpus_version:version,atlas_references:[]})+
  "# "+Tu(selection.title)+"\n\n[Explorer dans l’Atlas]("+Zf(selection.key,vault)+")\n\n> [!info] Repère documentaire\n> "+prompt+" Les références suggérées ci-dessous sont un instantané à vérifier. Les sections personnelles ne seront jamais réécrites par le plugin.\n\n## Repères du corpus\n\n"+(e.description||"")+"\n\n## Sources proposées par le corpus\n\n"+[...refs.map(Tu),...sources].map(r=>"- "+r).join("\n")+"\n\n## Mes questions\n\n\n## Mes recherches et observations\n\n\n## Mes références et sources examinées\n\n\n## Mes conclusions\n\n\n## Mes applications\n\n";
}
function jwsdStudyProgress(note){
  // Ignore suggested corpus sources; count presence of student-authored material only.
  const sections=note.sections||{};
  return jwsdStudySections.map(([key,label])=>({key,label,filled:!!sections[key]?.trim()}));
}
function jwsdStudyIdentity(event){return event?.historicalPersonId?"person:"+vi(event.historicalPersonId):event?.id?"event:"+event.id:null}
function jwsdStudyBadgeCount(hub,key){return hub?.graph?.byKey?.get(key)?.length||0}
function jwsdStudySelectionKey(event,place,route,person){
  return person?"person:"+vi(person.id):event?jwsdStudyIdentity(event):place?"place:"+place.id:route?"route:"+route.id:null;
}
function jwsdStudyPanel({hub,entityKey}){
  const [expanded,setExpanded]=$.useState(false);
  $.useEffect(()=>setExpanded(false),[entityKey]);
  const item=hub?.catalog?.get(entityKey),notes=hub?.graph?.byKey?.get(entityKey)||[],edges=hub?.graph?.edges?.get(entityKey)||new Map();
  if(!item)return null;
  return I.jsxs("section",{className:"jwsd-connected-study",children:[
    I.jsx("h3",{children:"Mon étude connectée"}),
    I.jsx("p",{className:"jwsd-dossier-muted",children:notes.length?notes.length+" note(s) du coffre reliée(s) à cette fiche.":"Aucune note reliée. Crée une fiche d’étude ou associe une note existante."}),
    I.jsxs("div",{className:"jwsd-dossier-actions",children:[
      I.jsx("button",{type:"button",className:"atlas-control",onClick:()=>hub.ensure(item),children:notes.some(n=>n.primary===entityKey||n.origin==="corpus-snapshot"||n.uid&&entityKey===n.kind+":vault-"+n.uid)?"Ouvrir ma fiche d’étude":"Créer ma fiche d’étude"}),
      I.jsx("button",{type:"button",className:"atlas-control",onClick:()=>hub.link(item),children:"Relier une note"}),
      I.jsx("button",{type:"button",className:"atlas-control",onClick:()=>hub.research([entityKey]),children:"Nouvelle recherche liée"})
    ]}),
    ...notes.slice(0,expanded?notes.length:3).map(note=>I.jsxs("article",{className:"jwsd-connected-note",children:[
      I.jsx("button",{type:"button",className:"jwsd-connected-title",onClick:()=>hub.open(note.path),children:note.title}),
      I.jsx("p",{className:"jwsd-dossier-muted",children:note.path}),
      I.jsx("div",{className:"jwsd-study-progress","aria-label":"Sections renseignées, pas une évaluation de l’étude",children:jwsdStudyProgress(note).map(p=>I.jsxs("span",{"data-filled":p.filled?"yes":"no",children:[p.filled?"✓ ":"○ ",p.label]},p.key))}),
      I.jsxs("details",{children:[I.jsx("summary",{children:"Aperçu de mes recherches"}),...jwsdStudySections.filter(([k])=>note.sections?.[k]).map(([k,label])=>I.jsxs("div",{className:"jwsd-note-extract",children:[I.jsx("strong",{children:label}),I.jsx("p",{children:note.sections[k].slice(0,500)})]},k)),note.studyTruncated&&I.jsx("p",{children:"Aperçu limité : ouvre la note pour tout lire."})]}),
      I.jsx("button",{type:"button",className:"atlas-control",onClick:()=>hub.search(note.path),children:"Rechercher Bible / WOL depuis cette note"})
    ]},note.path)),
    notes.length>3&&I.jsx("button",{type:"button",className:"atlas-control",onClick:()=>setExpanded(!expanded),children:expanded?"Réduire":"Voir les "+notes.length+" notes"}),
    edges.size>0&&I.jsxs("details",{children:[I.jsx("summary",{children:"Connexions de mon étude ("+edges.size+")"}),I.jsx("p",{className:"jwsd-dossier-muted",children:"Fiches reliées par tes notes et liens Markdown ; ce ne sont pas des relations historiques démontrées."}),I.jsx("div",{className:"jwsd-dossier-list",children:[...edges].slice(0,40).map(([key,paths])=>I.jsx("button",{type:"button",onClick:()=>hub.navigate(key),title:[...paths].join("\n"),children:(hub.catalog.get(key)?.title||key)+" · "+paths.size},key))})]}),
    I.jsx("button",{type:"button",className:"atlas-control",onClick:()=>hub.investigate([item,...[...edges.keys()].slice(0,11).map(k=>hub.catalog.get(k)).filter(Boolean)]),children:"Construire un graphe Canvas"})
  ]});
}
function jwsdStudyHub(host,snapshot){
  return {graph:snapshot.studyGraph,catalog:snapshot.atlas.catalog,open:host.openNote,ensure:host.openEntityNote,link:host.linkNote,research:host.newResearch,navigate:host.openEntity,investigate:host.newInvestigation,search:path=>host.run((async()=>{const file=host.app.vault.getAbstractFileByPath(path);if(!(file instanceof Y.TFile))throw Error("Note introuvable.");await host.storage.open(path);host._uxRememberNote?.(file);await host.openBibleLab(undefined,undefined,file)})())};
}
function jwsdOwnedNote(notes,key){
  const found=(notes||[]).filter(n=>n.uid&&n.kind!=="research"&&key===n.kind+":vault-"+n.uid&&!n.warnings?.length);
  return found.length===1?found[0]:null;
}
async function jwsdMoveOwnedPlace(host,selection,coordinates){
  const note=jwsdOwnedNote(host.snapshot.notes,selection.key);
  if(!note||host.snapshot.notes.some(n=>n.edit?.key===selection.key))return host.persistEntity(selection,n=>({...n,coordinates}));
  if(!Array.isArray(coordinates)||coordinates.length!==2||!coordinates.every(Number.isFinite)||Math.abs(coordinates[0])>85||Math.abs(coordinates[1])>180)throw Error("Coordonnées invalides.");
  const file=host.app.vault.getAbstractFileByPath(note.path);
  if(!(file instanceof Y.TFile))throw Error("Note de lieu introuvable.");
  await host.app.fileManager.processFrontMatter(file,front=>{
    if(front.atlas_uid!==note.uid||front.atlas_kind!=="place")throw Error("La fiche a changé. Réessaie après l’actualisation de la carte.");
    front.atlas_latitude=coordinates[0];front.atlas_longitude=coordinates[1];
  });
  // Obsidian's metadata changed event refreshes the map once properties are indexed.
}
function jwsdStudyPersonalPerson(note){
  const id="vault-"+note.uid;
  const keys=note.keys.map(jwsdStudyKey).filter(Boolean),span=kg(note.startYear,note.endYear);
  return {...ku("person",{id,name:note.title,description:"Personnage de recherche personnelle, datation hypothétique.",certainty:"unknown",lifeSpan:span,activityPeriods:[],biblicalReferences:note.references||[],sources:[{id,label:"Note personnelle : "+note.path}],associatedLocationIds:keys.filter(k=>k.startsWith("place:")).map(k=>Xd(k).id),associatedPersonIds:keys.filter(k=>k.startsWith("person:")&&k!=="person:"+id).map(k=>Xd(k).id),},id),personalization:{path:note.path,created:true,revision:0}};
}
class JwsdStudyJump extends Y.FuzzySuggestModal{
  constructor(host,keys){super(host.app);this.host=host;this.keys=keys;this.setPlaceholder("Explorer une fiche liée à cette note…")}
  getItems(){return this.keys.map(k=>ru(this.host.snapshot.atlas.catalog,k)).filter(Boolean)}
  getItemText(item){return item.title+" · "+item.type}
  onChooseItem(item){this.host.openEntity(item.key)}
}
EN.prototype.jwsdRefreshGraph=function(){
  if(!this.snapshot?.atlas)return;
  const old=this.snapshot.studyGraph,prior=new Map(this.snapshot.notes.map(n=>[n.path,n])),raw=[...this.indexedNotes.values()].map(n=>prior.has(n.path)?{...n,warnings:prior.get(n.path).warnings}:n);
  const graph=jwsdStudyGraph(raw,this.snapshot.atlas.catalog,(link,path)=>link.split("#")[0]?this.app.metadataCache.getFirstLinkpathDest(link.split("#")[0],path)?.path:null);
  const signature=g=>JSON.stringify(g?.notes.map(n=>[n.path,n.studyKeys,n.studyLinks]).sort((a,b)=>a[0].localeCompare(b[0]))||[]);
  if(signature(old)===signature(graph))return;
  this.snapshot={...this.snapshot,notes:graph.notes,studyGraph:graph};this.listeners.forEach(fn=>fn());
};
EN.prototype.jwsdJumpFromNote=async function(file){
  await this.ready;
  if(!file||file.extension!=="md")throw Error("Ouvre une note Markdown.");
  await this.indexFile(file);
  const note=this.snapshot.studyGraph?.notes.find(n=>n.path===file.path);
  const keys=(note?.studyKeys||[]).filter(k=>this.snapshot.atlas.catalog.has(k));
  if(!keys.length){new Y.Notice("Aucune fiche Atlas reliée. Utilise « Relier une note » depuis une fiche.");return}
  this._uxRememberNote?.(file);
  if(keys.length===1){await this.openAtlas(keys[0]);return}
  new JwsdStudyJump(this,keys).open();
};
"""
def patch_connected(bundle:bytes)->bytes:
    s=bundle.decode()
    def once(a,b):
        nonlocal s
        assert s.count(a)==1,'Connected anchor '+str(s.count(a))+': '+a[:150]
        s=s.replace(a,b,1)
    # Native notes remain the sole persistent store of studies; legacy notes remain valid.
    once('l=a.atlas_kind==="event"||a.atlas_kind==="place"?a.atlas_kind:"research"','l=["event","place","person"].includes(a.atlas_kind)?a.atlas_kind:"research"')
    once('return l==="event"&&(g===void 0||p===void 0||p<g)','return (l==="event"||l==="person")&&(g===void 0||p===void 0||p<g)')
    once('l==="event"&&a.atlas_end_year!==void 0','(l==="event"||l==="person")&&a.atlas_end_year!==void 0')
    once('function G4(t){const e=[],a=[],i=new Set;','function G4(t){const e=[],a=[],people=[],i=new Set;')
    once('if(n.kind==="event"&&n.startYear!==void 0','if(n.kind==="person"){try{people.push(jwsdStudyPersonalPerson(n))}catch(error){console.warn("JWSD personal person",n.path,error)}}if(n.kind==="event"&&n.startYear!==void 0')
    once('return{events:e,places:a}}function $d','return{events:e,places:a,people}}function $d')
    once('for(const R of a.places)e.set(\x60place:\x24{R.id}\x60,_l("place",R));','for(const R of a.places)e.set(\x60place:\x24{R.id}\x60,_l("place",R));for(const R of a.people)e.set("person:"+R.id,_l("person",R));')
    # Personal marker IDs are stable, and the original event/place note schema is kept.
    once('h.settingEl.hidden=n!=="event",y.settingEl.hidden=n!=="event"','h.settingEl.hidden=n!=="event"&&n!=="person",y.settingEl.hidden=n!=="event"&&n!=="person"')
    once('event:"Événement sur la frise",place:"Lieu sur la carte"','event:"Événement / période sur la frise",person:"Personnage personnel",place:"Lieu sur la carte"')
    once('if(n==="event"&&(D.startYear=SA(o.trim())','if((n==="event"||n==="person")&&(D.startYear=SA(o.trim())')
    # Prevent selecting an arbitrary research note when opening the canonical study.
    once('const i=this.notes().find(g=>g.keys.includes(e.key)),n=i&&this.app.vault.getAbstractFileByPath(i.path);','const candidates=this.notes().filter(g=>g.keys.includes(e.key)&&(g.primary===e.key||g.origin==="corpus-snapshot"||g.uid&&e.key===g.kind+":vault-"+g.uid));if(candidates.length>1)throw Error("Plusieurs fiches d’étude principales existent ; ouvre celle que tu souhaites depuis le dossier.");const i=candidates[0],n=i&&this.app.vault.getAbstractFileByPath(i.path);')
    start=s.index('async writeEntityNote(e){')
    end=s.index('async createResearch(e){',start)
    assert 'corpus-snapshot' in s[start:end]
    s=s[:start]+'async writeEntityNote(e){return this.createUnique(es(this.folder())+"/Fiches",e.title,"md",jwsdStudyTemplate(e,this.app.vault.getName(),this.version))}'+s[end:]
    once('## Sources et versets\n\n\n## Ma méditation\n\nQue m’apprend cette recherche sur Jéhovah ? Comment agir ?','## Mes références vérifiées\n\n\n## Mes conclusions\n\n\n## Mes applications\n')
    # Index body only for explicitly connected notes. Resolve wiki links on publish, never by title similarity.
    once('const o=this.app.metadataCache.getFileCache(e)?.frontmatter,l=U4(i,e.basename,o);if(l&&o?.atlas_entity)try','const cache=this.app.metadataCache.getFileCache(e),o=cache?.frontmatter;let l=U4(i,e.basename,o);try{const large=e.stat?.size>2000000;l=jwsdStudyCandidate(l,o,large?"":await this.app.vault.cachedRead(e),cache,this.app.vault.getName(),i,e.basename);if(l&&large)l.studyTruncated=true}catch{if(l)l.warnings.push("Aperçu de note indisponible.")}if(l&&o?.atlas_entity&&o.atlas_data!==void 0)try')
    once('async indexAll(){await Promise.all(this.app.vault.getMarkdownFiles().map(e=>this.indexFile(e,!1))),this.publish()}','async indexAll(){const files=this.app.vault.getMarkdownFiles();let index=0;await Promise.all(Array.from({length:Math.min(6,files.length)},async()=>{while(index<files.length)await this.indexFile(files[index++],!1)}));this.publish()}')
    once('n=LE(i);','n=jwsdCatalogFor(this,i);')
    once('this.snapshot={notes:i.map(o=>n.diagnostics.has(o.path)?{...o,warnings:[...o.warnings,...n.diagnostics.get(o.path)]}:o),settings:this.settings,atlas:n},','const notes=i.map(o=>n.diagnostics.has(o.path)?{...o,warnings:[...o.warnings,...n.diagnostics.get(o.path)]}:o),studyGraph=jwsdStudyGraph(notes,n.catalog,(link,path)=>link.split("#")[0]?this.app.metadataCache.getFirstLinkpathDest(link.split("#")[0],path)?.path:null);this.snapshot={notes:studyGraph.notes,studyGraph,settings:this.settings,atlas:n},')
    once('this.addCommand({id:"open-atlas",name:"Ouvrir l’Atlas",callback:()=>this.run(this.openAtlas())}),','this.addCommand({id:"open-atlas",name:"Ouvrir l’Atlas",callback:()=>this.run(this.openAtlas())}),this.addCommand({id:"atlas-connected-note",name:"Explorer les fiches liées à la note active",callback:()=>this.run(this.jwsdJumpFromNote(this.app.workspace.getActiveFile()))}),')
    # Resolve links again after Obsidian finishes resolving metadata (including rename or creation).
    once('this.registerEvent(this.app.metadataCache.on("changed",p=>this.run(this.indexFile(p)))),','this.registerEvent(this.app.metadataCache.on("changed",p=>this.run(this.indexFile(p)))),this.registerEvent(this.app.metadataCache.on("resolved",()=>{clearTimeout(this.jwsdGraphTimer);this.jwsdGraphTimer=setTimeout(()=>this.jwsdRefreshGraph(),180)})),this.register(()=>clearTimeout(this.jwsdGraphTimer)),')
    # Reuse the personal note itself for editing its properties. Never materialize
    # a second competing atlas_data override merely to move a note-owned place.
    once('this.editEntity=e=>{const a=this.snapshot.atlas.all.get(e.key)??e,','this.editEntity=e=>{const note=jwsdOwnedNote(this.snapshot.notes,e.key);if(note&&!this.snapshot.notes.some(n=>n.edit?.key===e.key)){this.openNote(note.path);return}const a=this.snapshot.atlas.all.get(e.key)??e,')
    once('i&&this.run(this.persistEntity(i,n=>({...n,coordinates:a})))','i&&this.run(jwsdMoveOwnedPlace(this,i,a))')
    once('notes:"Recherche personnelle conservée dans le coffre Obsidian ; elle ne modifie pas le corpus documentaire.",sources:', 'notes:"Recherche personnelle conservée dans le coffre Obsidian ; elle ne modifie pas le corpus documentaire.",personalization:{path:n.path,created:true,revision:0},sources:')
    # Surface the same live graph in both standard and floating Atlas, with native controls.
    once('[e,a,jwsdStudySearch,n.atlas,n.settings.allowOnlineMaps,_,V,t,D,f,ee,W,K]','[e,a,jwsdStudySearch,n.atlas,n.studyGraph,n.settings.allowOnlineMaps,_,V,t,D,f,ee,W,K]')
    once('reviewStore:jwsdReviewAdapter(t),linkForSelection:','reviewStore:jwsdReviewAdapter(t),studyHub:jwsdStudyHub(t,n),linkForSelection:')
    once('pe=$.useMemo(()=>l?n.notes.filter(de=>de.keys.includes(l.key)):[],[n.notes,l?.key])','pe=$.useMemo(()=>l?n.studyGraph?.byKey.get(l.key)||[]:[],[n.studyGraph,l?.key])')
    once('de.keys.map(he=>{const je=X.get(he)','(de.studyKeys||de.keys).map(he=>{const je=X.get(he)')
    once('reviewStore:t?.reviewStore,hideOnMobile:','reviewStore:t?.reviewStore,studyHub:t?.studyHub,hideOnMobile:')
    once('reviewStore:jwsdReviews,hideOnMobile:w=!1','reviewStore:jwsdReviews,studyHub:jwsdHub,hideOnMobile:w=!1')
    once('I.jsx(jwsdDossier,{entity:oe,','I.jsx(jwsdStudyPanel,{hub:jwsdHub,entityKey:jwsdStudySelectionKey(t,e,a,i)}),I.jsx(jwsdDossier,{entity:oe,')
    once('searchQuery:y,ageProbe:B,reviewStore:jwsdReviews})','searchQuery:y,ageProbe:B,reviewStore:jwsdReviews,studyHub:jwsdHub})')
    once('searchQuery:"",ageProbe:t?.ageProbe,reviewStore:t?.reviewStore})','searchQuery:"",ageProbe:t?.ageProbe,reviewStore:t?.reviewStore,studyHub:t?.studyHub})')
    once('I.jsx(jwsdNewTimelineCanvas,{onFit:','I.jsx(jwsdNewTimelineCanvas,{studyHub:jwsdHub,onFit:')
    once('mapTiles:Q,onViewport:w})=>','mapTiles:Q,onViewport:w,studyHub:jwsdHub})=>')
    once('mapTiles:t?.mapTiles,onViewport:t?.onMapViewport})','mapTiles:t?.mapTiles,onViewport:t?.onMapViewport,studyHub:t?.studyHub})')
    once('jwsdMapMarkerElement(ge,da,Re,jwsdMapContextPlace(ge,a,i,n),ta)','jwsdMapMarkerElement(ge,da,Re,jwsdMapContextPlace(ge,a,i,n),ta,(jwsdHub?.graph?.byKey?.get("place:"+ge.id)?.length||0))')
    once('},[t,a,i,n,o,p,be,d,y,l])','},[t,a,i,n,o,p,be,d,y,l,jwsdHub?.graph])')
    # Preserve source text and URL through the existing explicit insertion modal.
    once('He(buttons,"Ajouter à ma note","file-plus",()=>view.insertMarkdownLink(row.label+(row.source?" — "+row.source:""),row.url));','He(buttons,"Ajouter à ma note","file-plus",()=>view.insertMarkdownLink(row.label+(row.source?" — "+row.source:""),row.url));if(row.excerpt)He(buttons,"Ajouter l’aperçu sourcé","text-quote",()=>{const link=jwsdDiscoveryLink(row.label+(row.source?" — "+row.source:""),row.url);if(link)view.insertMarkdownText("Aperçu du résultat WOL (à vérifier dans la source) :\\n> "+row.excerpt.replace(/\\n/g," ")+"\\n\\n"+link)});')
    return (s+'\n'+CONNECTED_HELPER+'\n').encode()

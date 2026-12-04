"""Cumulative search roadmap 26–30, built on Alpha 25's native sidebar.
No remote full-text corpus, automatic external suggestions or new persistent store."""
SEARCH_ROADMAP = r"""const jwsdResearchMemory=new WeakMap();
function jwsdResearchState(view){
  const key=view.host||view;
  let state=jwsdResearchMemory.get(key);
  if(!state){state={recent:new Map(),localCache:new Map(),pending:new Map(),write:Promise.resolve()};jwsdResearchMemory.set(key,state)}
  return state;
}
function jwsdSearchFold(text){
  return String(text||"").normalize("NFKD").replace(/\p{M}/gu,"").toLocaleLowerCase("fr").replace(/[’‘ʼ]/g,"'").replace(/[‐‑‒–—−]/g,"-").replace(/\s+/g," ").trim();
}
function jwsdNormalizeQuery(query){
  return Ua(String(query||"").normalize("NFKC")).replace(/[‐‑‒–—−]/g,"-").replace(/[：]/g,":").trim();
}
function jwsdRankRows(rows,query){
  const q=jwsdSearchFold(query).replace(/^["«]|["»]$/g,""),terms=q.split(/[\s'’-]+/).filter(t=>t.length>1);
  const score=row=>{
    const title=jwsdSearchFold(row.label),body=jwsdSearchFold([row.source,row.excerpt].join(" "));
    if(!q)return 0;
    return (title===q?100:0)+(title.includes(q)?30:0)+(body.includes(q)?10:0)+terms.reduce((n,t)=>n+(title.includes(t)?3:0)+(body.includes(t)?1:0),0);
  };
  return rows.map((row,index)=>({row,index,score:score(row)})).sort((a,b)=>b.score-a.score||a.index-b.index).map(x=>x.row);
}
function jwsdVariants(query){
  const text=jwsdNormalizeQuery(query),out=[];
  const normalized=text.replace(/[’‘ʼ]/g,"'"),plain=normalized.normalize("NFD").replace(/\p{M}/gu,"");
  for(const candidate of [normalized,plain])if(candidate!==text&&!out.includes(candidate))out.push(candidate);
  return out;
}
function jwsdGuideUrl(text,match){
  return Vw(text,{scope:"index",match});
}
function jwsdScopeUrl(text,scope,match){
  return scope==="guide"?jwsdGuideUrl(text,match):Vw(text,{scope,match});
}
function jwsdSafeScope(scope){return ["all","index","guide","perspicace"].includes(scope)?scope:"all"}
function jwsdSnapshotSearch(view){
  const current=jwsdSearchSession(view).current;
  if(!current||current.status!=="ok"||!current.base)return;
  const recent=jwsdResearchState(view).recent,key=current.scope+"|"+current.base;
  recent.delete(key);recent.set(key,{...current,rows:current.rows.slice(0,250)});
  while(recent.size>12)recent.delete(recent.keys().next().value);
}
function jwsdRestoreSearch(view,record){
  const session=jwsdSearchSession(view);session.sequence++;
  view.query=record.query;view.searchScope=jwsdSafeScope(record.scope);view.searchMatch=record.match==="sen"?"sen":"par";
  const saved=jwsdResearchState(view).recent.get(record.scope+"|"+(record.base||record.url));
  if(saved){session.current={...saved,rows:[...saved.rows]};session.visible=30;jwsdSearchRender(view);return}
  void jwsdRunSearch(view);
}
function jwsdAddResearchTools(view,panel){
  const session=jwsdSearchSession(view),state=jwsdResearchState(view),current=session.current;
  const tools=panel.createDiv({cls:"jwsd-research-tools"});
  const query=jwsdNormalizeQuery(view.query);
  if(query){
    const row=tools.createDiv({cls:"jwsd-inline-search-actions"});
    He(row,"Dans mes notes","notebook-text",()=>void jwsdSearchLocal(view,query));
    He(row,"Sources conservées","bookmark",()=>{session.localSequence=(session.localSequence||0)+1;session.local={query,status:"ok",kind:"saved",rows:jwsdFindSaved(view,query)};jwsdSearchRender(view)});
    if(Va(query)&&view.searchScope==="all")He(row,"Index de ce verset","search",()=>{view.searchScope="index";void jwsdRunSearch(view)});
    if(Va(query)&&view.searchScope!=="all")He(row,"Lire le passage","book-open-text",()=>view.focusReference(Yi(query),query));
    if(current&&current.query===query&&["empty","unrecognized"].includes(current.status))for(const variant of jwsdVariants(query))He(row,"Essayer : "+variant,"search",()=>{view.query=variant;void jwsdRunSearch(view)});
  }
  const history=Array.isArray(view.archive?.history)?view.archive.history:[];
  const recent=[...state.recent.values()].reverse();
  if(recent.length||history.length){
    const box=tools.createEl("details",{cls:"jwsd-research-history"});
    box.createEl("summary",{text:"Reprendre une recherche"});
    const seen=new Set();
    for(const entry of [...recent,...history]){
      const url=entry.base||entry.url,key=entry.scope+"|"+url;if(!url||seen.has(key)||seen.size>=8)continue;seen.add(key);
      He(box,entry.query+" · "+({all:"Publications",index:"Index",guide:"Guide",perspicace:"Perspicace"}[entry.scope]||"Publications"),"history",()=>jwsdRestoreSearch(view,entry));
    }
  }
  if(session.local)jwsdRenderLocal(view,tools,session.local);
}
function jwsdFindSaved(view,query){
  const q=jwsdSearchFold(query);if(!q)return [];
  return jwsdRankRows((view.host.getResearchCollection()?.captures||[]).filter(row=>jwsdSearchFold([row.label,row.excerpt,row.comment].join(" ")).includes(q)),query).slice(0,100);
}
async function jwsdSearchLocal(view,query){
  const session=jwsdSearchSession(view),state=jwsdResearchState(view),seq=(session.localSequence||0)+1;
  session.localSequence=seq;session.local={query,status:"loading",kind:"notes",rows:[]};jwsdSearchRender(view);
  const vault=view.app?.vault||view.host.app?.vault;
  if(!vault){session.local={query,status:"unavailable",kind:"notes",rows:[]};jwsdSearchRender(view);return}
  const files=vault.getMarkdownFiles(),q=jwsdSearchFold(query),rows=[];if(!q){session.local={query,status:"ok",kind:"notes",rows:[]};jwsdSearchRender(view);return}
  const cache=state.localCache,paths=new Set(files.map(f=>f.path));
  for(const path of cache.keys())if(!paths.has(path))cache.delete(path);
  let index=0,skipped=0,unread=0;
  await Promise.all(Array.from({length:Math.min(4,files.length)},async()=>{
    while(index<files.length&&session.localSequence===seq){
      const file=files[index++];
      if(file.stat?.size>1000000){skipped++;continue}
      const stamp=file.stat?.mtime+":"+file.stat?.size;
      try{
        let item=cache.get(file.path);
        if(!item||item.stamp!==stamp){
          const text=await vault.cachedRead(file);
          if(text.length>1000000){skipped++;continue}
          item={stamp,lines:text.split(/\r?\n/)};cache.set(file.path,item);
          while(cache.size>40)cache.delete(cache.keys().next().value);
        }
        let matches=0;
        for(let line=0;line<item.lines.length;line++){
          const text=item.lines[line];
          if(!jwsdSearchFold(text).includes(q))continue;
          if(matches++<3)rows.push({path:file.path,label:file.basename||file.path,line,excerpt:text.trim().slice(0,300)});
        }
        if(!matches&&jwsdSearchFold(file.path).includes(q))rows.push({path:file.path,label:file.basename||file.path,line:0,excerpt:"Correspondance dans le nom de la note"});
      }catch{unread++}
      await new Promise(resolve=>setTimeout(resolve,0));
    }
  }));
  if(session.localSequence!==seq)return;
  session.local={query,status:"ok",kind:"notes",rows:jwsdRankRows(rows,query).slice(0,100),total:rows.length,skipped,unread};jwsdSearchRender(view);
}
function jwsdRenderLocal(view,root,data){
  const box=root.createDiv({cls:"jwsd-local-research"});
  box.createEl("h4",{text:(data.kind==="notes"?"Notes personnelles":"Sources conservées")+" · "+data.query});
  He(box,"Fermer","x",()=>{const session=jwsdSearchSession(view);session.localSequence=(session.localSequence||0)+1;session.local=null;jwsdSearchRender(view)});
  box.createEl("p",{cls:"jwsd-inline-search-status",text:data.status==="loading"?"Recherche locale en cours…":data.status==="unavailable"?"Coffre indisponible.":data.rows.length+" résultat(s) affiché(s)"+(data.total>data.rows.length?" sur "+data.total:"")+(data.skipped?" · "+data.skipped+" fichiers volumineux ignorés":"")+(data.unread?" · "+data.unread+" fichiers illisibles":"")});
  for(const row of data.rows){
    const item=box.createDiv({cls:"jwsd-inline-search-result"});
    item.createEl("strong",{text:row.label});
    if(row.excerpt)item.createEl("p",{cls:"jwsd-inline-search-excerpt",text:row.excerpt});
    if(row.path){item.createEl("small",{text:row.path+" · ligne "+(row.line+1)});He(item,"Ouvrir la note","notebook-text",()=>void view.vaultIndex.open({...row,from:0,to:0}).catch(e=>new Y.Notice(e.message)))}
    else if(row.url){He(item,"Lire","book-open-text",()=>view.focusReference(row.url,row.label));He(item,"Ajouter à ma note","file-plus",()=>view.insertMarkdownLink(row.label,row.url))}
  }
}
function jwsdParseDocumentLinks(html,base){
  const doc=new DOMParser().parseFromString(html,"text/html"),root=doc.querySelector(".bodyTxt,#articleContent,#article,article");
  if(!root)return {status:"unrecognized",rows:[]};
  const rows=[],seen=new Set();
  for(const a of root.querySelectorAll("a[href]")){
    if(a.closest("nav,header,footer,aside,[hidden],[aria-hidden=true]"))continue;
    const url=jwsdResultUrl(a.getAttribute("href"),base),label=String(a.textContent||"").replace(/\s+/g," ").trim().slice(0,180);
    if(!url||!label||label.length<2||url===base||seen.has(url))continue;
    seen.add(url);rows.push({url,label,source:"Lien présent dans le document",excerpt:""});
    if(rows.length>=80)break;
  }
  return {status:"ok",rows};
}
async function jwsdExploreDocument(view,row){
  const session=jwsdSearchSession(view),seq=(session.relatedSequence||0)+1;session.relatedSequence=seq;
  session.related={row,status:"loading",rows:[]};jwsdSearchRender(view);
  const url=jwsdResultUrl(row.url,row.url);
  let timer,result={status:"unavailable",rows:[]};
  if(url)try{
    const response=await Promise.race([Y.requestUrl({url,throw:false}),new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error("timeout")),10000)})]);
    if(response.status===200&&typeof response.text==="string"&&response.text.length<4000000)result=jwsdParseDocumentLinks(response.text,url);
  }catch{}finally{clearTimeout(timer)}
  if(session.relatedSequence!==seq)return;
  session.related={row,...result};jwsdSearchRender(view);
}
function jwsdRenderRelated(view,panel){
  const session=jwsdSearchSession(view),related=session.related;if(!related)return;
  const box=panel.createDiv({cls:"jwsd-local-research"});
  box.createEl("h4",{text:"Références dans : "+related.row.label});
  He(box,"Fermer les références","x",()=>{session.relatedSequence++;session.related=null;jwsdSearchRender(view)});
  box.createEl("p",{cls:"jwsd-inline-search-status",text:related.status==="loading"?"Lecture des liens de la source…":related.status==="ok"?related.rows.length+" lien(s) relevé(s) dans le document":"Liens non disponibles. Consulte la source officielle."});
  for(const row of related.rows){
    const item=box.createDiv({cls:"jwsd-inline-search-actions"});
    He(item,row.label,"book-open-text",()=>view.focusReference(row.url,row.label));
    He(item,"Conserver","bookmark-plus",()=>void jwsdSaveSearchResult(view,row));
  }
}
async function jwsdRequestPage(view,url){
  const state=jwsdResearchState(view),existing=state.pending.get(url);
  if(existing)return existing;
  // Limit concurrent official requests; a new query must not flood WOL.
  if(state.pending.size>=3)return {status:"busy",rows:[],next:null};
  const pending=jwsdFetchSearch(url,args=>Y.requestUrl(args));
  state.pending.set(url,pending);
  try{return await pending}finally{state.pending.delete(url)}
}
"""
def patch_search_roadmap(bundle: bytes) -> bytes:
    s=bundle.decode()
    def once(old,new):
        nonlocal s
        assert s.count(old)==1, 'Search roadmap anchor missing: '+old[:130]
        s=s.replace(old,new,1)
    # Alpha 26: Unicode normalization; keep official order as default.
    once('const text=Ua(query).trim().slice(0,250);','const text=jwsdNormalizeQuery(query).slice(0,250);scope=jwsdSafeScope(scope);')
    once('if(scope!=="all"&&!direct)url=Vw(text,{scope,match});','if(scope!=="all"&&!direct)url=jwsdScopeUrl(text,scope,match);')
    once('guide:"Guide (filtre Index)"','guide:"Guide (dans les résultats Index)"')
    # Alpha 27–29: local search, source groups, history and related references.
    once('heading.createEl("h3",{text:"Résultats WOL"});','heading.createEl("h3",{text:"Résultats WOL"});jwsdAddResearchTools(view,panel);jwsdRenderRelated(view,panel);')
    once('const sequence=++session.sequence,previous=session.current;','jwsdSnapshotSearch(view);const sequence=++session.sequence,previous=session.current;session.visible=explicitUrl?(session.visible||30)+30:30;')
    once('session.current={...intent,base:intent.url,url,...result,rows,failedPage:append&&result.status!=="ok"?url:null};','session.current={...intent,base:intent.url,url,...result,rows,failedPage:append&&result.status!=="ok"?url:null};jwsdSnapshotSearch(view);')
    once('for(const row of current.rows){','const order=actions.createEl("select",{attr:{"aria-label":"Ordre des résultats"}});for(const [value,title] of [["official","Ordre WOL"],["relevance","Correspondances proches"]])order.createEl("option",{text:title,attr:{value}});order.value=session.order||"official";order.addEventListener("change",()=>{session.order=order.value;jwsdSearchRender(view)});const scoped=current.scope==="guide"?current.rows.filter(row=>/guide de recherche|\\brsg\\d*\\b/i.test(row.source)):current.rows;const ordered=session.order==="relevance"?jwsdRankRows(scoped,current.query):scoped;if(current.scope==="guide")panel.createEl("p",{cls:"jwsd-inline-search-status",text:"Guide : "+scoped.length+" résultat(s) identifié(s) parmi "+current.rows.length+" résultats Index chargés. Consulte les pages suivantes pour approfondir."});for(const row of ordered.slice(0,session.visible||30)){')
    once('He(buttons,"Source","external-link",','He(buttons,"Références","list-tree",()=>void jwsdExploreDocument(view,row));He(buttons,"Source","external-link",')
    once('if(current.next&&intent?.url===current.base)He(panel,','if(ordered.length>(session.visible||30))He(panel,"Afficher plus de résultats","chevron-down",()=>{session.visible=(session.visible||30)+30;jwsdSearchRender(view)});else if(current.next&&intent?.url===current.base)He(panel,')
    once('const same=previous?.base===intent.url;','const same=previous?.base===intent.url&&previous?.scope===intent.scope;')
    once('if(session.current?.url===url&&session.current.status==="loading")return;','if(session.current?.url===url&&session.current.scope===intent.scope&&session.current.status==="loading")return;')
    once('if(intent?.url!==current.base)','if(intent?.url!==current.base||intent?.scope!==current.scope)')
    once('else if(current.next&&intent?.url===current.base)','else if(current.next&&intent?.url===current.base&&intent?.scope===current.scope)')
    # Alpha 30: bounded concurrent requests, stable layout, queued writes.
    once('current.status==="network"?"Connexion à WOL indisponible.":','current.status==="network"?"Connexion à WOL indisponible.":current.status==="busy"?"Plusieurs recherches sont en cours. Réessaie dans un instant.":')
    once('text:current.rows.length+" affiché(s)"','text:current.rows.length+" chargé(s)"')
    once('async onClose(){jwsdSearchSession(this).sequence++;','async onClose(){const jwsdSession=jwsdSearchSession(this);jwsdSession.sequence++;jwsdSession.localSequence=(jwsdSession.localSequence||0)+1;jwsdSession.relatedSequence=(jwsdSession.relatedSequence||0)+1;')
    once('const result=await jwsdFetchSearch(url,args=>Y.requestUrl(args));','const result=await jwsdRequestPage(view,url);')
    once('const session=jwsdSearchSession(view);\n  if(session.saving.has(row.url))return;','const session=jwsdSearchSession(view);\n  if(session.saving.has(row.url))return;')
    once('session.saving.add(row.url);\n  try{','session.saving.add(row.url);\n  const state=jwsdResearchState(view),prior=state.write;let release;state.write=new Promise(resolve=>release=resolve);await prior.catch(()=>{});\n  try{')
    once('finally{session.saving.delete(row.url);jwsdSearchRender(view)}','finally{release();session.saving.delete(row.url);jwsdSearchRender(view)}')
    return (s+'\n'+SEARCH_ROADMAP+'\n').encode()

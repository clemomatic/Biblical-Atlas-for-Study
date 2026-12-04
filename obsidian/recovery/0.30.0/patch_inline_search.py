"""Alpha 25: native inline WOL results, explicit fallback, and source-preserving collection."""
SEARCH_HELPER = r"""const jwsdSearchSessions=new WeakMap();
function jwsdSearchSession(view){
  let state=jwsdSearchSessions.get(view);
  if(!state){state={sequence:0,current:null,cache:new Map(),saving:new Set(),failedSaves:new Set()};jwsdSearchSessions.set(view,state)}
  return state;
}
function jwsdSearchIntent(query,scope,match){
  const text=Ua(query).trim().slice(0,250);
  if(!text)return null;
  const direct=la(text),verse=Va(text),citation=cp(text).some(x=>x.from===0&&x.to===text.length);
  let url=direct||(verse||citation?Yi(text):Vw(text,{scope,match}));
  if(scope!=="all"&&!direct)url=Vw(text,{scope,match});
  const path=new URL(url).pathname;
  return {query:text,url,scope,match,kind:/^\/fr\/wol\/(?:s|l)\//.test(path)?"search":"reference"};
}
function jwsdResultUrl(value,base,kind="document"){
  try{
    const u=new URL(value,base);
    if(u.protocol!=="https:"||u.hostname!=="wol.jw.org"||u.port||u.username||u.password)return null;
    if(kind==="search"){
      const b=new URL(base);
      if(u.pathname!==b.pathname||!/^\/fr\/wol\/(?:s|l)\/r30\/lp-f$/.test(u.pathname))return null;
      const params=x=>JSON.stringify([...x.searchParams.entries()].filter(([k])=>k!=="pg").map(([k,v])=>JSON.stringify([k,v])).sort());
      if(params(u)!==params(b)||!/^\d{1,5}$/.test(u.searchParams.get("pg")||"1"))return null;
      u.hash="";return u.href;
    }
    if(!/^\/fr\/wol\/(?:d\/r30\/lp-f\/\d+|b\/r30\/lp-f\/[a-z0-9-]+\/\d+\/\d+|(?:pc|bc)\/r30\/lp-f\/\d+\/\d+\/\d+)\/?$/.test(u.pathname))return null;
    return u.href;
  }catch{return null}
}
function jwsdParseSearch(html,base){
  const doc=new DOMParser().parseFromString(html,"text/html");
  const clean=(value,max=600)=>String(value||"").replace(/\s+/g," ").trim().slice(0,max);
  const title=clean(doc.title);
  if(/captcha|access denied|just a moment|accès refusé|vérification de sécurité/i.test(title))return {status:"unavailable",rows:[],next:null};
  const roots="#searchResults,.searchResults,.search-results,#results,.resultList,#lookupResults,[data-search-results],.search-result-list,.searchResultList";
  const entry=".searchResult,.search-result,.result,.result-item,.resultItem,[data-result],li.result,article.result";
  const root=doc.querySelector(roots);
  // No generic page-wide scraping: navigation, related articles and recommendations are not results.
  let entries=Array.from((root||doc).querySelectorAll(entry));
  if(!root&&!/recherch|search|consultation/i.test(title))entries=[];
  if(root&&!entries.length)entries=Array.from(root.querySelectorAll("li,article"));
  const rows=[],seen=new Set();
  for(const node of entries){
    const anchors=[...node.querySelectorAll("h1 a[href],h2 a[href],h3 a[href],h4 a[href],a.resultTitle[href],a.result-title[href],a.title[href]"),...node.querySelectorAll("a[href]")];
    const anchor=anchors.find(a=>jwsdResultUrl(a.getAttribute("href"),base)&&clean(a.textContent,240));
    if(!anchor)continue;
    const url=jwsdResultUrl(anchor.getAttribute("href"),base),label=clean(anchor.textContent,240);
    if(seen.has(url))continue;
    seen.add(url);
    const source=clean(node.querySelector(".pubRef,.publication,.source,.resultMeta,.resultSource,.publicationName,small")?.textContent,200);
    const excerpt=clean(node.querySelector(".snippet,.excerpt,.resultSnippet,.result-snippet,.resultText,.result-text,.searchSnippet,.bodyTxt,p")?.textContent,420);
    rows.push({url,label,source,excerpt:excerpt===label?"":excerpt});
  }
  const current=Number(new URL(base).searchParams.get("pg")||1);
  const nextLinks=Array.from(doc.querySelectorAll('a[rel="next"],.pagination a[href],.paging a[href],#pagination a[href],a[href*="pg="]')).map(a=>jwsdResultUrl(a.getAttribute("href"),base,"search")).filter(Boolean);
  const next=nextLinks.filter(u=>Number(new URL(u).searchParams.get("pg"))===current+1)[0]||null;
  if(rows.length)return {status:"ok",rows,next};
  const empty=doc.querySelector(".noResults,.no-results,#noResults,[data-no-results]");
  const explicit=empty&&/aucun|pas de résultat|no results/i.test(clean(empty.textContent));
  return {status:explicit?"empty":"unrecognized",rows:[],next:null};
}
async function jwsdFetchSearch(url,request,timeout=10000){
  let timer;
  try{
    const response=await Promise.race([request({url,throw:false}),new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error("timeout")),timeout)})]);
    if(response.status!==200)return {status:"http",code:response.status,rows:[],next:null};
    if(typeof response.text!=="string"||response.text.length>4000000)return {status:"unrecognized",rows:[],next:null};
    return jwsdParseSearch(response.text,url);
  }catch(error){return {status:error?.message==="timeout"?"timeout":"network",rows:[],next:null}}
  finally{clearTimeout(timer)}
}
function jwsdSearchRender(view){
  if(view.tab==="wol"&&view.scroller?.isConnected){const scroll=view.scroller.scrollTop;view.render();view.scroller.scrollTop=scroll}
}
async function jwsdRunSearch(view,explicitUrl=null){
  const intent=jwsdSearchIntent(view.query,view.searchScope,view.searchMatch);
  if(!intent){new Y.Notice("Saisis un sujet ou une référence à rechercher.");return}
  if(intent.kind==="reference"&&!explicitUrl){const session=jwsdSearchSession(view);session.sequence++;if(session.current?.status==="loading")session.current=null;view.focusReference(intent.url,intent.query);return}
  const session=jwsdSearchSession(view),url=explicitUrl||intent.url;
  if(explicitUrl&&!jwsdResultUrl(explicitUrl,intent.url,"search"))return;
  if(session.current?.url===url&&session.current.status==="loading")return;
  const sequence=++session.sequence,previous=session.current;
  const same=previous?.base===intent.url;
  const append=!!explicitUrl&&same;
  const retained=append?previous.rows:[];
  view.updateArchive(IR(view.archive,{query:intent.query,scope:intent.scope,match:intent.match,url:intent.url,planId:view.researchDesk.activeId}),false);
  session.current={...intent,base:intent.url,url,status:"loading",rows:retained,next:null};
  jwsdSearchRender(view);
  let value=session.cache.get(url);
  if(!value||Date.now()-value.at>120000){
    const result=await jwsdFetchSearch(url,args=>Y.requestUrl(args));
    value={at:Date.now(),result};
    if(["ok","empty"].includes(result.status)){session.cache.set(url,value);if(session.cache.size>24)session.cache.delete(session.cache.keys().next().value)}
  }
  if(sequence!==session.sequence)return;
  const result=value.result,rows=[...retained],seen=new Set(rows.map(r=>r.url));
  for(const row of result.rows)if(!seen.has(row.url)){rows.push(row);seen.add(row.url)}
  session.current={...intent,base:intent.url,url,...result,rows,failedPage:append&&result.status!=="ok"?url:null};
  jwsdSearchRender(view);
}
async function jwsdSaveSearchResult(view,row){
  const session=jwsdSearchSession(view);
  if(session.saving.has(row.url))return;
  session.saving.add(row.url);
  try{
    const collection=view.host.getResearchCollection();
    const planId=view.researchDesk.activeId||null;
    const existing=collection.captures.some(c=>c.url===row.url&&(c.planId||null)===planId);
    if(existing&&!session.failedSaves.has(row.url)){new Y.Notice("Cette source est déjà conservée.");return}
    const next=existing?collection:RA(collection,{label:row.label,url:row.url,excerpt:row.excerpt||"",comment:row.source?"Source : "+row.source+" (aperçu WOL)":"",planId});
    if(!existing&&next===collection){new Y.Notice("Impossible de conserver cette source : vérifie la capacité de la collecte.");return}
    await view.host.saveResearchCollection(next);
    session.failedSaves.delete(row.url);
    new Y.Notice("Source conservée dans Mes idées et références.");
  }catch(error){session.failedSaves.add(row.url);console.error("JWSD conservation",error);new Y.Notice("Enregistrement non confirmé. Vérifie ta collecte avant de réessayer.")}
  finally{session.saving.delete(row.url);jwsdSearchRender(view)}
}
function jwsdRenderSearchResults(view,root){
  const session=jwsdSearchSession(view),current=session.current;
  const intent=jwsdSearchIntent(view.query,view.searchScope,view.searchMatch);
  const panel=root.createDiv({cls:"jwsd-inline-search"});
  const heading=panel.createDiv({cls:"jwsd-inline-search-heading"});
  heading.createEl("h3",{text:"Résultats WOL"});
  if(!current){panel.createEl("p",{cls:"jwsd-inline-search-status",text:"Saisis un sujet ou une référence. Les résultats s’afficheront ici lorsque WOL les fournit."});return}
  heading.createSpan({cls:"jwsd-inline-search-count",text:current.rows.length+" affiché(s)"});
  panel.createEl("p",{cls:"jwsd-inline-search-query",text:current.query+" · "+({all:"Publications",index:"Index",guide:"Guide (filtre Index)",perspicace:"Perspicace"}[current.scope]||current.scope)});
  if(intent?.url!==current.base)panel.createEl("p",{cls:"jwsd-inline-search-status",text:"Recherche précédente. Lance la recherche pour appliquer le nouveau terme ou filtre."});
  const status=panel.createEl("p",{cls:"jwsd-inline-search-status",attr:{role:"status"}});
  status.textContent=current.status==="loading"?"Recherche en cours…":current.status==="empty"?"Aucun résultat signalé par WOL.":current.status==="ok"?"Résultats dans l’ordre de WOL.":current.status==="http"?"WOL a répondu HTTP "+current.code+". Ouvre la page officielle.":current.status==="timeout"?"Le délai de réponse est dépassé.":current.status==="network"?"Connexion à WOL indisponible.":"La réponse WOL n’a pas pu être interprétée. Elle ne signifie pas qu’il n’y a aucun résultat.";
  const actions=panel.createDiv({cls:"jwsd-inline-search-actions"});
  He(actions,"Page officielle","external-link",()=>void view.host.openWolSearchTab(current.url));
  if(!["loading","ok","empty"].includes(current.status))He(actions,"Réessayer","refresh-cw",()=>void jwsdRunSearch(view,intent?.url===current.base?current.failedPage||null:null));
  const saved=view.host.getResearchCollection().captures;
  for(const row of current.rows){
    const card=panel.createEl("article",{cls:"jwsd-inline-search-result"});
    const title=card.createEl("button",{cls:"jwsd-inline-search-title",text:row.label,attr:{type:"button"}});
    title.addEventListener("click",()=>view.focusReference(row.url,row.label));
    if(row.source)card.createEl("p",{cls:"jwsd-inline-search-source",text:row.source});
    if(row.excerpt)card.createEl("p",{cls:"jwsd-inline-search-excerpt",text:row.excerpt});
    const buttons=card.createDiv({cls:"jwsd-inline-search-actions"});
    He(buttons,"Lire","book-open-text",()=>view.focusReference(row.url,row.label));
    const kept=!session.failedSaves.has(row.url)&&saved.some(c=>c.url===row.url&&(c.planId||null)===(view.researchDesk.activeId||null));
    const keep=He(buttons,kept?"Conservé":"Conserver","bookmark-plus",()=>void jwsdSaveSearchResult(view,row));keep.disabled=kept||session.saving.has(row.url);
    He(buttons,"Ajouter à ma note","file-plus",()=>view.insertMarkdownLink(row.label+(row.source?" — "+row.source:""),row.url));
    He(buttons,"Source","external-link",()=>void view.host.openWolArticleTab({label:row.label,url:row.url,kind:"document",origin:"pinned"}));
  }
  if(current.next&&intent?.url===current.base)He(panel,"Afficher la page suivante","chevron-down",()=>void jwsdRunSearch(view,current.next),true);
}
"""
def patch_inline_search(bundle: bytes) -> bytes:
    s=bundle.decode()
    def once(old,new):
        nonlocal s
        assert s.count(old)==1, 'Search anchor missing or ambiguous: '+old[:130]
        s=s.replace(old,new,1)
    old='openSearch(){if(!this.query.trim()){new Y.Notice("Saisis un sujet ou une référence à rechercher.");return}const e=this.officialSearchUrl();this.updateArchive(IR(this.archive,{query:this.query,scope:this.searchScope,match:this.searchMatch,url:e,planId:this.researchDesk.activeId}),!1),this.host.openWolSearchTab(e)}'
    once(old,'openSearch(){if(!this.host._uxNoteTargetPath)this.host._uxRememberNote?.();void jwsdRunSearch(this)}')
    once('if(this.query=a,Va(a)||la(a)||cp(a).some(i=>i.from===0&&i.to===a.length)||/^(?:w\\d{2}|g\\d{2}|mwb\\d{2}|it-\\d)/i.test(a)){this.focusReference(a);return}this.setTab("wol"),this.openSearch()',
         'this.query=a,this.setTab("wol"),this.openSearch()')
    once('const v=this.scroller.createEl("details",{cls:"biblelab-wol-extras"})',
         'jwsdRenderSearchResults(this,this.scroller);const v=this.scroller.createEl("details",{cls:"biblelab-wol-extras"})')
    once('Les résultats et les articles s’ouvrent directement dans la visionneuse web d’Obsidian. Utilise les liens, le retour arrière et le mode lecture de WOL, tout en gardant tes notes à côté.',
         'Les résultats sont affichés dans le panneau lorsque la réponse WOL est reconnue. La page officielle reste accessible dans la visionneuse ou le navigateur.')
    once('renderRefs(){this.scroller.addClass("biblelab-reading-simple");',
         'renderRefs(){this.scroller.addClass("biblelab-reading-simple");if(jwsdSearchSession(this).current){const row=this.scroller.createDiv({cls:"jwsd-inline-search-return"});He(row,"Revenir aux résultats","arrow-left",()=>this.setTab("wol"))}')
    once('async onClose(){this.liveViewOpen=!1,this.sequence++,this.vaultSearchSequence++,',
         'async onClose(){jwsdSearchSession(this).sequence++;this.liveViewOpen=!1,this.sequence++,this.vaultSearchSequence++,')
    # A generic E0 fallback is not evidence that a typed topic is a reference.
    once('const url=la(W)||this.referenceUrl(W);if(!url){new Y.Notice("Cette référence n’a pas été reconnue. Essaie une recherche WOL.");return}this.focusReference(url,W)',
         'const intent=jwsdSearchIntent(W,this.searchScope,this.searchMatch);if(!intent||intent.kind!=="reference"){new Y.Notice("Cette référence n’a pas été reconnue comme passage ou document direct. Lance la recherche.");return}this.focusReference(intent.url,W)')
    return (s+'\n'+SEARCH_HELPER+'\n').encode()

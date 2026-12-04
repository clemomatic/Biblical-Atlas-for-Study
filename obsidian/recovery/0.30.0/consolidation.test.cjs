/* Alpha 54 regression: load the actual packaged Atlas, not only helper snippets.
   Obsidian APIs are simulated, and network is blocked. */
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {chromium}=require(process.env.JWSD_PLAYWRIGHT);
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined,headless:true,args:['--no-sandbox']});
 try{
 const page=await browser.newPage({viewport:{width:1200,height:850}});
 await page.route('**/*',route=>route.abort());
 const errors=[];page.on('pageerror',err=>errors.push(String(err)));
 await page.setContent('<html><body class="theme-light"><div class="atlas-obsidian-surface" style="height:820px;width:1180px"></div></body></html>');
 await page.addScriptTag({content:'const storage=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>storage.get(k)??null,setItem:(k,v)=>storage.set(k,String(v)),removeItem:k=>storage.delete(k)}});window.module={exports:{}};class Dummy{};const decoration={mark:()=>({range:()=>{}}),widget:()=>({range:()=>{}}),none:[],set:()=>[]};const dummyObs=new Proxy({Platform:{isMobile:false,isDesktop:true},debounce:fn=>fn,addIcon:()=>{},setIcon:()=>{}},{get:(t,k)=>t[k]??Dummy});window.require=k=>k==="obsidian"?dummyObs:{ViewPlugin:{fromClass:()=>({})},Decoration:decoration};'});
 const bundle=fs.readFileSync(process.argv[2],'utf8');
 await page.addScriptTag({content:bundle+'\nwindow.api={LE,F8,z4,ru,nh:nf,React:$,CN,jwsdStudyGraph,Qt,jwsdRecordFor,uM,jwsdDisplayEvents,jwsdDisplayAlternates,jwsdCatalogFor,jwsdInsertDiscoveryText,jwsdStudyRead,jwsdStudyProgress};'});
 const stats=await page.evaluate(()=>{
   const {LE,jwsdRecordFor,jwsdDisplayEvents,jwsdDisplayAlternates,jwsdCatalogFor,jwsdStudyGraph}=api;
   const atlas=LE([]),people=atlas.dataset.people,events=atlas.dataset.events;
   const david=people.find(p=>p.name==="David");
   const matches=people.filter(p=>jwsdRecordFor(p,p)).length;
   const d=jwsdRecordFor(david,david);
   const displayed=jwsdDisplayEvents(events,null);
   const alternative=jwsdDisplayEvents(events,"event-wcg-onction-saul-1117");
   const pairs=[["samuel-onction-saul","event-wcg-onction-saul-1117"],["alliance-davidique","bm-alliance-david-1070"]];
   const groups=pairs.map(([a,b])=>{
     const x=events.find(e=>e.id===a),y=events.find(e=>e.id===b);
     return {ids:[a,b],exists:!!x&&!!y,visible:displayed.filter(e=>[a,b].includes(e.id)).map(e=>e.id),alternates:jwsdDisplayAlternates(x,events).map(e=>e.id),distinct:jwsdDisplayEvents([x,{...y,startPos:y.startPos+1,startYear:y.startYear+1}],null).length,personal:jwsdDisplayEvents([x,{...y,personalization:{path:"Test"}}],null).length};
   });
   const base={path:"Research.md",title:"Research",kind:"research",keys:["person:"+david.id],warnings:[],references:[]};
   const host={};let builds=0;
   const build=n=>{builds++;return LE(n)};
   const first=jwsdCatalogFor(host,[base],build);
   const second=jwsdCatalogFor(host,[{...base,sections:{applications:"New prose"}}],build);
   const event={path:"My-event.md",title:"My event",kind:"event",uid:"test-event",startYear:-100,endYear:-90,keys:["event:vault-test-event"],references:[],warnings:[]};
   const third=jwsdCatalogFor(host,[base,event],build);
   const fourth=jwsdCatalogFor(host,[base,{...event,startYear:-101}],build);
   const fifth=jwsdCatalogFor(host,[base,{...event,startYear:-101,sections:{conclusions:"More prose"}}],build);
   const sixth=jwsdCatalogFor(host,[base],build);
   const projection={reused:first===second,created:third.dataset.events.some(e=>e.id==="vault-test-event"),changed:fourth.dataset.events.find(e=>e.id==="vault-test-event")?.startYear,prose:fourth===fifth,deleted:!sixth.dataset.events.some(e=>e.id==="vault-test-event"),builds};
   const editor={text:"## Mes recherches et observations\nUne observation.\n\n## Mes références et sources examinées\n\n## Mes applications\n",lineCount(){return this.text.split("\n").length},getLine(i){return this.text.split("\n")[i]},replaceRange(value,from,to){if(JSON.stringify(from)!==JSON.stringify(to))throw Error("replacement");const offset=this.text.split("\n").slice(0,from.line).reduce((a,b)=>a+b.length+1,0)+from.ch;this.text=this.text.slice(0,offset)+value+this.text.slice(offset)}};
   const link="[1 Samuel 24:6](https://wol.jw.org/fr/wol/d/r30/lp-f/123)",inserted=api.jwsdInsertDiscoveryText(editor,link,"references"),parsed=api.jwsdStudyRead(editor.text),legacy=api.jwsdStudyRead("## Mes applications\n"+link+"\n<!--\nCommentaire non personnel\n-->");
   const placement={inserted,refs:parsed.references,applications:parsed.applications,legacy:legacy.applications};
   const keys=[...atlas.catalog.keys()].slice(0,40);
   const notes=Array.from({length:5000},(_,i)=>({path:"Synthetic/"+i+".md",title:"Note "+i,keys,kind:"research",warnings:[]}));
   const times=[];let graph;
   for(let i=0;i<3;i++){const t=performance.now();graph=jwsdStudyGraph(notes,atlas.catalog,()=>null);times.push(performance.now()-t)}
   const edgeStart=performance.now(),relations=graph.edges.get(keys[0]),edgeTime=performance.now()-edgeStart;
   return {david:{id:david.id,record:d?.id,start:d?.startLabel,end:d?.endLabel},matches,people:people.length,groups,alternate:alternative.some(e=>e.id==="event-wcg-onction-saul-1117")&&!alternative.some(e=>e.id==="samuel-onction-saul"),projection,placement,times,edgeTime,edgeCount:relations.size,paths:relations.get(keys[1])?.size};
 });
 console.log('Full Atlas preliminary audit: '+JSON.stringify(stats));
 assert.equal(stats.david.record,'atlas-0189');
 assert.equal(stats.matches,78);assert.equal(stats.people,167);
 for(const group of stats.groups){assert.ok(group.exists);assert.equal(group.visible.length,1);assert.equal(group.alternates.length,1);assert.equal(group.distinct,2);assert.equal(group.personal,2)}
 assert.ok(stats.alternate);assert.deepEqual(stats.projection,{reused:true,created:true,changed:-101,prose:true,deleted:true,builds:4});
 assert.ok(stats.placement.inserted);assert.match(stats.placement.refs,/1 Samuel 24:6/);assert.equal(stats.placement.applications,'');assert.equal(stats.placement.legacy,'');
 assert.equal(stats.edgeCount,39);assert.equal(stats.paths,5000);
 const rendered=await page.evaluate(css=>{
   const {LE,F8,z4,nh,React,CN,jwsdStudyGraph,Qt}=api;
   const atlas=LE([]),notes=[],state={atlas,notes,studyGraph:jwsdStudyGraph(notes,atlas.catalog,()=>null),settings:{allowOnlineMaps:false}};
   const log=()=>{};const host={subscribe:()=>()=>{},getSnapshot:()=>state,maps:{subscribe:()=>()=>{},getSnapshot:()=>window.mapSnap??=({revision:0,areas:[],downloading:false}),createLayer:()=>Qt.layerGroup([])},openEntity:log,openNote:log,openEntityNote:log,newResearch:log,linkNote:log,newInvestigation:log,openBibleLab:log,_uxInsertAtlasSelection:log,_uxInsertDiscovery:log,setMapViewport:log,linkForSelection:()=>'',renderMarkdown:({text})=>React.createElement('div',null,text),mapActions:{},jwsdReviews:{}};
   const h=document.querySelector('.atlas-obsidian-surface');h.dataset.jwsdAtlasUx='';h.dataset.jwsdTheme='light';const sh=h.attachShadow({mode:'open'});const style=document.createElement('style');style.textContent=CN()+css;sh.append(style);const root=document.createElement('div');root.className='atlas-obsidian-mount';sh.append(root);
   const david=[...atlas.catalog.values()].find(x=>x.type==='person'&&x.title==='David');const initial=z4(david.key);initial.visiblePeriod={startYear:-1120,endYear:-1020};nh.createRoot(root).render(React.createElement(F8,{host,initialState:initial,onNavigate:log}));
   return david.key;
 },JSON.parse(bundle.match(/const ATLAS_STYLE = (".*");\n/)[1]));
 assert.ok(rendered.startsWith('person:'));
 await page.locator('.jwsd-study-dossier').waitFor();
 const dossier=await page.locator('.jwsd-study-dossier').innerText();
 assert.match(dossier,/1107 av\. n\. è\./);
 assert.match(dossier,/1037 av\. n\. è\./);
 assert.match(dossier,/Justification enregistrée/);
 assert.doesNotMatch(dossier,/Aucune datation de vie/);
 await page.setViewportSize({width:390,height:844});
 await page.evaluate(()=>document.querySelector('.atlas-obsidian-surface').style.cssText='height:820px;width:374px');
 await page.waitForTimeout(300);
 if(!await page.locator('.jwsd-study-dossier').isVisible())await page.getByText('Fiche',{exact:true}).click();
 await page.locator('.jwsd-study-dossier').waitFor();
 assert.match(await page.locator('.jwsd-study-dossier').innerText(),/1107 av\. n\. è\./);
 assert.deepEqual(errors,[]);
 console.log('Full Atlas audit: '+JSON.stringify(stats)+'; real David dossier rendered on desktop and narrow pane.');
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});

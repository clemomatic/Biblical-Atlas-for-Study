/* Alpha 62: execute the shipped sidebar and workspace logic with simulated Obsidian APIs. */
const assert=require("node:assert/strict");
const {execFileSync}=require("node:child_process");
const {chromium}=require(process.env.JWSD_PLAYWRIGHT);
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined,headless:true,args:["--no-sandbox"]});
 try{
  const bundle=execFileSync("unzip",["-p",process.argv[2],"atlas-biblique/main.js"],{encoding:"utf8",maxBuffer:24*1024*1024});
  const css=execFileSync("unzip",["-p",process.argv[2],"atlas-biblique/styles.css"],{encoding:"utf8",maxBuffer:24*1024*1024});
  const page=await browser.newPage({viewport:{width:1280,height:900}}),errors=[];
  page.on("pageerror",error=>errors.push(String(error)));await page.route("**/*",route=>route.abort());
  await page.setContent('<html><body class="theme-light" style="--background-primary:#fff;--background-secondary:#f5f6f7;--text-normal:#23272b;--text-muted:#626b76;--background-modifier-border:#d3d9df;--interactive-accent:#285983;--text-on-accent:#fff"><div id="desk" style="width:430px;height:850px;overflow:auto"></div></body></html>');
  await page.addStyleTag({content:css});
  await page.evaluate(()=>{
    class Dummy{}
    class TFile{constructor(path){this.path=path;this.basename=path.split("/").pop().replace(/\.md$/,"");this.extension="md"}}
    class MarkdownView{constructor(file,editor){this.file=file;this.editor=editor}getMode(){return "source"}}
    const decoration={mark:()=>({range:()=>{}}),widget:()=>({range:()=>{}}),none:[],set:()=>[]};
    const dummyObs=new Proxy({TFile,MarkdownView,Platform:{isMobile:false,isDesktop:true},debounce:fn=>fn,addIcon:()=>{},setIcon:()=>{},Notice:class{constructor(message){window.notice=message}}},{get:(t,k)=>t[k]??Dummy});
    window.TFile=TFile;window.MarkdownView=MarkdownView;window.module={exports:{}};window.require=k=>k==="obsidian"?dummyObs:{ViewPlugin:{fromClass:()=>({})},Decoration:decoration};
    for(const name of ["createEl","createDiv","createSpan","empty","addClass","removeClass","setText"]){
      HTMLElement.prototype[name]=function(a,b){
        if(name==="empty"){this.replaceChildren();return}
        if(name==="addClass"){this.classList.add(...arguments);return}
        if(name==="removeClass"){this.classList.remove(...arguments);return}
        if(name==="setText"){this.textContent=a;return}
        const node=document.createElement(name==="createEl"?a:name==="createDiv"?"div":"span"),opts=(name==="createEl"?b:a)||{};
        if(opts.cls)node.className=opts.cls;if(opts.text!==undefined)node.textContent=opts.text;for(const [k,v] of Object.entries(opts.attr||{}))node.setAttribute(k,String(v));this.append(node);return node;
      };
    }
  });
  await page.addScriptTag({content:bundle+'\nwindow.api62={LE,ln,EN,He,jwsdStudyGraph,jwsdDeskStore,jwsdDeskState,jwsdDeskRelocate,jwsdDeskFind,jwsdDeskConnections,jwsdDeskQuickInsert,jwsdDeskHome,jwsdStudyRead,jwsdDeskActive,jwsdAtlasStudyContext,F8,z4,React:$,nh:nf,CN,Qt};'});
  const model=await page.evaluate(async()=>{
    const api=api62,{LE,jwsdStudyGraph,jwsdDeskStore,jwsdDeskRelocate,jwsdDeskFind,jwsdDeskConnections,jwsdDeskQuickInsert,jwsdStudyRead}=api;
    const atlas=LE([]),david=[...atlas.catalog.values()].find(x=>x.type==="person"&&x.title==="David"),place=[...atlas.catalog.values()].find(x=>x.type==="place"&&x.title==="Jérusalem");
    const note={path:"Études/David.md",title:"David et la patience",keys:[david.key,place.key],studyKeys:[david.key,place.key],kind:"research",warnings:[],references:[],sections:{questions:"Pourquoi David attend-il ?",recherches:"Observations",conclusions:"Respecter le moment choisi."}};
    const old={path:"Études/Ancienne.md",title:"Une ancienne étude",keys:[david.key],kind:"research",warnings:[],references:[],sections:{conclusions:"Une réflexion ancienne"}};
    const graph=jwsdStudyGraph([note,old],atlas.catalog,()=>null),state={atlas,notes:graph.notes,studyGraph:graph,settings:{allowOnlineMaps:false}};
    const files=new Map([note.path,old.path,"Autre.md"].map(p=>[p,new TFile(p)]));
    function editor(text){return {text,writes:0,lineCount(){return this.text.split("\n").length},getLine(i){return this.text.split("\n")[i]},replaceRange(value,from,to){if(JSON.stringify(from)!==JSON.stringify(to))throw Error("replacement");const offset=this.text.split("\n").slice(0,from.line).reduce((a,b)=>a+b.length+1,0)+from.ch;this.text=this.text.slice(0,offset)+value+this.text.slice(offset);this.writes++}}}
    const edit=editor("## Mes références et sources examinées\n\n## Mes applications\n"),other=editor("Ne pas modifier"),leaf={view:new MarkdownView(files.get(note.path),edit)},otherLeaf={view:new MarkdownView(files.get("Autre.md"),other)};
    const ws={getActiveFile:()=>files.get("Autre.md"),getLeavesOfType:type=>type==="markdown"?[leaf,otherLeaf]:[],activeLeaf:otherLeaf};
    let writes=0,opened=[],actions=[];
    const host=Object.create(api.EN.prototype);
    Object.assign(host,{app:{vault:{getAbstractFileByPath:p=>files.get(p),getMarkdownFiles:()=>[...files.values()]},workspace:ws},getSnapshot:()=>state,subscribe:()=>()=>{},enqueuePluginData:async()=>{writes++},storage:{open:async path=>opened.push(path)},openNote:path=>actions.push(["open",path]),newResearch:keys=>actions.push(["new",keys]),openEntity:key=>actions.push(["entity",key]),openStudyAtlas:async()=>actions.push(["atlas"]),openStudyDesk:async key=>actions.push(["desk",key]),openVisualLibrary:async()=>{},openTalkStudio:async()=>{},run:p=>p.catch(err=>{throw err}),jwsdChooseStudy:()=>actions.push(["choose"])});
    host.jwsdActivateStudy(files.get(note.path));const store=jwsdDeskStore(host);store.set({entity:david.key});
    await host.jwsdResumeStudy(note.path);
    const link="[Source](https://wol.jw.org/fr/wol/d/r30/lp-f/123)",inserted=jwsdDeskQuickInsert(host,link,"references");
    const found=jwsdDeskFind(state,"David"),connections=jwsdDeskConnections(state,david.key,note.path);
    const rel=jwsdDeskRelocate(store.get(),"Études","Archives"),del=jwsdDeskRelocate(rel,"Archives/David.md",null);
    const saved=JSON.parse(JSON.stringify(host.jwsdDeskContext)),restored=api.jwsdDeskState(saved);
    const home=document.getElementById("desk");home.className="biblelab-side";
    const view=Object.create(api.ln.prototype);
    Object.assign(view,{host,tab:"home",contentEl:home,tabs:home.createDiv({cls:"biblelab-tabs"}),scroller:home.createDiv({cls:"biblelab-scroller"}),tabScroll:new Map(),inboxItems:()=>[{label:"Source conservée",url:"https://wol.jw.org/fr/wol/d/r30/lp-f/123"}],renderResearchPlan:()=>{},renderTodayPanel:()=>{},loadLive:async()=>{},openSearch:()=>actions.push(["wol",view.query]),focusReference:(url,q)=>actions.push(["reference",url,q]),renderRefs:()=>view.scroller.createEl("p",{text:"Lecteur natif simulé"}),renderWol:()=>view.scroller.createEl("p",{text:"Résultats WOL simulés"}),renderCollection:()=>view.scroller.createEl("p",{text:"Collecte simulée"}),renderArchive:()=>view.scroller.createEl("p",{text:"Archives simulées"})});
    view.render();window.test62={view,host,store,files,leaf,otherLeaf,edit,other,actions,state,david,place};
    return {path:store.get().path,entity:store.get().entity,opened,writes,inserted,refs:jwsdStudyRead(edit.text).references,application:jwsdStudyRead(edit.text).applications,other:other.text,rel:rel.path,del:del.path,restored:restored.path,search:found.entities.some(r=>r.item.key===david.key),noteSearch:found.notes.some(r=>r.note.path===note.path),related:connections.items.some(r=>r.item.key===place.key),old:connections.notes.some(r=>r.note.path===old.path)};
  });
  assert.equal(model.path,"Études/David.md");assert.ok(model.entity);assert.equal(model.opened[0],model.path);assert.ok(model.writes>=1);
  assert.ok(model.inserted);assert.match(model.refs,/Source/);assert.equal(model.application,"");assert.equal(model.other,"Ne pas modifier");
  assert.equal(model.rel,"Archives/David.md");assert.equal(model.del,null);assert.equal(model.restored,model.path);assert.ok(model.search&&model.noteSearch&&model.related&&model.old);
  await page.getByText("Que veux-tu étudier ?",{exact:true}).waitFor();assert.equal(await page.locator(".biblelab-focus-nav button").count(),4);
  assert.equal(await page.locator(".jwsd-desk-context strong").innerText(),"David");
  await page.getByRole("searchbox",{name:"Recherche transversale"}).fill("David");
  await page.locator(".jwsd-desk-query button").click();
  assert.ok(await page.locator(".jwsd-desk-results .jwsd-desk-result").count()>0);
  await page.locator(".jwsd-desk-results .jwsd-desk-result").filter({hasText:"David et la patience"}).first().click();
  assert.equal(await page.evaluate(()=>test62.store.get().path),model.path);
  assert.ok(await page.locator(".jwsd-desk-graph-node").count()>0);
  await page.locator(".jwsd-desk-graph-node").first().click();
  assert.equal(await page.evaluate(()=>test62.store.get().path),model.path);
  await page.getByRole("searchbox",{name:"Recherche transversale"}).fill("Jean 3:16");
  await page.locator(".jwsd-desk-query button").click();
  await page.getByRole("button",{name:"Lire la référence",exact:true}).last().click();
  assert.equal(await page.evaluate(()=>test62.actions.at(-1)[0]),"reference");
  for(const width of [320,390,760]){
    await page.setViewportSize({width:Math.max(width,360),height:800});await page.evaluate(w=>document.querySelector("#desk").style.width=w+"px",width);
    const geometry=await page.locator(".jwsd-desk-home").evaluate(el=>({width:el.clientWidth,scroll:el.scrollWidth}));
    assert.ok(geometry.scroll<=geometry.width+2,JSON.stringify(geometry));
  }
  await page.evaluate(()=>{test62.host.jwsdActivateStudy(test62.files.get("Autre.md"))});
  assert.equal(await page.locator(".jwsd-desk-context strong").innerText(),"Autre");
  assert.equal(await page.locator(".jwsd-desk-card h3").first().innerText(),"Autre");
  await page.getByRole("button",{name:"Libérer",exact:true}).click();
  assert.equal(await page.locator(".jwsd-desk-context strong").innerText(),"Recherche libre");
  assert.equal(await page.evaluate(()=>api62.jwsdDeskQuickInsert(test62.host,"test","references")),false);
  assert.deepEqual(errors,[]);
  console.log("Alpha 62 desk: "+JSON.stringify(model)+"; native sidebar, four destinations, search, graph, safe capture, rename/delete, context switch, release and responsive geometry passed.");
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});

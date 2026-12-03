/* Real Chromium + React test of the exact native bridge from the packaged plugin.
   The Atlas content and Obsidian workspace are representative fixtures. */
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {chromium}=require(process.env.JWSD_PLAYWRIGHT);
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined,headless:true,args:['--no-sandbox']});
 try{
  const page=await browser.newPage({viewport:{width:1280,height:800}});
  const errors=[];page.on('pageerror',err=>errors.push(String(err)));
  await page.setContent('<style>body{margin:0;--background-primary:#faf9f6;--background-secondary:#efede8;--background-modifier-border:#dedbd5;--text-normal:#24303c;--text-muted:#586575;--text-accent:#28638e;--font-ui-small:13px}textarea{position:absolute;left:20px;top:80px;width:380px;height:400px}.theme-dark{--background-primary:#15191f;--background-secondary:#242a33;--text-normal:#eff2f7;--text-muted:#aab7c8}</style><textarea aria-label="Note en cours">Mon étude</textarea>');
  await page.addStyleTag({content:fs.readFileSync(__dirname+'/navigation.css','utf8')});
  const modules=path.dirname(path.dirname(require.resolve(process.env.JWSD_PLAYWRIGHT)));
  await page.addScriptTag({path:path.join(modules,'react/umd/react.production.min.js')});
  await page.addScriptTag({path:path.join(modules,'react-dom/umd/react-dom.production.min.js')});
  await page.addScriptTag({content:
    'const nf=ReactDOM,I={jsx:(tag,props)=>React.createElement(tag,props)};'+
    'function CN(){return ":host{display:block;width:100%;height:100%;container:atlas/size}.atlas-obsidian-mount{height:100%}"};'+
    'const yN=s=>({activeTab:s?.activeTab||"timeline",...(s?.placeId?{placeId:s.placeId}:{})}),ru=(catalog,key)=>catalog.get(key),z4=key=>({activeTab:"map",placeId:key.split(":")[1]});'+
    'const Ar="bible-lab-sidebar",Va=s=>/^Jean 3:16$/.test(s),la=s=>/^https:\\/\\/wol\\.jw\\.org\\//.test(s)?s:null;class ln{constructor(){this.tab="refs";this.query="";this.renderCount=0}setTab(t){this.tab=t;this.render()}render(){this.renderCount++}};class EN{async openAtlas(key){window.fullCalls++;window.fullKey=key}async openBibleLab(...args){window.readerCalls.push(args)} };window.readerCalls=[];window.module={exports:EN};window.require=()=>({Notice:class{constructor(m){window.notices.push(m)}},setIcon(el,name){el.textContent=name.slice(0,1)}});window.fullCalls=0;window.mounts=0;window.unmounts=0;window.notices=[];'+
    'function F8({host,initialState,navigation,onNavigate,studySearch}){const [state,setState]=React.useState(initialState);const [search,setSearch]=React.useState(null);React.useEffect(()=>{if(studySearch)setSearch(studySearch.query)},[studySearch]);React.useEffect(()=>{window.mounts++;return()=>window.unmounts++},[]);React.useEffect(()=>{if(navigation)setState(navigation.state)},[navigation]);React.useEffect(()=>onNavigate(state),[state]);return React.createElement("main",null,React.createElement("nav",{"aria-label":"Vue principale"},["Frise","Carte"].map((name,i)=>React.createElement("button",{key:name,"aria-pressed":String(state.activeTab===(i?"map":"timeline")),onClick:()=>setState({...state,activeTab:i?"map":"timeline"})},name))),React.createElement("button",{"aria-label":"Ouvrir la recherche globale"},"Recherche"),React.createElement("div",{"data-testid":"timeline-view"},React.createElement("button",{"aria-label":"À ce moment-là"},"Période")),React.createElement("div",{"data-testid":"map-view"},React.createElement("button",{"aria-controls":"atlas-map-layer-menu"},"Couches")),React.createElement("p",{id:"selection"},state.placeId||"aucune"),search!==null&&React.createElement("div",{role:"dialog","aria-modal":"true","aria-label":"Recherche globale",style:{position:"fixed",inset:0,background:"#fff"}},React.createElement("input",{value:search,onChange:e=>setSearch(e.target.value),"aria-label":"Terme Atlas"}),React.createElement("button",{onClick:()=>setSearch(null)},"Fermer la recherche")))};\n'+fs.readFileSync(process.argv[2],'utf8')});
  await page.addScriptTag({content:fs.readFileSync(__dirname+'/atlas-float.js','utf8')});
  await page.addScriptTag({content:fs.readFileSync(__dirname+'/navigation.js','utf8')});
  await page.evaluate(()=>{
    const p=new module.exports();window.plugin=p;p.ready=Promise.resolve();p._uxRoots=new Map();p.snapshot={atlas:{catalog:new Map([["place:jerusalem",{key:"place:jerusalem"}]])}};
    const leaf={view:{getState:()=>({activeTab:'timeline'})},setViewState:async state=>{window.tabState=state}};
    window.readView=new ln();p.app={workspace:{getLeavesOfType:type=>type===Ar?[{view:window.readView}]:[leaf]}};
  });
  const note=page.getByRole('textbox',{name:'Note en cours'});
  await note.focus();await note.press('End');
  await page.evaluate(()=>window.plugin.openStudyAtlas());
  const popup=page.getByRole('dialog',{name:'Atlas biblique — fenêtre d’étude'});
  await popup.waitFor();
  assert.equal(await popup.getAttribute('aria-modal'),'false');
  await note.fill('Mon étude — texte modifié pendant la consultation');
  assert.match(await note.inputValue(),/modifié/);
  assert.equal(await popup.count(),1);
  await page.evaluate(()=>window.plugin.openStudyAtlas());
  assert.equal(await popup.count(),1);
  const contextual=await page.evaluate(()=>{
    const titles=[],callbacks=[],menu={addItem(fn){const item={setTitle(t){titles.push(t);return this},setIcon(){return this},onClick(f){callbacks.push(f);return this}};fn(item)}};
    const file={path:'Mon étude.md',extension:'md'};
    window.plugin._uxNoteMenu(menu,{getSelection:()=> 'Jean 3:16'},{file});
    callbacks[0]();
    return titles;
  });
  assert.deepEqual(contextual,['JWSD · Lire la référence','JWSD · Préparer une recherche WOL','JWSD · Explorer dans l’Atlas']);
  await page.waitForFunction(()=>window.readerCalls.length===1);
  assert.deepEqual(await page.evaluate(()=>window.readerCalls[0]),['Jean 3:16','Jean 3:16',{path:'Mon étude.md',extension:'md'}]);
  await page.evaluate(()=>window.plugin._uxStudySelection('Jean 3:16',{path:'Mon étude.md'},true));
  assert.equal(await page.evaluate(()=>window.readView.query),'Jean 3:16');
  assert.equal(await page.evaluate(()=>window.readView.tab),'wol');
  await page.evaluate(()=>window.plugin._uxSearchAtlasSelection('Jérusalem'));
  const search=popup.getByRole('dialog',{name:'Recherche globale'});
  await search.waitFor();
  assert.equal(await search.getByRole('textbox',{name:'Terme Atlas'}).inputValue(),'Jérusalem');
  assert.equal(await popup.count(),1);
  const outer=await popup.boundingBox(),inner=await search.boundingBox();
  assert.ok(inner.x>=outer.x&&inner.y>=outer.y&&inner.x+inner.width<=outer.x+outer.width+1&&inner.y+inner.height<=outer.y+outer.height+1);
  await note.fill('Je peux écrire même pendant la recherche Atlas');
  await search.getByRole('button',{name:'Fermer la recherche'}).click();
  await search.waitFor({state:'detached'});
  await popup.locator('[data-jwsd-action="map"]').click();
  await page.waitForFunction(()=>window.plugin._uxFloat.getState().activeTab==='map');
  await page.evaluate(()=>window.plugin.openAtlas('place:jerusalem'));
  await popup.locator('#selection').getByText('jerusalem').waitFor();
  assert.equal(await page.evaluate(()=>window.fullCalls),0);
  const old=await popup.boundingBox();
  const drag=popup.getByRole('button',{name:'Déplacer l’Atlas avec les flèches ou par glisser-déposer'});
  await drag.focus();await page.keyboard.press('Shift+ArrowLeft');
  assert.ok((await popup.boundingBox()).x<old.x);
  const left=popup.getByRole('button',{name:'Redimensionner l’Atlas depuis le coin gauche'});
  const w=(await popup.boundingBox()).width;
  await left.focus();await page.keyboard.press('Shift+ArrowLeft');
  assert.ok((await popup.boundingBox()).width>w);
  const resizeStart=await popup.boundingBox(),corner=await left.boundingBox();
  await page.mouse.move(corner.x+corner.width/2,corner.y+corner.height/2);
  await page.mouse.down();await page.mouse.move(corner.x+corner.width/2-35,corner.y+corner.height/2-30,{steps:5});await page.mouse.up();
  const resized=await popup.boundingBox();assert.ok(resized.width>resizeStart.width&&resized.height<resizeStart.height);
  const before=await popup.boundingBox(),handle=await drag.boundingBox();
  await page.mouse.move(handle.x+handle.width/2,handle.y+handle.height/2);
  await page.mouse.down();await page.mouse.move(handle.x+handle.width/2-60,handle.y+handle.height/2+30,{steps:6});await page.mouse.up();
  const moved=await popup.boundingBox();assert.ok(moved.x<before.x&&moved.y>before.y);
  await popup.getByRole('button',{name:'Réduire l’Atlas'}).click();
  assert.ok((await popup.boundingBox()).height<=44);
  await note.fill('Je continue ma note');
  await popup.getByRole('button',{name:'Rétablir l’Atlas'}).click();
  await popup.locator('#selection').getByText('jerusalem').waitFor();
  assert.equal(await page.evaluate(()=>window.mounts),1);
  await page.evaluate(()=>document.body.classList.add('theme-dark'));
  assert.equal(await popup.evaluate(e=>getComputedStyle(e).backgroundColor),'rgb(21, 25, 31)');
  await page.setViewportSize({width:390,height:700});
  // setViewportSize can complete before the native browser resize event has fired.
  await page.waitForFunction(()=>{const r=document.querySelector('.jwsd-atlas-float').getBoundingClientRect();return r.x>=0&&r.right<=390&&r.y>=0&&r.bottom<=700});
  const narrow=await popup.boundingBox();
  assert.ok(narrow.x>=0&&narrow.x+narrow.width<=390&&narrow.y+narrow.height<=700,JSON.stringify(narrow));
  await popup.getByRole('button',{name:'Ouvrir en onglet'}).click();
  await popup.waitFor({state:'detached'});
  assert.equal(await page.evaluate(()=>window.tabState.state.placeId),'jerusalem');
  assert.equal(await page.evaluate(()=>window.unmounts),1);
  assert.equal(await note.inputValue(),'Je continue ma note');
  await page.evaluate(()=>window.plugin.openStudyAtlas());
  await popup.locator('#selection').getByText('jerusalem').waitFor();
  await page.evaluate(()=>window.plugin.onunload());
  await popup.waitFor({state:'detached'});
  assert.equal(await page.evaluate(()=>window.unmounts),2);
  assert.deepEqual(errors,[]);
  assert.deepEqual(await page.evaluate(()=>window.notices),[]);
  console.log('Atlas companion: note editing, singleton, native navigation, keyboard/pointer move and resize, minimize state, theme, narrow viewport, tab transfer, unmount and unload passed');
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});

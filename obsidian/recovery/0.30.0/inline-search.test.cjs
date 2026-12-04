/* Actual bundled search helper, Chromium DOM with representative WOL HTML and native sidebar adapter.
   No live WOL connection is claimed by this test. */
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {chromium}=require(process.env.JWSD_PLAYWRIGHT);
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined,headless:true,args:['--no-sandbox']});
 try{
  const page=await browser.newPage({viewport:{width:360,height:720}});
  const errors=[];page.on('pageerror',e=>errors.push(String(e)));
  await page.setContent('<style>body{margin:0;--font-interface:system-ui;--font-ui-small:12px;--background-primary:#faf9f6;--background-modifier-border:#dedbd5;--text-normal:#24303c;--text-muted:#586575;--text-accent:#28638e;--interactive-accent:#28638e}.theme-dark{--background-primary:#15191f;--text-normal:#eff2f7;--text-muted:#aab7c8;--text-accent:#a4d5ff}button{box-sizing:border-box}</style><main class="biblelab-side"></main>');
  await page.addStyleTag({content:fs.readFileSync(__dirname+'/navigation.css','utf8')});
  await page.addScriptTag({content:`
    const Ua=s=>s.trim(),Va=s=>s==="Jean 3:16",la=s=>/^https:\\/\\/wol\\.jw\\.org\\/fr\\/wol\\//.test(s)?s:null,cp=s=>s==="w22 février p. 8"?[{from:0,to:s.length}]:[],Yi=s=>s==="Jean 3:16"?"https://wol.jw.org/fr/wol/b/r30/lp-f/nwt/43/3":"https://wol.jw.org/fr/wol/d/r30/lp-f/2022281";
    const pending=[],notices=[],collection={captures:[]};
    const Y={Notice:class{constructor(m){notices.push(m)}},requestUrl:args=>new Promise((resolve,reject)=>pending.push({args,resolve,reject}))};
    const IR=(archive,row)=>[row,...archive],RA=(collection,row)=>({...collection,captures:[row,...collection.captures]});
    function create(tag,opts={}){const el=document.createElement(tag);if(opts.cls)el.className=opts.cls;if(opts.text)el.textContent=opts.text;for(const [k,v] of Object.entries(opts.attr||{}))el.setAttribute(k,v);return el}
    HTMLElement.prototype.createEl=function(tag,opts){const el=create(tag,opts);this.append(el);return el};
    HTMLElement.prototype.createDiv=function(opts){return this.createEl("div",opts)};
    HTMLElement.prototype.createSpan=function(opts){return this.createEl("span",opts)};
    function He(root,label,icon,onClick){const b=root.createEl("button",{text:label,attr:{"aria-label":label},cls:"biblelab-btn"});b.onclick=onClick;return b}
    const view={query:"humilité",searchScope:"all",searchMatch:"par",tab:"wol",archive:[],researchDesk:{activeId:"study"},scroller:document.querySelector("main"),
      updateArchive(a){this.archive=a},
      render(){this.scroller.replaceChildren();jwsdRenderSearchResults(this,this.scroller)},
      focusReference(url,label){window.read={url,label};this.tab="refs"},
      insertMarkdownLink(label,url){window.insertion={label,url}},
      host:{getResearchCollection:()=>collection,async saveResearchCollection(next){collection.captures=next.captures;if(window.failSave)throw Error("disk");window.saved=true},openWolArticleTab:row=>window.opened=row,openWolSearchTab:url=>window.fallback=url}};
    window.fixture={view,pending,notices,collection};
  `.replaceAll("\\\\","\\")+'\n'+fs.readFileSync(process.argv[2],'utf8')});
  await page.evaluate(()=>{window.first=jwsdRunSearch(fixture.view)});
  await page.getByRole('status').getByText('Recherche en cours…').waitFor();
  const url=await page.evaluate(()=>fixture.pending[0].args.url);
  const html=(base,id,label,next)=>{const u=new URL(base);u.searchParams.set('pg','2');return '<html><head><title>Rechercher</title></head><body><nav><a href="/fr/wol/d/r30/lp-f/999">Navigation à ignorer</a></nav><ul id="searchResults"><li class="result"><h3><a href="/fr/wol/d/r30/lp-f/'+id+'#h=7">'+label+'</a></h3><small class="pubRef">Publication exemple</small><p class="snippet">Aperçu de la source.</p></li><li class="result"><a href="https://invalid.example/doc">Lien externe</a></li><li class="result"><a href="/fr/wol/d/r30/lp-f/'+id+'#h=7">Doublon</a></li></ul>'+(next?'<a rel="next" href="'+u.href.replaceAll('&','&amp;')+'">Suivant</a>':'')+'</body></html>'};
  await page.evaluate(html=>fixture.pending[0].resolve({status:200,text:html}),html(url,100,'Sujet A',true));
  await page.evaluate(()=>window.first);
  assert.equal(await page.locator('.jwsd-inline-search-result').count(),1);
  assert.equal(await page.getByText('Navigation à ignorer').count(),0);
  assert.equal(await page.getByText('Lien externe').count(),0);
  assert.equal(await page.getByText('Publication exemple').count(),1);
  await page.getByRole('button',{name:'Ajouter à ma note'}).click();
  assert.deepEqual(await page.evaluate(()=>window.insertion),{label:'Sujet A — Publication exemple',url:'https://wol.jw.org/fr/wol/d/r30/lp-f/100#h=7'});
  await page.getByRole('button',{name:'Conserver',exact:true}).click();
  await page.getByRole('button',{name:'Conservé',exact:true}).waitFor();
  assert.equal(await page.evaluate(()=>fixture.collection.captures.length),1);
  assert.equal(await page.evaluate(()=>fixture.collection.captures[0].excerpt),'Aperçu de la source.');
  await page.getByRole('button',{name:'Afficher la page suivante'}).click();
  await page.waitForFunction(()=>fixture.pending.length===2);
  const pg=await page.evaluate(()=>fixture.pending[1].args.url);
  assert.equal(new URL(pg).searchParams.get('pg'),'2');
  await page.evaluate(html=>fixture.pending[1].resolve({status:200,text:html}),html(pg,101,'Sujet B',false));
  await page.waitForFunction(()=>document.querySelectorAll('.jwsd-inline-search-result').length===2);
  await page.getByRole('button',{name:'Lire',exact:true}).first().click();
  assert.equal(await page.evaluate(()=>window.read.url),'https://wol.jw.org/fr/wol/d/r30/lp-f/100#h=7');
  await page.evaluate(()=>{fixture.view.tab='wol';fixture.view.render()});
  assert.equal(await page.locator('.jwsd-inline-search-result').count(),2);
  // New query supersedes an older in-flight response.
  await page.evaluate(()=>{fixture.view.query='ancienne';window.old=jwsdRunSearch(fixture.view);fixture.view.query='nouvelle';window.latest=jwsdRunSearch(fixture.view)});
  const newUrl=await page.evaluate(()=>fixture.pending[3].args.url);
  await page.evaluate(html=>fixture.pending[3].resolve({status:200,text:html}),html(newUrl,102,'Dernier résultat',false));
  await page.evaluate(()=>window.latest);
  await page.evaluate(html=>fixture.pending[2].resolve({status:200,text:html}),html(newUrl,103,'Résultat obsolète',false));
  await page.evaluate(()=>window.old);
  assert.equal(await page.getByText('Résultat obsolète').count(),0);
  assert.equal(await page.getByText('Dernier résultat').count(),1);
  // A repeated request within TTL should not hit the network.
  await page.evaluate(()=>jwsdRunSearch(fixture.view));
  assert.equal(await page.evaluate(()=>fixture.pending.length),4);
  // Direct references and scoped Bible reference searches are distinct.
  const intents=await page.evaluate(()=>[jwsdSearchIntent('Jean 3:16','all','par'),jwsdSearchIntent('Jean 3:16','index','par'),jwsdSearchIntent('w22 février p. 8','all','par')]);
  assert.equal(intents[0].kind,'reference');assert.equal(intents[1].kind,'search');assert.ok(new URL(intents[1].url).searchParams.getAll('fc[]').includes('dx'));assert.equal(intents[2].kind,'reference');
  // Explicit failures are not mislabeled as zero results, and fallback is available.
  await page.evaluate(()=>{fixture.view.query='indisponible';window.blocked=jwsdRunSearch(fixture.view);fixture.pending[4].resolve({status:403,text:'blocked'})});
  await page.evaluate(()=>window.blocked);
  assert.match(await page.getByRole('status').textContent(),/HTTP 403/);
  await page.getByRole('button',{name:'Page officielle'}).click();
  assert.equal(new URL(await page.evaluate(()=>window.fallback)).searchParams.get('q'),'indisponible');
  const guards=await page.evaluate(async base=>{
    const timeout=await jwsdFetchSearch(base,()=>new Promise(()=>{}),10);
    const bad=jwsdParseSearch('<title>Just a moment</title>',base);
    const unknown=jwsdParseSearch('<title>Rechercher</title><a href="/fr/wol/d/r30/lp-f/100">Nav</a>',base);
    const empty=jwsdParseSearch('<title>Rechercher</title><div class="no-results">Aucun résultat</div>',base);
    const external=jwsdResultUrl('https://wol.jw.org.evil.example/fr/wol/d/r30/lp-f/100',base);
    const crossQuery=jwsdResultUrl(base.replace('indisponible','autre')+'&pg=2',base,'search');
    return [timeout.status,bad.status,unknown.status,empty.status,external,crossQuery];
  },await page.evaluate(()=>fixture.pending[4].args.url));
  assert.deepEqual(guards,['timeout','unavailable','unrecognized','empty',null,null]);
  await page.evaluate(()=>document.body.classList.add('theme-dark'));
  assert.ok(await page.locator('.jwsd-inline-search').evaluate(el=>el.scrollWidth<=el.clientWidth+1));
  assert.deepEqual(errors,[]);
  console.log('Inline search: result parsing, official-only links, source metadata, deduplication, pagination, collection, note insertion, return, stale-response rejection, cache, scoped references, timeout and HTTP fallback passed (synthetic WOL fixtures).');
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});

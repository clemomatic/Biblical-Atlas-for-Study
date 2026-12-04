/* Actual new canvas, not a reconstruction of its markup. */
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {chromium}=require(process.env.JWSD_PLAYWRIGHT);
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined,headless:true,args:['--no-sandbox']});
 try{
  const page=await browser.newPage({viewport:{width:1280,height:850}});
  const errors=[];page.on('pageerror',e=>errors.push(String(e)));
  const modules=path.dirname(path.dirname(require.resolve(process.env.JWSD_PLAYWRIGHT)));
  const css=JSON.parse(fs.readFileSync(__dirname+'/navigation.js','utf8').match(/const ATLAS_STYLE = (".*");\n/)[1]);
  assert.ok(css.includes(fs.readFileSync(__dirname+'/timeline-rebuild.css','utf8')));
  await page.setContent('<div id="atlas" data-jwsd-atlas-ux></div>');
  await page.addScriptTag({path:path.join(modules,'react/umd/react.production.min.js')});
  await page.addScriptTag({path:path.join(modules,'react-dom/umd/react-dom.production.min.js')});
  await page.addScriptTag({content:'const $=React,I={jsx:(tag,props,key)=>React.createElement(tag,{...props,key}),jsxs:(tag,props,key)=>React.createElement(tag,{...props,key})};const Ea=y=>String(y);function jD({label,width}){return I.jsx("div",{style:{width,height:44},"data-testid":"biographical-ribbon",children:label})}\n'+fs.readFileSync(process.argv[2],'utf8')});
  await page.evaluate(css=>{
    const sh=document.querySelector('#atlas').attachShadow({mode:'open'});
    sh.innerHTML='<div data-testid="timeline-view"><div id="scroll" style="overflow:auto;height:660px;width:760px"><div id="app" style="width:1600px"></div></div></div>';
    const style=document.createElement('style');style.textContent=css;sh.append(style);
    const record=(id,text,start,end,extra={})=>({startX:start,endX:end,primaryEvent:{id,text,startYear:start,endYear:end,isPoint:start===end,...extra}});
    const books=Array.from({length:24},(_,i)=>record('book'+i,'Livre '+i,290+i*2,430+i*4));
    const points=[record('major','Événement majeur',320,320,{timelineLevel:'overview'}),record('selected','Événement choisi',320,320),...Array.from({length:12},(_,i)=>record('e'+i,'Épisode '+i,320+i,320+i))];
    const periods=[record('reign1','Règne A',280,550),record('reign2','Règne B',350,610),record('reign3','Règne C',390,680,{certainty:'possible',fuzzyEnd:true})];
    const person=[record('person','Personnage A',300,750,{historicalPersonId:'p',historicalPersonSpanKind:'lifespan'})];
    const lanes=[{categoryName:'Événements',semanticKind:'point',semanticLaneId:'point-history',events:points},{categoryName:'Règnes',semanticKind:'period',semanticLaneId:'period-reigns',events:periods},{categoryName:'Personnages',biographyLaneId:'people',events:person}];
    window.fixture={books,points,periods,person,lanes};
    window.chosen=null;window.group=null;window.fitted=null;
    const mount=sh.querySelector('#app');
    const root=ReactDOM.createRoot(mount);
    window.renderTrial=(scale,width,dark,startOverride)=>{
      document.body.classList.toggle('theme-dark',dark);
      sh.querySelector('#scroll').style.width=width+'px';
      const project=rows=>rows.map(r=>({...r,startX:r.startX*scale,endX:r.endX*scale}));
      const start=startOverride??Math.max(0,320*scale-width/2);const view={startX:start,endX:start+width};
      mount.style.width=Math.max(1600,900*scale)+'px';
      sh.querySelector('#scroll').scrollLeft=view.startX;
      function App(){
        const [closed,setClosed]=React.useState(new Set());
        return React.createElement(jwsdNewTimelineCanvas,{eras:[{id:'era1',name:'Première période',startPos:0,endPos:500},{id:'era2',name:'Deuxième période',startPos:500,endPos:900}],books:project(books),lanes:lanes.map(l=>({...l,events:project(l.events)})),ticks:[{position:200,label:'200'},{position:300,label:'300'},{position:400,label:'400'}],viewport:view,toX:x=>x*scale,selected:'selected',compact:scale<1,closed,onToggle:key=>setClosed(old=>{const next=new Set(old);next.has(key)?next.delete(key):next.add(key);return next}),onSelect:e=>window.chosen=e.id,onFit:e=>window.fitted=e.id,onHover:()=>{},onGroup:events=>window.group=events.map(e=>e.id),personName:e=>e.text,related:new Map(),probe:null,discovery:[],onDiscover:()=>{}});
      }
      ReactDOM.flushSync(()=>root.render(React.createElement(App)));
    };
  },css);
  // Use the authoritative records embedded in this exact bundle, not invented dates.
  const corpus=await page.evaluate(()=>{
    const dated=jwsdCorpusRecords.filter(r=>Number.isFinite(r.startYear)&&Number.isFinite(r.endYear??r.startYear)&&r.startYear!==0);
    const layers=[...new Set(dated.map(r=>r.layer))];
    const checks=[];
    for(const scale of [.35,1.2,8,36,360])for(const year of [-1657,-607,1,33]){
      const view={startX:(year+4100)*scale-180,endX:(year+4100)*scale+580};
      for(const layer of layers){
        const records=dated.filter(r=>r.layer===layer).map(r=>({startX:(r.startYear+4100)*scale,endX:((r.endYear??r.startYear)+4100)*scale,primaryEvent:{id:r.id,text:r.title,isPoint:r.startYear===(r.endYear??r.startYear),timelineLevel:r.zoomMin===0?'overview':'study'}}));
        const visible=jwsdNewTimelineVisible(records,view);
        const full=jwsdNewTimelineLayout(records,{book:layer==='Livres bibliques',biography:layer==='Personnages',compact:scale<1});
        const layout=jwsdNewTimelineLayout(visible,{book:layer==='Livres bibliques',biography:layer==='Personnages',compact:scale<1});
        const found=layout.items.flatMap(x=>x.group?x.events.map(e=>e.id):[x.id]);
        const overlaps=layout.items.some((a,i)=>layout.items.slice(i+1).some(b=>a.track===b.track&&a.left<b.right&&b.left<a.right));
        const edition=jwsdTimelineEdition(layout,{book:layer==='Livres bibliques',biography:layer==='Personnages',compact:scale<1});
        const retained=edition.items.flatMap(x=>x.group?x.events.map(e=>e.id):[x.id]).concat(edition.hidden.map(e=>e.id));
        const required=layout.items.filter(x=>!x.group&&x.priority>=2);
        const first=jwsdTimelineWindow(full,view),second=jwsdTimelineWindow(full,{startX:view.startX+20,endX:view.endX+20});
        const stable=first.items.every(x=>{const y=second.items.find(v=>v.id===x.id);return !y||x.track===y.track});
        const windowEdition=jwsdTimelineEdition(first,{book:layer==='Livres bibliques',biography:layer==='Personnages',compact:scale<1});
        const retainedWindow=windowEdition.items.flatMap(x=>x.group?x.events.map(e=>e.id):[x.id]).concat(windowEdition.hidden.map(e=>e.id));
        checks.push({layer,scale,year,expected:new Set(visible.map(x=>x.primaryEvent.id)).size,actual:found.length,unique:new Set(found).size,overlaps,tracks:layout.tracks,editionTotal:retained.length,editionUnique:new Set(retained).size,majorPreserved:required.every(x=>edition.items.some(y=>y.id===x.id)),visibleTracks:edition.tracks,stable,windowCount:first.total,windowUnique:new Set(retainedWindow).size,windowRetained:retainedWindow.length});
      }
    }
    return {total:jwsdCorpusRecords.length,dated:dated.length,checks};
  });
  assert.ok(corpus.total>=400);
  for(const c of corpus.checks){assert.equal(c.actual,c.expected,JSON.stringify(c));assert.equal(c.unique,c.expected,JSON.stringify(c));assert.ok(!c.overlaps,JSON.stringify(c));assert.equal(c.editionTotal,c.expected);assert.equal(c.editionUnique,c.expected);assert.ok(c.majorPreserved);assert.ok(c.visibleTracks<=c.tracks);assert.ok(c.stable);assert.equal(c.windowCount,c.windowUnique);assert.equal(c.windowCount,c.windowRetained)}
  console.log('Embedded corpus: '+corpus.total+' raw records, '+corpus.dated+' dated; '+corpus.checks.length+' layer/viewport layout checks passed.');
  const model=await page.evaluate(()=>{
    const {books,points,periods}=fixture;
    const results=[];
    for(const scale of [.15,.5,1,4,12]){
      for(const rows of [books,points,periods]){
        const source=rows.map(r=>({...r,startX:r.startX*scale,endX:r.endX*scale}));
        const before=JSON.stringify(source),layout=jwsdNewTimelineLayout(source,{selected:'selected',compact:scale<1,book:rows===books});
        const found=layout.items.flatMap(x=>x.group?x.events.map(e=>e.id):[x.id]);
        const overlaps=layout.items.some((a,i)=>layout.items.slice(i+1).some(b=>a.track===b.track&&a.left<b.right&&b.left<a.right));
        results.push({scale,immutable:before===JSON.stringify(source),overlaps,count:found.length,unique:new Set(found).size,expected:source.length,selected:rows!==points||layout.items.some(x=>x.id==='selected'&&!x.group),major:rows!==points||layout.items.some(x=>x.id==='major'&&!x.group)});
      }
    }
    return results;
  });
  for(const r of model){assert.ok(r.immutable);assert.ok(!r.overlaps);assert.equal(r.count,r.expected);assert.equal(r.unique,r.expected);assert.ok(r.selected&&r.major)}
  for(const scale of [.15,1,4])for(const width of [360,760,1200])for(const dark of [false,true]){
    await page.evaluate(([s,w,d])=>renderTrial(s,w,d),[scale,width,dark]);
    assert.equal(await page.locator('.jwsd-tl-book-frame').count(),0);
    assert.equal(await page.locator('[class*="era-wash"]').count(),0);
    assert.equal(await page.locator('.jwsd-new-tl-lane[data-timeline-kind="books"]').count(),1);
    assert.equal(await page.locator('[data-event-id="selected"]').count(),1);
    assert.equal(await page.locator('[data-event-id="major"]').count(),1);
    const actual=await page.locator('.jwsd-new-tl-canvas').evaluate(el=>{
      const lanes=[...el.querySelectorAll('.jwsd-new-tl-lane')];
      const boxes=lanes.map(l=>l.getBoundingClientRect());
      const collisions=lanes.some(l=>{
        const nodes=[...l.querySelectorAll('.jwsd-new-tl-track > button,.jwsd-new-tl-track > .jwsd-new-tl-group')];
        return nodes.some((a,i)=>nodes.slice(i+1).some(b=>{const x=a.getBoundingClientRect(),y=b.getBoundingClientRect();return Math.min(x.right,y.right)-Math.max(x.left,y.left)>1&&Math.min(x.bottom,y.bottom)-Math.max(x.top,y.top)>1}));
      });
      return {bg:getComputedStyle(el).backgroundColor,collisions,stacked:boxes.every((r,i)=>i===0||r.top>=boxes[i-1].bottom-.5)};
    });
    assert.ok(actual.stacked);assert.ok(!actual.collisions,JSON.stringify({scale,width,dark,actual}));assert.equal(actual.bg,dark?'rgb(21, 25, 31)':'rgb(250, 249, 246)');
  }
  await page.evaluate(()=>renderTrial(1,760,false));
  const denseBooks=page.locator('.jwsd-new-tl-lane[data-timeline-kind="books"]');
  assert.equal(await denseBooks.getByRole('button',{name:/Livres bibliques/}).getAttribute('aria-expanded'),'true');
  const more=denseBooks.getByRole('button',{name:/Afficher \d+ autres éléments/});
  await more.waitFor();
  const before=await denseBooks.locator('.jwsd-new-tl-track').boundingBox();
  await denseBooks.getByRole('button',{name:'Consulter la liste'}).click();
  assert.ok((await page.evaluate(()=>window.group)).length>0);
  await more.click();
  const after=await denseBooks.locator('.jwsd-new-tl-track').boundingBox();
  assert.ok(after.height>before.height);
  await denseBooks.getByRole('button',{name:'Réduire les pistes'}).click();
  assert.equal((await denseBooks.locator('.jwsd-new-tl-track').boundingBox()).height,before.height);
  const ruler=await page.evaluate(()=>jwsdTimelineRuler([{position:0,label:'607 av. n. è.'},{position:15,label:'606 av. n. è.'},{position:30,label:'605 av. n. è.'},{position:180,label:'600 av. n. è.'}],x=>x,{startX:-100,endX:300}));
  assert.ok(ruler[0].show&&!ruler[1].show&&!ruler[2].show&&ruler[3].show);
  const budgets=await page.evaluate(()=>{
    const input=Array.from({length:12},(_,i)=>({startX:10,endX:500,primaryEvent:{id:'r'+i,text:'Période '+i,isPoint:false,timelineLevel:i<2?'overview':'study'}}));
    const full=jwsdNewTimelineLayout(input,{selected:'r11'});
    const compact=jwsdTimelineEdition(full,{compact:true,selected:'r11'});
    const expanded=jwsdTimelineEdition(full,{compact:true,selected:'r11',expanded:true});
    return {visible:compact.items.map(x=>x.id),hidden:compact.hidden.length,tracks:compact.tracks,expanded:expanded.items.length};
  });
  assert.equal(budgets.tracks,3);assert.equal(budgets.hidden,9);assert.equal(budgets.expanded,12);assert.ok(['r0','r1','r11'].every(id=>budgets.visible.includes(id)));
  console.log('Editorial density: visible previews, 200 corpus coverage checks, expandable overflow, exact list and ruler label spacing verified.');
  // A reign beginning off-screen keeps its label inside the visible portion,
  // and a small pan moves the label, not the underlying chronology.
  await page.evaluate(()=>renderTrial(4,360,false,1400));
  const continued=page.locator('[data-event-id="reign1"]');
  assert.equal(await continued.getAttribute('data-continuation'),'yes');
  const label=continued.locator('.jwsd-new-tl-period-name');
  assert.ok(await label.isVisible());
  assert.equal(await label.locator('.jwsd-new-tl-continuation').textContent(),'‹');
  const left1=await label.evaluate(el=>parseFloat(el.style.left));
  const top1=await continued.evaluate(el=>el.style.top);
  await page.evaluate(()=>renderTrial(4,360,false,1420));
  const left2=await label.evaluate(el=>parseFloat(el.style.left));
  assert.equal(left2-left1,20);
  assert.equal(await continued.evaluate(el=>el.style.top),top1);
  const titleAboveBar=await continued.evaluate(el=>el.querySelector('.jwsd-new-tl-period-name').getBoundingClientRect().bottom<=el.querySelector('.jwsd-new-tl-interval').getBoundingClientRect().top+1);
  assert.ok(titleAboveBar);
  const phase=await page.evaluate(()=>{
    const ticks=Array.from({length:18},(_,i)=>({position:i*5,label:String(i*5)}));
    const a=jwsdTimelineRuler(ticks,x=>x*5,{startX:0,endX:300}).filter(t=>t.show).map(t=>t.position);
    const b=jwsdTimelineRuler(ticks.slice(1),x=>x*5,{startX:20,endX:320}).filter(t=>t.show).map(t=>t.position);
    return a.filter(x=>x>=65&&x<=250).join(',')===b.filter(x=>x>=65&&x<=250).join(',');
  });
  assert.ok(phase);
  console.log('Editorial continuity: full-corpus fixed-scale track assignment, preserved window records, pan-following period labels, separate duration strokes and stable ruler phase verified.');
  await page.evaluate(()=>renderTrial(.15,760,false));
  const books=page.locator('.jwsd-new-tl-lane[data-timeline-kind="books"]');
  await books.getByRole('button',{name:/Livres bibliques/}).click();
  assert.equal(await books.locator('.jwsd-new-tl-track').count(),0);
  await books.getByRole('button',{name:/Livres bibliques/}).click();
  assert.equal(await books.locator('.jwsd-new-tl-track').count(),1);
  await page.locator('[data-event-id="selected"]').click();
  assert.equal(await page.evaluate(()=>window.chosen),'selected');
  await page.locator('[data-event-id="selected"]').dblclick();
  assert.equal(await page.evaluate(()=>window.fitted),'selected');
  await page.locator('.jwsd-new-tl-lane[data-timeline-kind="point"] .jwsd-new-tl-count').first().click();
  assert.ok((await page.evaluate(()=>window.group)).length>=2);
  assert.deepEqual(errors,[]);
  console.log('Rebuilt timeline: 15 interval models, 18 React/browser render configurations, exact record coverage, no lane overlap, protected major/selected events, theme, collapse and selection passed.');
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});

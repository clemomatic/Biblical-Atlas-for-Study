/* Shared tokens: native Obsidian panes and Atlas shadow DOM, both themes. */
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {chromium}=require(process.env.JWSD_PLAYWRIGHT);
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined,headless:true,args:['--no-sandbox']});
 try{
  const page=await browser.newPage({viewport:{width:720,height:540}});
  const sheet=fs.readFileSync(__dirname+'/design-system.css','utf8');
  const css=JSON.parse(fs.readFileSync(__dirname+'/navigation.js','utf8').match(/const ATLAS_STYLE = (".*");\n/)[1]);
  assert.ok(css.includes(sheet));
  await page.setContent('<div id="atlas" data-jwsd-atlas-ux></div><div class="biblelab-side jwsd-ux-study"><div class="biblelab-focus-nav"><button class="biblelab-tab" aria-pressed="true">Bible</button></div><div class="biblelab-focus-search"><h2>Que veux-tu étudier ?</h2></div></div><div class="jwsd-theme"><button class="jwsd-tool-card">Atlas</button></div><aside class="jwsd-talk-reference-reader"><details class="jwsd-talk-reader-study"><summary>Notes d’étude</summary></details><div id="verse" style="font-family:serif;font-size:19px">Texte biblique</div></aside><div id="outside" style="color:rgb(8,9,10)">Obsidian</div>');
  await page.addStyleTag({content:sheet});
  await page.evaluate(css=>{
    const sh=document.querySelector('#atlas').attachShadow({mode:'open'});
    sh.innerHTML='<div data-testid="timeline-view">Frise</div><div data-testid="detail-panel"><h2>Personnage</h2><div role="tablist"><button role="tab" aria-selected="true">Présentation</button><button role="tab" aria-selected="false">Relations</button></div><div role="tabpanel">Description</div><button class="bg-[var(--color-primary-dark)]">Ouvrir</button></div><div data-testid="map-view"><button aria-controls="atlas-map-layer-menu">Fond de carte</button><section id="atlas-map-layer-menu"><h2>Couches de la carte</h2><div role="radiogroup"><button role="radio" aria-checked="true">Relief naturel</button><button role="radio" aria-checked="false">Carte claire</button></div><button role="switch" aria-checked="true">Déplacements</button></section><canvas id="tile" style="background:rgb(123,145,167)"></canvas></div>';
    const style=document.createElement('style');style.textContent=css;sh.append(style);
  },css);
  const read=()=>page.evaluate(()=>{
    const sh=document.querySelector('#atlas').shadowRoot;
    const q=s=>sh.querySelector(s), st=s=>getComputedStyle(q(s)), native=s=>getComputedStyle(document.querySelector(s));
    const lum=c=>{const [r,g,b]=c.match(/[\d.]+/g).slice(0,3).map(x=>{x=Number(x)/255;return x<=.04045?x/12.92:((x+.055)/1.055)**2.4});return .2126*r+.7152*g+.0722*b};
    const contrast=(a,b)=>(Math.max(lum(a),lum(b))+.05)/(Math.min(lum(a),lum(b))+.05);
    const action=st('[data-testid="detail-panel"] button[class*="primary-dark"]');
    return {atlas:st('#atlas-map-layer-menu').backgroundColor,study:native('.biblelab-focus-search').backgroundColor,reader:native('.jwsd-talk-reader-study').backgroundColor,timeline:st('[data-testid="timeline-view"]').backgroundColor,tab:st('[role="tab"][aria-selected="true"]').backgroundColor,mapRadio:st('[role="radio"][aria-checked="true"]').backgroundColor,studyTab:native('.biblelab-tab').backgroundColor,actionContrast:contrast(action.color,action.backgroundColor),mapTile:st('#tile').backgroundColor,verseFont:native('#verse').fontFamily,verseSize:native('#verse').fontSize,outside:native('#outside').color};
  });
  const light=await read();
  await page.evaluate(()=>document.body.classList.add('theme-dark'));
  const dark=await read();
  for(const mode of [light,dark]){
    assert.equal(mode.atlas,mode.study);assert.equal(mode.reader,mode.timeline);assert.equal(mode.atlas,mode.timeline);
    assert.equal(mode.tab,mode.mapRadio);assert.equal(mode.tab,mode.studyTab);
    assert.ok(mode.actionContrast>=4.5);
    assert.equal(mode.mapTile,'rgb(123, 145, 167)');
    assert.equal(mode.verseFont,'serif');assert.equal(mode.verseSize,'19px');
    assert.equal(mode.outside,'rgb(8, 9, 10)');
  }
  assert.notEqual(light.atlas,dark.atlas);
  await page.evaluate(()=>document.body.classList.remove('theme-dark'));
  assert.deepEqual(await read(),light);
  console.log('Shared design system: matched native/shadow surfaces, selection, contrast, map tiles and reading preferences preserved');
 }finally{await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});

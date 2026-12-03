/* Chromium contrast regression against the exact embedded timeline stylesheet. */
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {chromium}=require(process.env.JWSD_PLAYWRIGHT);
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined,headless:true,args:['--no-sandbox']});
 try{
  const page=await browser.newPage({viewport:{width:950,height:700}});
  await page.setContent('<div id="host" data-jwsd-atlas-ux></div>');
  const source=fs.readFileSync(__dirname+'/navigation.js','utf8');
  const css=JSON.parse(source.match(/const ATLAS_STYLE = (".*");\n/)[1]);
  assert.ok(css.includes(fs.readFileSync(__dirname+'/timeline-theme.css','utf8')));
  await page.evaluate(css=>{
    const sh=document.querySelector('#host').attachShadow({mode:'open'});
    sh.innerHTML='<div data-testid="timeline-view"><div aria-label="Règle chronologique"><span>607 av. n. è.</span></div><div data-timeline-lane="biography:people" data-timeline-kind="biography"><div data-testid="biographical-ribbon" data-person-subcategory="people"><div class="jwsd-timeline-life" style="background-color:#e9ede2;border:1px solid #687258"></div><span data-testid="biographical-label" style="background:white">Abraham</span></div></div><div data-timeline-lane="period-journeys" data-timeline-kind="period"><div class="jwsd-timeline-period" style="background-image:linear-gradient(to right,transparent,#aabbcc 35%)"><div class="jwsd-timeline-period-label" style="color:white"><span>Voyage</span></div></div></div><div data-timeline-kind="point" data-timeline-lane="point-biblical"><span class="jwsd-timeline-point" style="background-color:#000;border:2px solid white"></span></div><div data-pinned-timeline-lane="period-reigns"><button style="color:#8d4f56;background:#f2e5e5;border:1px solid #8d4f56">Règne</button></div><div class="jwsd-timeline-grid" style="border-right:1px dashed"></div><div data-testid="selected-event-marker"></div></div><div id="map" style="color:rgb(8,9,10)">Carte</div>';
    const style=document.createElement('style');style.textContent=css;sh.append(style);
  },css);
  const read=()=>page.evaluate(()=>{
    const sh=document.querySelector('#host').shadowRoot;
    const rgba=value=>{const cv=document.createElement('canvas');cv.width=cv.height=1;const ctx=cv.getContext('2d');ctx.fillStyle=value;ctx.fillRect(0,0,1,1);return [...ctx.getImageData(0,0,1,1).data].slice(0,3)};
    const lum=rgb=>rgb.map(v=>v/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4).reduce((sum,v,i)=>sum+v*[.2126,.7152,.0722][i],0);
    const contrast=(a,b)=>{const x=lum(rgba(a)),y=lum(rgba(b));return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
    const style=selector=>getComputedStyle(sh.querySelector(selector));
    const tl=style('[data-testid=timeline-view]');
    const pairs=[
     ['body',tl.color,tl.backgroundColor],
     ['ruler',style('[aria-label="Règle chronologique"] span').color,style('[aria-label="Règle chronologique"]').backgroundColor],
     ['person',style('[data-testid=biographical-label]').color,style('[data-testid=biographical-label]').backgroundColor],
     ['period',style('.jwsd-timeline-period-label span').color,style('.jwsd-timeline-period-label').backgroundColor],
     ['pinned',style('[data-pinned-timeline-lane] button').color,style('[data-pinned-timeline-lane] button').backgroundColor]
    ];
    return {theme:tl.colorScheme,background:tl.backgroundColor,contrasts:pairs.map(([name,a,b])=>[name,contrast(a,b)]),selection:contrast(style('[data-testid=selected-event-marker]').backgroundColor,tl.backgroundColor),gradient:style('.jwsd-timeline-period').backgroundImage,life:style('.jwsd-timeline-life').backgroundColor,map:style('#map').color,point:style('.jwsd-timeline-point').backgroundColor};
  });
  const light=await read();
  await page.evaluate(()=>document.body.classList.add('theme-dark'));
  const dark=await read();
  assert.equal(light.theme,'light');assert.equal(dark.theme,'dark');
  assert.notEqual(light.background,dark.background);
  assert.notEqual(light.life,dark.life);
  assert.notEqual(light.point,dark.point);
  for(const mode of [light,dark]){
    for(const [name,ratio] of mode.contrasts)assert.ok(ratio>=4.5,name+' contrast '+ratio);
    assert.ok(mode.selection>=3);
    assert.ok(mode.gradient.includes('linear-gradient'));
    assert.equal(mode.map,'rgb(8, 9, 10)');
  }
  await page.evaluate(()=>document.body.classList.remove('theme-dark'));
  assert.deepEqual(await read(),light);
  console.log('Timeline theme contrasts:',JSON.stringify({light:light.contrasts,dark:dark.contrasts,selection:[light.selection,dark.selection]}));
 }finally{await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});

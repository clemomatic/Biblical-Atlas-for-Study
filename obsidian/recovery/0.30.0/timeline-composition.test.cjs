/* Check the shared date origin and continuous canvas in a representative real browser layout. */
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {chromium}=require(process.env.JWSD_PLAYWRIGHT);
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined,headless:true,args:['--no-sandbox']});
 try{
  const page=await browser.newPage({viewport:{width:950,height:700}});
  const css=JSON.parse(fs.readFileSync(__dirname+'/navigation.js','utf8').match(/const ATLAS_STYLE = (".*");\n/)[1]);
  assert.ok(css.includes(fs.readFileSync(__dirname+'/timeline-composition.css','utf8')));
  await page.setContent('<div id="atlas" data-jwsd-atlas-ux style="width:700px"></div>');
  await page.evaluate(css=>{
    const sh=document.querySelector('#atlas').attachShadow({mode:'open'});
    sh.innerHTML='<div data-testid="timeline-view" style="width:100%;height:400px;display:flex;flex-direction:column"><div id="scroll" style="position:relative;overflow:auto;flex:1"><div id="canvas" style="position:relative;width:1200px"><div aria-label="Règle chronologique" style="position:relative;height:32px"><div class="jwsd-tl-ruler-tick" style="position:absolute;left:300px;display:flex;flex-direction:column;align-items:center"><span>607 av. n. è.</span><i style="width:1px;height:7px"></i></div></div><div class="jwsd-tl-canvas-lanes" style="position:relative;padding-inline:12px"><section class="jwsd-tl-lane" data-timeline-lane="point-history" data-timeline-kind="point" style="background:#fff;box-shadow:inset 3px 0 red"><button class="jwsd-tl-lane-heading" style="position:sticky"><span class="jwsd-tl-lane-name">Événements</span></button><div class="jwsd-tl-lane-body" style="position:relative;height:30px"><button id="point" style="position:absolute;left:300px;top:0;padding:0;border:0;display:flex;align-items:center"><i class="jwsd-timeline-point" style="display:block;width:14px;height:14px;border:2px solid"></i><span>Un événement</span></button></div></section><section class="jwsd-tl-lane" data-timeline-lane="period-context" data-timeline-kind="period"><button class="jwsd-tl-lane-heading" style="position:sticky">Périodes</button><div class="jwsd-tl-lane-body" style="position:relative;height:60px"><button id="period" data-jwsd-custom-color="no" data-jwsd-fuzzy-start="no" data-jwsd-fuzzy-end="no" style="position:absolute;left:300px;width:180px;padding:0;border:0"><div class="jwsd-timeline-period" style="position:relative;background:var(--tl-fill);height:20px"><span class="jwsd-timeline-period-label">Période documentée</span></div></button><button id="fuzzy" data-jwsd-custom-color="no" data-jwsd-fuzzy-start="yes" data-jwsd-fuzzy-end="no" style="position:absolute;left:300px;top:30px;width:180px;padding:0;border:0"><div class="jwsd-timeline-period" style="position:relative;height:20px;background-image:linear-gradient(to right,transparent,var(--tl-fill))"><span class="jwsd-timeline-period-label">Période incertaine</span></div></button></div></section></div></div></div><details class="jwsd-tl-footer"><summary class="jwsd-tl-footer-summary">Légende et repères</summary><div class="jwsd-tl-context-key">Toutes les catégories</div></details></div>';
    const style=document.createElement('style');style.textContent=css;sh.append(style);
  },css);
  const read=()=>page.evaluate(()=>{
    const sh=document.querySelector('#atlas').shadowRoot,q=s=>sh.querySelector(s),r=s=>q(s).getBoundingClientRect(),st=s=>getComputedStyle(q(s));
    const canvas=r('#canvas'),tick=r('.jwsd-tl-ruler-tick'),point=r('.jwsd-timeline-point'),period=r('#period');
    return {tick:tick.left+tick.width/2-canvas.left,point:point.left+point.width/2-canvas.left,period:period.left-canvas.left,lane:st('.jwsd-tl-lane').backgroundColor,shadow:st('.jwsd-tl-lane').boxShadow,certain:st('#period .jwsd-timeline-period-label').backgroundColor,fuzzy:st('#fuzzy .jwsd-timeline-period-label').backgroundColor,gradient:st('#fuzzy .jwsd-timeline-period').backgroundImage,footer:r('.jwsd-tl-footer').height};
  });
  const light=await read();
  await page.evaluate(()=>{document.body.classList.add('theme-dark');document.querySelector('#atlas').shadowRoot.querySelector('#scroll').scrollLeft=170;});
  const dark=await read();
  for(const mode of [light,dark]){
    for(const k of ['tick','point','period'])assert.ok(Math.abs(mode[k]-300)<1,k+' offset '+mode[k]);
    assert.equal(mode.lane,'rgba(0, 0, 0, 0)');
    assert.equal(mode.shadow,'none');
    assert.equal(mode.certain,'rgba(0, 0, 0, 0)');
    assert.notEqual(mode.fuzzy,mode.certain);
    assert.ok(mode.gradient.includes('linear-gradient'));
    assert.ok(mode.footer<=42);
  }
  await page.locator('.jwsd-tl-footer-summary').click();
  await page.locator('.jwsd-tl-context-key').waitFor({state:'visible'});
  await page.locator('.jwsd-tl-footer-summary').click();
  await page.locator('.jwsd-tl-context-key').waitFor({state:'hidden'});
  console.log('Timeline composition: common date origin before/after scroll, continuous canvas, uncertainty, compact legend in both themes');
 }finally{await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});

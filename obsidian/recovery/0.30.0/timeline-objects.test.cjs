/* Test actual embedded object styles and ensure native dimensions are unchanged. */
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {chromium}=require(process.env.JWSD_PLAYWRIGHT);
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined,headless:true,args:['--no-sandbox']});
 try{
  const page=await browser.newPage();
  const css=JSON.parse(fs.readFileSync(__dirname+'/navigation.js','utf8').match(/const ATLAS_STYLE = (".*");\n/)[1]);
  assert.ok(css.includes(fs.readFileSync(__dirname+'/timeline-objects.css','utf8')));
  await page.setContent('<div id="atlas" data-jwsd-atlas-ux></div>');
  await page.evaluate(css=>{
   const sh=document.querySelector('#atlas').attachShadow({mode:'open'});
   sh.innerHTML='<div data-testid="timeline-view"><div data-timeline-kind="point"><button id="point" data-jwsd-state="selected" data-jwsd-object="point" style="position:absolute;left:100px;top:10px;width:80px;height:24px"><span class="jwsd-timeline-point" style="display:block;width:14px;height:14px"></span></button><button id="custom" data-jwsd-custom-color="yes"><span class="jwsd-timeline-point" style="--tl-custom-point:#aa3377;display:block;width:14px;height:14px"></span></button></div><div data-timeline-lane="period-journeys"><button id="journey" data-jwsd-object="journey" data-jwsd-state="nearby" data-jwsd-fuzzy-start="yes" style="position:absolute;left:100px;top:40px;width:150px;height:20px"><div class="jwsd-timeline-period" style="position:relative;width:150px;height:20px;background-image:linear-gradient(to right,transparent,var(--tl-fill) 35%)"></div></button></div><div data-timeline-kind="biography"><div data-jwsd-span="life"><div class="jwsd-timeline-life" style="width:200px;height:12px;mask-image:linear-gradient(to right,transparent,black 10%)"></div><span class="jwsd-timeline-activity" style="position:absolute;left:40px;width:80px;height:10px;background:repeating-linear-gradient(90deg,green 0 7px,transparent 7px 11px)"></span></div><div data-jwsd-span="activity"><div class="jwsd-timeline-life" style="width:200px;height:12px"></div></div></div><details class="jwsd-timeline-object-legend"><summary>Comprendre les symboles</summary><div class="jwsd-timeline-object-key"><span><i data-jwsd-symbol="point"></i>Événement</span></div></details></div>';
   const style=document.createElement('style');style.textContent=css;sh.append(style);
  },css);
  const read=()=>page.evaluate(()=>{
   const sh=document.querySelector('#atlas').shadowRoot;
   const st=(q,pseudo)=>getComputedStyle(sh.querySelector(q),pseudo);
   const p=st('#point .jwsd-timeline-point'),j=st('#journey .jwsd-timeline-period'),edge=st('#journey .jwsd-timeline-period','::after');
   return {pointRadius:p.borderRadius,pointRotate:p.rotate,selected:p.boxShadow,nearby:j.boxShadow,custom:st('#custom .jwsd-timeline-point').backgroundColor,journeyBorder:edge.borderTopStyle,journeyLeft:edge.borderLeftColor,gradient:j.backgroundImage,life:st('[data-jwsd-span=life] .jwsd-timeline-life').borderRadius,mask:st('[data-jwsd-span=life] .jwsd-timeline-life').maskImage,activityOnly:st('[data-jwsd-span=activity] .jwsd-timeline-life').borderRadius,pattern:st('.jwsd-timeline-activity').backgroundImage,pointLeft:st('#point').left,pointWidth:st('#point').width,journeyLeftPx:st('#journey').left,journeyWidth:st('#journey').width,activityLeft:st('.jwsd-timeline-activity').left,activityWidth:st('.jwsd-timeline-activity').width};
  });
  const light=await read();
  await page.evaluate(()=>document.body.classList.add('theme-dark'));
  const dark=await read();
  for(const mode of [light,dark]){
    assert.equal(mode.pointRadius,'2px');assert.equal(mode.pointRotate,'45deg');
    assert.equal(mode.custom,'rgb(170, 51, 119)');
    assert.notEqual(mode.selected,mode.nearby);
    assert.equal(mode.journeyBorder,'dashed');assert.equal(mode.journeyLeft,'rgba(0, 0, 0, 0)');
    assert.ok(mode.gradient.includes('linear-gradient'));assert.ok(mode.mask.includes('linear-gradient'));
    assert.equal(mode.life,'999px');assert.equal(mode.activityOnly,'2px');
    assert.ok(mode.pattern.includes('repeating-linear-gradient'));
    assert.equal(mode.pointLeft,'100px');assert.equal(mode.pointWidth,'80px');
    assert.equal(mode.journeyLeftPx,'100px');assert.equal(mode.journeyWidth,'150px');
    assert.equal(mode.activityLeft,'40px');assert.equal(mode.activityWidth,'80px');
  }
  await page.locator('.jwsd-timeline-object-legend summary').click();
  await page.locator('.jwsd-timeline-object-key').waitFor({state:'visible'});
  console.log('Timeline objects: shape, custom colour, certainty, life/activity, selection and geometry verified in both themes');
 }finally{await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});

/* Test editorial hierarchy, glyph consistency and secondary metadata with both themes. */
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {chromium}=require(process.env.JWSD_PLAYWRIGHT);
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined,headless:true,args:['--no-sandbox']});
 try{
  const page=await browser.newPage();
  const css=JSON.parse(fs.readFileSync(__dirname+'/navigation.js','utf8').match(/const ATLAS_STYLE = (".*");\n/)[1]);
  assert.ok(css.includes(fs.readFileSync(__dirname+'/timeline-typography.css','utf8')));
  await page.setContent('<div id="atlas" data-jwsd-atlas-ux></div>');
  await page.evaluate(css=>{
    const sh=document.querySelector('#atlas').attachShadow({mode:'open'});
    sh.innerHTML='<div data-testid="timeline-view"><div data-timeline-lane="biography:people" data-timeline-kind="biography"><button class="jwsd-tl-lane-heading" aria-expanded="true"><svg class="jwsd-tl-glyph" aria-hidden="true"></svg><span class="jwsd-tl-lane-name">Personnages</span><span>3 pers.</span></button><button data-jwsd-state="selected" style="position:relative;width:240px;height:48px"><div data-testid="biographical-label" style="width:220px;white-space:nowrap;overflow:hidden"><svg class="jwsd-tl-glyph" aria-hidden="true"></svg><span class="jwsd-tl-person-name">Un personnage biblique</span><span class="jwsd-tl-date">Datation incertaine</span></div></button></div><div class="jwsd-timeline-period-label" style="display:flex;position:relative;width:150px;overflow:hidden;white-space:nowrap"><svg class="jwsd-tl-glyph"></svg><span>Un événement historique</span><span class="jwsd-tl-date">607 av. n. è.</span></div><div aria-label="Règle chronologique"><span>607 av. n. è.</span></div></div>';
    const style=document.createElement('style');style.textContent=css;sh.append(style);
  },css);
  const read=()=>page.evaluate(()=>{
    const sh=document.querySelector('#atlas').shadowRoot;
    const q=s=>sh.querySelector(s), st=s=>getComputedStyle(q(s));
    const num=(s,p)=>parseFloat(st(s)[p]);
    const d=q('.jwsd-timeline-period-label .jwsd-tl-date');
    return {heading:num('.jwsd-tl-lane-name','fontSize'),person:num('.jwsd-tl-person-name','fontSize'),date:num('.jwsd-tl-date','fontSize'),weight:num('.jwsd-tl-person-name','fontWeight'),dateWeight:num('.jwsd-tl-date','fontWeight'),icon:num('.jwsd-tl-glyph','width'),labelIcon:num('[data-testid="biographical-label"] .jwsd-tl-glyph','width'),dateColor:st('.jwsd-tl-date').color,personColor:st('.jwsd-tl-person-name').color,dateWidth:d.getBoundingClientRect().width,periodWidth:q('.jwsd-timeline-period-label').getBoundingClientRect().width,aria:q('.jwsd-tl-lane-heading').getAttribute('aria-expanded')};
  });
  const light=await read();
  await page.evaluate(()=>document.body.classList.add('theme-dark'));
  const dark=await read();
  for(const mode of [light,dark]){
    assert.ok(mode.heading>mode.person&&mode.person>mode.date);
    assert.ok(mode.weight>mode.dateWeight);
    assert.equal(mode.icon,17);assert.equal(mode.labelIcon,14);
    assert.notEqual(mode.dateColor,mode.personColor);
    assert.ok(mode.dateWidth<=mode.periodWidth*.38+1);
    assert.equal(mode.aria,'true');
  }
  assert.notEqual(light.dateColor,dark.dateColor);
  console.log('Timeline typography: hierarchy, glyph size, secondary date width and theme verified');
 }finally{await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});

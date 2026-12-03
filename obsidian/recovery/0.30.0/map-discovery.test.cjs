/* Actual bundled group popup: keyboard, selection, zoom, safe names. */
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {chromium}=require(process.env.JWSD_PLAYWRIGHT);
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined,headless:true,args:['--no-sandbox']});
 try{
  const page=await browser.newPage({viewport:{width:360,height:640}});
  await page.setContent('<main id="map"></main>');
  await page.addScriptTag({content:fs.readFileSync(process.argv[2],'utf8')});
  await page.evaluate(()=>{
    window.chosen=null;window.zoomed=0;
    document.querySelector('#map').append(jwsdMapClusterPopup({places:[{id:'one',name:'Lieu 1'},{id:'two',name:'<b>Lieu 2</b>'}]},p=>window.chosen=p.id,()=>window.zoomed++));
  });
  assert.equal(await page.getByRole('group',{name:'Lieux à explorer'}).count(),1);
  assert.equal(await page.locator('.jwsd-map-cluster-list b').count(),0);
  await page.getByRole('button',{name:'Agrandir cette zone'}).focus();
  await page.keyboard.press('Enter');
  assert.equal(await page.evaluate(()=>window.zoomed),1);
  await page.getByRole('button',{name:'<b>Lieu 2</b>',exact:true}).click();
  assert.equal(await page.evaluate(()=>window.chosen),'two');
  console.log('Map discovery popup: direct selection, keyboard zoom and safe label rendering passed');
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});

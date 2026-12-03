/* Test the actual marker and label-placement helpers in Chromium. */
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {chromium}=require(process.env.JWSD_PLAYWRIGHT);
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined,headless:true,args:['--no-sandbox']});
 try{
  const page=await browser.newPage({viewport:{width:720,height:540}});
  const css=JSON.parse(fs.readFileSync(__dirname+'/navigation.js','utf8').match(/const ATLAS_STYLE = (".*");\n/)[1]);
  assert.ok(css.includes(fs.readFileSync(__dirname+'/map-identity.css','utf8')));
  await page.setContent('<div id="atlas" data-jwsd-atlas-ux></div>');
  await page.addScriptTag({content:fs.readFileSync(process.argv[2],'utf8')});
  const result=await page.evaluate(css=>{
    const sh=document.querySelector('#atlas').attachShadow({mode:'open'});
    sh.innerHTML='<div data-testid="map-view" style="position:relative;width:700px;height:500px;background:#d6e2d9"></div>';
    const map=sh.querySelector('[data-testid="map-view"]'),style=document.createElement('style');style.textContent=css;sh.append(style);
    const places=[
      {id:'major',name:'Jérusalem',mapLabelLevel:'major',mapCategory:'ancient-city',coordinates:[200,150],coordinatePrecision:'site'},
      {id:'selected',name:'Lieu choisi',mapLabelLevel:'local',mapCategory:'summit',coordinates:[200,150],coordinatePrecision:'approximate'},
      {id:'river',name:'Jourdain',mapLabelLevel:'regional',mapCategory:'river',coordinates:[220,155],coordinatePrecision:'representative'},
      {id:'other',name:'<b>Site</b>',mapLabelLevel:'local',mapCategory:'biblical-site',coordinates:[220,150]}
    ];
    const markers={};
    for(const place of places){
      const host=document.createElement('div');host.className='map-label-host';host.style.cssText='position:absolute;width:24px;height:24px;left:'+(place.coordinates[0]-12)+'px;top:'+(place.coordinates[1]-12)+'px';
      host.append(jwsdMapMarkerElement(place,{color:'#405871'},true,place.id==='selected',place.mapLabelLevel));map.append(host);
      markers[place.id]={getElement:()=>host};
    }
    const before=JSON.stringify(places);
    jwsdMapLayoutLabels({project:c=>({x:c[0],y:c[1]})},markers,places,[],7,p=>p.id==='selected',false);
    const read=()=>places.map(p=>{
      const root=markers[p.id].getElement(),label=root.querySelector('.map-label'),symbol=root.querySelector('.jwsd-map-symbol');
      return {id:p.id,position:label.dataset.jwsdPosition,visibility:getComputedStyle(label).visibility,border:getComputedStyle(symbol).borderTopStyle,kind:root.firstChild.dataset.kind,text:label.textContent,svg:!!symbol.querySelector('svg path'),color:getComputedStyle(label).color,html:!!label.querySelector('b')};
    });
    const light=read();document.body.classList.add('theme-dark');const dark=read();
    const dense=Array.from({length:10},(_,i)=>({id:String(i),x:100,y:100,width:80,height:15,priority:10-i,required:i<2}));
    const plan=jwsdMapLabelPositions(dense);
    return {light,dark,immutable:before===JSON.stringify(places),dense:[...plan],precision:jwsdMapPrecision(places[3]).key};
  },css);
  for(const mode of [result.light,result.dark]){
    const byId=id=>mode.find(p=>p.id===id);
    assert.notEqual(byId('major').position,'hidden');assert.notEqual(byId('selected').position,'hidden');
    assert.notEqual(byId('major').position,byId('selected').position);
    assert.equal(byId('major').border,'solid');assert.equal(byId('selected').border,'dashed');assert.equal(byId('river').border,'dashed');
    assert.ok(mode.every(p=>p.svg));assert.equal(byId('other').html,false);
    assert.equal(byId('other').text,'<b>Site</b>');
    assert.equal(byId('major').color,mode===result.light?'rgb(36, 48, 60)':'rgb(241, 245, 249)');
  }
  assert.ok(result.dense.slice(0,2).every(p=>p[1]!=='hidden'));
  assert.ok(result.dense.some(p=>p[1]==='hidden'));assert.equal(result.immutable,true);assert.equal(result.precision,'unspecified');
  console.log('Map identity: distinct pictograms, explicit coordinate precision, safe names, collision priority and light/dark label contrast verified');
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});

/* Test the actual shipped renderer in Chromium using decoded vector-tile fixtures. */
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {chromium}=require(process.env.JWSD_PLAYWRIGHT);
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined,headless:true,args:['--no-sandbox']});
 try{
  const page=await browser.newPage();
  const helper=fs.readFileSync(process.argv[2],'utf8');
  await page.setContent('<canvas id="tile" width="256" height="256"></canvas>');
  await page.addScriptTag({content:helper});
  const result=await page.evaluate(()=>{
    const canvas=document.querySelector('#tile'),ctx=canvas.getContext('2d');
    const feature=(type,properties,geometry)=>({type,properties,loadGeometry:()=>geometry.map(r=>r.map(([x,y])=>({x,y})))});
    const poly=(x,y,w,h)=>[[[x,y],[x+w,y],[x+w,y+h],[x,y+h],[x,y]]];
    const point=(x,y)=>[[[x,y]]],line=(x,y,x2,y2)=>[[[x,y],[x2,y2]]];
    const layer=features=>({extent:256,length:features.length,feature:i=>features[i]});
    const tile={layers:{
      landcover:layer([feature(3,{class:'wood'},poly(0,0,50,50))]),
      building:layer([feature(3,{class:'building'},poly(60,0,30,30))]),
      water:layer([feature(3,{class:'lake'},poly(100,0,70,50))]),
      waterway:layer([feature(2,{class:'river'},line(0,80,220,80)),feature(2,{class:'stream',intermittent:1},line(0,100,220,100)),feature(2,{class:'canal'},line(0,120,220,120))]),
      water_name:layer([feature(1,{'name:fr':'Lac test'},point(125,35))]),
      place:layer([feature(1,{class:'city',name:'Ville test'},point(100,180)),feature(1,{class:'town',name:'Trop proche'},point(105,180)),feature(1,{class:'village',name:'Village test'},point(150,225))]),
      mountain_peak:layer([feature(1,{name:'Sommet test',rank:1},point(190,150))])
    }};
    const strokes=[],texts=[];
    const originalStroke=ctx.stroke.bind(ctx),originalText=ctx.fillText.bind(ctx);
    ctx.stroke=()=>{strokes.push({width:ctx.lineWidth,dash:ctx.getLineDash()});originalStroke()};
    ctx.fillText=(text,...args)=>{texts.push(text);originalText(text,...args)};
    const run=(reference,factor=1,zoom=12)=>{
      ctx.clearRect(0,0,256,256);strokes.length=0;texts.length=0;
      jwsdDrawMapVector(canvas,tile,reference,factor,0,0,zoom);
      const pixel=(x,y)=>Array.from(ctx.getImageData(x,y,1,1).data);
      return {building:pixel(70,10),water:pixel(110,10),strokes:[...strokes],texts:[...texts],alpha:ctx.globalAlpha,transform:ctx.getTransform().a};
    };
    return {physical:run(false),reference:run(true),fallback:run(true,2),overview:run(true,1,6)};
  });
  assert.equal(result.physical.building[3],0);
  assert.ok(result.reference.building[3]>0);
  assert.deepEqual(result.physical.water,[168,205,223,255]);
  assert.equal(result.physical.strokes.length,2);
  assert.equal(result.reference.strokes.length,3);
  assert.ok(result.physical.strokes[0].width>result.physical.strokes[1].width);
  assert.deepEqual(result.physical.strokes[1].dash,[3,2]);
  assert.deepEqual(result.physical.texts,[]);
  assert.ok(result.reference.texts.includes('Lac test'));
  assert.ok(result.reference.texts.includes('Ville test'));
  assert.ok(result.reference.texts.includes('Sommet test'));
  assert.ok(!result.reference.texts.includes('Trop proche'));
  assert.ok(!result.overview.texts.includes('Village test'));
  assert.deepEqual(result.fallback.texts,[]);
  assert.equal(result.reference.alpha,1);
  assert.equal(result.fallback.transform,1);
  console.log('Map renderer: hydrography, intermittent streams, modern building isolation, named reference labels, collision, zoom and cached parent rendering verified');
 }finally{await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});

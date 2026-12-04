/* Test the actual shipped terrain renderer and its Leaflet integration with real Canvas. */
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {chromium}=require(process.env.JWSD_PLAYWRIGHT);
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined,headless:true,args:['--no-sandbox']});
 try{
  const page=await browser.newPage();
  const errors=[];page.on('pageerror',err=>errors.push(String(err)));
  await page.setContent('<main></main>');
  await page.addScriptTag({content:'const Qt={GridLayer:class{constructor(options){this.options=options}}};\n'+fs.readFileSync(process.argv[2],'utf8')+'\nwindow.TerrainLayer=JwsdTerrainLayer;'});
  const result=await page.evaluate(async()=>{
    const source=document.createElement('canvas');source.width=source.height=512;
    const ctx=source.getContext('2d'),img=ctx.createImageData(512,512);
    for(let y=0;y<512;y++)for(let x=0;x<512;x++){
      const altitude=32768+(x<256?x*2:1024-x*2),i=(y*512+x)*4;
      img.data[i]=Math.floor(altitude/256);img.data[i+1]=altitude%256;img.data[i+3]=255;
    }
    ctx.putImageData(img,0,0);
    const blob=await new Promise(resolve=>source.toBlob(resolve,'image/webp',1));
    const buffer=await blob.arrayBuffer(),calls=[];
    const service={tileWithFallback:async(coords,online)=>{calls.push({coords,online});return {...coords,buffer}}};
    const draw=(layer,coords)=>new Promise(resolve=>{let count=0;layer.createTile(coords,(error,canvas)=>{count++;const d=canvas.getContext('2d').getImageData(0,0,512,512).data;let shaded=0;for(let i=3;i<d.length;i+=4)if(d[i])shaded++;resolve({error:!!error,width:canvas.width,shaded,count})})});
    const reports=[];const layer=new window.TerrainLayer(service,false,ok=>reports.push(ok));
    const tile=await draw(layer,{z:12,x:2450,y:1650});
    const fallback=new window.TerrainLayer({tileWithFallback:async()=>null},false,ok=>reports.push(ok));
    const blank=await draw(fallback,{z:12,x:2450,y:1650});
    const parent=new window.TerrainLayer({tileWithFallback:async()=>({z:11,x:1225,y:825,buffer})},false);
    const cropped=await draw(parent,{z:12,x:2450,y:1650});
    return {reports,options:layer.options,tile,blank,cropped,calls,valid:jwsdValidTerrain(buffer)};
  });
  assert.equal(result.options.maxNativeZoom,12);
  assert.equal(result.options.minZoom,3);assert.equal(result.options.pane,'atlasTerrain');assert.deepEqual(result.reports,[true,false]);
  assert.ok(result.options.attribution.includes('mapterhorn.com/attribution'));
  assert.equal(result.calls.length,1);assert.equal(result.calls[0].online,false);assert.equal(result.calls[0].coords.kind,'terrain');
  assert.equal(result.valid,true);
  assert.equal(result.tile.width,512);assert.ok(result.tile.shaded>0);assert.equal(result.tile.count,1);
  assert.equal(result.blank.shaded,0);assert.equal(result.blank.error,false);
  assert.ok(result.cropped.shaded>0);assert.deepEqual(errors,[]);
  console.log('Terrain layer: real WebP decoding, Canvas shading, cached parent, offline flag, transparent fallback and attribution verified');
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});

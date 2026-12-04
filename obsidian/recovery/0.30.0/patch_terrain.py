"""Alpha 19: optional Terrarium elevation shading, preserving all existing cache paths."""
TERRAIN_HELPER = """function jwsdTerrainUrl(z,x,y){
  return "https://tiles.mapterhorn.com/"+z+"/"+x+"/"+y+".webp";
}
function jwsdValidTerrain(buffer){
  const b=new Uint8Array(buffer);
  return b.length>=16&&b[0]===82&&b[1]===73&&b[2]===70&&b[3]===70&&b[8]===87&&b[9]===69&&b[10]===66&&b[11]===80;
}
function jwsdTerrarium(r,g,b){return r*256+g+b/256-32768}
function jwsdTerrainShade(source,width,height,z,tileY){
  if(width<2||height<2||source.length!==width*height*4)throw Error("Invalid elevation raster");
  const heights=new Float32Array(width*height),result=new Uint8ClampedArray(source.length);
  for(let i=0;i<heights.length;i++)heights[i]=jwsdTerrarium(source[i*4],source[i*4+1],source[i*4+2]);
  const latitude=Math.atan(Math.sinh(Math.PI*(1-2*(tileY+.5)/2**z)));
  const meters=Math.max(.1,40075016.686*Math.cos(latitude)/(2**z*width));
  const baseline=Math.SQRT1_2,lightX=-.5,lightY=-.5,lightZ=baseline;
  for(let y=0;y<height;y++)for(let x=0;x<width;x++){
    const i=y*width+x,k=i*4;
    if(!source[k+3])continue;
    const left=Math.max(0,x-1),right=Math.min(width-1,x+1),top=Math.max(0,y-1),bottom=Math.min(height-1,y+1);
    const dx=(heights[y*width+right]-heights[y*width+left])/((right-left)*meters);
    const dy=(heights[bottom*width+x]-heights[top*width+x])/((bottom-top)*meters);
    const normal=Math.hypot(dx,dy,1);
    const illumination=(-dx*lightX-dy*lightY+lightZ)/normal;
    const delta=illumination-baseline;
    if(delta<0){result[k]=45;result[k+1]=39;result[k+2]=30;result[k+3]=Math.min(72,-delta*110)}
    else{result[k]=255;result[k+1]=250;result[k+2]=231;result[k+3]=Math.min(50,delta*135)}
  }
  return result;
}
"""
TERRAIN_LAYER = """class JwsdTerrainLayer extends Qt.GridLayer{
  constructor(service,online,report){
    super({tileSize:256,maxNativeZoom:12,maxZoom:19,minZoom:3,pane:report?"atlasTerrain":"tilePane",className:"jwsd-terrain-tile-layer",attribution:'<a href="https://mapterhorn.com/attribution" target="_blank" rel="noopener noreferrer">© Mapterhorn</a>'});
    this.service=service;this.online=online;this.report=report;
  }
  createTile(coords,done){
    const output=document.createElement("canvas");
    output.width=output.height=512;output.style.width=output.style.height="256px";
    let drawn=false,finished=false;
    const finish=()=>{if(finished)return;finished=true;this.report?.(drawn);done(void 0,output)};
    this.service.tileWithFallback({...coords,kind:"terrain"},this.online).then(result=>{
      if(!result){finish();return}
      const url=URL.createObjectURL(new Blob([result.buffer],{type:"image/webp"})),image=new Image();
      image.onload=()=>{
        try{
          if(image.naturalWidth!==512||image.naturalHeight!==512)throw Error("Unexpected terrain dimensions");
          const source=document.createElement("canvas");source.width=source.height=512;
          const ctx=source.getContext("2d",{willReadFrequently:true});
          if(!ctx)return;
          ctx.drawImage(image,0,0);
          const pixels=ctx.getImageData(0,0,512,512);
          pixels.data.set(jwsdTerrainShade(pixels.data,512,512,result.z,result.y));
          ctx.putImageData(pixels,0,0);
          const factor=2**(coords.z-result.z),size=512/factor;
          const dest=output.getContext("2d");if(!dest)return;
          dest.drawImage(source,(coords.x-result.x*factor)*size,(coords.y-result.y*factor)*size,size,size,0,0,512,512);drawn=true;
        }catch{/* Original Natural Earth layer remains underneath. */}
        finally{URL.revokeObjectURL(url);finish()}
      };
      image.onerror=()=>{URL.revokeObjectURL(url);finish()};
      image.src=url;
    }).catch(finish);
    return output;
  }
}
"""
def patch_terrain(bundle: bytes) -> bytes:
    s=bundle.decode()
    def once(old,new):
        nonlocal s
        if s.count(old)!=1: raise ValueError(f'Terrain anchor count {s.count(old)}: {old[:120]}')
        s=s.replace(old,new,1)
    once('class hk{constructor(e,a){this.app=e,this.folder=a',
         TERRAIN_LAYER+'class hk{constructor(e,a){this.app=e,this.folder=a')
    once('...i==="natural-relief"?[new Ik(this,n)]:[],new mk(this,n,i==="light-map")',
         '...i==="natural-relief"||i==="terrain-detail"?[new Ik(this,n)]:[],new mk(this,n,i==="light-map"),...i==="terrain-detail"?[new JwsdTerrainLayer(this,n,report)]:[]')
    once('this.createLayer=(i,n)=>Qt.layerGroup','this.createLayer=(i,n,report)=>Qt.layerGroup')
    once('const l=e.kind==="vector"?o.version:"natural-earth-2",d=this.path(\x60tiles/\x24{l}/\x24{e.z}/\x24{n}/\x24{e.y}.\x24{e.kind==="vector"?"pbf":"png"}\x60)',
         'const l=e.kind==="vector"?o.version:e.kind==="terrain"?"mapterhorn-dem-1":"natural-earth-2",d=this.path(\x60tiles/\x24{l}/\x24{e.z}/\x24{n}/\x24{e.y}.\x24{e.kind==="vector"?"pbf":e.kind==="terrain"?"webp":"png"}\x60)')
    once(':\x60https://tiles.openfreemap.org/natural_earth/ne2sr/\x24{e.z}/\x24{n}/\x24{e.y}.png\x60,h=await Y.requestUrl',
         ':e.kind==="terrain"?jwsdTerrainUrl(e.z,n,e.y):\x60https://tiles.openfreemap.org/natural_earth/ne2sr/\x24{e.z}/\x24{n}/\x24{e.y}.png\x60,h=await Y.requestUrl')
    once('else if(new Uint8Array(y)[0]!==137)throw new Error("Le serveur n’a pas renvoyé une image de carte.")',
         'else if(e.kind==="terrain"?!jwsdValidTerrain(y):new Uint8Array(y)[0]!==137)throw new Error("Le serveur n’a pas renvoyé une image de carte valide.")')
    once('this.publish({error:v instanceof Error?v.message:"Une tuile est indisponible."}),v',
         '(e.kind!=="terrain"&&this.publish({error:v instanceof Error?v.message:"Une tuile est indisponible."})),v')
    # Cache clearing must include terrain images, not other vault files.
    start=s.index('async clear(){',s.index('class hk{'))
    end=s.index('dispose()',start)
    part=s[start:end]
    assert part.count(r'\.(pbf|png)$')==1, 'Terrain cache clear anchor missing'
    s=s[:start]+part.replace(r'\.(pbf|png)$',r'\.(pbf|png|webp)$',1)+s[end:]
    once('Relief général, hydrographie et paysages','Relief détaillé si disponible, hydrographie et paysages')
    once('Géographie actuelle : le relief et les rivages ne constituent pas une reconstitution de l’époque biblique.',
         'Géographie actuelle, pas une reconstitution antique. Relief Mapterhorn si disponible ; les zones consultées sont mises en cache.')
    return (s+'\n'+TERRAIN_HELPER+'\n').encode()

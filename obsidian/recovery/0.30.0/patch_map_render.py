"""Alpha 18: render existing cached vector geometry more faithfully; no new network provider."""
MAP_RENDER_HELPER = """function jwsdDrawMapVector(canvas,tile,reference,factor=1,offsetX=0,offsetY=0,zoom=0){
  const ctx=canvas.getContext("2d");if(!ctx)return;
  const size=canvas.width,ratio=size/256;
  ctx.save();
  try{
    ctx.setTransform(factor,0,0,factor,-offsetX*size,-offsetY*size);
    ctx.lineJoin="round";ctx.lineCap="round";
    const layers=reference?["landcover","landuse","building","water","waterway"]:["landcover","water","waterway"];
    for(const name of layers){
      const layer=tile.layers[name];if(!layer)continue;
      const scale=size/layer.extent;
      for(let index=0;index<layer.length;index++){
        const feature=layer.feature(index),p=feature.properties||{},kind=String(p.class||"");
        if(name==="waterway"&&!reference&&["canal","ditch","drain"].includes(kind))continue;
        if(name==="waterway"&&["tunnel"].includes(p.brunnel))continue;
        if(name==="water"&&!reference&&["dock","canal"].includes(kind))continue;
        ctx.beginPath();
        for(const ring of feature.loadGeometry())ring.forEach((point,i)=>i===0?ctx.moveTo(point.x*scale,point.y*scale):ctx.lineTo(point.x*scale,point.y*scale));
        if(feature.type===3){
          const fill=name==="water"?"#a8cddf":name==="building"?"#d1cbc0":name==="landcover"?({wood:"#a9bda0",forest:"#a9bda0",grass:"#d6ddbd",sand:"#e7d8b7",wetland:"#b9d1c2",rock:"#c9c4b8",ice:"#edf1ef"}[kind]||"#dce1c7"):"#e5e0d6";
          ctx.globalAlpha=name==="water"?1:reference?(name==="building"?.8:.85):.3;
          ctx.fillStyle=fill;ctx.fill("evenodd");
        }
        if(feature.type===2&&name==="waterway"){
          ctx.globalAlpha=.94;ctx.strokeStyle="#548ea8";
          ctx.lineWidth=(kind==="river"?1.5:kind==="canal"?1.05:kind==="stream"?.8:.55)*ratio/factor;
          ctx.setLineDash(p.intermittent===1||p.intermittent===true||p.intermittent==="yes"?[3*ratio/factor,2*ratio/factor]:[]);
          ctx.stroke();ctx.setLineDash([]);
        }
      }
    }
    // Text is drawn only on the contemporary reference map, at native tile resolution.
    // Suppress cross-tile labels and local collisions; never invent geographical names.
    if(!reference||factor!==1)return;
    const occupied=[],labels=[];
    for(const name of ["water_name","mountain_peak","place"]){
      const layer=tile.layers[name];if(!layer)continue;
      for(let index=0;index<layer.length;index++){
        const feature=layer.feature(index),p=feature.properties||{},kind=String(p.class||"");
        if(feature.type!==1)continue;
        if(name==="mountain_peak"&&(zoom<9||Number(p.rank||1)>4))continue;
        if(name==="place"&&(!["city","town","village"].includes(kind)||zoom<(kind==="city"?6:kind==="town"?9:11)))continue;
        if(name==="water_name"&&zoom<6)continue;
        const text=String(p["name:fr"]||p.name_fr||p.name_int||p.name_en||p.name||"").trim();
        if(!text||text.length>64)continue;
        const point=feature.loadGeometry()[0]?.[0];if(!point)continue;
        const x=point.x*size/layer.extent,y=point.y*size/layer.extent;
        labels.push({text,x,y,kind,name,rank:Number(p.rank||99)});
      }
    }
    const priority=l=>l.name==="water_name"?0:l.name==="place"?(l.kind==="city"?1:l.kind==="town"?2:3):4;
    labels.sort((a,b)=>priority(a)-priority(b)||a.rank-b.rank||a.text.localeCompare(b.text));
    ctx.globalAlpha=1;ctx.textAlign="center";ctx.textBaseline="middle";
    for(const label of labels){
      const fontSize=(label.name==="water_name"?10:label.kind==="city"?12:10)*ratio;
      ctx.font=(label.name==="water_name"?"italic 500 ":"500 ")+fontSize+"px system-ui, sans-serif";
      const width=ctx.measureText(label.text).width+8*ratio,height=fontSize+6*ratio;
      const b={left:label.x-width/2,right:label.x+width/2,top:label.y-height/2,bottom:label.y+height/2};
      if(b.left<2*ratio||b.top<2*ratio||b.right>size-2*ratio||b.bottom>size-2*ratio||occupied.some(o=>b.left<o.right&&b.right>o.left&&b.top<o.bottom&&b.bottom>o.top))continue;
      occupied.push(b);
      ctx.strokeStyle="#f6f3eb";ctx.lineWidth=2.8*ratio;
      ctx.fillStyle=label.name==="water_name"?"#35677d":label.name==="mountain_peak"?"#645f54":"#53616b";
      ctx.strokeText(label.text,label.x,label.y);ctx.fillText(label.text,label.x,label.y);
    }
  }finally{ctx.restore()}
}
"""
def patch_map_render(bundle: bytes) -> bytes:
    s=bundle.decode()
    def once(old,new):
        nonlocal s
        if s.count(old)!=1: raise ValueError(f'Map render anchor count {s.count(old)}: {old[:120]}')
        s=s.replace(old,new,1)
    start=s.index('function uk(t,e,a,i=1,n=0,o=0){')
    end=s.index('class mk extends Qt.GridLayer',start)
    assert '["landcover","landuse","water","waterway","building"]' in s[start:end]
    s=s[:start]+'function uk(t,e,a,i=1,n=0,o=0,z=0){return jwsdDrawMapVector(t,new Dw(new kw(new Uint8Array(e))),a,i,n,o,z)}'+s[end:]
    once('uk(i,o.buffer,this.light,l,e.x-o.x*l,e.y-o.y*l)','uk(i,o.buffer,this.light,l,e.x-o.x*l,e.y-o.y*l,e.z)')
    once('["natural-relief","Relief naturel",Q?"Natural Earth et OpenFreeMap":"Sans routes modernes",Nh],["light-map","Carte claire",Q?"Fond clair OpenFreeMap":"Fond CartoDB",kA]',
         '["natural-relief","Fond physique",Q?"Relief général, hydrographie et paysages":"Sans routes modernes",Nh],["light-map","Repérage actuel",Q?"Noms géographiques et repères contemporains":"Fond CartoDB actuel",kA]')
    once('I.jsx("legend",{className:"text-sm font-semibold text-[var(--color-ink)]",children:"Fond de carte"}),I.jsx("div",{role:"radiogroup","aria-label":"Fond de carte",className:"mt-2 grid grid-cols-2 gap-2"',
         'I.jsx("legend",{className:"text-sm font-semibold text-[var(--color-ink)]",children:"Fond de carte"}),I.jsx("p",{className:"jwsd-map-source-note",children:"Géographie actuelle : le relief et les rivages ne constituent pas une reconstitution de l’époque biblique."}),I.jsx("div",{role:"radiogroup","aria-label":"Fond de carte",className:"mt-2 grid grid-cols-2 gap-2"')
    once('children:v?_==="natural-relief"?"Relief naturel":"Carte claire":h?"Carte hors connexion":"Repères hors connexion"',
         'children:Q||v?_==="natural-relief"?"Fond physique":"Repérage actuel":h?"Carte hors connexion":"Repères hors connexion"')
    return (s+'\n'+MAP_RENDER_HELPER+'\n').encode()

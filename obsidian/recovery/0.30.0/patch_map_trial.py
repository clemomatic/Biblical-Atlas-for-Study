"""Alpha 21.1 — keep cluster controls reachable and lay out labels within the actual panel."""
MAP_TRIAL_HELPER = """function jwsdMapClusterOffset(group,anchors,previous,project){
  const origin=project(group.coordinates),obstacles=[...anchors.map(p=>project(p.coordinates)),...previous];
  const candidates=[[0,0]];
  for(const distance of [38,56,74,92])for(let i=0;i<8;i++){const angle=i*Math.PI/4;candidates.push([Math.round(Math.cos(angle)*distance),Math.round(Math.sin(angle)*distance)])}
  let best=candidates[0],bestScore=Infinity;
  for(const [dx,dy] of candidates){
    const x=origin.x+dx,y=origin.y+dy;
    const score=obstacles.reduce((sum,p)=>sum+Math.max(0,34-Math.hypot(x-p.x,y-p.y))**2,0);
    if(score<bestScore){best=[dx,dy];bestScore=score}
    if(score===0)break;
  }
  return {dx:best[0],dy:best[1],x:origin.x+best[0],y:origin.y+best[1]};
}
function jwsdMapTrialLabelPlan(items,obstacles=[],bounds=null){
  const occupied=[...obstacles],result=new Map();
  const overlap=(a,b)=>Math.max(0,Math.min(a.right,b.right)-Math.max(a.left,b.left))*Math.max(0,Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top));
  const sorted=[...items].sort((a,b)=>b.priority-a.priority||String(a.id).localeCompare(String(b.id)));
  for(const item of sorted){
    const {x,y,width:w,height:h}=item;
    const offsets=[["below",0,15+h/2],["above",0,-15-h/2],["right",15+w/2,0],["left",-15-w/2,0]];
    if(item.required)for(const radius of [34,52,72,96,124,156])for(let i=0;i<8;i++){
      const angle=i*Math.PI/4,dx=Math.round(Math.cos(angle)*(radius+w/2)),dy=Math.round(Math.sin(angle)*(radius+h/2));
      offsets.push(["offset-"+radius+"-"+i,dx,dy]);
    }
    let best=null;
    for(const [pos,dx,dy] of offsets){
      const box={left:x+dx-w/2,right:x+dx+w/2,top:y+dy-h/2,bottom:y+dy+h/2};
      const collision=occupied.reduce((sum,o)=>sum+overlap(box,o),0);
      const outside=bounds?Math.max(0,w*h-overlap(box,bounds)):0;
      const score=collision+outside*3;
      if(!best||score<best.score)best={pos,dx,dy,box,score};
      if(score===0)break;
    }
    if(!item.required&&best.score>0){result.set(item.id,{pos:"hidden"});continue}
    result.set(item.id,best);occupied.push(best.box);
  }
  return result;
}
function jwsdMapTrialLayout(map,markers,places,clusters,zoom,context,force){
  if(!map)return;
  const items=[],obstacles=[],size=map.getSize();
  const bounds={left:3,top:3,right:Math.max(3,size.x-3),bottom:Math.max(3,size.y-3)};
  for(const place of places){
    const marker=markers[place.id],root=marker?.getElement?.();
    if(!root)continue;
    const p=map.latLngToContainerPoint(place.coordinates),x=p.x,y=p.y;
    const label=root.querySelector(".map-label");
    root.querySelector(".jwsd-map-label-leader")?.remove();
    if(label){label.style.removeProperty("--jwsd-label-x");label.style.removeProperty("--jwsd-label-y");label.removeAttribute("data-jwsd-position");label.removeAttribute("data-jwsd-offset");}
    if(x<-16||y<-16||x>size.x+16||y>size.y+16)continue;
    obstacles.push({left:x-12,right:x+12,top:y-12,bottom:y+12});
    if(!label)continue;
    const level=place.mapLabelLevel||"local",priority=context(place)?100:level==="major"?80:level==="regional"?60:level==="study"?40:20;
    const width=label.offsetWidth||Math.min(180,Math.max(24,place.name.length*7)),height=label.offsetHeight||15;
    items.push({id:place.id,x,y,width:width+4,height:height+3,priority,required:context(place)||level==="major"||force,label,root});
  }
  for(const group of clusters){
    const p=map.latLngToContainerPoint(group.coordinates),dx=group.displayOffset?.dx||0,dy=group.displayOffset?.dy||0;
    obstacles.push({left:p.x+dx-17,right:p.x+dx+17,top:p.y+dy-17,bottom:p.y+dy+17});
  }
  const plan=jwsdMapTrialLabelPlan(items,obstacles,bounds);
  for(const item of items){
    const placement=plan.get(item.id);
    item.label.dataset.jwsdPosition=placement.pos;
    if(placement.pos!=="hidden"){
      item.label.dataset.jwsdOffset="true";
      item.label.style.setProperty("--jwsd-label-x",placement.dx+"px");
      item.label.style.setProperty("--jwsd-label-y",placement.dy+"px");
      if(item.required)item.label.dataset.jwsdRequired="true";
      if(placement.pos.startsWith("offset-")){
        const line=document.createElement("span");line.className="jwsd-map-label-leader";line.setAttribute("aria-hidden","true");
        const distance=Math.hypot(placement.dx,placement.dy),angle=Math.atan2(placement.dy,placement.dx);
        line.style.width=Math.max(0,distance-12)+"px";line.style.transform="rotate("+angle+"rad) translateX(12px)";
        item.root.querySelector(".jwsd-map-symbol-host")?.prepend(line);
      }
    }
  }
}
"""
def patch_map_trial(bundle: bytes) -> bytes:
    s=bundle.decode()
    def once(old,new):
        nonlocal s
        if s.count(old)!=1: raise ValueError(f'Map trial anchor count {s.count(old)}: {old[:120]}')
        s=s.replace(old,new,1)
    # Cluster offset is display-only, with stable underlying coordinates and popup anchor.
    once('for(const group of jwsdGroups.clusters){\n           const count=group.places.length,marker=',
         'const jwsdClusterPositions=[];for(const group of jwsdGroups.clusters){\n           const offset=jwsdMapClusterOffset(group,jwsdGroups.anchors,jwsdClusterPositions,coords=>jwsdMap.project(coords,be));group.displayOffset=offset;jwsdClusterPositions.push(offset);const count=group.places.length,marker=')
    once('iconSize:[32,32],iconAnchor:[16,16]})',
         'iconSize:[32,32],iconAnchor:[16-offset.dx,16-offset.dy],popupAnchor:[offset.dx,offset.dy-16]})')
    # Recalculate on actual Leaflet pan and resize without rebuilding markers.
    once('jwsdMapLayoutLabels(jwsdMap,Z.current,jwsdGroups.anchors,jwsdGroups.clusters,be,place=>jwsdMapContextPlace(place,a,i,n),!!we||!!y)},[t,a,i,n,o,p,be,d,y,l])',
         'const jwsdRelayout=()=>jwsdMapTrialLayout(jwsdMap,Z.current,jwsdGroups.anchors,jwsdGroups.clusters,be,place=>jwsdMapContextPlace(place,a,i,n),!!we||!!y);jwsdRelayout();jwsdMap?.on("moveend resize",jwsdRelayout);return()=>jwsdMap?.off("moveend resize",jwsdRelayout)},[t,a,i,n,o,p,be,d,y,l])')
    return (s+'\n'+MAP_TRIAL_HELPER+'\n').encode()

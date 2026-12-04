"""Alpha 21: cartographic symbol system and label placement. Coordinates never change."""
MAP_IDENTITY_HELPER = """const jwsdMapGlyphs={
 city:"M3 19V9h5V5h8v4h5v10H3 M9 19v-5h6v5",
 site:"M12 3 21 12 12 21 3 12Z M12 9v6",
 mountain:"M2 19 10 5 15 13 18 9 23 19H2 M7 10l3 2 3-2",
 river:"M2 8c5-6 7 6 12 0s7 0 8 0 M2 15c5-6 7 6 12 0s7 0 8 0",
 water:"M3 9c5 0 5-4 9-4s4 4 9 4v7c-5 0-5 3-9 3s-4-3-9-3Z M6 13h12",
 spring:"M12 3c-2 4-6 8-6 12a6 6 0 0 0 12 0c0-4-4-8-6-12Z",
 stage:"M5 20V4 M5 5h14l-3 5 3 5H5",
 refuge:"M12 3 21 7v5c0 5-5 8-9 10-4-2-9-5-9-10V7Z M9 12l2 2 4-4",
 levite:"M3 20h18 M5 18V8h14v10 M3 8l9-5 9 5 M9 11v7 M15 11v7"
};
function jwsdMapKind(place){
  return ({"ancient-city":"city","both-scriptures":"city","hebrew-scriptures":"site","greek-scriptures":"site","biblical-site":"site","levitical-city":"levite","refuge-city":"refuge","exodus-stage":"stage","summit":"mountain","wadi":"river","river":"river","body-of-water":"water","spring":"spring"})[place.mapCategory]||"site";
}
function jwsdMapPrecision(place){
  const precision=place.coordinatePrecision;
  if(precision==="approximate")return {key:"approximate",label:"Position approximative"};
  if(precision==="representative")return {key:"representative",label:"Position représentative d’une zone"};
  if(precision==="cartographic")return {key:"cartographic",label:"Position cartographique"};
  if(precision==="site")return {key:"site",label:"Position de site renseignée"};
  return {key:"unspecified",label:"Précision géographique non renseignée"};
}
function jwsdMapMarkerElement(place,style,showLabel,highlight,level,studyCount=0){
  const root=document.createElement("div");root.className="atlas-map-marker-host jwsd-map-symbol-host";
  const kind=jwsdMapKind(place),precision=jwsdMapPrecision(place);
  root.dataset.kind=kind;root.dataset.precision=precision.key;root.dataset.level=level;if(studyCount){root.dataset.studyLinked=String(studyCount);root.title=studyCount+" note(s) d’étude reliée(s)"}
  if(highlight)root.dataset.selected="true";
  const symbol=document.createElement("span");symbol.className="jwsd-map-symbol";symbol.setAttribute("aria-hidden","true");
  if(typeof style?.color==="string"&&CSS.supports("color",style.color))symbol.style.setProperty("--jwsd-map-symbol-color",style.color);
  const svg=document.createElementNS("http://www.w3.org/2000/svg","svg");
  svg.setAttribute("viewBox","0 0 24 24");svg.setAttribute("fill","none");svg.setAttribute("stroke","currentColor");svg.setAttribute("stroke-width","1.8");svg.setAttribute("stroke-linecap","round");svg.setAttribute("stroke-linejoin","round");
  const path=document.createElementNS("http://www.w3.org/2000/svg","path");path.setAttribute("d",jwsdMapGlyphs[kind]);svg.append(path);symbol.append(svg);root.append(symbol);
  if(showLabel){
    const label=document.createElement("span");label.className="map-label map-label--"+level;
    if(["river","water","mountain","spring"].includes(kind))label.classList.add("map-label--natural");
    label.textContent=place.name;
    root.append(label);
  }
  return root;
}
function jwsdMapLabelPositions(items,obstacles=[]){
  const intersects=(a,b)=>a.left<b.right&&a.right>b.left&&a.top<b.bottom&&a.bottom>b.top;
  const occupied=[...obstacles],result=new Map();
  const order=[...items].sort((a,b)=>b.priority-a.priority||String(a.id).localeCompare(String(b.id)));
  for(const item of order){
    const {x,y,width:w,height:h}=item, gap=15;
    const boxes=[
      ["below",{left:x-w/2,right:x+w/2,top:y+gap,bottom:y+gap+h}],
      ["above",{left:x-w/2,right:x+w/2,top:y-gap-h,bottom:y-gap}],
      ["right",{left:x+gap,right:x+gap+w,top:y-h/2,bottom:y+h/2}],
      ["left",{left:x-gap-w,right:x-gap,top:y-h/2,bottom:y+h/2}]
    ];
    const scored=boxes.map(([pos,box])=>({pos,box,score:occupied.reduce((sum,o)=>sum+(o.id===item.id?0:intersects(box,o)?Math.max(0,Math.min(box.right,o.right)-Math.max(box.left,o.left))*Math.max(0,Math.min(box.bottom,o.bottom)-Math.max(box.top,o.top)):0),0)}));
    scored.sort((a,b)=>a.score-b.score);
    const best=scored[0];
    if(best.score>0&&!item.required){result.set(item.id,"hidden");continue;}
    result.set(item.id,best.pos);occupied.push({...best.box,id:item.id});
  }
  return result;
}
function jwsdMapLayoutLabels(map,markers,places,clusters,zoom,context,force){
  if(!map)return;
  const items=[],obstacles=[];
  for(const place of places){
    const marker=markers[place.id],root=marker?.getElement?.();
    if(!root)continue;
    const p=map.project(place.coordinates,zoom),x=p.x,y=p.y;
    obstacles.push({id:place.id,left:x-11,right:x+11,top:y-11,bottom:y+11});
    const label=root.querySelector(".map-label");if(!label)continue;
    const level=place.mapLabelLevel||"local",priority=context(place)?100:level==="major"?80:level==="regional"?60:level==="study"?40:20;
    const width=label.offsetWidth||Math.min(180,Math.max(24,place.name.length*7)),height=label.offsetHeight||15;
    items.push({id:place.id,x,y,width:width+4,height:height+2,priority,required:context(place)||level==="major"||force,label});
  }
  for(const group of clusters){const p=map.project(group.coordinates,zoom);obstacles.push({left:p.x-16,right:p.x+16,top:p.y-16,bottom:p.y+16});}
  const positions=jwsdMapLabelPositions(items,obstacles);
  for(const item of items)item.label.dataset.jwsdPosition=positions.get(item.id)||"below";
}
function jwsdMapSymbolKey(){
  return I.jsxs("details",{className:"jwsd-map-symbol-key",children:[I.jsx("summary",{children:"Symboles et précision géographique"}),I.jsx("div",{className:"jwsd-map-symbol-key-grid",children:[["city","Ville"],["site","Site biblique"],["mountain","Montagne"],["river","Cours d’eau"],["water","Étendue d’eau"],["spring","Source"],["stage","Étape"],["refuge","Ville de refuge"],["levite","Ville lévitique"]].map(([kind,label])=>I.jsxs("span",{children:[I.jsx("svg",{viewBox:"0 0 24 24",fill:"none",stroke:"currentColor",strokeWidth:1.8,strokeLinecap:"round",strokeLinejoin:"round","aria-hidden":"true",children:I.jsx("path",{d:jwsdMapGlyphs[kind]})}),label]},kind))}),I.jsxs("p",{children:[I.jsx("span",{className:"jwsd-map-precision-example",children:"≈"})," Contour discontinu : position approximative ou représentative. Aucun contour ne signifie pas une certitude absolue."]})]});
}
"""
def patch_map_identity(bundle: bytes) -> bytes:
    s=bundle.decode()
    def once(old,new):
        nonlocal s
        if s.count(old)!=1: raise ValueError(f'Map identity anchor count {s.count(old)}: {old[:120]}')
        s=s.replace(old,new,1)
    start=s.index('qa=\x60\n        <div class="atlas-map-marker-host">')
    end=s.index(',We=Qt.marker(ge.coordinates',start)
    assert 'jn(ge.name)' in s[start:end]
    s=s[:start]+'qa=jwsdMapMarkerElement(ge,da,Re,jwsdMapContextPlace(ge,a,i,n),ta)'+s[end:]
    once('title:y?\x60Déplacer \x24{ge.name}\x60:ge.name,icon:Qt.divIcon({html:qa,className:"map-label-host",iconSize:[18,18],iconAnchor:[9,9]})',
         'title:y?\x60Déplacer \x24{ge.name}\x60:ge.name+" · "+jwsdMapPrecision(ge).label,alt:ge.name+" · "+jwsdMapPrecision(ge).label,icon:Qt.divIcon({html:qa,className:"map-label-host",iconSize:[24,24],iconAnchor:[12,12]})')
    once('We.bindTooltip(jn(ge.name),{direction:"top",offset:[0,-8]})',
         'We.bindTooltip(jn(ge.name+" · "+jwsdMapPrecision(ge).label),{direction:"top",offset:[0,-12]})')
    once('Z.current[ge.id]=We})},[t,a,i,n,o,p,be,d,y])',
         'Z.current[ge.id]=We});jwsdMapLayoutLabels(jwsdMap,Z.current,jwsdGroups.anchors,jwsdGroups.clusters,be,place=>jwsdMapContextPlace(place,a,i,n),!!we||!!y)},[t,a,i,n,o,p,be,d,y,l])')
    once('I.jsx("p",{className:"jwsd-map-source-note",children:"Géographie actuelle, pas une reconstitution antique. Relief Mapterhorn si disponible ; les zones consultées sont mises en cache."})',
         'I.jsx("p",{className:"jwsd-map-source-note",children:"Géographie actuelle, pas une reconstitution antique. Relief Mapterhorn si disponible ; les zones consultées sont mises en cache."}),I.jsx(jwsdMapSymbolKey,{})')
    return (s+'\n'+MAP_IDENTITY_HELPER+'\n').encode()

"""Alpha 20: protect major places, selected context and route steps before clustering."""
MAP_DISCOVERY_HELPER = """function jwsdMapContextPlace(place,selected,event,route){
  return Boolean(place.id===selected?.id||event?.associatedLocationIds?.includes(place.id)||route?.associatedPlaceIds?.includes(place.id)||route?.points?.some(step=>step.placeId===place.id||(!step.placeId&&step.coordinates?.[0]===place.coordinates?.[0]&&step.coordinates?.[1]===place.coordinates?.[1])));
}
function jwsdMapProtected(place,zoom,selected,event,route,query,editing){
  return Boolean(editing||query||jwsdMapContextPlace(place,selected,event,route)||place.mapLabelLevel==="major"||(place.mapLabelLevel==="regional"&&zoom>=6));
}
function jwsdMapGroups(places,project,zoom,protectedPlace){
  const anchors=[],groups=[],seen=new Set();
  const levels={major:0,regional:1,study:2,local:3};
  const radius=46;
  const sorted=[...places].sort((a,b)=>(levels[a.mapLabelLevel??"local"]??3)-(levels[b.mapLabelLevel??"local"]??3)||String(a.id).localeCompare(String(b.id)));
  for(const place of sorted){
    if(!place.id||seen.has(place.id)||!Array.isArray(place.coordinates)||!place.coordinates.every(Number.isFinite))continue;
    seen.add(place.id);
    if(protectedPlace(place)){anchors.push(place);continue}
    const p=project(place.coordinates);
    if(!Number.isFinite(p.x)||!Number.isFinite(p.y)){anchors.push(place);continue}
    let group=groups.find(g=>Math.hypot(g.x-p.x,g.y-p.y)<=radius);
    if(!group){group={x:p.x,y:p.y,places:[]};groups.push(group)}
    group.places.push(place);
  }
  const clusters=[];
  for(const group of groups){
    if(group.places.length===1){anchors.push(group.places[0]);continue}
    // Bounded clusters use an actual member as the centre; no invented site.
    const center=group.places[0].coordinates;
    clusters.push({coordinates:center,places:group.places});
  }
  return {anchors,clusters};
}
function jwsdMapClusterPopup(group,onSelect,onZoom){
  const root=document.createElement("div");root.className="jwsd-map-cluster-list";root.setAttribute("role","group");root.setAttribute("aria-label","Lieux à explorer");
  const title=document.createElement("strong");title.textContent=group.places.length+" lieux à explorer";root.append(title);
  if(onZoom){const zoom=document.createElement("button");zoom.type="button";zoom.className="jwsd-map-cluster-zoom";zoom.textContent="Agrandir cette zone";zoom.addEventListener("click",onZoom);root.append(zoom)}
  for(const place of group.places){
    const button=document.createElement("button");button.type="button";button.textContent=place.name;
    button.addEventListener("click",()=>onSelect(place));root.append(button);
  }
  return root;
}
"""

def patch_map_discovery(bundle: bytes) -> bytes:
    s=bundle.decode()
    def once(old,new):
        nonlocal s
        if s.count(old)!=1: raise ValueError(f'Map discovery anchor count {s.count(old)}: {old[:120]}')
        s=s.replace(old,new,1)
    once('if(a?.id!==ge.id&&!Rg(ge.startYear,ge.endYear,o)||i?.associatedLocationIds?.length&&!i.associatedLocationIds.includes(ge.id))return!1;const Te=ge.mapLabelLevel||"local",pa=i?.associatedLocationIds?.includes(ge.id)||!1;return!we&&a?.id!==ge.id&&!pa&&be<Sg[Te]?!1:we?',
         'if(jwsdMapContextPlace(ge,a,i,n))return!0;if(!Rg(ge.startYear,ge.endYear,o)||i?.associatedLocationIds?.length&&!i.associatedLocationIds.includes(ge.id))return!1;return we?')
    once('qe(re.length),re.sort((ge,Te)=>ge.id===a?.id?1:Te.id===a?.id?-1:0).forEach(ge=>{',
         '''qe(re.length);const jwsdMap=M.current,jwsdGroups=jwsdMap?jwsdMapGroups(re,coords=>jwsdMap.project(coords,be),be,place=>jwsdMapProtected(place,be,a,i,n,we,y)):{anchors:re,clusters:[]};
         for(const group of jwsdGroups.clusters){
           const count=group.places.length,marker=Qt.marker(group.coordinates,{title:count+" lieux à explorer",alt:count+" lieux à explorer",keyboard:true,zIndexOffset:-500,icon:Qt.divIcon({className:"jwsd-map-cluster-host",html:'<span class="jwsd-map-cluster-count">+'+count+'</span>',iconSize:[32,32],iconAnchor:[16,16]})});
           marker.bindPopup(()=>jwsdMapClusterPopup(group,place=>{jwsdMap.closePopup();d(place)},be<Math.min(19,jwsdMap.getMaxZoom())?()=>{jwsdMap.closePopup();jwsdMap.setView(group.coordinates,Math.min(be+2,19,jwsdMap.getMaxZoom()))}:null),{maxWidth:270});
           marker.addTo(oe);
         }
         jwsdGroups.anchors.sort((ge,Te)=>ge.id===a?.id?1:Te.id===a?.id?-1:0).forEach(ge=>{''')
    once('Re=be>=Sg[ta]||Te,Ve=',
         'Re=ta==="major"||be>=Sg[ta]||jwsdMapContextPlace(ge,a,i,n)||!!we||!!y,Ve=')
    once('Qt.marker(ge.coordinates,{draggable:!!y,title:y?',
         'Qt.marker(ge.coordinates,{draggable:!!y,zIndexOffset:jwsdMapContextPlace(ge,a,i,n)?2000:ge.mapLabelLevel==="major"?1000:ge.mapLabelLevel==="regional"?500:0,title:y?')
    once('Z.current[ge.id]=We})},[t,a,i,o,p,be,d,y])',
         'Z.current[ge.id]=We})},[t,a,i,n,o,p,be,d,y])')
    return (s+'\n'+MAP_DISCOVERY_HELPER+'\n').encode()

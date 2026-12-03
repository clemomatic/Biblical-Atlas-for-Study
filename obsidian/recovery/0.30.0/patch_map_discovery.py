"""Alpha 20: protect major places, selected context and route steps before clustering."""
MAP_DISCOVERY_HELPER = """function jwsdMapProtected(place,zoom,selected,event,route,query,editing){
  return Boolean(editing||query||place.id===selected?.id||event?.associatedLocationIds?.includes(place.id)||route?.associatedPlaceIds?.includes(place.id)||route?.points?.some(step=>step.placeId===place.id||(!step.placeId&&step.coordinates?.[0]===place.coordinates?.[0]&&step.coordinates?.[1]===place.coordinates?.[1]))||place.mapLabelLevel==="major"||(place.mapLabelLevel==="regional"&&zoom>=6));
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
function jwsdMapClusterPopup(group,onSelect){
  const root=document.createElement("div");root.className="jwsd-map-cluster-list";
  const title=document.createElement("strong");title.textContent=group.places.length+" lieux à explorer";root.append(title);
  for(const place of group.places){
    const button=document.createElement("button");button.type="button";button.textContent=place.name;
    button.addEventListener("click",()=>onSelect(place));root.append(button);
  }
  return root;
}
"""

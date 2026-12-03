"""Discovery hints represent hidden point records, never synthetic historical events."""
DISCOVERY_HELPER = """function jwsdDiscoveryClusters(candidates,shown,toX,viewStart,viewEnd,selectedId){
  const shownIds=new Set(shown.map(e=>e.id)),seen=new Set(),points=[];
  for(const event of candidates){
    if(!event.isPoint||!event.id||event.id===selectedId||shownIds.has(event.id)||seen.has(event.id)||!Number.isFinite(event.startPos))continue;
    const x=toX(event.startPos);
    if(!Number.isFinite(x)||x<viewStart||x>viewEnd)continue;
    seen.add(event.id);points.push({event,x});
  }
  points.sort((a,b)=>a.x-b.x||String(a.event.id).localeCompare(String(b.event.id)));
  const groups=[];
  for(const point of points){
    const last=groups[groups.length-1];
    // Fixed maximum diameter, rather than chaining nearby events across the whole era.
    if(last&&point.x-last.firstX<=64){last.lastX=point.x;last.events.push(point.event);}
    else groups.push({firstX:point.x,lastX:point.x,events:[point.event]});
  }
  return groups.map(group=>({...group,x:(group.firstX+group.lastX)/2}));
}
"""

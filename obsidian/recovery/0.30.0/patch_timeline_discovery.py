"""Discovery hints represent hidden point records, never synthetic historical events."""
DISCOVERY_HELPER = """function jwsdDiscoveryNextScale(event,level){
  const scales=[0,.75,2.4,8,360];
  for(let next=level+1;next<scales.length;next++){
    const p=event.timelinePresentation;
    if(p&&(next<p.zoomMin||next>p.zoomMax))continue;
    if(event.timelineLevel==="detail"&&next<3)continue;
    return scales[next];
  }
  return null;
}
function jwsdDiscoveryClusters(candidates,shown,toX,viewStart,viewEnd,selectedId,level){
  const shownIds=new Set(shown.map(e=>e.id)),seen=new Set(),points=[];
  for(const event of candidates){
    if(!event.isPoint||!event.id||event.id===selectedId||shownIds.has(event.id)||seen.has(event.id)||!Number.isFinite(event.startPos))continue;
    const x=toX(event.startPos);
    if(!Number.isFinite(x)||x<viewStart||x>viewEnd)continue;
    const nextScale=jwsdDiscoveryNextScale(event,level);
    if(nextScale===null)continue;
    seen.add(event.id);points.push({event,x,nextScale});
  }
  points.sort((a,b)=>a.x-b.x||String(a.event.id).localeCompare(String(b.event.id)));
  const groups=[];
  for(const point of points){
    const last=groups[groups.length-1];
    // Fixed maximum diameter, rather than chaining nearby events across the whole era.
    if(last&&point.x-last.firstX<=72){last.lastX=point.x;last.events.push(point.event);last.nextScale=Math.min(last.nextScale,point.nextScale);}
    else groups.push({firstX:point.x,lastX:point.x,events:[point.event],nextScale:point.nextScale});
  }
  return groups.map(group=>({...group,x:(group.firstX+group.lastX)/2}));
}
"""

def patch_timeline_discovery(bundle: bytes) -> bytes:
    import re
    s=bundle.decode()
    def once(old,new):
        nonlocal s
        if s.count(old)!=1:
            raise ValueError(f'Timeline discovery anchor count {s.count(old)}: {old[:120]}')
        s=s.replace(old,new,1)
    # The native filtered lists already reflect user categories, search and zoom.
    once('[_e,y,vt,Pt,ct]),yi=$.useMemo(',
         '[_e,y,vt,Pt,ct]),jwsdDiscovery=$.useMemo(()=>y.trim()||Pt>=4?[]:jwsdDiscoveryClusters(_e.filter(T=>!ct.has(T.category)&&!T.historicalPersonId),ba,Ta,D.startX,D.endX,o,Pt),[_e,ba,y,Pt,ct,D,We,ta,Ve,o]),yi=$.useMemo(')
    # Maintain the native body origin when the new optional rail is present.
    anchor=re.findall(r'\bbi=([^,;]{1,100})(?=[,;])',s)
    anchors=[a for a in anchor if 'YE' in a and 'Ks' in a]
    if len(anchors)!=1: raise ValueError(f'Native body offset not identified: {anchors}')
    once('bi='+anchors[0],'bi=('+anchors[0]+')+(jwsdDiscovery.length?34:0)')
    # Own thin rail; the group is an exploration control, never a historical event.
    once('},T.position)})}),Ir.length>0&&I.jsxs("div",{style:{height:\x60\x24{Ks}px\x60}',
         '},T.position)})}),jwsdDiscovery.length>0&&I.jsx("div",{className:"jwsd-tl-discovery-rail","aria-label":"Événements à découvrir en zoomant",style:{height:34},children:jwsdDiscovery.map(group=>I.jsxs("div",{className:"jwsd-tl-discovery-group",children:[I.jsx("span",{className:"jwsd-tl-discovery-range","aria-hidden":"true",style:{left:group.firstX,width:Math.max(1,group.lastX-group.firstX)}}),I.jsx("button",{type:"button",className:"jwsd-tl-discovery-count",style:{left:Math.max(D.startX+18,Math.min(D.endX-18,group.x))},onMouseDown:event=>event.stopPropagation(),onTouchStart:event=>event.stopPropagation(),onClick:event=>{event.stopPropagation();if(U.current)ur(group.nextScale,U.current.clientWidth/2,group.x/We)},title:group.events.length+" événement(s) à découvrir · Zoomer dans cette période","aria-label":"Explorer "+group.events.length+" événement"+(group.events.length>1?"s":"")+" masqué"+(group.events.length>1?"s":"")+" à cette échelle",children:"+"+group.events.length})]},group.events.map(event=>event.id).join("|")))}),Ir.length>0&&I.jsxs("div",{style:{height:\x60\x24{Ks}px\x60}')
    return (s+'\n'+DISCOVERY_HELPER+'\n').encode()

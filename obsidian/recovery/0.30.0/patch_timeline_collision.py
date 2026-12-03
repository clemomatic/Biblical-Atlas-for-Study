"""Alpha 16.1: when zoom cannot separate coincident marks, offer the real records.
Grouping is visual only, per native point lane and sublane."""
COLLISION_HELPER = """function jwsdCoincidentPoints(items,selectedId){
  const tracks=new Map(),groups=new Map(),hidden=new Set();
  for(const item of items){
    const event=item.primaryEvent;
    if(!event?.isPoint||!event.id||!Number.isFinite(item.startX))continue;
    const track=item.sublaneIndex;
    if(!tracks.has(track))tracks.set(track,[]);
    tracks.get(track).push(item);
  }
  for(const track of tracks.values()){
    const sorted=[...track].sort((a,b)=>a.startX-b.startX||String(a.primaryEvent.id).localeCompare(String(b.primaryEvent.id)));
    let batch=[];
    const flush=()=>{
      if(batch.length<2||batch.some(item=>item.primaryEvent.id===selectedId)){batch=[];return;}
      const seen=new Set(),distinct=batch.filter(item=>{const id=item.primaryEvent.id;if(seen.has(id))return false;seen.add(id);return true;});
      if(distinct.length>1){
        const first=distinct[0],last=distinct[distinct.length-1];
        groups.set(first.primaryEvent.id,{x:(first.startX+last.startX)/2,events:distinct.map(item=>item.primaryEvent)});
        for(const item of distinct.slice(1))hidden.add(item.primaryEvent.id);
      }
      batch=[];
    };
    for(const item of sorted){
      if(batch.length&&item.startX-batch[0].startX>=16)flush();
      batch.push(item);
    }
    flush();
  }
  return {groups,hidden};
}
function jwsdDiscoveryDialog({events,onClose,onSelect}){
  const dialog=$.useRef(null),close=$.useRef(null);
  $.useEffect(()=>{
    const node=dialog.current;if(!node)return;
    const previous=node.getRootNode().activeElement??document.activeElement;
    if(!node.open)node.showModal();
    close.current?.focus();
    return ()=>{if(node.open)node.close();if(previous?.isConnected)previous.focus()};
  },[]);
  return I.jsxs("dialog",{ref:dialog,className:"jwsd-tl-discovery-dialog",role:"dialog","aria-modal":"true","aria-labelledby":"jwsd-discovery-title",onCancel:event=>{event.preventDefault();onClose()},children:[
    I.jsxs("header",{className:"jwsd-tl-discovery-header",children:[
      I.jsxs("div",{children:[I.jsx("h2",{id:"jwsd-discovery-title",children:"À explorer"}),I.jsx("p",{children:events.length+" événements proches sur la frise"})]}),
      I.jsx("button",{ref:close,type:"button",className:"atlas-control",onClick:onClose,"aria-label":"Fermer la liste",children:"Fermer"})
    ]}),
    I.jsx("div",{className:"jwsd-tl-discovery-list",children:events.map(event=>I.jsxs("button",{type:"button",className:"jwsd-tl-discovery-entry",onClick:()=>onSelect(event),children:[
      jwsdTimelineIcon("flag"),I.jsxs("span",{children:[I.jsx("strong",{children:event.text}),I.jsx("small",{children:jwsdTimelineDate(event)})]}),I.jsx("span",{"aria-hidden":"true",children:"›"})
    ]},event.id))})
  ]});
}
"""
def patch_timeline_collision(bundle: bytes) -> bytes:
    s=bundle.decode()
    def once(old,new):
        nonlocal s
        if s.count(old)!=1:
            raise ValueError(f'Timeline collision anchor count {s.count(old)}: {old[:120]}')
        s=s.replace(old,new,1)
    once('jwsdDiscovery=$.useMemo(',
         '[jwsdGroup,jwsdSetGroup]=$.useState(null),jwsdDiscovery=$.useMemo(')
    once('"data-testid":"timeline-view",className:"relative flex h-full flex-col select-none overflow-hidden bg-[var(--color-paper)] text-[var(--color-ink)]",children:[',
         '"data-testid":"timeline-view",className:"relative flex h-full flex-col select-none overflow-hidden bg-[var(--color-paper)] text-[var(--color-ink)]",children:[jwsdGroup&&I.jsx(jwsdDiscoveryDialog,{events:jwsdGroup,onClose:()=>jwsdSetGroup(null),onSelect:event=>{jwsdSetGroup(null);p(event)}}),')
    # The native point positions, track assignment and lane body size are unchanged.
    once('Ma=va*Pa,Pe=(D.startX+D.endX)/2,',
         'Ma=va*Pa,jwsdCollision=se?jwsdCoincidentPoints(T.events,o):null,Pe=(D.startX+D.endX)/2,')
    once('children:T.events.map(La=>{const at=La.sublaneIndex*Pa,Je=La.primaryEvent,',
         'children:T.events.map(La=>{const jwsdCluster=jwsdCollision?.groups.get(La.primaryEvent.id);if(jwsdCollision?.hidden.has(La.primaryEvent.id))return null;if(jwsdCluster)return I.jsx("button",{type:"button",className:"jwsd-tl-coincident-count",style:{left:jwsdCluster.x,top:La.sublaneIndex*Pa+2},onMouseDown:event=>event.stopPropagation(),onTouchStart:event=>event.stopPropagation(),onClick:event=>{event.stopPropagation();jwsdSetGroup(jwsdCluster.events)},title:jwsdCluster.events.length+" événements proches · Ouvrir les fiches","aria-label":"Consulter "+jwsdCluster.events.length+" événements proches",children:jwsdCluster.events.length},La.primaryEvent.id);const at=La.sublaneIndex*Pa,Je=La.primaryEvent,')
    return (s+'\n'+COLLISION_HELPER+'\n').encode()

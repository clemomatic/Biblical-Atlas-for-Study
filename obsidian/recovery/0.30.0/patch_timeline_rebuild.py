"""Rebuild timeline canvas from a new interval layout. Keep native chronology and study callbacks."""
TIMELINE_REBUILD = r"""function jwsdNewTimelineLayout(records,options={}){
  const gap=options.gap??8, compact=!!options.compact, book=!!options.book, biography=!!options.biography, selected=options.selected;
  const seen=new Set(),normal=[],small=[];
  for(const record of records){
    const event=record.primaryEvent;
    if(!event?.id||seen.has(event.id)||!Number.isFinite(record.startX)||!Number.isFinite(record.endX))continue;
    seen.add(event.id);
    const start=record.startX,end=Math.max(start,record.endX),point=!!event.isPoint;
    const label=String(event.text||"Sans titre");
    const width=Math.max(point?12:3,end-start);
    const labelWidth=Math.min(228,Math.max(68,label.length*7.4+18));
    const priority=event.id===selected?3:event.timelineLevel==="overview"&&!book?2:biography?1:0;
    const protectedItem=priority>0||biography;
    const item={id:event.id,event,start,end,point,width,label,labelWidth,shortPeriod:!point&&!biography&&width<48,priority,group:false};
    if(!protectedItem&&(point||width<48))small.push(item);else normal.push(item);
  }
  small.sort((a,b)=>a.start-b.start||a.id.localeCompare(b.id));
  let batch=[];
  function flush(){
    if(!batch.length)return;
    if(batch.length===1){normal.push(batch[0]);batch=[];return;}
    const start=batch[0].start,end=Math.max(...batch.map(x=>x.end)),events=batch.map(x=>x.event);
    normal.push({id:"cluster:"+batch.map(x=>x.id).join("|"),start,end,events,group:true,point:true,width:34,labelWidth:34});
    batch=[];
  }
  for(const item of small){
    if(batch.length&&Math.max(item.end,...batch.map(x=>x.end))-batch[0].start>(compact?64:34))flush();
    batch.push(item);
  }
  flush();
  normal.sort((a,b)=>a.start-b.start||Number(a.group)-Number(b.group)||b.width-a.width||a.id.localeCompare(b.id));
  const tracks=[],items=[];
  for(const item of normal){
    const labelVisible=!item.group&&(!compact||item.event.id===selected||item.event.timelineLevel==="overview"||biography||book);
    const extent=item.group?Math.max(34,item.end-item.start):biography?Math.max(item.width,item.labelWidth+6):item.point?(labelVisible?item.labelWidth+(item.event.icon?36:18):16):item.shortPeriod&&labelVisible?item.width+item.labelWidth+6:Math.max(item.width,labelVisible?Math.min(item.width,192):3);
    const left=item.start-(item.point&&!item.group?7:0);
    const right=item.start+extent+gap;
    let track=tracks.findIndex(last=>last<=left);
    if(track<0){track=tracks.length;tracks.push(right)}else tracks[track]=right;
    items.push({...item,track,left,right,labelVisible});
  }
  return {items,tracks:tracks.length,total:seen.size};
}
/* Budget presentation only: no forced collisions or loss of records. */
function jwsdTimelineEdition(layout,{compact=false,book=false,biography=false,expanded=false,selected=null}={}){
  const budget=book?3:biography?(compact?3:4):compact?3:5;
  const stats=Array.from({length:layout.tracks},(_,track)=>({track,priority:0,records:0}));
  for(const item of layout.items){
    const row=stats[item.track];
    row.priority=Math.max(row.priority,item.group?0:item.id===selected?3:item.priority||0);
    row.records+=item.group?item.events.length:1;
  }
  const occupied=stats.filter(t=>t.records>0);
  occupied.sort((a,b)=>b.priority-a.priority||a.track-b.track);
  const required=occupied.filter(t=>t.priority>=2).length;
  const visible=occupied.slice(0,expanded?occupied.length:Math.max(budget,required)).map(t=>t.track).sort((a,b)=>a-b);
  const positions=new Map(visible.map((track,index)=>[track,index]));
  const items=[],hidden=[];
  for(const item of layout.items){
    if(positions.has(item.track))items.push({...item,track:positions.get(item.track)});
    else hidden.push(...(item.group?item.events:[item.event]));
  }
  return {items,hidden,tracks:visible.length,canCompact:occupied.length>Math.max(budget,required)};
}
/* Assign once for a fixed zoom/filter, then consult a slice of the same layout. */
function jwsdTimelineWindow(layout,viewport,overscan=64){
  const items=layout.items.filter(item=>item.right>=viewport.startX-overscan&&item.left<=viewport.endX+overscan);
  return {...layout,items,total:items.reduce((sum,item)=>sum+(item.group?item.events.length:1),0)};
}
function jwsdTimelineLabelWindow(item,viewport){
  const left=Math.max(item.start,viewport.startX),right=Math.min(item.start+item.width,viewport.endX);
  const offset=Math.max(2,left-item.start+6),space=Math.max(0,right-item.start-offset-5);
  return {offset,space,continued:item.start<viewport.startX-2,continues:item.end>viewport.endX+2};
}
function jwsdTimelineRuler(ticks,toX,viewport){
  const visible=ticks.map(tick=>({...tick,x:toX(tick.position)})).filter(t=>Number.isFinite(t.x)).sort((a,b)=>a.x-b.x);
  const spacing=visible.length>1?visible[1].x-visible[0].x:0,unit=visible.length>1?visible[1].position-visible[0].position:0;
  const regular=spacing>0&&unit>0&&visible.every((t,i)=>!i||Math.abs(t.x-visible[i-1].x-spacing)<.01);
  const widest=visible.reduce((n,t)=>Math.max(n,Math.max(40,Math.min(170,String(t.label).length*6.6+10))),40);
  const stride=regular?Math.max(1,Math.ceil((widest+8)/spacing)):1;
  let edge=-Infinity;
  return visible.map(tick=>{
    const width=Math.max(40,Math.min(170,String(tick.label).length*6.6+10)),left=tick.x-width/2;
    const phase=!regular||((Math.round(tick.position/unit)%stride)+stride)%stride===0;
    const show=phase&&left>=edge+8&&left>=viewport.startX+2&&tick.x+width/2<=viewport.endX-2;
    if(show)edge=tick.x+width/2;
    return {...tick,show};
  });
}
function jwsdNewTimelineDate(event){
  if(event.temporalSpan?.displayLabel)return event.temporalSpan.displayLabel;
  return jwsdTimelineDate(event);
}
function jwsdNewTimelineEra({eras,toX,viewport}){
  const records=eras.map(era=>({startX:toX(era.startPos),endX:toX(era.endPos),primaryEvent:{id:era.id,text:era.name,isPoint:false,timelineLevel:"overview",era}}));
  const layout=jwsdNewTimelineLayout(records,{selected:null,gap:0});
  return I.jsx("section",{className:"jwsd-new-tl-era","aria-label":"Ères historiques",style:{height:Math.max(1,layout.tracks)*28},children:layout.items.map(item=>{
    const left=Math.max(item.start,viewport.startX),right=Math.min(item.end,viewport.endX),width=right-left;
    if(width<=0)return null;
    return I.jsxs("div",{className:"jwsd-new-tl-era-item",style:{left:item.start,top:item.track*28,width:Math.max(2,item.end-item.start)},title:item.label,children:[I.jsx("span",{style:{left:Math.max(4,left-item.start+5),maxWidth:Math.max(0,width-10)},children:width>=36?item.label:""})]},item.id);
  })});
}
function jwsdNewTimelineVisible(records,viewport){
  return records.filter(r=>r.endX>=viewport.startX-210&&r.startX<=viewport.endX+210);
}
function jwsdNewTimelineLane({lane,viewport,selected,compact,collapsed,onToggle,onSelect,onHover,onGroup,personName,related,probe,toX,onFit,studyHub}){
  const biography=!!lane.biographyLaneId,book=!!lane.book;
  const full=$.useMemo(()=>jwsdNewTimelineLayout(lane.events,{compact,book,biography,selected}),[lane.events,compact,book,biography,selected]);
  const layout=jwsdTimelineWindow(full,viewport);
  const [expanded,setExpanded]=$.useState(false),pendingClick=$.useRef(null);
  $.useEffect(()=>()=>clearTimeout(pendingClick.current),[]);
  const edition=jwsdTimelineEdition(layout,{compact,book,biography,expanded,selected});
  const height=biography?54:33;
  if(!layout.total)return null;
  return I.jsxs("section",{className:"jwsd-new-tl-lane","data-timeline-kind":book?"books":biography?"biography":lane.semanticKind||"period","data-timeline-lane":lane.semanticLaneId||lane.biographyLaneId||"books",children:[
    I.jsxs("button",{type:"button",className:"jwsd-new-tl-heading","aria-expanded":!collapsed,onClick:onToggle,children:[jwsdTimelineIcon(book?"book":jwsdTimelineKind(lane.semanticLaneId,lane.biographyLaneId)),I.jsx("span",{children:lane.categoryName}),I.jsx("small",{title:"Éléments dans cette portion de la frise",children:layout.total}),I.jsx("span",{className:"jwsd-new-tl-chevron","aria-hidden":"true",children:collapsed?"›":"⌄"})]}),
    !collapsed&&I.jsx("div",{className:"jwsd-new-tl-track",style:{height:Math.max(1,edition.tracks)*height+6},children:edition.items.filter(item=>item.right>=viewport.startX-210&&item.left<=viewport.endX+210).map(item=>{
      const top=item.track*height+4;
      if(item.group)return I.jsxs("div",{className:"jwsd-new-tl-group",style:{left:item.start,top,width:Math.max(34,item.end-item.start)},children:[I.jsx("span",{className:"jwsd-new-tl-group-range",style:{width:Math.max(1,item.end-item.start)},"aria-hidden":"true"}),I.jsx("button",{type:"button",className:"jwsd-new-tl-count",onMouseDown:e=>e.stopPropagation(),onClick:e=>{e.stopPropagation();onGroup(item.events)},"aria-label":"Consulter "+item.events.length+" éléments proches",title:item.events.length+" éléments proches — afficher les fiches",children:"+"+item.events.length})]},item.id);
      const event=item.event,active=event.id===selected,certainty=event.certainty||"unspecified",uncertain=certainty==="possible"||certainty==="unknown"||certainty==="probable";
      const date=jwsdNewTimelineDate(event),label=biography?personName(event):item.label;
      const color=typeof event.defaultColor==="string"?(event.defaultColor.startsWith("#")||event.defaultColor.startsWith("rgb")?event.defaultColor:"rgb("+event.defaultColor+")"):null;
      const tint=color&&CSS.supports("color",color)?{"--tl-lane-ink":"color-mix(in srgb,"+color+" var(--tl-custom-weight,65%),var(--jwsd-text))","--tl-lane-fill":"color-mix(in srgb,"+color+" 12%,var(--jwsd-surface))"}:{};
      const labelWindow=jwsdTimelineLabelWindow(item,viewport),labelOffset=labelWindow.offset,labelSpace=labelWindow.space;
      const showDate=!compact&&!item.point&&!biography&&!item.shortPeriod&&labelSpace>=Math.min(228,item.labelWidth)+Math.min(200,date.length*6+18);
      const calc=event.historicalPersonId?related?.get(event.historicalPersonId):undefined;
      const age=probe&&event.historicalPersonId&&probe.position>=event.startPos&&probe.position<=event.endPos?{offset:toX(probe.position)-item.start,label:probe.ages.get(event.historicalPersonId)?.label??"Âge inconnu",explanation:probe.ages.get(event.historicalPersonId)?.explanation??""}:undefined;
      const props={type:"button",className:"jwsd-new-tl-item"+(item.point?" is-point":biography?" is-person":" is-period"),"data-continuation":!item.point&&labelWindow.continued?"yes":"no","data-level":event.timelineLevel==="overview"?"major":"normal",style:{...tint,left:item.start,top,width:item.point?item.labelVisible?item.labelWidth+(event.icon?36:18):16:biography?Math.max(item.width,item.labelWidth+6):item.shortPeriod&&item.labelVisible?item.width+item.labelWidth+6:item.width},onMouseDown:e=>e.stopPropagation(),onClick:e=>{e.stopPropagation();if(!onFit||e.detail===0){onSelect(event);return}clearTimeout(pendingClick.current);if(e.detail===1)pendingClick.current=setTimeout(()=>{pendingClick.current=null;onSelect(event)},260)},onDoubleClick:e=>{if(onFit){e.preventDefault();e.stopPropagation();clearTimeout(pendingClick.current);pendingClick.current=null;onFit(event)}},"aria-label":label+" · "+date,"aria-pressed":active,"data-event-id":event.id,"data-study-linked":(studyHub?.graph?.byKey?.get(event.historicalPersonId?"person:"+event.historicalPersonId:"event:"+event.id)?.length||0)||void 0,"data-certainty":certainty,"data-fuzzy-start":event.fuzzyStart?"yes":"no","data-fuzzy-end":event.fuzzyEnd?"yes":"no",title:label+" · "+date+((studyHub?.graph?.byKey?.get(event.historicalPersonId?"person:"+event.historicalPersonId:"event:"+event.id)?.length||0)?" · Note(s) d’étude reliée(s)":"")+(onFit?" · Double-clic : cadrer la période":"")};
      if(biography&&!item.point)return I.jsx("button",{...props,children:I.jsx(jD,{event,width:item.width,isActive:active,label,labelOffset:Math.min(Math.max(2,labelOffset),Math.max(2,item.width-40)),labelWidth:Math.min(item.labelWidth,Math.max(40,labelSpace)),markerOffset:calc&&related.marker!==null?related.marker-item.start:undefined,calculation:calc,probe:age})},item.id);
      if(item.point)return I.jsxs("button",{...props,children:[I.jsx("span",{className:"jwsd-new-tl-dot"+(uncertain?" is-uncertain":""),"aria-hidden":"true"}),item.labelVisible&&event.icon&&I.jsx("img",{className:"jwsd-new-tl-custom-icon",src:"data:image/png;base64,"+event.icon,alt:""}),item.labelVisible&&I.jsx("span",{className:"jwsd-new-tl-point-name",children:label})]},item.id);
      return I.jsxs("button",{...props,children:[I.jsx("span",{className:"jwsd-new-tl-interval"+(uncertain?" is-uncertain":""),style:item.shortPeriod?{width:item.width,right:"auto"}:undefined,"aria-hidden":"true"}),item.labelVisible&&(item.shortPeriod||labelSpace>=26)&&I.jsxs("span",{className:"jwsd-new-tl-period-name",style:item.shortPeriod?{left:item.width+6,maxWidth:item.labelWidth}:{left:labelOffset,maxWidth:labelSpace},children:[labelWindow.continued&&!item.shortPeriod&&I.jsx("span",{className:"jwsd-new-tl-continuation","aria-hidden":"true",children:"‹"}),I.jsx("span",{className:"jwsd-new-tl-label-text",children:label}),showDate&&I.jsx("small",{className:"jwsd-new-tl-period-date",children:date})]})]},item.id);
    })}),
    !collapsed&&edition.canCompact&&I.jsxs("div",{className:"jwsd-new-tl-more",children:[I.jsx("button",{type:"button",className:"jwsd-new-tl-more-button","aria-expanded":expanded,onMouseDown:e=>e.stopPropagation(),onClick:()=>setExpanded(!expanded),children:expanded?"Réduire les pistes":"Afficher "+edition.hidden.length+" autres éléments"}),!expanded&&edition.hidden.length>0&&I.jsx("button",{type:"button",className:"jwsd-new-tl-more-list",onMouseDown:e=>e.stopPropagation(),onClick:()=>onGroup(edition.hidden),children:"Consulter la liste"})]})
  ]});
}
function jwsdNewTimelineCanvas({eras,books,lanes,ticks,viewport,toX,selected,compact,closed,onToggle,onSelect,onHover,onGroup,personName,related,probe,discovery,onDiscover,onFit,onBack,onAudit,studyHub}){
  const [bookChoice,setBookChoice]=$.useState(null);
  const visibleBooks=books;
  const selectedBook=books.some(record=>record.primaryEvent.id===selected);
  $.useEffect(()=>{if(selectedBook)setBookChoice(true)},[selected,selectedBook]);
  const bookClosed=bookChoice===false&&!selectedBook;
  const all=visibleBooks.length?[...lanes,{categoryName:"Livres bibliques",book:true,events:books,semanticLaneId:"books"}]:lanes;
  const ruler=jwsdTimelineRuler(ticks,toX,viewport),step=ruler.length>1?ruler[1].x-ruler[0].x:0;
  const grid=step>=28?{"--tl-grid-step":step+"px","--tl-grid-offset":((ruler[0].x%step)+step)%step+"px"}:{};
  return I.jsxs("div",{className:"jwsd-new-tl-canvas",style:grid,children:[
    (onBack||onAudit)&&I.jsxs("div",{className:"jwsd-tl-study-tools",children:[onBack&&I.jsx("button",{type:"button",className:"atlas-control",onMouseDown:e=>e.stopPropagation(),onClick:onBack,children:"Cadrage précédent"}),onAudit&&I.jsx("button",{type:"button",className:"atlas-control",onMouseDown:e=>e.stopPropagation(),onClick:onAudit,children:"Registre documentaire"})]}),
    I.jsx("div",{className:"jwsd-new-tl-axis","aria-label":"Règle chronologique",children:ruler.map(tick=>I.jsxs("span",{className:"jwsd-new-tl-tick",style:{left:tick.x},"data-major":tick.show?"yes":"no",children:[tick.show&&I.jsx("span",{children:tick.label}),I.jsx("i",{"aria-hidden":"true"})]},tick.position))}),
    I.jsx(jwsdNewTimelineEra,{eras,toX,viewport}),
    discovery.length>0&&I.jsx("div",{className:"jwsd-new-tl-discovery","aria-label":"Événements à découvrir en zoomant",children:discovery.map(group=>I.jsx("button",{type:"button",className:"jwsd-new-tl-count",style:{position:"absolute",left:Math.max(viewport.startX+4,Math.min(viewport.endX-38,group.x-17))},onMouseDown:e=>e.stopPropagation(),onClick:e=>{e.stopPropagation();onDiscover(group)},"aria-label":"Explorer "+group.events.length+" événements à cette échelle",children:"+"+group.events.length},group.events.map(e=>e.id).join("|")))}),
    I.jsxs("div",{className:"jwsd-new-tl-body",children:[Number.isFinite(related?.marker)&&I.jsx("span",{className:"jwsd-new-tl-selected-guide",style:{left:related.marker},"aria-hidden":"true"}),...all.map(lane=>I.jsx(jwsdNewTimelineLane,{lane,viewport,selected,compact,collapsed:lane.book?bookClosed:closed.has(lane.categoryName)&&!lane.events.some(record=>record.primaryEvent.id===selected),onToggle:lane.book?()=>setBookChoice(bookClosed):()=>onToggle(lane.categoryName),onSelect,onHover,onGroup,personName,related,probe,toX,onFit,studyHub},lane.semanticLaneId||lane.biographyLaneId||lane.categoryName))]})
  ]});
}
"""
def patch_timeline_rebuild(bundle: bytes) -> bytes:
    s=bundle.decode()
    # Entire visual canvas, not just its stylesheet. The native toolbar, viewport,
    # year conversion, data filtering, selection, touch/zoom and detail panel remain.
    start=s.index('I.jsxs("div",{style:{height:\x60\x24{KE}px\x60},className:"relative z-[6]')
    end=s.index(']}),mn&&I.jsx(xD,{event:mn',start)
    removed=s[start:end]
    assert 'era-wash-' in removed and 'book-frame-' in removed and 'jwsd-tl-canvas-lanes' in removed
    canvas='''I.jsx(jwsdNewTimelineCanvas,{eras:t,books:mr,lanes:[...Xe,...Ft],ticks:Ct,viewport:D,toX:Ta,selected:o,compact:Nt,closed:oe,onToggle:re,onSelect:event=>{fe(null);pe(null);p(event)},onHover:pe,onGroup:events=>jwsdSetGroup(events),personName:event=>i.find(person=>person.id===event.historicalPersonId)?.name??event.text.split(" — ")[0],related:Object.assign(new Map(ga),{marker:ft}),probe:B,discovery:jwsdDiscovery,onDiscover:group=>{if(U.current)ur(group.nextScale,U.current.clientWidth/2,group.x/We)}})'''
    # The boundary includes one closing element of the old canvas, then the
    # native scrolling div closes. Keep the latter and the existing hover card.
    assert removed.endswith('})})'), removed[-100:]
    s=s[:start]+canvas+s[end:]
    start=s.index('Ft.length>0&&I.jsx("section",{"data-testid":"timeline-context-dock"')
    end=s.index('I.jsxs("details",{className:"jwsd-tl-footer',start)
    assert 'pinned-event-' in s[start:end]
    s=s[:start]+s[end:]
    # Remove the old capped interval-track allocation entirely. Retain native category mapping.
    start=s.index('wa=[],ua=[],Fa=va.map(Ia=>Ta(Ia.startPos));va.forEach(')
    end=s.index('T[Fe]={categoryName:',start)
    assert 'wa.length<xt' in s[start:end]
    s=s[:start]+'''ua=va.map(Ia=>({id:Ia.id,startX:Ta(Ia.startPos),endX:Ta(Ia.isPoint?Ia.startPos:Ia.endPos),minYear:Ia.startYear,maxYear:Ia.endYear||Ia.startYear,primaryEvent:Ia}));'''+s[end:]
    assert s.count('events:ua,numSublanes:wa.length,totalEventsCount:Oe.length')==1
    s=s.replace('events:ua,numSublanes:wa.length,totalEventsCount:Oe.length','events:ua,totalEventsCount:Oe.length',1)
    start=s.index('Oi=$.useMemo(()=>{const T=Array.from({length:HE}')
    end=s.index('ot=$.useMemo(',start)
    s=s[:start]+s[end:]
    start=s.index('Ir=$.useMemo(()=>{const T=D.endX-D.startX')
    end=s.index('hn=T=>',start)
    assert 'bi=(KE+YE+Ks)' in s[start:end]
    s=s[:start]+s[end:]
    # Keep selection discoverable even when the automatic zoom-level filter would omit it.
    old='ba=$.useMemo(()=>y.trim()?_e:_e.filter(T=>{if(ct.has(T.category))return!0;'
    assert s.count(old)==1
    s=s.replace(old,'ba=$.useMemo(()=>y.trim()?_e:_e.filter(T=>{if(ct.has(T.category)||T.id===o)return!0;',1)
    old='[_e,y,vt,Pt,ct]),[jwsdGroup,jwsdSetGroup]'
    assert s.count(old)==1
    s=s.replace(old,'[_e,y,vt,Pt,ct,o]),[jwsdGroup,jwsdSetGroup]',1)
    # The native viewport-only filter still drives visible counts/discovery. The
    # track assignment instead receives all filtered records at this zoom.
    old='yi=$.useMemo(()=>{const T=new Set(ba.filter(se=>se.historicalPersonId&&se.historicalPersonSpanKind==="lifespan").map(se=>se.historicalPersonId));return ba.filter(se=>!(se.historicalPersonSpanKind==="activity"&&se.historicalPersonId&&T.has(se.historicalPersonId)))},[ba])'
    new='jwsdLayoutEvents=$.useMemo(()=>y.trim()?Ue:Ue.filter(T=>{if(ct.has(T.category)||T.id===o)return!0;const se=T.timelinePresentation;if(se&&(Pt<se.zoomMin||Pt>se.zoomMax))return!1;const Me=T.timelineLevel||"study";return vt==="overview"?Me==="overview":vt==="study"?Me!=="detail":!0}),[Ue,y,vt,Pt,ct,o]),yi=$.useMemo(()=>{const T=new Set(jwsdLayoutEvents.filter(se=>se.historicalPersonId&&se.historicalPersonSpanKind==="lifespan").map(se=>se.historicalPersonId));return jwsdLayoutEvents.filter(se=>se.id===o||!(se.historicalPersonSpanKind==="activity"&&se.historicalPersonId&&T.has(se.historicalPersonId)))},[jwsdLayoutEvents,o])'
    assert s.count(old)==1
    s=s.replace(old,new,1)
    # Native scroll listener used to queue a separate callback for every event.
    old='let se;const Me=()=>{se=requestAnimationFrame(et)};'
    assert s.count(old)==1
    s=s.replace(old,'let se;const Me=()=>{if(se!==void 0)cancelAnimationFrame(se);se=requestAnimationFrame(()=>{se=void 0;et()})};',1)
    return (s+'\n'+TIMELINE_REBUILD+'\n').encode()

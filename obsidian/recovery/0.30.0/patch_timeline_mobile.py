"""Alpha 34: pane-width responsive Atlas and commit-synchronous anchored timeline zoom."""
TIMELINE_MOBILE_HELPER=r"""function jwsdUseAtlasWidth(ref){
  const [width,setWidth]=$.useState(0);
  $.useLayoutEffect(()=>{
    const el=ref.current;if(!el)return;
    const measure=()=>setWidth(Math.round(el.getBoundingClientRect().width));
    measure();const observer=new ResizeObserver(measure);observer.observe(el);return()=>observer.disconnect();
  });
  return width;
}
function jwsdZoomTarget(scale,anchor,ratio,span,width,min,max){
  const next=Math.max(min,Math.min(max,Number(scale)));
  if(!Number.isFinite(next)||!Number.isFinite(ratio)||!Number.isFinite(anchor)||width<=0)return null;
  const canvas=Math.max(1200,span*next),x=Math.max(0,Math.min(width,anchor));
  return {scale:next,canvas,left:Math.max(0,Math.min(Math.max(0,canvas-width),ratio*canvas-x)),anchor:x,ratio};
}
function jwsdUseTimelineZoom(ref,z,span,setScale,setViewport,active){
  const pending=$.useRef(null),model=$.useRef(null),committed=$.useRef(null),exact=$.useRef(null);
  const last=$.useRef({scale:z,canvas:Math.max(1200,span*z),left:0,width:0});
  const read=(force=false)=>{
    const el=ref.current;if(!el||!el.clientWidth)return;
    const width=el.clientWidth,left=el.scrollLeft;
    // ResizeObserver must reconcile a width change before scroll events update the old anchor.
    if(!force&&last.current.width&&last.current.width!==width)return;
    const canvas=Math.max(1200,span*z);
    if(exact.current&&(exact.current.canvas!==canvas||Math.abs(exact.current.left-left)>1))exact.current=null;
    last.current={scale:z,canvas,left,width};
    setViewport(old=>old.startX===left&&old.endX===left+width?old:{startX:left,endX:left+width});
  };
  const apply=target=>{
    const el=ref.current;if(!el||!el.clientWidth)return;
    // The width is committed by React before this layout effect; never scroll a stale canvas.
    el.scrollLeft=Math.max(0,Math.min(el.scrollWidth-el.clientWidth,target.left));
    const actual=el.scrollLeft,ideal=target.ratio*target.canvas-target.anchor;
    exact.current={canvas:target.canvas,left:actual,anchor:target.anchor,ratio:Math.abs(ideal-actual)<=1?target.ratio:(actual+target.anchor)/target.canvas};
    pending.current=null;read(true);
  };
  const request=(scale,anchor,explicitRatio)=>{
    const el=ref.current;if(!el||!el.clientWidth)return;
    const width=el.clientWidth,base=pending.current||{scale:z,canvas:Math.max(1200,span*z),left:el.scrollLeft};
    const x=Math.max(0,Math.min(width,anchor??width/2));
    const precise=pending.current||exact.current;
    const ratio=explicitRatio??(precise&&precise.canvas===base.canvas&&Math.abs(precise.left-base.left)<=1?precise.ratio+(x-precise.anchor)/base.canvas:(base.left+x)/base.canvas);
    const target=jwsdZoomTarget(scale,x,ratio,span,width,NA,Jd);
    if(!target)return;
    pending.current=target;
    if(target.scale===z&&!committed.current){apply(target);return}
    committed.current=true;setScale(target.scale);
    // A batched request returning to the already committed scale needs no render.
    if(target.scale===z){committed.current=false;apply(target)}
  };
  model.current={request,read,relative:(factor,anchor)=>request((pending.current?.scale??z)*factor,anchor)};
  $.useLayoutEffect(()=>{
    const target=pending.current;
    committed.current=false;
    if(target&&target.scale===z)apply(jwsdZoomTarget(z,target.anchor,target.ratio,span,ref.current?.clientWidth||0,NA,Jd)||target);
    else if(!target)read();
  },[z,span,active]);
  $.useLayoutEffect(()=>{
    const el=ref.current;if(!el||!active)return;
    let frame=null;
    const onScroll=()=>{if(frame!==null)return;frame=requestAnimationFrame(()=>{frame=null;if(!pending.current)model.current.read()})};
    const resize=()=>{
      const width=el.clientWidth;if(!width)return;
      if(last.current.width&&last.current.width!==width&&!pending.current){
        const previous=last.current,precise=exact.current,ratio=precise&&precise.canvas===previous.canvas&&Math.abs(precise.left-previous.left)<=1?precise.ratio+(previous.width/2-precise.anchor)/previous.canvas:(previous.left+previous.width/2)/previous.canvas;
        model.current.request(previous.scale,width/2,ratio);
      }else if(!pending.current)model.current.read();
    };
    el.addEventListener("scroll",onScroll,{passive:true});const observer=new ResizeObserver(resize);observer.observe(el);
    return()=>{el.removeEventListener("scroll",onScroll);observer.disconnect();if(frame!==null)cancelAnimationFrame(frame)};
  },[ref,active]);
  $.useEffect(()=>{
    const el=ref.current;if(!el||!active)return;
    let pinch=null;
    const center=touches=>(touches[0].clientX+touches[1].clientX)/2-el.getBoundingClientRect().left;
    const distance=touches=>Math.hypot(touches[0].clientX-touches[1].clientX,touches[0].clientY-touches[1].clientY);
    const wheel=e=>{if(!e.ctrlKey||Math.abs(e.deltaY)<=Math.abs(e.deltaX))return;e.preventDefault();const factor=e.deltaMode===1?16:e.deltaMode===2?el.clientHeight:1;model.current.relative(Math.exp(-Math.max(-120,Math.min(120,e.deltaY*factor))*.0025),e.clientX-el.getBoundingClientRect().left)};
    const start=e=>{if(e.touches.length!==2)return;const d=distance(e.touches);if(d<=0)return;e.preventDefault();const base=pending.current||last.current,x=center(e.touches);pinch={distance:d,scale:base.scale,ratio:(base.left+x)/base.canvas}};
    const move=e=>{if(!pinch||e.touches.length!==2)return;e.preventDefault();model.current.request(pinch.scale*distance(e.touches)/pinch.distance,center(e.touches),pinch.ratio)};
    const end=()=>{pinch=null};
    el.addEventListener("wheel",wheel,{passive:false});el.addEventListener("touchstart",start,{passive:false});el.addEventListener("touchmove",move,{passive:false});el.addEventListener("touchend",end);el.addEventListener("touchcancel",end);
    return()=>{el.removeEventListener("wheel",wheel);el.removeEventListener("touchstart",start);el.removeEventListener("touchmove",move);el.removeEventListener("touchend",end);el.removeEventListener("touchcancel",end)};
  },[ref,active]);
  return {request,read,pending,relative:(factor,anchor)=>model.current.relative(factor,anchor)};
}
"""
def patch_timeline_mobile(bundle:bytes)->bytes:
    s=bundle.decode()
    def once(a,b):
        nonlocal s
        assert s.count(a)==1,'Alpha 34 anchor: '+a[:150]
        s=s.replace(a,b,1)
    # Responsive layout is driven by actual panel size, including a floating Atlas.
    once('function y8({integration:t}={}){const e=$.useRef(null),a=','function y8({integration:t}={}){const e=$.useRef(null),jwsdWidth=jwsdUseAtlasWidth(e),jwsdNarrow=jwsdWidth<900,a=')
    once('I.jsxs("div",{ref:e,className:\x60flex \x24{t?"h-full":"h-dvh"}','I.jsxs("div",{ref:e,"data-jwsd-narrow":jwsdNarrow?"yes":"no",className:\x60flex \x24{t?"h-full":"h-dvh"}')
    once('isOpen:W,isCollapsed:qe||et,categories:n','isOpen:W,isCollapsed:!jwsdNarrow&&(qe||et),categories:n')
    once('"aria-label":"Légende et filtres de consultation",children:','"aria-label":"Légende et filtres de consultation","data-jwsd-drawer":t?"open":"closed",children:')
    once('{"aria-label":"Fermer les filtres",className:"fixed inset-0','{"aria-label":"Fermer les filtres","data-jwsd-filter-backdrop":"true",className:"fixed inset-0')
    once('"data-testid":"detail-panel",className:', '"data-testid":"detail-panel","data-jwsd-hide-mobile":w?"yes":"no",className:')
    # Replace the competing effect / animation-frame / timeout scroll paths.
    start=s.index('et=()=>{if(U.current){const T=U.current.scrollLeft')
    end=s.index('$.useEffect(()=>{w(new Set(e.map(T=>T.name)))',start)
    s=s[:start]+'''jwsdZoom=jwsdUseTimelineZoom(U,z,Ve,N,R,g),et=jwsdZoom.read;$.useEffect(()=>{if(!B||!g||!O.current||jwsdZoom.pending.current)return;const T=U.current;if(!T||!T.clientWidth)return;const x=Ta(B.position);if(x<T.scrollLeft||x>T.scrollLeft+T.clientWidth)jwsdZoom.request(z,T.clientWidth/2,(B.position-ta)/Ve)},[B?.position,g]),$.useEffect(()=>{if(!g||O.current&&Z.current===d)return;const T=U.current;if(!T)return;const apply=()=>{if(!T.clientWidth||O.current&&Z.current===d)return;const valid=l&&Number.isFinite(l.startYear)&&Number.isFinite(l.endYear)&&l.endYear>l.startYear,scale=valid?T.clientWidth/(l.endYear-l.startYear):PE,ratio=valid?((l.startYear+l.endYear)/2-ta)/Ve:(MD-ta)/Ve;O.current=!0;Z.current=d;jwsdZoom.request(scale,T.clientWidth/2,ratio)};apply();const observer=new ResizeObserver(apply);observer.observe(T);return()=>observer.disconnect()},[g,d,l,Ve,ta]),'''+s[end:]
    once('!g||!O.current||v({startYear:Za(D.startX),endYear:Za(D.endX)})','!g||!O.current||jwsdZoom.pending.current||Math.abs((U.current?.scrollLeft??D.startX)-D.startX)>1||v({startYear:Za(D.startX),endYear:Za(D.endX)})')
    start=s.index('ur=(T,se,Me=U.current?')
    end=s.index('Un=$.useMemo(',start)
    s=s[:start]+'ur=(T,se,Me)=>jwsdZoom.request(T,se,Me),'+s[end:]
    once('onWheel:ji,onTouchStart:zn,onTouchMove:In,onTouchEnd:Ci,','')
    start=s.index('ji=T=>{if(!T.ctrlKey')
    end=s.index('Si=$.useMemo(',start)
    s=s[:start]+s[end:]
    start=s.index('return $.useEffect(()=>{if(o&&U.current){const T=a.find(se=>se.id===o);')
    end=s.index('$.useEffect(()=>{if(!mn)return;',start)
    s=s[:start]+'''return $.useEffect(()=>{if(!o||!g||!U.current)return;const event=a.find(se=>se.id===o),el=U.current;if(!event||!el.clientWidth)return;const x=Ta(event.startPos),end=Ta(event.isPoint?event.startPos:event.endPos);if(end>=el.scrollLeft&&x<=el.scrollLeft+el.clientWidth)return;const scale=event.timelineLevel==="detail"&&z<qa?12:z;ur(scale,el.clientWidth/2,(event.startPos-ta)/Ve)},[o,g]),'''+s[end:]
    once('onClick:()=>ur(z/2,(U.current?.clientWidth||0)/2)','onClick:()=>jwsdZoom.relative(1/1.5,(U.current?.clientWidth||0)/2)')
    once('onClick:()=>ur(z*2,(U.current?.clientWidth||0)/2)','onClick:()=>jwsdZoom.relative(1.5,(U.current?.clientWidth||0)/2)')
    once('hn=T=>{U.current&&(_(!0),be(T.pageX-U.current.offsetLeft),K(U.current.scrollLeft))}', 'hn=T=>{if(T.button!==0||T.target.closest?.("button,input,select,summary,a,textarea"))return;U.current&&(_(!0),be(T.clientX),K(U.current.scrollLeft))}')
    once('const Me=(T.pageX-U.current.offsetLeft-le)*1.5;', 'const Me=T.clientX-le;')
    once('className:"relative z-30 flex min-h-13 shrink-0 items-center gap-2 border-b','className:"jwsd-tl-mobile-toolbar relative z-30 flex min-h-13 shrink-0 items-center gap-2 border-b')
    once('className:"ml-auto hidden text-xs font-medium tabular-nums text-[var(--color-ink-soft)] lg:block",children:["Centre · ",Ea(st)]','className:"jwsd-tl-centre ml-auto text-xs font-medium tabular-nums text-[var(--color-ink-soft)]",children:["Centre · ",Ea(ND(Za((D.startX+D.endX)/2)))]')
    # Move the exact-year form into a compact disclosure; no extra scrolling row.
    start=s.index('I.jsxs("form",{className:"jwsd-atlas-year",')
    end=s.index(',I.jsxs("button",{type:"button",onClick:h,"aria-label":"À ce moment-là"',start)
    form=s[start:end]
    s=s[:start]+'I.jsxs("details",{className:"jwsd-tl-year-disclosure",children:[I.jsx("summary",{children:"Aller à une année"}),'+form+']})'+s[end:]
    return (s+'\n'+TIMELINE_MOBILE_HELPER+'\n').encode()

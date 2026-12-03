/* One non-modal Atlas window in the main Obsidian document. Native study engine is reused. */
function jwsdFloatRect(rect,viewport){
  const margin=8,availW=Math.max(1,viewport.width-2*margin),availH=Math.max(1,viewport.height-2*margin);
  const width=Math.min(availW,Math.max(Math.min(340,availW),rect.width));
  const height=Math.min(availH,Math.max(Math.min(240,availH),rect.height));
  return {x:Math.min(Math.max(margin,rect.x),viewport.width-margin-width),y:Math.min(Math.max(margin,rect.y),viewport.height-margin-height),width,height};
}
function jwsdCreateAtlasFloat(plugin,state,initialRect){
  const doc=document,win=doc.defaultView;
  const viewport=()=>({width:Math.min(win.innerWidth,win.visualViewport?.width||win.innerWidth),height:Math.min(win.innerHeight,win.visualViewport?.height||win.innerHeight)});
  const el=doc.createElement('section');el.className='jwsd-atlas-float';el.setAttribute('role','dialog');el.setAttribute('aria-modal','false');el.setAttribute('aria-label','Atlas biblique — fenêtre d’étude');
  const bar=doc.createElement('header');bar.className='jwsd-atlas-float-header';
  const button=(label,cls,icon,click)=>{
    const node=doc.createElement('button');node.type='button';node.className=cls;node.title=label;node.setAttribute('aria-label',label);
    const glyph=doc.createElement('span');glyph.className='jwsd-atlas-float-icon';glyph.setAttribute('aria-hidden','true');
    plugin._uxSetIcon(glyph,icon);node.append(glyph);node.addEventListener('click',click);return node;
  };
  const drag=button('Déplacer l’Atlas avec les flèches ou par glisser-déposer','jwsd-atlas-float-drag','grip-horizontal',()=>{});
  const title=doc.createElement('span');title.className='jwsd-atlas-float-title';title.textContent='Atlas biblique';
  const label=doc.createElement('span');label.className='jwsd-atlas-float-caption';label.textContent='Compagnon d’étude';
  const titleBlock=doc.createElement('div');titleBlock.className='jwsd-atlas-float-heading';titleBlock.append(title,label);
  const body=doc.createElement('div');body.className='jwsd-atlas-float-body atlas-obsidian-host';
  const previous=doc.activeElement;
  let closed=false,minimized=false,native,observer;
  let size=viewport(),rect=jwsdFloatRect(initialRect||{x:size.width-Math.min(800,Math.max(500,size.width*.55))-20,y:60,width:Math.min(800,Math.max(500,size.width*.55)),height:Math.min(740,size.height*.79)},size);
  function paint(){
    rect=jwsdFloatRect(rect,viewport());
    const width=minimized?Math.min(320,rect.width):rect.width,height=minimized?42:rect.height;
    const x=minimized?Math.min(viewport().width-8-width,rect.x+rect.width-width):rect.x;
    Object.assign(el.style,{left:x+'px',top:rect.y+'px',width:width+'px',height:height+'px'});
    el.classList.toggle('is-minimized',minimized);body.hidden=minimized;resize.hidden=minimized;resizeLeft.hidden=minimized;
    min.setAttribute('aria-label',minimized?'Rétablir l’Atlas':'Réduire l’Atlas');min.title=min.getAttribute('aria-label');
    min.setAttribute('aria-expanded',String(!minimized));
    min.firstChild.replaceChildren();plugin._uxSetIcon(min.firstChild,minimized?'square':'minus');
    full.hidden=minimized;
    if(!minimized)plugin._uxRefresh(body);
  }
  function toggle(){minimized=!minimized;paint();if(minimized&&previous?.isConnected&&el.contains(doc.activeElement))previous.focus({preventScroll:true});}
  const min=button('Réduire l’Atlas','jwsd-atlas-float-action','minus',toggle);
  const full=button('Ouvrir en onglet','jwsd-atlas-float-action','maximize-2',()=>plugin._uxShowAtlasTab());
  const close=button('Fermer l’Atlas flottant','jwsd-atlas-float-action','x',()=>plugin._uxCloseAtlasFloat());
  const resize=button('Redimensionner l’Atlas avec les flèches ou par glisser-déposer','jwsd-atlas-float-resize','move-diagonal-2',()=>{});
  const resizeLeft=button('Redimensionner l’Atlas depuis le coin gauche','jwsd-atlas-float-resize jwsd-atlas-float-resize-left','move-diagonal',()=>{});
  bar.append(drag,titleBlock,min,full,close);el.append(bar,body,resizeLeft,resize);doc.body.append(el);
  function geometry(mode,dx,dy){if(mode==='move'){rect={...rect,x:rect.x+dx,y:rect.y+dy}}else if(mode==='resize-left'){const right=rect.x+rect.width,minW=Math.min(340,viewport().width-16),left=Math.max(8,Math.min(right-minW,rect.x+dx));rect={...rect,x:left,width:right-left,height:Math.min(viewport().height-8-rect.y,rect.height+dy)}}else{rect={...rect,width:Math.min(viewport().width-8-rect.x,rect.width+dx),height:Math.min(viewport().height-8-rect.y,rect.height+dy)}}paint();}
  function pointer(handle,mode){
    let active=null;
    handle.addEventListener('pointerdown',event=>{
      if(event.button!==0||closed)return;
      event.preventDefault();handle.setPointerCapture?.(event.pointerId);active={id:event.pointerId,x:event.clientX,y:event.clientY};
      el.classList.add('is-manipulating');
    });
    handle.addEventListener('pointermove',event=>{
      if(!active||active.id!==event.pointerId)return;
      const dx=event.clientX-active.x,dy=event.clientY-active.y;active.x=event.clientX;active.y=event.clientY;geometry(mode,dx,dy);
    });
    const finish=event=>{if(active?.id!==event.pointerId)return;active=null;el.classList.remove('is-manipulating');};
    handle.addEventListener('pointerup',finish);handle.addEventListener('pointercancel',finish);handle.addEventListener('lostpointercapture',finish);
    handle.addEventListener('keydown',event=>{
      const dir={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]}[event.key];if(!dir)return;
      event.preventDefault();event.stopPropagation();const step=event.shiftKey?40:10;geometry(mode,dir[0]*step,dir[1]*step);
    });
  }
  pointer(drag,'move');pointer(titleBlock,'move');pointer(resize,'resize');pointer(resizeLeft,'resize-left');
  bar.addEventListener('keydown',event=>{if(event.key==='Escape'){event.preventDefault();event.stopPropagation();plugin._uxCloseAtlasFloat()}});
  const onResize=()=>paint();win.addEventListener('resize',onResize);win.visualViewport?.addEventListener('resize',onResize);
  try{
    native=plugin._uxCreateNativeAtlas(body,state,next=>{plugin._uxFloatState=next});
    plugin._uxMount(body,'atlas-biblique');
    observer={outer:{disconnect(){}},inner:null,resize:null,shadow:null,frame:null};
    plugin._uxWatchShadow(body,observer);
    paint();
  }catch(error){native?.dispose();if(observer)plugin._uxDisconnect(body,observer);win.removeEventListener('resize',onResize);win.visualViewport?.removeEventListener('resize',onResize);el.remove();throw error}
  return {
    el,body,getState:()=>native.getState(),getRect:()=>({...rect}),
    show(){if(minimized){minimized=false;paint()}},
    navigate(next){native.navigate(next)},navigateKey(key){native.navigateKey(key)},
    search(query){if(typeof native.search!=='function')return false;native.search(query);return true},
    close(){
      if(closed)return;closed=true;const restore=el.contains(doc.activeElement);
      win.removeEventListener('resize',onResize);win.visualViewport?.removeEventListener('resize',onResize);plugin._uxDisconnect(body,observer);plugin._uxClear(body);
      native.dispose();el.remove();
      if(restore&&previous?.isConnected)previous.focus({preventScroll:true});
    }
  };
}

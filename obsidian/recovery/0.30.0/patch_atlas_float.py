"""Mount the exact recovered Atlas component in a non-modal study window."""
ATLAS_FLOAT_BRIDGE = """EN.prototype._uxCreateNativeAtlas=function(container,state,onNavigate){
  const doc=container.ownerDocument,host=doc.createElement("div");
  host.className="atlas-obsidian-surface";container.append(host);
  const shadow=host.attachShadow({mode:"open"}),style=doc.createElement("style"),mount=doc.createElement("div");
  style.textContent=CN();mount.className="atlas-obsidian-mount";shadow.append(style,mount);
  const react=nf.createRoot(mount),plugin=this,initial=yN(state);
  let current=initial,request,sequence=0,disposed=false;
  const changed=next=>{if(!disposed){current=yN(next);onNavigate?.({...current})}};
  const render=()=>{if(!disposed)react.render(I.jsx(F8,{host:plugin,initialState:initial,navigation:request,onNavigate:changed}))};
  render();
  return {
    getState:()=>({...current}),
    navigate(next){if(disposed)return;current=yN(next);request={sequence:++sequence,state:current};render()},
    navigateKey(key){const item=ru(plugin.snapshot.atlas.catalog,key);if(!item)throw new Error("Cette fiche n’existe pas dans le corpus ou les recherches de ce coffre.");this.navigate(z4(item.key))},
    dispose(){if(disposed)return;disposed=true;react.unmount();host.remove()}
  };
};
"""
def patch_atlas_float(bundle: bytes) -> bytes:
    s=bundle.decode()
    for marker in ('class bN extends Y.ItemView','function F8({host:t,initialState:e,navigation:a,onNavigate:i})','function CN(){','function yN(t){','async openAtlas(e){','this.openEntity=e=>{this.run(this.openAtlas(e))}','this.root=nf.createRoot(n),this.render()'):
        assert s.count(marker)==1, 'Atlas bridge anchor missing or ambiguous: '+marker
    def once(old,new):
        nonlocal s
        assert s.count(old)==1, 'Atlas popup anchor: '+old
        s=s.replace(old,new,1)
    once('aria:"Ouvrir l’Atlas biblique",tone:"bible",run:()=>void this.host.openAtlas()',
         'aria:"Ouvrir l’Atlas biblique",tone:"bible",run:()=>void (this.host.openStudyAtlas?this.host.openStudyAtlas():this.host.openAtlas())')
    for parent in ('jwsdResume','jwsdReadingActions'):
        once('He('+parent+',"Explorer l’Atlas","map",()=>void this.host.openAtlas())',
             'He('+parent+',"Explorer l’Atlas","map",()=>void (this.host.openStudyAtlas?this.host.openStudyAtlas():this.host.openAtlas()))')
    return (s+'\n'+ATLAS_FLOAT_BRIDGE+'\n').encode()

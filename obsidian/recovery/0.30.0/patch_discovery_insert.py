"""Alpha 24: one explicit, non-destructive return path from discoveries to notes."""
DISCOVERY_INSERT_HELPER = """function jwsdDiscoveryLink(label,url){
  const title=String(label||"Source").replace(/\\s+/g," ").trim().replace(/[\\\\\\[\\]<>*_\`]/g,"\\\\$&");
  const target=String(url||"").trim();
  if(!/^(https?:\\/\\/|obsidian:\\/\\/|jwlibrary:\\/\\/)/i.test(target))return null;
  return "["+title+"]("+target.replace(/[()\\s]/g,c=>c==="("?"%28":c===")"?"%29":encodeURIComponent(c))+")";
}
function jwsdDiscoveryTargets(workspace,preferred){
  const active=workspace.getActiveFile?.()?.path;
  const targets=new Map();
  for(const leaf of workspace.getLeavesOfType("markdown")){
    const view=leaf.view;
    if(!(view instanceof Y.MarkdownView)||view.getMode?.()!=="source"||!view.file?.path||!view.editor)continue;
    const path=view.file.path;
    if(!targets.has(path)||leaf===workspace.activeLeaf)targets.set(path,{path,view,leaf});
  }
  return [...targets.values()].sort((a,b)=>Number(b.path===preferred)-Number(a.path===preferred)||Number(b.path===active)-Number(a.path===active)||a.path.localeCompare(b.path,"fr"));
}
function jwsdDiscoverySection(editor,kind){
  const n=editor.lineCount(),heads=[];let front=false,fence=null,comment=false;
  for(let i=0;i<n;i++){
    const line=editor.getLine(i),trim=line.trim();
    if(i===0&&trim==="---"){front=true;continue}
    if(front){if(trim==="---"||trim==="...")front=false;continue}
    if(comment){if(trim.includes("-->"))comment=false;continue}
    if(trim.startsWith("<!--")){if(!trim.includes("-->"))comment=true;continue}
    const m=line.match(/^\\s{0,3}(\\x60{3,}|~{3,})(.*)$/);
    if(m){if(!fence)fence=m[1];else if(m[1][0]===fence[0]&&m[1].length>=fence.length&&!m[2].trim())fence=null;continue}
    if(fence)continue;
    const h=line.match(/^(#{1,6})\\s+(.+?)\\s*#*\\s*$/);
    if(h)heads.push({line:i,level:h[1].length,label:h[2].normalize("NFD").replace(/\\p{M}/gu,"").toLowerCase().trim()});
  }
  if(front||fence||comment)return {invalid:true};
  const match=kind==="research"?/^(?:mes )?(?:recherches(?: et observations)?|observations)$/ : /^(?:mes )?(?:references(?: et sources examinees| verifiees)?|sources(?: et versets)?|versets)$/;
  const matches=heads.filter(h=>h.level>=2&&match.test(h.label));
  const personal=matches.filter(h=>h.label.startsWith("mes "));
  const candidates=personal.length?personal:matches.filter(h=>h.label!=="sources");
  if(candidates.length>1)return {ambiguous:true};
  if(candidates.length){
    const h=candidates[0],end=heads.find(next=>next.line>h.line&&next.level<=h.level)?.line??n;
    let line=end-1;while(line>h.line&&!editor.getLine(line).trim())line--;
    return {line,heading:null};
  }
  // Existing personal applications must never receive newly discovered sources.
  return {line:n-1,heading:kind==="research"?"## Mes recherches et observations":"## Mes références et sources examinées"};
}
function jwsdDiscoveryKind(text,kind){
  if(kind==="research"||kind==="references")return kind;
  return /(?:https?:\\/\\/|jwlibrary:\\/\\/)/i.test(text)?"references":"research";
}
function jwsdInsertDiscoveryText(editor,text,mode){
  if(typeof text!=="string"||!text.trim()||typeof editor.replaceRange!=="function")return false;
  const lines=editor.lineCount();if(lines<1)return false;
  let line=lines-1;
  if(mode==="references"||mode==="research"){
    const section=jwsdDiscoverySection(editor,mode);
    if(section.invalid||section.ambiguous)return false;
    line=section.line;
    if(section.heading)text=section.heading+"\\n\\n"+text;
  }
  if(mode==="cursor"){
    line=Math.max(0,Math.min(lines-1,editor.getCursor("to").line));
    // Never insert inside YAML frontmatter or a fenced block.
    if(editor.getLine(0).trim()==="---"){
      let end=-1;for(let i=1;i<lines;i++)if(/^(---|\\.\\.\\.)$/.test(editor.getLine(i).trim())){end=i;break;}
      if(end<0||line<end)return false;
    }
    let fence=null;
    for(let i=0;i<=line;i++){
      const m=editor.getLine(i).match(/^\\s{0,3}(\`{3,}|~{3,})(.*)$/);
      if(!m)continue;
      if(!fence)fence=m[1];
      else if(m[1][0]===fence[0]&&m[1].length>=fence.length&&!m[2].trim())fence=null;
    }
    if(fence)return false;
  }else{
    // Reject malformed Markdown rather than add text to an unclosed frontmatter or fence.
    if(editor.getLine(0).trim()==="---"&&!Array.from({length:lines-1},(_,i)=>editor.getLine(i+1).trim()).some(v=>v==="---"||v==="..."))return false;
    let fence=null;
    for(let i=0;i<lines;i++){
      const m=editor.getLine(i).match(/^\\s{0,3}(\`{3,}|~{3,})(.*)$/);
      if(!m)continue;
      if(!fence)fence=m[1];
      else if(m[1][0]===fence[0]&&m[1].length>=fence.length&&!m[2].trim())fence=null;
    }
    if(fence)return false;
  }
  const pos={line,ch:editor.getLine(line).length};
  const prefix=pos.ch?"\\n\\n":line>0&&editor.getLine(line-1).trim()?"\\n":"";
  const suffix=line<lines-1?"\\n\\n":"\\n";
  editor.replaceRange(prefix+text.trim()+suffix,pos,pos);
  return true;
}
class JwsdDiscoveryModal extends Y.Modal{
  constructor(plugin,text,preferred,kind){super(plugin.app);this.plugin=plugin;this.text=text;this.preferred=preferred;this.kind=jwsdDiscoveryKind(text,kind);}
  onOpen(){
    const root=this.contentEl;root.empty();root.classList.add("jwsd-discovery-insert");
    const doc=root.ownerDocument,add=(tag,cls,value)=>{const node=doc.createElement(tag);if(cls)node.className=cls;if(value)node.textContent=value;root.append(node);return node};
    add("h2","jwsd-discovery-heading","Ajouter à ma note");
    add("p","jwsd-discovery-caption","Conserve la découverte et sa source sans remplacer ton texte.");
    const targets=jwsdDiscoveryTargets(this.app.workspace,this.preferred);
    if(!targets.length){add("p","jwsd-discovery-warning","Ouvre une note Markdown en mode édition, puis réessaie.");const close=add("button","jwsd-discovery-confirm","Fermer");close.onclick=()=>this.close();return;}
    const label=add("label","jwsd-discovery-label","Note de destination");
    const select=doc.createElement("select");select.setAttribute("aria-label","Note de destination");label.append(select);
    const placeholder=doc.createElement("option");placeholder.value="";placeholder.textContent="Choisir une note…";placeholder.disabled=true;select.append(placeholder);
    for(const target of targets){const option=doc.createElement("option");option.value=target.path;option.textContent=target.path;select.append(option)}
    const active=this.app.workspace.getActiveFile?.()?.path;
    select.value=this.preferred?(targets.some(t=>t.path===this.preferred)?this.preferred:""):(targets.some(t=>t.path===active)?active:targets.length===1?targets[0].path:"");
    const previewLabel=add("label","jwsd-discovery-label","Aperçu de la découverte");
    const preview=doc.createElement("textarea");preview.readOnly=true;preview.value=this.text;preview.rows=4;preview.setAttribute("aria-label","Aperçu de la découverte");previewLabel.append(preview);
    const modeLabel=add("label","jwsd-discovery-label","Emplacement");
    const mode=doc.createElement("select");mode.setAttribute("aria-label","Emplacement");modeLabel.append(mode);
    for(const [key,title] of [["references","Références et sources"],["research","Recherches et observations"],["end","À la fin de la note"],["cursor","Après la ligne du curseur ou de la sélection"]]){const option=doc.createElement("option");option.value=key;option.textContent=title;mode.append(option)}
    mode.value=this.kind;
    const error=add("p","jwsd-discovery-warning",this.preferred&&!select.value?"La note d’origine n’est plus ouverte en édition. Choisis la destination.":"");error.setAttribute("role","status");
    const row=add("div","jwsd-discovery-actions","");
    const cancel=doc.createElement("button");cancel.textContent="Annuler";cancel.onclick=()=>this.close();
    const confirm=doc.createElement("button");confirm.textContent="Ajouter à la note";confirm.className="mod-cta";row.append(cancel,confirm);
    confirm.disabled=!select.value;
    select.onchange=()=>{confirm.disabled=!select.value;error.textContent="";};
    confirm.onclick=()=>{
      const target=targets.find(t=>t.path===select.value);
      const current=this.app.workspace.getLeavesOfType("markdown").find(leaf=>leaf===target?.leaf);
      if(!current||current.view!==target.view||current.view.file?.path!==target.path||current.view.getMode?.()!=="source"||!current.view.editor){error.textContent="La note n’est plus ouverte en édition. Aucun texte n’a été modifié.";return;}
      try{
        if(!jwsdInsertDiscoveryText(current.view.editor,this.text,mode.value)){error.textContent="Insertion non effectuée : vérifie les titres en double, le frontmatter et les blocs de code, ou choisis un autre emplacement.";return;}
        confirm.disabled=true;this.close();new Y.Notice("Découverte ajoutée à "+target.path+".");
      }catch(e){error.textContent="Insertion impossible. Vérifie la note avant de réessayer.";console.error("JWSD insertion",e);}
    };
  }
  onClose(){this.contentEl.empty();if(this.plugin._uxDiscoveryModal===this)this.plugin._uxDiscoveryModal=null;}
}
EN.prototype._uxInsertDiscovery=function(text,preferred,kind){
  if(typeof text!=="string"||!text.trim())return;
  const active=typeof jwsdDeskActive==="function"?jwsdDeskActive(this):null;
  if(active&&(!preferred||preferred===active.path)){preferred=active.path;if(jwsdDeskQuickInsert(this,text,kind))return;}
  this._uxDiscoveryModal?.close();
  const modal=new JwsdDiscoveryModal(this,text,preferred||this._uxNoteTargetPath,kind);
  this._uxDiscoveryModal=modal;modal.open();
};
EN.prototype._uxInsertAtlasSelection=function(selection){
  if(!selection?.key||!selection.title)return;
  const link=jwsdDiscoveryLink(selection.title,this.linkForSelection(selection));
  if(link)this._uxInsertDiscovery(link,this._uxNoteTargetPath,"research");
};
"""
def patch_discovery_insert(bundle: bytes) -> bytes:
    s=bundle.decode()
    def once(old,new):
        nonlocal s
        assert s.count(old)==1, 'Discovery insertion anchor: '+old[:130]
        s=s.replace(old,new,1)
    # Existing native citation formatting is unchanged. All reader and collection insertions converge here.
    start=s.index('insertMarkdownText(e){')
    end=s.index('async loadIndex(){',start)
    assert 'replaceSelection(e)' in s[start:end]
    s=s[:start]+'insertMarkdownText(e){this.host._uxInsertDiscovery(e,this.host._uxNoteTargetPath||this.lastMarkdownPath)}'+s[end:]
    start=s.index('insertMarkdownLink(e,a){')
    end=s.index('}class QR{',start)
    assert 'replaceSelection(' in s[start:end]
    s=s[:start]+'insertMarkdownLink(e,a){const text=jwsdDiscoveryLink(e,a);if(text)this.insertMarkdownText(text);else new Y.Notice("Lien de source non reconnu.")}'+s[end:]
    once('Be(o,"Insérer la référence","file-plus",()=>this.actions.insert(Yu(i)));',
         'Be(o,"Ajouter la référence à ma note","file-plus",()=>this.actions.insert(Yu(i)));i.excerpt&&i.url&&la(i.url)&&Be(o,"Ajouter l’extrait à ma note","text-quote",()=>this.actions.insert(uy({label:i.label,url:i.url},null,i.excerpt)));')
    once('Or(h,"Ajouter la citation","text-quote"',
         'Or(h,"Ajouter la citation à ma note","text-quote"')
    once('Or(h,"Insérer dans ma note","file-plus"',
         'Or(h,"Ajouter la référence à ma note","file-plus"')
    once('l&&I.jsxs("button",{type:"button",className:"atlas-vault-button",onClick:()=>t.openEntityNote(l),children:[I.jsx(Uo,{size:16}),I.jsx("span",{children:"Ouvrir la note d’étude"})]}),',
         'l&&I.jsxs("button",{type:"button",className:"atlas-vault-button jwsd-atlas-add-note",onClick:()=>t._uxInsertAtlasSelection(l),children:[I.jsx(Uo,{size:16}),I.jsx("span",{children:"Ajouter à ma note"})]}),l&&I.jsxs("button",{type:"button",className:"atlas-vault-button",onClick:()=>t.openEntityNote(l),children:[I.jsx(Uo,{size:16}),I.jsx("span",{children:"Ouvrir la note de la fiche"})]}),')
    return (s+'\n'+DISCOVERY_INSERT_HELPER+'\n').encode()

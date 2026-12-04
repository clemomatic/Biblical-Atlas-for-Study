"""Cumulative Alpha 36–43: documentary dossier, transparent dating, framing and relief diagnostics.
No historical facts or source verification statuses are silently rewritten."""
DOSSIER_HELPER=r"""function jwsdDatingProfile(record,event={}){
  const fold=s=>String(s||"").normalize("NFD").replace(/\p{M}/gu,"").toLowerCase();
  const raw=record||{},method=raw.normalizedMethod||raw.datingMethod||"Méthode non renseignée";
  const precisions=[raw.startPrecision,raw.endPrecision].filter(Boolean).map(fold);
  const confidence=fold(raw.confidence),uncertain=event.fuzzyStart||event.fuzzyEnd||event.historicalOpenStart||event.historicalOpenEnd;
  const noDate=record?!Number.isFinite(raw.startYear):!Number.isFinite(event.startYear);
  const precision=noDate?"Sans ancre absolue":precisions.some(p=>/inconnue|future|relative|avant|apres|borne ouverte|a verifier|thematique/.test(p))||event.historicalOpenStart||event.historicalOpenEnd?"Relative ou ouverte":precisions.some(p=>/approximative|estime|estimation|intervalle|saison|mois|harmonisation|deduction/.test(p))||uncertain?"Approximative":precisions.length?"Bornes déclarées":"Non renseignée";
  let level=({"tres elevee":4,"elevee":3,"moyenne":2,"faible":1,"a determiner":0})[confidence]??0;
  if(/convention visuelle/.test(fold(method)))level=Math.min(level,1);
  else if(/deduction narrative/.test(fold(method)))level=Math.min(level,2);
  if(event.certainty==="possible")level=Math.min(level,2);
  if(event.certainty==="unknown")level=0;
  if(!record)level=0;
  const labels=["Non évaluée","Hypothèse","Plausible","Confiance élevée déclarée","Confiance très élevée déclarée"];
  return {level,label:labels[level],precision,method,confidence:raw.confidence||"Non renseignée",verified:false};
}
function jwsdCorpusIndex(records){
  const ids=new Map();
  for(const record of records||[]){if(!record?.id)continue;const list=ids.get(record.id)||[];list.push(record);ids.set(record.id,list)}
  return ids;
}
let jwsdRawIndex;
function jwsdRecordFor(entity,person){
  if(!jwsdRawIndex)jwsdRawIndex=jwsdCorpusIndex(uM);
  // Never match a title or a date by similarity. Only an unambiguous stable ID.
  for(const id of [entity?.authoritativeRecordId,entity?.id,person?.legacyEventId,person?.id]){
    const matches=jwsdRawIndex.get(id);
    if(matches?.length===1)return matches[0];
  }
  return null;
}
function jwsdAuditRecord(record,ids){
  const issues=[];
  if((ids.get(record.id)||[]).length!==1)issues.push("Identifiant absent ou dupliqué");
  if(record.startYear===0||record.endYear===0)issues.push("Année zéro à examiner");
  if(Number.isFinite(record.startYear)&&Number.isFinite(record.endYear)&&record.endYear<record.startYear)issues.push("Bornes inversées");
  if(!Array.isArray(record.sourceUrls)||!record.sourceUrls.some(jwsdEvidenceUrl))issues.push("Lien documentaire absent");
  if(!record.normalizedMethod&&!record.datingMethod)issues.push("Méthode absente");
  if(!record.notes&&!record.positioningNotes)issues.push("Justification narrative absente");
  if(Number.isFinite(record.startYear)&&Number.isFinite(record.startMin)&&Number.isFinite(record.startMax)&&record.startYear<Math.min(record.startMin,record.startMax))issues.push("Début hors intervalle déclaré");
  if(Number.isFinite(record.startYear)&&Number.isFinite(record.startMin)&&Number.isFinite(record.startMax)&&record.startYear>Math.max(record.startMin,record.startMax))issues.push("Début hors intervalle déclaré");
  return {id:record.id,title:record.title,profile:jwsdDatingProfile(record),issues,review:"Source à relire"};
}
function jwsdEvidenceUrl(value){
  try{const u=new URL(value);return u.protocol==="https:"&&!u.username&&!u.password?u.href:null}catch{return null}
}
function jwsdFitPeriod(start,end,min,span,width){
  if(![start,end,min,span,width].every(Number.isFinite)||span<=0||width<=0||end<start)return null;
  const a=Math.max(min,start),b=Math.min(min+span,end);
  if(b<a)return null;
  const duration=Math.max(b-a,1),padding=Math.max(duration*.12,.25);
  const left=Math.max(min,a-padding),right=Math.min(min+span,b+padding);
  return {scale:width/Math.max(1,right-left),ratio:((left+right)/2-min)/span,start:left,end:right};
}
function jwsdFitEvent(event){
  if(!event||event.historicalOpenStart||event.historicalOpenEnd)return null;
  const raw=jwsdRecordFor(event,null);if(raw&&!Number.isFinite(raw.startYear))return null;
  if(!Number.isFinite(event.startPos))return null;
  const end=event.isPoint?event.startPos:event.endPos;
  return Number.isFinite(end)&&end>=event.startPos?{start:event.startPos,end}:null;
}
function jwsdCertaintyMeter({profile}){
  return I.jsxs("div",{className:"jwsd-dating-meter","aria-label":"Indice de confiance chronologique : "+profile.label,children:[
    I.jsx("span",{className:"jwsd-dating-bars","aria-hidden":"true",children:[1,2,3,4].map(n=>I.jsx("i",{"data-active":n<=profile.level?"yes":"no"},n))}),
    I.jsx("strong",{children:profile.label})
  ]});
}
function jwsdEvidenceMarkdown(record,title,event){
  const p=jwsdDatingProfile(record,event);
  const lines=["**"+String(title).replace(/\n/g," ")+" — datation**","- Indice de confiance : "+p.label,"- Précision : "+p.precision,"- Méthode déclarée : "+p.method,"- État : justification et sources à relire."];
  if(record?.startLabel)lines.push("- Début : "+record.startLabel);
  if(record?.endLabel)lines.push("- Fin : "+record.endLabel);
  if(record?.notes)lines.push("\nJustification du corpus (non relue) : "+record.notes);
  if(record?.positioningNotes)lines.push("\nPositionnement : "+record.positioningNotes);
  for(const url of [...new Set(record?.sourceUrls||[])].map(jwsdEvidenceUrl).filter(Boolean))lines.push("- "+url);
  return lines.join("\n");
}
function jwsdDossier({entity,person,title,event,events,people,places,relations,onFit,onEvent,onPerson,onPlace,onInsert,onRelations,onReferences}){
  const record=jwsdRecordFor(entity,entity===person?person:null),profile=jwsdDatingProfile(record,event||entity);
  const refs=[...new Set((record?.citedReferences||[]).filter(r=>r!=="Atlas actuel"))];
  const urls=[...new Set(record?.sourceUrls||[])].map(jwsdEvidenceUrl).filter(Boolean);
  const fit=onFit&&jwsdFitEvent(event),bounds=fit?[fit.start,fit.end]:null;
  const around=bounds?(events||[]).filter(e=>e.id!==event.id&&Number.isFinite(e.startPos)&&Number.isFinite(e.endPos)&&!e.historicalOpenStart&&!e.historicalOpenEnd&&e.startPos<=bounds[1]&&e.endPos>=bounds[0]).sort((a,b)=>a.startPos-b.startPos):[];
  const linked=(entity?.associatedLocationIds||person?.associatedLocationIds||[]).map(id=>(places||[]).find(p=>p.id===id)).filter(Boolean);
  return I.jsxs("section",{className:"jwsd-study-dossier",children:[
    I.jsx("h3",{children:"Repères d’étude"}),
    record?I.jsxs(I.Fragment,{children:[
      I.jsx(jwsdCertaintyMeter,{profile}),
      I.jsx("p",{className:"jwsd-dossier-muted",children:"Confiance dans le positionnement chronologique selon le corpus, non dans le récit biblique. Indice ordinal, non une probabilité ni une validation de source."}),
      I.jsxs("dl",{children:[
        I.jsx("dt",{children:"Début déclaré"}),I.jsx("dd",{children:record.startLabel||"Non déterminé"}),
        I.jsx("dt",{children:"Fin déclarée"}),I.jsx("dd",{children:record.endLabel||"Non déterminée"}),
        I.jsx("dt",{children:"Précision"}),I.jsx("dd",{children:profile.precision}),I.jsx("dt",{children:"Méthode"}),I.jsx("dd",{children:profile.method}),
        I.jsx("dt",{children:"Confiance du corpus"}),I.jsx("dd",{children:profile.confidence}),
        I.jsx("dt",{children:"Contrôle documentaire"}),I.jsx("dd",{children:"À relire — présence de sources, pas preuve de vérification"})
      ]}),
      record.notes&&I.jsxs("section",{children:[I.jsx("h4",{children:"Justification enregistrée"}),I.jsx("p",{className:"jwsd-dossier-note",children:record.notes})]}),
      record.positioningNotes&&I.jsxs("section",{children:[I.jsx("h4",{children:"Pourquoi ce positionnement ?"}),I.jsx("p",{className:"jwsd-dossier-note",children:record.positioningNotes})]}),
      I.jsxs("details",{open:true,children:[I.jsx("summary",{children:"Références à examiner ("+(refs.length+urls.length)+")"}),I.jsx("ul",{children:refs.map(r=>I.jsx("li",{children:r},r))}),I.jsx("ul",{children:urls.map((url,i)=>I.jsx("li",{children:I.jsx("a",{href:url,target:"_blank",rel:"noreferrer",children:"Source "+(i+1)+" · "+new URL(url).hostname})},url))}),I.jsx("p",{className:"jwsd-dossier-muted",children:"Ces sources sont associées à la fiche entière. Elles ne constituent pas encore une preuve individualisée de chaque borne."})]})
    ]}):I.jsx("p",{className:"jwsd-dossier-muted",children:"Aucun enregistrement chronologique correspondant par identifiant stable. Consulte les références natives ; aucun niveau de précision n’est inventé."}),
    I.jsxs("div",{className:"jwsd-dossier-actions",children:[
      fit&&I.jsx("button",{type:"button",className:"atlas-control",onClick:()=>onFit(event),children:"Cadrer cette période"}),
      I.jsx("button",{type:"button",className:"atlas-control",onClick:onReferences,children:"Toutes les sources"}),
      I.jsx("button",{type:"button",className:"atlas-control",onClick:onRelations,children:"Relations"}),
      record&&onInsert&&I.jsx("button",{type:"button",className:"atlas-control",onClick:()=>onInsert(jwsdEvidenceMarkdown(record,title,event)),children:"Ajouter la justification à ma note"})
    ]}),
    around.length>0&&I.jsxs("details",{children:[I.jsx("summary",{children:"Dans la même fenêtre temporelle ("+around.length+")"}),I.jsx("p",{className:"jwsd-dossier-muted",children:"Chevauchement calculé des positions du corpus ; ne démontre ni rencontre, ni simultanéité certaine."}),I.jsx("div",{className:"jwsd-dossier-list",children:around.slice(0,30).map(e=>I.jsx("button",{type:"button",onClick:()=>onEvent(e),children:e.text},e.id))}),around.length>30&&I.jsx("p",{children:"30 premiers repères ; cadre la période pour explorer les autres."})]}),
    linked.length>0&&I.jsxs("details",{children:[I.jsx("summary",{children:"Lieux associés ("+linked.length+")"}),I.jsx("div",{className:"jwsd-dossier-list",children:linked.map(p=>I.jsx("button",{type:"button",onClick:()=>onPlace(p),children:p.name},p.id))})]})
  ]});
}
function jwsdAuditDialog({onClose}){
  const [query,setQuery]=$.useState(""),[only,setOnly]=$.useState(false),[limit,setLimit]=$.useState(40);
  const rows=$.useMemo(()=>{const ids=jwsdCorpusIndex(uM);return uM.map(r=>jwsdAuditRecord(r,ids))},[]);
  const shown=rows.filter(r=>(!only||r.issues.length)&&[r.title,r.id,r.profile.method].join(" ").toLocaleLowerCase("fr").includes(query.toLocaleLowerCase("fr")));
  const counts=[0,0,0,0,0];for(const row of rows)counts[row.profile.level]++;
  return I.jsxs("dialog",{open:true,className:"jwsd-corpus-audit",role:"dialog",onKeyDown:e=>{if(e.key==="Escape"){e.preventDefault();e.stopPropagation();onClose()}},"aria-label":"Registre documentaire du corpus",children:[
    I.jsx("h2",{children:"Registre documentaire"}),
    I.jsx("button",{type:"button",className:"atlas-control",onClick:onClose,children:"Fermer"}),
    I.jsx("p",{children:rows.length+" fiches sources · "+rows.filter(r=>r.issues.length).length+" à examiner sur des contrôles structurels. Aucune source n’est déclarée relue par cet audit."}),
    I.jsx("div",{className:"jwsd-dossier-list",children:counts.map((n,i)=>I.jsx("span",{children:["Non évaluée","Hypothèse","Plausible","Élevée déclarée","Très élevée déclarée"][i]+" : "+n},i))}),
    I.jsx("input",{type:"search",value:query,placeholder:"Titre, identifiant, méthode",onChange:e=>{setQuery(e.target.value);setLimit(40)},"aria-label":"Filtrer le registre"}),
    I.jsxs("label",{children:[I.jsx("input",{type:"checkbox",checked:only,onChange:e=>setOnly(e.target.checked)})," Contrôles structurels à examiner"]}),
    I.jsx("div",{className:"jwsd-audit-results",children:shown.slice(0,limit).map(r=>I.jsxs("details",{children:[I.jsx("summary",{children:r.title+" · "+r.id}),I.jsx(jwsdCertaintyMeter,{profile:r.profile}),I.jsx("p",{children:r.profile.method+" · "+r.profile.precision+" · "+r.review}),I.jsx("p",{children:r.issues.length?r.issues.join(" ; "):"Aucune anomalie structurelle détectée par ces contrôles."})]},r.id))}),
    shown.length>limit&&I.jsx("button",{type:"button",className:"atlas-control",onClick:()=>setLimit(limit+40),children:"Afficher 40 autres fiches"})
  ]});
}
function jwsdDossierHeader({title,type,onClose}){
  return I.jsxs("header",{className:"jwsd-dossier-header",children:[I.jsxs("div",{children:[I.jsx("small",{children:type}),I.jsx("h2",{children:title})]}),I.jsx("button",{type:"button",className:"atlas-control",onClick:onClose,"aria-label":"Fermer la fiche",children:"×"})]});
}
function jwsdTerrainStatus({status,online,mode}){
  if(mode!=="terrain-detail")return null;
  return I.jsx("p",{className:"jwsd-terrain-status",role:"status",children:status?.ok?"Relief Mapterhorn : "+status.ok+" tuile(s) affichée(s)"+(status.failed?" · "+status.failed+" indisponible(s)":""):status?.failed?online?"Relief indisponible ; fond simplifié conservé.":"Aucun relief en cache. Active les cartes en ligne dans les réglages.":online?"Chargement du relief détaillé…":"Recherche du relief en cache…"});
}
"""
def patch_dossier(bundle:bytes)->bytes:
    s=bundle.decode()
    def once(a,b):
        nonlocal s
        assert s.count(a)==1,'Dossier anchor '+str(s.count(a))+': '+a[:150]
        s=s.replace(a,b,1)
    # Native map layer service gets a distinct detailed mode. Never enable online access without permission.
    once('oe.createPane("historicalRoads"),oe.getPane("historicalRoads").style.zIndex="320"','oe.createPane("atlasTerrain"),oe.getPane("atlasTerrain").style.zIndex="250",oe.getPane("atlasTerrain").style.pointerEvents="none",oe.createPane("historicalRoads"),oe.getPane("historicalRoads").style.zIndex="320"')
    once('return t==="light-map"||t==="natural-relief"?t:"natural-relief"','return t==="light-map"||t==="natural-relief"||t==="terrain-detail"?t:"natural-relief"')
    once('createLayer:de=>t.maps.createLayer(de,n.settings.allowOnlineMaps)','createLayer:(de,report)=>t.maps.createLayer(de,n.settings.allowOnlineMaps,report)')
    once('Q.createLayer(_)]','Q.createLayer(_,jwsdReportTerrain)]')
    once('const Te=Qt.layerGroup([s1(h),Q.createLayer(_,jwsdReportTerrain)]).addTo(oe);','let live=true;const jwsdReportTerrain=ok=>{if(live)jwsdSetTerrain(old=>({ok:old.ok+(ok?1:0),failed:old.failed+(ok?0:1)}))};jwsdSetTerrain({ok:0,failed:0});const Te=Qt.layerGroup([s1(h),Q.createLayer(_,jwsdReportTerrain)]).addTo(oe);')
    once('return()=>{oe.removeLayer(Te),oe.getContainer().style.backgroundColor=""}}if(!v)','return()=>{live=false;oe.removeLayer(Te),oe.getContainer().style.backgroundColor=""}}if(!v)')
    once('[he,je]=$.useState(h5);return','[he,je]=$.useState(h5),[jwsdTerrain,jwsdSetTerrain]=$.useState({ok:0,failed:0});return')
    once('_==="natural-relief"?"Fond physique":"Repérage actuel"','_==="terrain-detail"?"Relief détaillé":_==="natural-relief"?"Fond physique":"Repérage actuel"')
    once('["natural-relief","Fond physique",Q?"Relief détaillé si disponible, hydrographie et paysages":"Sans routes modernes",Nh],','["natural-relief","Fond physique",Q?"Fond général et hydrographie":"Sans routes modernes",Nh],...(Q?[["terrain-detail","Relief détaillé","Ombrage Mapterhorn · en ligne ou cache",Nh]]:[]),')
    once('I.jsx(TA,{"aria-hidden":"true",className:\x60size-4 text-[var(--color-ink-muted)] transition-transform \x24{he?"rotate-180":""}\x60})]}),n&&n.startYear','I.jsx(TA,{"aria-hidden":"true",className:\x60size-4 text-[var(--color-ink-muted)] transition-transform \x24{he?"rotate-180":""}\x60})]}),I.jsx(jwsdTerrainStatus,{status:jwsdTerrain,online:v,mode:_}),n&&n.startYear')
    # Compact dossier replaces the decorative hero, preserves native relationships and references.
    once('onExplorePeriod:jwsdExplore,hideOnMobile:w=!1','onExplorePeriod:jwsdExplore,onFitPeriod:jwsdFit,onInsertEvidence:jwsdInsert,hideOnMobile:w=!1')
    start=s.index('I.jsxs("div",{className:"relative shrink-0",children:[I.jsx(q5,{title:U,type:O,media:de,')
    end=s.index(',I.jsx("div",{role:"tablist","aria-label":"Sections de la fiche"',start)
    s=s[:start]+'I.jsx(jwsdDossierHeader,{title:U,type:O,onClose:p})'+s[end:]
    once('label:"Présentation",icon:UE','label:"Étude",icon:UE')
    once('I.jsx(Lr,{icon:I.jsx(UE,{className:"size-4"}),children:"En bref"})','I.jsx(jwsdDossier,{entity:oe,person:fe,title:U,event:t||d.find(re=>re.id===fe?.legacyEventId)||d.find(re=>re.historicalPersonId===fe?.id&&re.historicalPersonSpanKind==="lifespan"),events:d,people:g,places:o,onFit:jwsdFit,onEvent:h,onPerson:B,onPlace:v,onInsert:jwsdInsert,onRelations:()=>D("relations"),onReferences:()=>D("references")})')
    once('onExplorePeriod:jwsdEvent=>{const context=jwsdEventContext(jwsdEvent);if(context)V(context)},hideOnMobile:','onExplorePeriod:jwsdEvent=>{const context=jwsdEventContext(jwsdEvent);if(context)V(context)},onFitPeriod:jwsdEvent=>{const fit=jwsdFitEvent(jwsdEvent);if(!fit)return;const pad=Math.max((fit.end-fit.start)*.12,.5);l("timeline");Re();Q(old=>({period:{startYear:fit.start-pad,endYear:fit.end+pad},key:old.key+1}))},onInsertEvidence:t?.onInsertEvidence,hideOnMobile:')
    once('onSelectionChange:V,linkForSelection:t.linkForSelection','onSelectionChange:V,onInsertEvidence:text=>t._uxInsertDiscovery(text,t._uxNoteTargetPath),linkForSelection:t.linkForSelection')
    # Reuse the stable Alpha 34 zoom controller. Store exact prior scale and ratio.
    once('jwsdZoom=jwsdUseTimelineZoom(U,z,Ve,N,R,g),et=jwsdZoom.read;', 'jwsdZoom=jwsdUseTimelineZoom(U,z,Ve,N,R,g),[jwsdFrames,jwsdSetFrames]=$.useState([]),[jwsdAuditOpen,jwsdSetAuditOpen]=$.useState(false),et=jwsdZoom.read;')
    once('I.jsx(jwsdNewTimelineCanvas,{eras:t,books:mr,','jwsdAuditOpen&&I.jsx(jwsdAuditDialog,{onClose:()=>jwsdSetAuditOpen(false)}),I.jsx(jwsdNewTimelineCanvas,{onFit:event=>{const fit=jwsdFitEvent(event),el=U.current;if(!fit||!el)return;const frame=jwsdFitPeriod(fit.start,fit.end,ta,Ve,el.clientWidth);if(!frame)return;jwsdSetFrames(old=>[...old.slice(-9),{scale:z,ratio:(el.scrollLeft+el.clientWidth/2)/We}]);jwsdZoom.request(frame.scale,el.clientWidth/2,frame.ratio)},onBack:jwsdFrames.length?()=>{const el=U.current,frame=jwsdFrames[jwsdFrames.length-1];if(!el||!frame)return;jwsdSetFrames(old=>old.slice(0,-1));jwsdZoom.request(frame.scale,el.clientWidth/2,frame.ratio)}:null,onAudit:()=>jwsdSetAuditOpen(true),eras:t,books:mr,')
    return (s+'\n'+DOSSIER_HELPER+'\n').encode()

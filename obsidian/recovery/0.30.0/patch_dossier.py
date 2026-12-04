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
let jwsdRawIndex,jwsdLifeIndex;
function jwsdLifeRecords(personId){
  // Use the canonical alias table and the original corpus' life/subject classification.
  // Never infer identity from display names or treat an activity as an entire lifespan.
  if(typeof vi!=="function"||typeof zo!=="function"||typeof ju!=="function")return [];
  if(!jwsdLifeIndex){
    jwsdLifeIndex=new Map();
    for(const record of uM){
      if(!zo(record))continue;
      const id=vi(ju(record));if(!id)continue;
      const list=jwsdLifeIndex.get(id)||[];list.push(record);jwsdLifeIndex.set(id,list);
    }
  }
  return jwsdLifeIndex.get(vi(personId))||[];
}
function jwsdRecordFor(entity,person){
  if(!jwsdRawIndex)jwsdRawIndex=jwsdCorpusIndex(uM);
  // A person's record must describe a life, not a reign or an associated event.
  if(person){
    const candidates=jwsdLifeRecords(person.id);
    if(candidates.length===1)return candidates[0];
    if(candidates.length>1)return null;
    // A native life span explicitly linked to an authoritative source is also valid.
    if(typeof Em!=="undefined"){
      const ids=[...new Set(Em.events.filter(e=>e.historicalPersonSpanKind==="lifespan"&&typeof vi==="function"&&vi(e.historicalPersonId)===vi(person.id)).map(e=>e.authoritativeRecordId).filter(Boolean))];
      if(ids.length===1){const matches=jwsdRawIndex.get(ids[0]);if(matches?.length===1&&(typeof zo!=="function"||zo(matches[0])))return matches[0]}
    }
    return null;
  }
  for(const id of [entity?.authoritativeRecordId,entity?.id]){
    const matches=jwsdRawIndex.get(id);
    if(matches?.length===1)return matches[0];
  }
  return null;
}
// Explicit audit candidates, not a deletion or a merge of documentary claims.
const jwsdPotentialDuplicates=new Map([
 ["samuel-onction-saul","event-wcg-onction-saul-1117"],["event-wcg-onction-saul-1117","samuel-onction-saul"],
 ["alliance-davidique","bm-alliance-david-1070"],["bm-alliance-david-1070","alliance-davidique"]
]);
function jwsdAuditRecord(record,ids){
  const issues=[];
  if(jwsdPotentialDuplicates.has(record.id))issues.push("Doublon potentiel avec "+jwsdPotentialDuplicates.get(record.id)+" — rapprocher les sources avant fusion.");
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
const jwsdEmptyReviews=Object.freeze({});
const jwsdReviewKinds={supports:"Confirme cette information",qualifies:"À nuancer",contradicts:"En désaccord",insufficient:"Source insuffisante"};
const jwsdReviewClaims={start:"Borne de début",end:"Borne de fin",method:"Méthode / justification"};
function jwsdClaimValue(record,claim){
  return claim==="start"?record?.startLabel:claim==="end"?record?.endLabel:claim==="method"?[record?.datingMethod,record?.normalizedMethod,record?.notes,record?.positioningNotes].filter(Boolean).join(" · "):null;
}
function jwsdReviewEntry(record,claim,input){
  const value=jwsdClaimValue(record,claim),source=String(input?.source||"").trim(),note=String(input?.note||"").trim();
  if(!record?.id||!value||!Object.hasOwn(jwsdReviewKinds,input?.conclusion)||!source||!note||source.length>1000||note.length>4000)throw Error("Précise la référence, la conclusion et ta justification.");
  if(/^[a-z][a-z0-9+.-]*:\/\//i.test(source)&&!jwsdEvidenceUrl(source))throw Error("Utilise un lien HTTPS ou une référence textuelle.");
  return {recordId:record.id,claim,value,source,note,conclusion:input.conclusion,reviewedAt:new Date().toISOString()};
}
function jwsdReadReviewData(data){
  if(!data||typeof data!=="object"||Array.isArray(data))return {};
  const out={};
  for(const entry of Object.values(data).slice(0,3000)){
    if(!entry||typeof entry.recordId!=="string"||!Object.hasOwn(jwsdReviewClaims,entry.claim)||!Object.hasOwn(jwsdReviewKinds,entry.conclusion)||typeof entry.value!=="string"||typeof entry.source!=="string"||typeof entry.note!=="string"||!entry.source.trim()||!entry.note.trim()||entry.source.length>1000||entry.note.length>4000||typeof entry.reviewedAt!=="string")continue;
    out[entry.recordId+":"+entry.claim]={recordId:entry.recordId,claim:entry.claim,value:entry.value,source:entry.source,note:entry.note,conclusion:entry.conclusion,reviewedAt:entry.reviewedAt};
  }
  return out;
}
const jwsdReviewAdapters=new WeakMap();
function jwsdReviewAdapter(host){
  let adapter=jwsdReviewAdapters.get(host);
  if(adapter)return adapter;
  let queue=Promise.resolve(),visible=host.jwsdReviews||{},listeners=new Set();
  adapter={
    get:()=>visible,
    subscribe:fn=>{listeners.add(fn);return()=>listeners.delete(fn)},
    save(record,claim,input){
      let entry;
      try{entry=jwsdReviewEntry(record,claim,input)}catch(error){return Promise.reject(error)}
      const operation=queue.catch(()=>{}).then(async()=>{
        const before=host.jwsdReviews||{};
        host.jwsdReviews={...before,[record.id+":"+claim]:entry};
        try{await host.enqueuePluginData()}catch(error){host.jwsdReviews=before;try{await host.enqueuePluginData()}catch{}throw error}
        visible=host.jwsdReviews;for(const listener of listeners)listener();
        return entry;
      });
      queue=operation;return operation;
    }
  };
  jwsdReviewAdapters.set(host,adapter);
  return adapter;
}
function jwsdUseReviews(store){
  return $.useSyncExternalStore(store?.subscribe||(()=>()=>{}),store?.get||(()=>jwsdEmptyReviews));
}
function jwsdReviewState(record,entry){
  if(!entry)return "À relire";
  return jwsdClaimValue(record,entry.claim)===entry.value?"Relecture personnelle · "+jwsdReviewKinds[entry.conclusion]:"À revoir : information modifiée depuis la relecture";
}
function jwsdClaimReview({record,claim,store,entry}){
  const value=jwsdClaimValue(record,claim);
  const [source,setSource]=$.useState(entry?.source||""),[note,setNote]=$.useState(entry?.note||""),[conclusion,setConclusion]=$.useState(entry?.conclusion||"insufficient"),[saving,setSaving]=$.useState(false),[error,setError]=$.useState("");
  if(!value)return null;
  const submit=async e=>{
    e.preventDefault();if(saving)return;setSaving(true);setError("");
    try{await store.save(record,claim,{source,note,conclusion})}catch(err){setError(err instanceof Error?err.message:"Enregistrement non confirmé.")}
    finally{setSaving(false)}
  };
  return I.jsxs("details",{className:"jwsd-claim-review",children:[
    I.jsx("summary",{children:jwsdReviewClaims[claim]+" · "+jwsdReviewState(record,entry)}),
    I.jsx("p",{className:"jwsd-dossier-note",children:value}),
    entry&&I.jsxs("div",{className:"jwsd-dossier-muted",children:[I.jsx("p",{children:"Source relue : "+entry.source}),I.jsx("p",{children:entry.note}),I.jsx("p",{children:"Relecture locale : "+entry.reviewedAt.slice(0,10)})]}),
    store&&I.jsxs("form",{className:"jwsd-claim-form",onSubmit:submit,children:[
      I.jsxs("label",{children:["Référence précise ou URL de la source",I.jsx("input",{value:source,maxLength:1000,required:true,onChange:e=>setSource(e.target.value)})]}),
      I.jsxs("label",{children:["Conclusion personnelle",I.jsx("select",{value:conclusion,onChange:e=>setConclusion(e.target.value),children:Object.entries(jwsdReviewKinds).map(([key,label])=>I.jsx("option",{value:key,children:label},key))})]}),
      I.jsxs("label",{children:["Justification / passage exact / calcul",I.jsx("textarea",{value:note,required:true,maxLength:4000,rows:3,onChange:e=>setNote(e.target.value)})]}),
      error&&I.jsx("p",{role:"alert",children:error}),
      I.jsx("button",{type:"submit",className:"atlas-control",disabled:saving,children:saving?"Enregistrement…":"Enregistrer ma relecture"})
    ]})
  ]});
}
function jwsdEvidenceMarkdown(record,title,event,reviews){
  const p=jwsdDatingProfile(record,event);
  const lines=["**"+String(title).replace(/\n/g," ")+" — datation**","- Indice de confiance : "+p.label,"- Précision : "+p.precision,"- Méthode déclarée : "+p.method,"- État : justification et sources à relire."];
  if(record?.startLabel)lines.push("- Début : "+record.startLabel);
  if(record?.endLabel)lines.push("- Fin : "+record.endLabel);
  if(record?.notes)lines.push("\nJustification du corpus (non relue) : "+record.notes);
  if(record?.positioningNotes)lines.push("\nPositionnement : "+record.positioningNotes);
  for(const url of [...new Set(record?.sourceUrls||[])].map(jwsdEvidenceUrl).filter(Boolean))lines.push("- "+url);
  for(const claim of Object.keys(jwsdReviewClaims)){const entry=reviews?.[record?.id+":"+claim];if(entry)lines.push("\nRelecture personnelle — "+jwsdReviewClaims[claim]+": "+jwsdReviewState(record,entry)+"\nSource : "+entry.source+"\n"+entry.note)}
  return lines.join("\n");
}
// Presentation-only equivalents explicitly identified in the Alpha 52 audit.
const jwsdDisplayPairs=[["samuel-onction-saul","event-wcg-onction-saul-1117"],["alliance-davidique","bm-alliance-david-1070"]];
function jwsdSameDisplayedPeriod(a,b){
  return a&&b&&!a.historicalPersonId&&!b.historicalPersonId&&Number.isFinite(a.startPos)&&Number.isFinite(a.endPos)&&a.startYear===b.startYear&&a.endYear===b.endYear&&Math.abs(a.startPos-b.startPos)<1&&Math.abs(a.endPos-b.endPos)<1&&!a.personalization&&!b.personalization;
}
function jwsdDisplayEvents(events,selected){
  const byId=new Map(events.map(e=>[e.id,e])),hidden=new Set();
  for(const [primary,alternate] of jwsdDisplayPairs){
    if(jwsdSameDisplayedPeriod(byId.get(primary),byId.get(alternate)))hidden.add(selected===alternate?primary:alternate);
  }
  return events.filter(e=>!hidden.has(e.id));
}
function jwsdDisplayAlternates(event,events){
  if(!event)return [];
  const pair=jwsdDisplayPairs.find(ids=>ids.includes(event.id));
  return pair?(events||[]).filter(e=>e.id!==event.id&&pair.includes(e.id)&&jwsdSameDisplayedPeriod(event,e)):[];
}
function jwsdDossier({entity,person,title,event,events,people,places,relations,onFit,onEvent,onPerson,onPlace,onInsert,onRelations,onReferences,reviewStore}){
  const reviews=jwsdUseReviews(reviewStore),record=jwsdRecordFor(entity,entity===person?person:null),profile=jwsdDatingProfile(record,event||entity);
  const refs=[...new Set((record?.citedReferences||[]).filter(r=>r!=="Atlas actuel"))];
  const urls=[...new Set(record?.sourceUrls||[])].map(jwsdEvidenceUrl).filter(Boolean);
  const nativeRefs=[...new Set([...(entity?.biblicalReferences||[]),...(entity?.documentaryReferences||[])])];
  const nativeSources=[...(entity?.sources||[]),...(entity?.encyclopediaReferences||[]).map(r=>({label:r.articleTitle,url:r.url}))];
  const alternatives=jwsdDisplayAlternates(event,events),fit=onFit&&jwsdFitEvent(event),bounds=fit?[fit.start,fit.end]:null;
  const around=bounds?(events||[]).filter(e=>e.id!==event.id&&Number.isFinite(e.startPos)&&Number.isFinite(e.endPos)&&!e.historicalOpenStart&&!e.historicalOpenEnd&&e.startPos<=bounds[1]&&e.endPos>=bounds[0]).sort((a,b)=>a.startPos-b.startPos):[];
  const linked=(entity?.associatedLocationIds||person?.associatedLocationIds||[]).map(id=>(places||[]).find(p=>p.id===id)).filter(Boolean);
  return I.jsxs("section",{className:"jwsd-study-dossier",children:[
    I.jsx("h3",{children:"Repères d’étude"}),
    jwsdPotentialDuplicates.has(event?.id||entity?.id)&&I.jsx("p",{className:"jwsd-dossier-muted",children:"Doublon potentiel : "+jwsdPotentialDuplicates.get(event?.id||entity?.id)+". Les deux fiches sont conservées tant que leurs sources n’ont pas été rapprochées."}),record?I.jsxs(I.Fragment,{children:[
      I.jsx(jwsdCertaintyMeter,{profile}),
      I.jsx("p",{className:"jwsd-dossier-muted",children:"Confiance dans le positionnement chronologique selon le corpus, non dans le récit biblique. Indice ordinal, non une probabilité ni une validation de source."}),entity?.personalization&&I.jsx("p",{className:"jwsd-dossier-muted",children:"Fiche personnalisée : ces repères et justifications se rapportent au corpus original, pas nécessairement aux données modifiées dans le coffre."}),
      I.jsxs("dl",{children:[
        I.jsx("dt",{children:"Début déclaré"}),I.jsx("dd",{children:record.startLabel||"Non déterminé"}),
        I.jsx("dt",{children:"Fin déclarée"}),I.jsx("dd",{children:record.endLabel||"Non déterminée"}),
        I.jsx("dt",{children:"Précision"}),I.jsx("dd",{children:profile.precision}),I.jsx("dt",{children:"Méthode"}),I.jsx("dd",{children:profile.method}),
        I.jsx("dt",{children:"Confiance du corpus"}),I.jsx("dd",{children:profile.confidence}),
        I.jsx("dt",{children:"Contrôle documentaire"}),I.jsx("dd",{children:"Sources présentes · relecture personnelle distincte"})
      ]}),
      record.notes&&I.jsxs("section",{children:[I.jsx("h4",{children:"Justification enregistrée"}),I.jsx("p",{className:"jwsd-dossier-note",children:record.notes})]}),
      record.positioningNotes&&I.jsxs("section",{children:[I.jsx("h4",{children:"Pourquoi ce positionnement ?"}),I.jsx("p",{className:"jwsd-dossier-note",children:record.positioningNotes})]}),reviewStore&&I.jsxs("section",{className:"jwsd-review-section",children:[I.jsx("h4",{children:"Ma relecture, affirmation par affirmation"}),I.jsx("p",{className:"jwsd-dossier-muted",children:"Tes conclusions sont conservées dans les données locales du plugin. Elles ne changent pas le corpus original ni son indice déclaré."}),...Object.keys(jwsdReviewClaims).map(claim=>I.jsx(jwsdClaimReview,{record,claim,store:reviewStore,entry:reviews[record.id+":"+claim]},record.id+":"+claim))]}),
      I.jsxs("details",{open:true,children:[I.jsx("summary",{children:"Références à examiner ("+(refs.length+urls.length)+")"}),I.jsx("ul",{children:refs.map(r=>I.jsx("li",{children:r},r))}),I.jsx("ul",{children:urls.map((url,i)=>I.jsx("li",{children:I.jsx("a",{href:url,target:"_blank",rel:"noreferrer",children:"Source "+(i+1)+" · "+new URL(url).hostname})},url))}),I.jsx("p",{className:"jwsd-dossier-muted",children:"Ces sources sont associées à la fiche entière. Elles ne constituent pas encore une preuve individualisée de chaque borne."})]})
    ]}):I.jsxs("section",{className:"jwsd-dossier-native-sources",children:[
      I.jsx("p",{className:"jwsd-dossier-muted",children:person?"Aucune datation de vie reliée sans ambiguïté au registre. Les activités et les références restent consultables ; elles ne donnent pas nécessairement les dates de naissance et de mort.":"Aucun repère du registre relié sans ambiguïté. Les références natives restent consultables."}),
      nativeRefs.length>0&&I.jsx("ul",{children:nativeRefs.map(ref=>I.jsx("li",{children:ref},ref))}),
      nativeSources.length>0&&I.jsx("ul",{children:nativeSources.map((source,index)=>I.jsx("li",{children:jwsdEvidenceUrl(source.url)?I.jsx("a",{href:jwsdEvidenceUrl(source.url),target:"_blank",rel:"noreferrer",children:source.label||"Source documentaire"}):source.label||"Source documentaire"},index))})
    ]}),
    I.jsxs("div",{className:"jwsd-dossier-actions",children:[
      fit&&I.jsx("button",{type:"button",className:"atlas-control",onClick:()=>onFit(event),children:"Cadrer cette période"}),
      I.jsx("button",{type:"button",className:"atlas-control",onClick:onReferences,children:"Toutes les sources"}),
      I.jsx("button",{type:"button",className:"atlas-control",onClick:onRelations,children:"Relations"}),
      record&&onInsert&&I.jsx("button",{type:"button",className:"atlas-control",onClick:()=>onInsert(jwsdEvidenceMarkdown(record,title,event,reviews)),children:"Ajouter la justification à ma note"})
    ]}),
    alternatives.length>0&&I.jsxs("section",{className:"jwsd-dossier-native-sources",children:[
      I.jsx("h4",{children:"Repères rapprochés dans la frise"}),
      I.jsx("p",{className:"jwsd-dossier-muted",children:"Deux fiches du corpus décrivent ce repère à la même année. Leurs positions techniques peuvent différer ; le regroupement visuel ne constitue pas une confirmation de la date. Les deux sources restent à relire."}),
      ...alternatives.map(e=>I.jsx("button",{type:"button",className:"atlas-control",onClick:()=>onEvent(e),children:e.text},e.id))
    ]}),
    around.length>0&&I.jsxs("details",{children:[I.jsx("summary",{children:"Dans la même fenêtre temporelle ("+around.length+")"}),I.jsx("p",{className:"jwsd-dossier-muted",children:"Chevauchement calculé des positions du corpus ; ne démontre ni rencontre, ni simultanéité certaine."}),I.jsx("div",{className:"jwsd-dossier-list",children:around.slice(0,30).map(e=>I.jsx("button",{type:"button",onClick:()=>onEvent(e),children:e.text},e.id))}),around.length>30&&I.jsx("p",{children:"30 premiers repères ; cadre la période pour explorer les autres."})]}),
    linked.length>0&&I.jsxs("details",{children:[I.jsx("summary",{children:"Lieux associés ("+linked.length+")"}),I.jsx("div",{className:"jwsd-dossier-list",children:linked.map(p=>I.jsx("button",{type:"button",onClick:()=>onPlace(p),children:p.name},p.id))})]})
  ]});
}
function jwsdAuditDialog({onClose,reviewStore}){
  const reviews=jwsdUseReviews(reviewStore);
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
    I.jsx("div",{className:"jwsd-audit-results",children:shown.slice(0,limit).map(r=>I.jsxs("details",{children:[I.jsx("summary",{children:r.title+" · "+r.id}),I.jsx(jwsdCertaintyMeter,{profile:r.profile}),I.jsx("p",{children:r.profile.method+" · "+r.profile.precision+" · "+r.review}),I.jsx("p",{children:Object.keys(jwsdReviewClaims).filter(claim=>reviews[r.id+":"+claim]).length+" relecture(s) personnelle(s) consignée(s)"}),I.jsx("p",{children:r.issues.length?r.issues.join(" ; "):"Aucune anomalie structurelle détectée par ces contrôles."})]},r.id))}),
    shown.length>limit&&I.jsx("button",{type:"button",className:"atlas-control",onClick:()=>setLimit(limit+40),children:"Afficher 40 autres fiches"})
  ]});
}
function jwsdDossierHeader({title,type,onClose}){
  return I.jsxs("header",{className:"jwsd-dossier-header",children:[I.jsxs("div",{children:[I.jsx("small",{children:type}),I.jsx("h2",{children:title})]}),I.jsx("button",{type:"button",className:"atlas-control",onClick:onClose,"aria-label":"Fermer la fiche",children:"×"})]});
}
function jwsdTerrainStatus({status,online,mode,zoom}){
  if(mode!=="terrain-detail")return null;
  if(zoom<3)return I.jsx("p",{className:"jwsd-terrain-status",children:"Agrandis la carte pour afficher le relief détaillé."});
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
    once('I.jsx(TA,{"aria-hidden":"true",className:\x60size-4 text-[var(--color-ink-muted)] transition-transform \x24{he?"rotate-180":""}\x60})]}),n&&n.startYear','I.jsx(TA,{"aria-hidden":"true",className:\x60size-4 text-[var(--color-ink-muted)] transition-transform \x24{he?"rotate-180":""}\x60})]}),I.jsx(jwsdTerrainStatus,{status:jwsdTerrain,online:v,mode:_,zoom:be}),n&&n.startYear')
    # Compact dossier replaces the decorative hero, preserves native relationships and references.
    once('onExplorePeriod:jwsdExplore,hideOnMobile:w=!1','onExplorePeriod:jwsdExplore,onFitPeriod:jwsdFit,onInsertEvidence:jwsdInsert,reviewStore:jwsdReviews,hideOnMobile:w=!1')
    start=s.index('I.jsxs("div",{className:"relative shrink-0",children:[I.jsx(q5,{title:U,type:O,media:de,')
    end=s.index(',I.jsx("div",{role:"tablist","aria-label":"Sections de la fiche"',start)
    s=s[:start]+'I.jsx(jwsdDossierHeader,{title:U,type:O,onClose:p})'+s[end:]
    once('label:"Présentation",icon:UE','label:"Étude",icon:UE')
    once('I.jsx(Lr,{icon:I.jsx(UE,{className:"size-4"}),children:"En bref"})','I.jsx(jwsdDossier,{entity:oe,person:fe,title:U,event:t||d.find(re=>re.id===fe?.legacyEventId)||d.find(re=>re.historicalPersonId===fe?.id&&re.historicalPersonSpanKind==="lifespan"),events:d,people:g,places:o,onFit:jwsdFit,onEvent:h,onPerson:B,onPlace:v,onInsert:jwsdInsert,reviewStore:jwsdReviews,onRelations:()=>D("relations"),onReferences:()=>D("references")})')
    once('onExplorePeriod:jwsdEvent=>{const context=jwsdEventContext(jwsdEvent);if(context)V(context)},hideOnMobile:','onExplorePeriod:jwsdEvent=>{const context=jwsdEventContext(jwsdEvent);if(context)V(context)},onFitPeriod:jwsdEvent=>{const fit=jwsdFitEvent(jwsdEvent);if(!fit)return;const pad=Math.max((fit.end-fit.start)*.12,.5);l("timeline");Re();Q(old=>({period:{startYear:fit.start-pad,endYear:fit.end+pad,jwsdFit:true},key:old.key+1}))},onInsertEvidence:t?.onInsertEvidence,reviewStore:t?.reviewStore,hideOnMobile:')
    once('onSelectionChange:V,linkForSelection:t.linkForSelection','onSelectionChange:V,onInsertEvidence:text=>t._uxInsertDiscovery(text,t._uxNoteTargetPath),reviewStore:jwsdReviewAdapter(t),linkForSelection:t.linkForSelection')
    # Reuse the existing serialized plugin-data queue; reviews are separate from dates and research.
    once('const a=await this.loadData();try{this.settings=', 'const a=await this.loadData();this.jwsdReviews=jwsdReadReviewData(a?.jwsdChronologyReviews);try{this.settings=')
    once('bibleLabCollection:this.researchCollection,bibleLabArchive:this.researchArchive};return this.dataWriteQueue=', 'bibleLabCollection:this.researchCollection,bibleLabArchive:this.researchArchive,jwsdChronologyReviews:this.jwsdReviews||{}};return this.dataWriteQueue=')
    once('searchQuery:y,ageProbe:B})=>{','searchQuery:y,ageProbe:B,reviewStore:jwsdReviews})=>{')
    once('searchQuery:"",ageProbe:t?.ageProbe})','searchQuery:"",ageProbe:t?.ageProbe,reviewStore:t?.reviewStore})')
    # Reuse the stable Alpha 34 zoom controller. Store exact prior scale and ratio.
    once('jwsdZoom=jwsdUseTimelineZoom(U,z,Ve,N,R,g),et=jwsdZoom.read;', 'jwsdZoom=jwsdUseTimelineZoom(U,z,Ve,N,R,g),[jwsdFrames,jwsdSetFrames]=$.useState([]),[jwsdAuditOpen,jwsdSetAuditOpen]=$.useState(false),et=jwsdZoom.read;')
    once('O.current=!0;Z.current=d;jwsdZoom.request(scale,T.clientWidth/2,ratio)','if(l?.jwsdFit&&O.current&&Z.current!==d)jwsdSetFrames(old=>[...old.slice(-9),{scale:z,ratio:(T.scrollLeft+T.clientWidth/2)/We}]);O.current=!0;Z.current=d;jwsdZoom.request(scale,T.clientWidth/2,ratio)')
    once('I.jsx(jwsdNewTimelineCanvas,{eras:t,books:mr,','jwsdAuditOpen&&I.jsx(jwsdAuditDialog,{onClose:()=>jwsdSetAuditOpen(false),reviewStore:jwsdReviews}),I.jsx(jwsdNewTimelineCanvas,{onFit:event=>{const fit=jwsdFitEvent(event),el=U.current;if(!fit||!el)return;const frame=jwsdFitPeriod(fit.start,fit.end,ta,Ve,el.clientWidth);if(!frame)return;jwsdSetFrames(old=>[...old.slice(-9),{scale:z,ratio:(el.scrollLeft+el.clientWidth/2)/We}]);jwsdZoom.request(frame.scale,el.clientWidth/2,frame.ratio)},onBack:jwsdFrames.length?()=>{const el=U.current,frame=jwsdFrames[jwsdFrames.length-1];if(!el||!frame)return;jwsdSetFrames(old=>old.slice(0,-1));jwsdZoom.request(frame.scale,el.clientWidth/2,frame.ratio)}:null,onAudit:()=>jwsdSetAuditOpen(true),eras:t,books:mr,')
    return (s+'\n'+DOSSIER_HELPER+'\n').encode()

/* Actual extracted helper and authoritative corpus; no network or source re-reading claimed. */
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {chromium}=require(process.env.JWSD_PLAYWRIGHT);
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined,headless:true,args:['--no-sandbox']});
 try{
  const page=await browser.newPage({viewport:{width:420,height:800}});
  const errors=[];page.on('pageerror',err=>errors.push(String(err)));
  const modules=path.dirname(path.dirname(require.resolve(process.env.JWSD_PLAYWRIGHT)));
  await page.setContent('<div id="atlas" data-jwsd-atlas-ux></div>');
  await page.addScriptTag({path:path.join(modules,'react/umd/react.production.min.js')});
  await page.addScriptTag({path:path.join(modules,'react-dom/umd/react-dom.production.min.js')});
  await page.addScriptTag({content:'const $=React,I={jsx:(tag,props,key)=>React.createElement(tag,{...props,key}),jsxs:(tag,props,key)=>React.createElement(tag,{...props,key}),Fragment:React.Fragment};\n'+fs.readFileSync(process.argv[2],'utf8')});
  const audit=await page.evaluate(()=>{
    const ids=jwsdCorpusIndex(uM),rows=uM.map(r=>jwsdAuditRecord(r,ids)),levels=[0,0,0,0,0];
    for(const row of rows)levels[row.profile.level]++;
    const david=jwsdRecordFor({id:"atlas-0189"},null),p=jwsdDatingProfile(david,{startYear:-1107,endYear:-1037});
    const uncertain=jwsdDatingProfile({startYear:-1000,confidence:"Très élevée",normalizedMethod:"Convention visuelle",startPrecision:"Approximative"});
    const explicit=jwsdDatingProfile({startYear:-1000,confidence:"Faible",startPrecision:"Année publiée"});
    const fits=[320,480,760,1200].map(width=>jwsdFitPeriod(-1107,-1037,-4100,6150,width));
    return {count:rows.length,levels,flagged:rows.filter(r=>r.issues.length).length,verified:rows.filter(r=>r.profile.verified).length,p,uncertain,explicit,fits,invalid:jwsdFitPeriod(20,10,-4100,6150,320),open:jwsdFitEvent({startPos:-100,endPos:20,historicalOpenStart:true}),unknown:jwsdRecordFor({id:'missing'},null),insertion:jwsdEvidenceMarkdown(david,'David',{startYear:-1107}),duplicate:jwsdAuditRecord(david,jwsdCorpusIndex([david,david])).issues};
  });
  assert.equal(audit.count,427);assert.equal(audit.levels.reduce((a,b)=>a+b,0),427);assert.equal(audit.verified,0);
  assert.equal(audit.p.level,4);assert.equal(audit.uncertain.level,1);assert.equal(audit.explicit.level,1);assert.equal(audit.explicit.precision,'Bornes déclarées');
  assert.equal(audit.invalid,null);assert.equal(audit.open,null);assert.equal(audit.unknown,null);assert.ok(audit.duplicate.includes('Identifiant absent ou dupliqué'));
  for(const frame of audit.fits){assert.ok(frame.start<-1107&&frame.end>-1037);assert.ok(Math.abs(frame.ratio-((-1072+4100)/6150))<1e-8)}
  assert.match(audit.insertion,/À relire|à relire/);assert.match(audit.insertion,/1107/);assert.match(audit.insertion,/wol.jw.org/);
  const css=JSON.parse(fs.readFileSync(__dirname+'/navigation.js','utf8').match(/const ATLAS_STYLE = (".*");\n/)[1]);
  await page.evaluate(css=>{
    const host=document.querySelector('#atlas'),shadow=host.attachShadow({mode:'open'});const style=document.createElement('style');style.textContent=css;shadow.append(style);
    const mount=document.createElement('div');shadow.append(mount);const root=ReactDOM.createRoot(mount);
    const david={id:"atlas-0189",text:"David",startYear:-1107,endYear:-1037,startPos:-1107,endPos:-1037,certainty:"certain"};
    const other={id:"other",text:"Contemporain fictif",startPos:-1100,endPos:-1080};
    const hostData={jwsdReviews:{},writes:0,async enqueuePluginData(){this.writes++;if(window.failReview)throw Error("Disk unavailable");window.persisted=JSON.parse(JSON.stringify(this.jwsdReviews))}};window.hostData=hostData;window.store=jwsdReviewAdapter(hostData);
    window.draw=mode=>ReactDOM.flushSync(()=>root.render(mode==="audit"?React.createElement(jwsdAuditDialog,{onClose:()=>window.auditClosed=true,reviewStore:window.store}):React.createElement(jwsdDossier,{entity:david,title:"David",event:david,events:[david,other],places:[],onFit:e=>window.fitted=e.id,onEvent:e=>window.chosen=e.id,onInsert:m=>window.inserted=m,onReferences:()=>window.refs=true,onRelations:()=>window.relations=true,reviewStore:window.store})));
    draw("dossier");
  },css);
  assert.equal(await page.locator('.jwsd-dating-bars i[data-active=yes]').count(),4);
  await page.getByRole('button',{name:'Cadrer cette période'}).click();assert.equal(await page.evaluate(()=>window.fitted),'atlas-0189');
  await page.getByRole('button',{name:'Ajouter la justification à ma note'}).click();assert.match(await page.evaluate(()=>window.inserted),/1107/);
  await page.getByText('Dans la même fenêtre temporelle (1)',{exact:true}).click();
  await page.getByRole('button',{name:'Contemporain fictif'}).click();assert.equal(await page.evaluate(()=>window.chosen),'other');
  await page.getByText('Borne de début · À relire',{exact:true}).click();
  const review=page.locator('.jwsd-claim-review').first();
  await review.getByLabel('Référence précise ou URL de la source').fill('2 Samuel 5:4-5');
  await review.getByLabel('Conclusion personnelle').selectOption('qualifies');
  await review.getByLabel('Justification / passage exact / calcul').fill('Le texte donne l’âge et la durée du règne, pas directement une année civile.');
  await review.getByRole('button',{name:'Enregistrer ma relecture'}).click();
  await page.getByText('Borne de début · Relecture personnelle · À nuancer',{exact:true}).waitFor();
  const saved=await page.evaluate(()=>window.persisted["atlas-0189:start"]);
  assert.equal(saved.source,'2 Samuel 5:4-5');assert.equal(saved.conclusion,'qualifies');assert.equal(saved.value,'1107 av. n. è.');
  const reviewChecks=await page.evaluate(async()=>{
    const record=jwsdRecordFor({id:"atlas-0189"});
    const restored=jwsdReadReviewData(window.persisted);
    const stale=jwsdReviewState({...record,startLabel:"Autre date"},restored["atlas-0189:start"]);
    window.failReview=true;let failed=false;
    try{await window.store.save(record,"end",{source:"1 Rois 2:10-11",note:"Relecture de test",conclusion:"insufficient"})}catch{failed=true}
    window.failReview=false;
    return {restored:restored["atlas-0189:start"].source,stale,failed,unchanged:Object.keys(window.store.get()).length===1};
  });
  assert.deepEqual(reviewChecks,{restored:'2 Samuel 5:4-5',stale:'À revoir : information modifiée depuis la relecture',failed:true,unchanged:true});
  await page.getByRole('button',{name:'Ajouter la justification à ma note'}).click();assert.match(await page.evaluate(()=>window.inserted),/Relecture personnelle/);
  await page.evaluate(()=>draw("audit"));
  await page.getByRole('searchbox',{name:'Filtrer le registre'}).fill('atlas-0189');
  assert.equal(await page.locator('.jwsd-audit-results details').count(),1);
  assert.equal(await page.getByText('1 relecture(s) personnelle(s) consignée(s)',{exact:true}).count(),1);
  await page.getByRole('button',{name:'Fermer',exact:true}).click();assert.equal(await page.evaluate(()=>window.auditClosed),true);
  assert.deepEqual(errors,[]);
  console.log('Documentary Atlas: '+JSON.stringify(audit.levels)+' confidence levels, '+audit.count+' source records, '+audit.flagged+' structural flags, '+audit.verified+' independently verified by audit; framing, dossier, evidence insertion, overlap caveat, registry filters passed.');
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});

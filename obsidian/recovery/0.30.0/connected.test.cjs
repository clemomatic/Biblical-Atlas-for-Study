/* Actual bundled U4/G4/ku and connected-note helpers; mocked Obsidian API and React UI. */
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {chromium}=require(process.env.JWSD_PLAYWRIGHT);
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined,headless:true,args:['--no-sandbox']});
 try{
  const page=await browser.newPage({viewport:{width:360,height:800}});
  const errors=[];page.on('pageerror',err=>errors.push(String(err)));
  const modules=path.dirname(path.dirname(require.resolve(process.env.JWSD_PLAYWRIGHT)));
  await page.setContent('<div id="atlas" data-jwsd-atlas-ux></div>');
  await page.addScriptTag({path:path.join(modules,'react/umd/react.production.min.js')});
  await page.addScriptTag({path:path.join(modules,'react-dom/umd/react-dom.production.min.js')});
  const nativeAdapter='const $=React,I={jsx:(tag,props,key)=>React.createElement(tag,{...props,key}),jsxs:(tag,props,key)=>React.createElement(tag,{...props,key})};const vi=id=>id==="legacy-david"?"david":id,Bm=v=>JSON.parse(JSON.stringify(v)),Du={id:"obsidian-research",name:"Mes recherches"},ns=raw=>({year:parseInt(raw,10),position:parseInt(raw,10)}),Y={TFile:class{constructor(path){this.path=path}},FuzzySuggestModal:class{},Notice:class{}},EN=class{};function Zf(t,e){return "obsidian://atlas-biblique?vault="+encodeURIComponent(e)+"&entity="+encodeURIComponent(t)};\n';
  // Zf is included in some native slices; avoid duplicate declaration.
  await page.addScriptTag({content:nativeAdapter+fs.readFileSync(process.argv[2],'utf8')});
  const result=await page.evaluate(()=>{
    const david={key:"person:david",id:"david",type:"person",title:"David",entity:{id:"david",name:"David",description:"Description corpus",biblicalReferences:["2 Samuel 5:4"],sources:[{label:"Source corpus",url:"https://wol.jw.org/fr/wol/d/r30/lp-f/123"}]}};
    const jerusalem={key:"place:jerusalem",id:"jerusalem",type:"place",title:"Jérusalem",entity:{id:"jerusalem",name:"Jérusalem",coordinates:[31.7,35.2]}};
    const catalog=new Map([[david.key,david],[jerusalem.key,jerusalem]]);
    const template=jwsdStudyTemplate(david,"Mon coffre","0.30.0-alpha.52");
    const noProgress=jwsdStudyRead(template);
    const front={atlas_schema:1,atlas_primary:david.key,atlas_entities:[david.key],atlas_origin:"corpus-snapshot"};
    const content=template+"\n## Mes conclusions\nDavid — observation personnelle.\n## Mes applications\nUne application personnelle.";
    const main=jwsdStudyCandidate(U4("Fiches/David.md","David",front),front,content,{links:[]},"Mon coffre","Fiches/David.md","David");
    const placeFront={atlas_schema:1,atlas_entities:[jerusalem.key]};
    const place=jwsdStudyCandidate(U4("Fiches/Jérusalem.md","Jérusalem",placeFront),placeFront,"# Jérusalem",{links:[]},"Mon coffre","Fiches/Jérusalem.md","Jérusalem");
    const linked=jwsdStudyCandidate(null,undefined,"# Recherche\n\n[David]("+Zf(david.key,"Mon coffre")+")\n## Mes questions\nPourquoi ?",{links:[{link:"Jérusalem"}]},"Mon coffre","Recherches/Question.md","Question");
    const unrelated=jwsdStudyCandidate(null,undefined,"# Autre",{links:[{link:"Ailleurs"}]},"Mon coffre","Autres/David.md","David");
    const resolve=(link,path)=>link==="Jérusalem"?"Fiches/Jérusalem.md":null;
    const graph=jwsdStudyGraph([main,place,linked,unrelated],catalog,resolve);
    const moved={...place,path:"Lieux/Jérusalem.md"};
    const renamed=jwsdStudyGraph([main,moved,linked,unrelated],catalog,link=>link==="Jérusalem"?moved.path:null);
    const deleted=jwsdStudyGraph([main,linked,unrelated],catalog,()=>null);
    const fake="[a]("+Zf(jerusalem.key,"Autre coffre")+")\n\n~~~md\n[a]("+Zf(jerusalem.key,"Mon coffre")+")\n~~~\n<!-- [a]("+Zf(jerusalem.key,"Mon coffre")+") -->";
    const personFront={atlas_schema:1,atlas_kind:"person",atlas_uid:"my-person",atlas_title:"Personnage hypothétique",atlas_start_year:-120,atlas_end_year:20,atlas_entities:[jerusalem.key]};
    const person=U4("Personne.md","Personne",personFront),bad=U4("Bad.md","Bad",{...personFront,atlas_uid:"bad",atlas_start_year:0}),event=U4("Event.md","Event",{atlas_schema:1,atlas_kind:"event",atlas_uid:"evt",atlas_start_year:-50,atlas_end_year:-40,atlas_entities:[david.key]}),location=U4("Lieu.md","Lieu",{atlas_schema:1,atlas_kind:"place",atlas_uid:"loc",atlas_latitude:31.2,atlas_longitude:34.2});
    const projected=G4([person,bad,event,location]);
    const original=JSON.stringify(david);
    window.test={catalog,graph,main,linked,person,location,projected};
    return {template,noProgress,mainProgress:jwsdStudyProgress(main),graphNotes:graph.notes.map(n=>n.path),david:graph.byKey.get(david.key).map(n=>n.path),relations:[...graph.edges.get(david.key).get(jerusalem.key)],renamed:renamed.byKey.get(jerusalem.key).map(n=>n.path),deleted:deleted.byKey.get(jerusalem.key),foreign:jwsdStudyDirectKeys(fake,"Mon coffre"),person:projected.people[0],personCount:projected.people.length,bad:bad.warnings,event:projected.events[0],place:projected.places[0],original:original===JSON.stringify(david),emptyLegacy:jwsdStudyRead("## Références bibliques\n- Genèse 1:1\n## Sources\n- Source",true)};
  });
  assert.match(result.template,/atlas_primary: "person:david"/);
  assert.match(result.template,/## Mes applications/);
  assert.ok(Object.values(result.noProgress).every(v=>!v));
  assert.ok(Object.values(result.emptyLegacy).every(v=>!v));
  assert.deepEqual(result.mainProgress.filter(x=>x.filled).map(x=>x.key),['conclusions','applications']);
  assert.equal(result.graphNotes.length,3);assert.ok(!result.graphNotes.includes('Autres/David.md'));
  assert.deepEqual(result.david,['Fiches/David.md','Recherches/Question.md']);
  assert.deepEqual(result.relations,['Recherches/Question.md']);
  assert.ok(result.renamed.includes('Lieux/Jérusalem.md'));assert.equal(result.deleted,undefined);
  assert.deepEqual(result.foreign,[]);assert.ok(result.original);
  assert.equal(result.personCount,1);assert.equal(result.person.id,'vault-my-person');assert.equal(result.person.certainty,'unknown');assert.equal(result.person.personalization.created,true);assert.equal(result.person.lifeSpan.start.yearMin,-120);assert.equal(result.person.lifeSpan.end.yearMax,20);
  assert.ok(result.bad.length);assert.equal(result.event.id,'vault-evt');assert.equal(result.event.personalization.path,'Event.md');assert.deepEqual(result.place.coordinates,[31.2,34.2]);
  const move=await page.evaluate(async()=>{
    const file=new Y.TFile("Lieu.md"),fm={atlas_uid:"loc",atlas_kind:"place",atlas_latitude:31.2,atlas_longitude:34.2,user_data:"preserve"};
    const host={snapshot:{notes:[test.location]},app:{vault:{getAbstractFileByPath:p=>p===file.path?file:null},fileManager:{processFrontMatter:async(f,callback)=>callback(fm)}},persistEntity:async()=>{throw Error("Unexpected override")}};
    await jwsdMoveOwnedPlace(host,{key:"place:vault-loc"},[32,35]);
    const persisted={...fm};let failed=false;try{await jwsdMoveOwnedPlace(host,{key:"place:vault-loc"},[90,35])}catch{failed=true}
    return {persisted,failed};
  });
  assert.equal(move.persisted.atlas_latitude,32);assert.equal(move.persisted.atlas_longitude,35);assert.equal(move.persisted.user_data,'preserve');assert.ok(move.failed);
  const css=JSON.parse(fs.readFileSync(__dirname+'/navigation.js','utf8').match(/const ATLAS_STYLE = (".*");\n/)[1]);
  await page.evaluate(css=>{
    const host=document.querySelector('#atlas'),shadow=host.attachShadow({mode:'open'});const style=document.createElement('style');style.textContent=css;shadow.append(style);
    const mount=document.createElement('div');mount.style.width='340px';shadow.append(mount);const root=ReactDOM.createRoot(mount);
    const hub={...test,open:p=>window.action=["open",p],ensure:item=>window.action=["ensure",item.key],link:item=>window.action=["link",item.key],research:keys=>window.action=["research",...keys],search:path=>window.action=["search",path],navigate:key=>window.action=["navigate",key],investigate:items=>window.action=["canvas",...items.map(i=>i.key)]};
    ReactDOM.flushSync(()=>root.render(React.createElement(jwsdStudyPanel,{hub,entityKey:"person:david"})));
  },css);
  await page.getByRole('button',{name:'Ouvrir ma fiche d’étude'}).click();assert.deepEqual(await page.evaluate(()=>window.action),['ensure','person:david']);
  await page.getByRole('button',{name:'David',exact:true}).click();assert.deepEqual(await page.evaluate(()=>window.action),['open','Fiches/David.md']);
  await page.getByText('Aperçu de mes recherches',{exact:true}).first().click();assert.equal(await page.getByText('David — observation personnelle.',{exact:true}).count(),1);
  await page.getByRole('button',{name:'Rechercher Bible / WOL depuis cette note'}).first().click();assert.deepEqual(await page.evaluate(()=>window.action),['search','Fiches/David.md']);
  await page.getByText('Connexions de mon étude (1)',{exact:true}).click();
  await page.getByRole('button',{name:'Jérusalem · 1'}).click();assert.deepEqual(await page.evaluate(()=>window.action),['navigate','place:jerusalem']);
  await page.getByRole('button',{name:'Construire un graphe Canvas'}).click();assert.deepEqual(await page.evaluate(()=>window.action),['canvas','person:david','place:jerusalem']);
  assert.ok(await page.locator('.jwsd-connected-study').evaluate(el=>el.scrollWidth<=el.clientWidth+1));
  assert.deepEqual(errors,[]);
  console.log('Connected notes: native YAML parser/validation and projection, personal person/event/place, unchanged corpus, stable IDs, same-vault deep links, code/comment rejection, direct wiki links, rename/delete, homonyms, template sections, note-owned map edit, real React study panel, source search and Canvas actions passed.');
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});

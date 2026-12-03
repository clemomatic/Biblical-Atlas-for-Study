/* Test the actual patched Orateur class extracted from the package, not a rewritten reader.
   Obsidian DOM extensions and network responses are simulated; Chromium handles DOM and dialogs. */
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {chromium}=require(process.env.JWSD_PLAYWRIGHT);
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined,headless:true,args:['--no-sandbox']});
 try{
  const page=await browser.newPage({viewport:{width:950,height:700}});
  const errors=[];page.on('pageerror',e=>errors.push(String(e)));
  await page.setContent('<button id="origin">Référence</button><div id="stage"></div>');
  await page.evaluate(()=>{
   const attach=(el,options={})=>{
     if(options.cls)el.className=options.cls;
     if(options.text!==undefined)el.textContent=options.text;
     for(const [key,value] of Object.entries(options.attr||{}))el.setAttribute(key,value);
     return el;
   };
   HTMLElement.prototype.createEl=function(tag,opts){const el=attach(document.createElement(tag),opts);this.append(el);return el};
   HTMLElement.prototype.createDiv=function(opts){return this.createEl('div',opts)};
   HTMLElement.prototype.empty=function(){this.replaceChildren()};
   window.la=url=>typeof url==='string'&&url.startsWith('https://wol.jw.org/')?url:null;
   window.Va=label=>!label.startsWith('Article');
   window.Be=(root,label,icon,click)=>{const b=root.createEl('button',{attr:{'aria-label':label,title:label,type:'button'}});b.createEl('span');b.createEl('span',{text:label});b.addEventListener('click',click);return b};
   window.Y={setIcon(){}};
   window.xm=()=> 'fixture';
   window.by=()=> '';
   window.Us=(el,part)=>el.append(document.createTextNode(part.text||''));
   window.Am=()=>{};
   window.rc=html=>html;
   window.gN=label=>label==='Non reconnue'?[]:label==='Jean 13:14-15'?['14','15']:[label];
   window.jwsdVerseIndicator=code=>'v. '+code;
   window.calls=[];
   window.pending=new Map();
   window.failures=new Set(['Erreur']);
   window.vN=class{async fetchNotes(lang,range){
     window.calls.push([lang,range]);
     if(range==='Retard')return new Promise(resolve=>window.pending.set('Retard',resolve));
     if(window.failures.has(range))throw Error('offline');
     if(range==='Vide')return [];
     return [{id:'note-'+range,verse:range,html:'Note officielle simulée '+range}];
   }};
   window.sR=async ref=>({kind:ref.kind==='scripture'?'verse':'document',title:ref.label,sourceUrl:ref.url,links:[],lines:[
     {type:ref.kind==='scripture'?'verse':'paragraph',number:'14',text:'Texte de test '+ref.label},
     ...(ref.label==='Non reconnue'?[{type:'study',text:'Note existante conservée',source:'v. 14'}]:[])
   ]});
  });
  await page.addScriptTag({content:fs.readFileSync(process.argv[2],'utf8')+'\nwindow.reader=new v9();'});
  const open=label=>page.evaluate(label=>reader.open(document.querySelector('#stage'),{label,url:'https://wol.jw.org/fr/wol/d/r30/lp-f/123'},document.querySelector('#origin')),label);
  const study=page.locator('.jwsd-talk-reader-study');
  await open('Jean 13:14-15');
  await study.locator('summary').getByText('Notes d’étude (2)',{exact:true}).waitFor();
  assert.equal(await study.evaluate(el=>el.open),false);
  await study.locator('summary').click();
  assert.deepEqual(await study.locator('.jwsd-talk-reader-study-note p').allTextContents(),['Note officielle simulée 14','Note officielle simulée 15']);
  assert.ok(await page.evaluate(()=>calls.every(([lang])=>lang==='fr')));
  await page.getByRole('button',{name:'Lecture plein écran',exact:true}).click();
  await page.locator('dialog[open] .jwsd-talk-reader-study').waitFor();
  await page.getByRole('button',{name:'Revenir à la lecture dans le panneau'}).click();
  await page.locator('#stage > aside .jwsd-talk-reader-study').waitFor();
  await open('Retard');
  await page.waitForFunction(()=>pending.has('Retard'));
  await open('Vide');
  await study.locator('summary').getByText('Notes d’étude',{exact:true}).waitFor();
  await page.evaluate(()=>pending.get('Retard')([{id:'late',verse:'1',html:'Réponse obsolète'}]));
  await study.locator('summary').click();
  await study.getByText('Aucune note d’étude trouvée pour cette référence.').waitFor();
  assert.equal(await page.getByText('Réponse obsolète',{exact:true}).count(),0);
  await open('Non reconnue');
  await study.locator('summary').getByText('Notes d’étude (1)',{exact:true}).waitFor();
  await study.locator('summary').click();
  await study.getByText('Note existante conservée').waitFor();
  await study.getByText('Référence non reconnue',{exact:false}).waitFor();
  await open('Erreur');
  await study.locator('summary').getByText('source partielle ou indisponible',{exact:false}).waitFor();
  await study.locator('summary').click();
  await page.evaluate(()=>failures.delete('Erreur'));
  await study.getByRole('button',{name:'Réessayer'}).click();
  await study.getByText('Note officielle simulée Erreur').waitFor();
  await open('Article de test');
  await page.getByText('Texte de test Article de test').waitFor();
  assert.equal(await study.count(),0);
  await page.getByRole('button',{name:'Retour au discours'}).click();
  assert.equal(await page.locator('.jwsd-talk-reference-reader').count(),0);
  assert.equal(await page.evaluate(()=>document.activeElement.id),'origin');
  assert.deepEqual(errors,[]);
  console.log('Packaged Orateur reader: notes, order, full screen, stale response, unknown label, retry, article, return passed');
 }finally{await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});

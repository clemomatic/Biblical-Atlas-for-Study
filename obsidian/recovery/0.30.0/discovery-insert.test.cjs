const assert=require('node:assert/strict');
const fs=require('node:fs');
const {chromium}=require(process.env.JWSD_PLAYWRIGHT||'playwright-core');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined,headless:true,args:['--no-sandbox']});
 try{
 const page=await browser.newPage();
 await page.setContent('<main></main>');
 await page.addScriptTag({content:`
 class MarkdownView{
   constructor(path,text,mode='source'){this.file={path};this.mode=mode;this.editor=editor(text)}
   getMode(){return this.mode}
 }
 function editor(text){
   return {text,cursor:{line:0,ch:2},writes:0,lineCount(){return this.text.split('\\n').length},getLine(i){return this.text.split('\\n')[i]},getCursor(){return this.cursor},replaceRange(value,from,to){if(JSON.stringify(from)!==JSON.stringify(to))throw Error('replacement');const n=this.text.split('\\n').slice(0,from.line).reduce((a,b)=>a+b.length+1,0)+from.ch;this.text=this.text.slice(0,n)+value+this.text.slice(n);this.writes++}};
 }
 class Modal{
   constructor(app){this.app=app;this.contentEl=document.createElement('section');this.contentEl.empty=()=>this.contentEl.replaceChildren()}
   open(){document.body.append(this.contentEl);this.onOpen()}
   close(){this.onClose();this.contentEl.remove()}
 }
 const Y={Modal,MarkdownView,Notice:class{constructor(text){window.notice=text}}};
 class EN{}
 const A={view:new MarkdownView('Étude/A.md','Ma réflexion\\nAutre paragraphe')}, B={view:new MarkdownView('Autre/A.md','Autre note')}, C={view:new MarkdownView('Lecture.md','Ne pas modifier','preview')};
 const ws={leaves:[A,B,C],activeLeaf:B,getActiveFile(){return this.activeLeaf.view.file},getLeavesOfType(){return this.leaves}};
 const plugin=new EN();plugin.app={workspace:ws};plugin.linkForSelection=s=>'obsidian://atlas-biblique?entity='+s.key;
 window.fixture={A,B,C,ws,plugin,editor};
 `});
 await page.addScriptTag({content:fs.readFileSync(process.argv[2],'utf8')});
 const link='[Jean 3:16](https://wol.jw.org/fr/wol/test)';
 await page.evaluate(link=>{fixture.plugin._uxNoteTargetPath='Étude/A.md';fixture.plugin._uxInsertDiscovery(link)},link);
 assert.equal(await page.getByLabel('Note de destination').inputValue(),'Étude/A.md');
 assert.equal(await page.getByLabel('Aperçu de la découverte').inputValue(),link);
 assert.equal(await page.locator('select').first().locator('option').count(),3);
 await page.getByRole('button',{name:'Annuler'}).click();
 assert.equal(await page.evaluate(()=>fixture.A.view.editor.writes),0);
 await page.evaluate(link=>fixture.plugin._uxInsertDiscovery(link),link);
 await page.getByRole('button',{name:'Ajouter à la note'}).click();
 assert.equal(await page.evaluate(()=>fixture.A.view.editor.text),'Ma réflexion\nAutre paragraphe\n\n## Mes références et sources examinées\n\n'+link+'\n');
 assert.equal(await page.evaluate(()=>fixture.B.view.editor.writes),0);
 await page.evaluate(()=>fixture.plugin._uxInsertAtlasSelection({key:'place-1',title:'Un lieu'}));
 assert.equal(await page.getByLabel('Aperçu de la découverte').inputValue(),'[Un lieu](obsidian://atlas-biblique?entity=place-1)');
 await page.getByLabel('Emplacement').selectOption('cursor');
 await page.getByRole('button',{name:'Ajouter à la note'}).click();
 assert.match(await page.evaluate(()=>fixture.A.view.editor.text),/^Ma réflexion\n\n\[Un lieu\].*?\n\n\nAutre paragraphe/s);
 await page.evaluate(link=>fixture.plugin._uxInsertDiscovery(link),link);
 await page.evaluate(()=>fixture.ws.leaves=[fixture.B,fixture.C]);
 await page.getByRole('button',{name:'Ajouter à la note'}).click();
 assert.match(await page.getByRole('status').textContent(),/plus ouverte/);
 await page.getByRole('button',{name:'Annuler'}).click();
 await page.evaluate(link=>fixture.plugin._uxInsertDiscovery(link),link);
 assert.equal(await page.getByLabel('Note de destination').inputValue(),'');
 assert.equal(await page.getByRole('button',{name:'Ajouter à la note'}).isDisabled(),true);
 await page.getByLabel('Note de destination').selectOption('Autre/A.md');
 await page.getByRole('button',{name:'Ajouter à la note'}).click();
 assert.equal(await page.evaluate(()=>fixture.B.view.editor.writes),1);
 const guards=await page.evaluate(()=>{
 const e=fixture.editor('---\ntitle: Test\n---\nTexte');e.cursor.line=1;
 const f=fixture.editor('~~~js\ncode');
 const h=fixture.editor('Texte');
 return [jwsdInsertDiscoveryText(e,'ref','cursor'),jwsdInsertDiscoveryText(f,'ref','end'),jwsdInsertDiscoveryText(h,'ref','end'),h.text,jwsdDiscoveryLink('Source','https://wol.jw.org/(test)'),jwsdDiscoveryLink('Source','javascript:alert(1)')];
 });
 assert.deepEqual(guards,[false,false,true,'Texte\n\nref\n','[Source](https://wol.jw.org/%28test%29)',null]);
 const structured=await page.evaluate(link=>{
   const note=fixture.editor('# David\n\n## Mes références et sources examinées\n\n## Mes conclusions\n\n## Mes applications\n');
   const old=fixture.editor('# David\n## Références bibliques\n- Corpus\n## Sources\n- Corpus\n## Mes applications\n');
   const duplicate=fixture.editor('## Mes références\n\n## Mes références\n');
   const code=fixture.editor('~~~md\n## Mes références\n~~~\n## Mes applications\n');
   const comment=fixture.editor('<!--\n## Mes références\n-->\n## Mes applications\n');
   const results=[note,old,duplicate,code,comment].map(e=>({ok:jwsdInsertDiscoveryText(e,link,'references'),text:e.text,writes:e.writes}));
   return results;
 },link);
 assert.ok(structured[0].ok);assert.match(structured[0].text,/sources examinées\n\n\[Jean 3:16\][\s\S]*## Mes conclusions\n\n## Mes applications\n$/);
 assert.match(structured[1].text,/## Mes applications\n\n## Mes références et sources examinées\n\n\[Jean/);
 assert.equal(structured[2].ok,false);assert.equal(structured[2].writes,0);
 assert.match(structured[3].text,/~~~\n## Mes applications\n\n## Mes références et sources examinées/);
 assert.match(structured[4].text,/-->\n## Mes applications\n\n## Mes références et sources examinées/);
 console.log('Discovery insert: source note, cancel, append, cursor, Atlas link, closed note, explicit alternate destination, metadata/fences and URL guards passed.');
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});

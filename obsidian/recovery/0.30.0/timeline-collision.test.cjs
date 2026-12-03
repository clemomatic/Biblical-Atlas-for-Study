/* Test the actual shipped collision dialog with React and Chromium in a representative shadow-root host. */
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {chromium}=require(process.env.JWSD_PLAYWRIGHT);
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined,headless:true,args:['--no-sandbox']});
 try{
  const page=await browser.newPage({viewport:{width:720,height:540}});
  const errors=[];page.on('pageerror',error=>errors.push(String(error)));
  await page.setContent('<div id="atlas" data-jwsd-atlas-ux></div>');
  const css=JSON.parse(fs.readFileSync(__dirname+'/navigation.js','utf8').match(/const ATLAS_STYLE = (".*");\n/)[1]);
  assert.ok(css.includes(fs.readFileSync(__dirname+'/timeline-collision.css','utf8')));
  await page.evaluate(css=>{
    const sh=document.querySelector('#atlas').attachShadow({mode:'open'});
    sh.innerHTML='<div data-testid="timeline-view"><div id="app"></div></div>';
    const style=document.createElement('style');style.textContent=css;sh.append(style);
  },css);
  const modules=path.dirname(path.dirname(require.resolve(process.env.JWSD_PLAYWRIGHT)));
  await page.addScriptTag({path:path.join(modules,'react/umd/react.production.min.js')});
  await page.addScriptTag({path:path.join(modules,'react-dom/umd/react-dom.production.min.js')});
  const helper=fs.readFileSync(process.argv[2],'utf8');
  await page.addScriptTag({content:'const $=React,I={jsx:(tag,props,key)=>React.createElement(tag,{...props,key}),jsxs:(tag,props,key)=>React.createElement(tag,{...props,key})};const Ea=y=>String(y);\n'+helper});
  await page.evaluate(()=>{
    const sh=document.querySelector('#atlas').shadowRoot;
    const records=[{id:'one',text:'Premier événement',temporalSpan:{displayLabel:'Vers 607 av. n. è.'}},{id:'two',text:'Autre événement',certainty:'possible'}];
    window.selected=null;
    function App(){
      const [open,setOpen]=React.useState(false);
      return React.createElement(React.Fragment,null,
        React.createElement('button',{className:'jwsd-tl-coincident-count',style:{left:100,top:25},onClick:()=>setOpen(true)},'2'),
        open&&React.createElement(jwsdDiscoveryDialog,{events:records,onClose:()=>setOpen(false),onSelect:event=>{window.selected=event.id;setOpen(false)}}));
    }
    ReactDOM.createRoot(sh.querySelector('#app')).render(React.createElement(App));
  });
  const button=page.locator('.jwsd-tl-coincident-count'),dialog=page.locator('.jwsd-tl-discovery-dialog');
  await button.click();
  await dialog.waitFor({state:'visible'});
  assert.equal(await dialog.evaluate(el=>el.open),true);
  assert.equal(await dialog.locator('.jwsd-tl-discovery-entry').count(),2);
  assert.equal(await dialog.locator('.jwsd-tl-discovery-entry small').first().textContent(),'Vers 607 av. n. è.');
  const light=await dialog.evaluate(el=>getComputedStyle(el).backgroundColor);
  await page.evaluate(()=>document.body.classList.add('theme-dark'));
  assert.notEqual(await dialog.evaluate(el=>getComputedStyle(el).backgroundColor),light);
  await page.keyboard.press('Escape');
  await dialog.waitFor({state:'detached'});
  assert.equal(await button.evaluate(el=>el.getRootNode().activeElement===el),true);
  await button.click();
  await dialog.getByText('Autre événement',{exact:true}).click();
  await dialog.waitFor({state:'detached'});
  assert.equal(await page.evaluate(()=>window.selected),'two');
  await page.setViewportSize({width:360,height:640});
  await button.click();
  assert.ok((await dialog.boundingBox()).width<=328);
  await dialog.getByRole('button',{name:'Fermer la liste'}).click();
  assert.deepEqual(errors,[]);
  console.log('Discovery dialog: real React, native modal, exact source labels, keyboard close, focus return, direct selection and narrow viewport passed');
 }finally{await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});

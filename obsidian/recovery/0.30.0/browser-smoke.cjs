/* Real Chromium smoke test of the navigation layer with a representative Obsidian pane.
   This fixture intentionally does not claim to run the original Obsidian application. */
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {chromium}=require(process.env.JWSD_PLAYWRIGHT);
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH,headless:true,args:['--no-sandbox']});
 try{
  const page=await browser.newPage({viewport:{width:1100,height:800}});
  const errors=[];page.on('pageerror',e=>errors.push(String(e)));
  await page.setContent('<style>body{margin:0} #pane{width:900px;height:680px; --text-normal:#222;--text-muted:#555;--text-accent:#284673;--background-primary:white;--background-modifier-hover:#e3e8ef;--background-modifier-border:#ccc;--font-ui-small:13px}</style><div id="pane"></div>');
  await page.addStyleTag({content:fs.readFileSync(__dirname+'/navigation.css','utf8')});
  await page.evaluate(()=>{
   const root=document.querySelector('#pane'), host=document.createElement('div');
   host.className='atlas-obsidian-surface';root.append(host);
   const sh=host.attachShadow({mode:'open'});
   sh.innerHTML='<style>:host{display:block;container:atlas/inline-size}.desktop{display:block}.mobile{display:none}@container atlas (max-width:600px){.desktop{display:none}.mobile{display:block}}</style><div class="atlas-plugin-shell"><header class="atlas-vault-toolbar"><div class="atlas-vault-context" data-jwsd-selection="no">Contexte</div><div class="atlas-vault-actions"><button class="atlas-vault-research">Explorer</button><button>Mon carnet</button><details class="jwsd-atlas-advanced"><summary>Outils avancés</summary><div class="jwsd-atlas-advanced-list"><button>Gérer toutes les fiches</button><button>Cartes hors connexion</button></div></details></div></header><details class="jwsd-atlas-age-disclosure"><summary>Calculer les âges</summary><section class="atlas-age-probe"><button>Date précise</button></section></details><main class="atlas-plugin-workspace"><header><button class="mobile" aria-label="Ouvrir les filtres">Filtres mobiles</button><div>Atlas</div><nav aria-label="Vue principale"><button aria-pressed="true">Frise</button><button aria-pressed="false">Carte</button></nav><button aria-label="Ouvrir la recherche globale">Recherche</button></header><aside aria-label="Légende et filtres de consultation"><button class="desktop" aria-label="Replier la légende">Filtres bureau</button></aside><div data-testid="timeline-view"><button aria-label="À ce moment-là">À ce moment-là</button></div><div data-testid="map-view"><button aria-controls="atlas-map-layer-menu">Couches</button></div></main></div>';
   window.clicks=[];
   sh.querySelectorAll('button').forEach(button=>button.addEventListener('click',()=>window.clicks.push(button.textContent)));
   for(const button of sh.querySelectorAll('nav button'))button.addEventListener('click',()=>{for(const other of sh.querySelectorAll('nav button'))other.setAttribute('aria-pressed',String(other===button))});
   window.module={exports:class{}};
   window.require=()=>({Notice:class{},setIcon(){}});
  });
  await page.addScriptTag({content:fs.readFileSync(__dirname+'/navigation.js','utf8')});
  await page.evaluate(()=>{window.plugin=new module.exports();window.plugin._uxRoots=new Map();window.plugin.app={workspace:{getLeavesOfType:type=>type==='atlas-biblique'?[{view:{contentEl:document.querySelector('#pane')}}]:[]}};window.plugin._uxSync()});
  const shortcut=id=>page.locator('[data-jwsd-action="'+id+'"]');
  const nativeMoment=page.locator('[data-testid="timeline-view"] button[aria-label="À ce moment-là"]');
  await nativeMoment.waitFor({state:'hidden'});
  await page.locator('.atlas-vault-research').waitFor({state:'hidden'});
  await page.locator('.atlas-vault-context').waitFor({state:'hidden'});
  await page.getByText('Gérer toutes les fiches',{exact:true}).waitFor({state:'hidden'});
  await page.getByText('Outils avancés',{exact:true}).click();
  await page.getByText('Gérer toutes les fiches',{exact:true}).click();
  assert.equal(await page.evaluate(()=>window.clicks.at(-1)),'Gérer toutes les fiches');
  await page.getByText('Outils avancés',{exact:true}).click();
  await page.getByText('Date précise',{exact:true}).waitFor({state:'hidden'});
  await page.getByText('Calculer les âges',{exact:true}).click();
  await page.getByText('Date précise',{exact:true}).waitFor({state:'visible'});
  await shortcut('filters').click();
  assert.equal(await page.evaluate(()=>window.clicks.at(-1)),'Filtres bureau');
  await page.locator('#pane').evaluate(el=>el.style.width='360px');
  await page.waitForFunction(()=>{const root=document.querySelector('#pane');return root.querySelector('.atlas-obsidian-surface').getBoundingClientRect().width<600});
  await shortcut('filters').click();
  assert.equal(await page.evaluate(()=>window.clicks.at(-1)),'Filtres mobiles');
  await shortcut('map').click();
  await page.waitForFunction(()=>!document.querySelector('[data-jwsd-action="layers"]').disabled);
  await shortcut('layers').click();
  assert.equal(await page.evaluate(()=>window.clicks.at(-1)),'Couches');
  await page.evaluate(()=>{const sh=document.querySelector('.atlas-obsidian-surface').shadowRoot;const dialog=document.createElement('aside');dialog.setAttribute('role','dialog');dialog.setAttribute('aria-modal','true');sh.append(dialog)});
  await page.waitForFunction(()=>[...document.querySelectorAll('.jwsd-ux-shortcut')].every(b=>b.disabled));
  await page.evaluate(()=>document.querySelector('.atlas-obsidian-surface').shadowRoot.querySelector('[role=dialog]').remove());
  await page.waitForFunction(()=>!document.querySelector('[data-jwsd-action="map"]').disabled);
  await page.locator('.jwsd-ux-focus').click();
  await page.locator('.atlas-vault-toolbar').waitFor({state:'hidden'});
  await page.locator('.jwsd-atlas-age-disclosure').waitFor({state:'hidden'});
  await page.locator('.jwsd-ux-focus').click();
  await page.locator('.atlas-vault-toolbar').waitFor({state:'visible'});
  await page.evaluate(()=>{const sh=document.querySelector('.atlas-obsidian-surface').shadowRoot;sh.querySelector('button[aria-label="Ouvrir la recherche globale"]').remove()});
  await nativeMoment.waitFor({state:'visible'});
  await page.locator('.atlas-vault-research').waitFor({state:'visible'});
  await page.evaluate(()=>window.plugin.onunload());
  assert.equal(await page.locator('.jwsd-ux-nav').count(),0);
  assert.deepEqual(errors,[]);
  console.log('Chromium smoke: native shortcuts, responsive filter, layers, dialog, focus, fallback and teardown passed');
 }finally{await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});

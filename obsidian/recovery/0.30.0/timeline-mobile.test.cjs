/* Actual extracted zoom hook and pane-width hook, real React and browser scrolling. */
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {chromium}=require(process.env.JWSD_PLAYWRIGHT);
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined,headless:true,args:['--no-sandbox']});
 try{
  const page=await browser.newPage({viewport:{width:1440,height:900}});
  const errors=[];page.on('pageerror',e=>errors.push(String(e)));
  const modules=path.dirname(path.dirname(require.resolve(process.env.JWSD_PLAYWRIGHT)));
  const css=JSON.parse(fs.readFileSync(__dirname+'/navigation.js','utf8').match(/const ATLAS_STYLE = (".*");\n/)[1]);
  assert.ok(css.includes(fs.readFileSync(__dirname+'/timeline-mobile.css','utf8')));
  await page.setContent('<div id="atlas" data-jwsd-atlas-ux></div>');
  await page.addScriptTag({path:path.join(modules,'react/umd/react.production.min.js')});
  await page.addScriptTag({path:path.join(modules,'react-dom/umd/react-dom.production.min.js')});
  await page.addScriptTag({content:'const $=React,NA=.35,Jd=720;\n'+fs.readFileSync(process.argv[2],'utf8')});
  await page.evaluate(css=>{
    const sh=document.querySelector('#atlas').attachShadow({mode:'open'});
    sh.innerHTML='<style>.workspace{height:650px;position:relative;container:atlas/size}.root{display:flex;flex-direction:column;height:100%}.body{display:flex;flex:1;min-height:0}aside{width:280px;flex-shrink:0;background:#eee}main{flex:1;min-width:0}#scroll{width:100%;height:430px;overflow:auto}#canvas{height:800px}header{height:36px}header button{display:none}</style><div class="workspace" style="width:1180px"><div id="mount" style="height:100%"></div></div>';
    const style=document.createElement('style');style.textContent=css;sh.append(style);
    const root=ReactDOM.createRoot(sh.querySelector('#mount'));
    function App(){
      const panel=$.useRef(null),width=jwsdUseAtlasWidth(panel),narrow=width<900;
      const scroll=$.useRef(null),[z,N]=$.useState(1.2),[D,R]=$.useState({startX:0,endX:0}),[open,setOpen]=$.useState(false);
      const zoom=jwsdUseTimelineZoom(scroll,z,6150,N,R,true);
      window.zoom=zoom;window.scale=z;window.D=D;window.open=setOpen;
      return React.createElement('div',{ref:panel,className:'root','data-jwsd-narrow':narrow?'yes':'no'},
        React.createElement('header',null,React.createElement('button',{'aria-label':'Ouvrir les filtres',onClick:()=>setOpen(true)},'Filtres')),
        React.createElement('div',{className:'body'},
          open&&React.createElement('button',{'data-jwsd-filter-backdrop':'true',onClick:()=>setOpen(false)}),
          React.createElement('aside',{'aria-label':'Légende et filtres de consultation','data-jwsd-drawer':open?'open':'closed'},React.createElement('button',{'aria-label':'Fermer les filtres',onClick:()=>setOpen(false)},'Fermer')),
          React.createElement('main',null,React.createElement('div',{id:'scroll',ref:scroll,'data-testid':'timeline-scroll-container'},React.createElement('div',{id:'canvas',style:{width:Math.max(1200,6150*z)}})))));
    }
    ReactDOM.flushSync(()=>root.render(React.createElement(App)));
    window.resizePane=w=>{sh.querySelector('.workspace').style.width=w+'px'};
    window.metrics=()=>{const el=sh.querySelector('#scroll'),root=sh.querySelector('.root'),aside=sh.querySelector('aside');return {z:window.scale,width:el.clientWidth,canvas:el.scrollWidth,left:el.scrollLeft,center:(el.scrollLeft+el.clientWidth/2)/el.scrollWidth,panel:root.clientWidth,narrow:root.dataset.jwsdNarrow,drawer:getComputedStyle(aside).display,top:el.scrollTop,D:window.D}};
    window.el=()=>sh.querySelector('#scroll');
  },css);
  await page.waitForFunction(()=>metrics().narrow==='no');
  await page.evaluate(()=>{zoom.request(1.2,el().clientWidth/2,.51);el().scrollTop=123});
  for(const z of [.35,2.4,8,36,360,720,1.2]){
    await page.evaluate(z=>zoom.request(z,el().clientWidth/2),z);
    await page.waitForFunction(z=>Math.abs(metrics().z-z)<1e-8,z);
    const m=await page.evaluate(()=>metrics());assert.ok(Math.abs(m.center-.51)*m.canvas<2,JSON.stringify(m));assert.equal(m.top,123);
    assert.ok(Math.abs(m.D.startX-m.left)<2);
  }
  await page.evaluate(()=>{const x=el().clientWidth/2;for(let i=0;i<20;i++)zoom.relative(1.1,x)});
  await page.waitForFunction(()=>Math.abs(metrics().z-1.2*1.1**20)<1e-7);
  let m=await page.evaluate(()=>metrics());assert.ok(Math.abs(m.center-.51)*m.canvas<2);
  await page.evaluate(()=>resizePane(360));
  await page.waitForFunction(()=>metrics().narrow==='yes'&&metrics().width>=345&&Math.abs(metrics().D.endX-metrics().D.startX-metrics().width)<1);
  await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
  m=await page.evaluate(()=>metrics());assert.equal(m.drawer,'none');assert.ok(Math.abs(m.center-.51)*m.canvas<3,JSON.stringify(m));
  await page.getByRole('button',{name:'Ouvrir les filtres'}).click();
  await page.waitForFunction(()=>metrics().drawer==='flex');
  assert.equal((await page.evaluate(()=>metrics())).width,m.width);
  await page.getByRole('button',{name:'Fermer les filtres'}).click();
  await page.waitForFunction(()=>metrics().drawer==='none');
  for(const width of [320,480,760,1180]){
    await page.evaluate(w=>resizePane(w),width);
    await page.waitForFunction(w=>metrics().panel===w&&metrics().narrow===(w<900?'yes':'no'),width);
    await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
    m=await page.evaluate(()=>metrics());assert.ok(m.width>=(width<900?width-18:width-298));assert.ok(Math.abs(m.center-.51)*m.canvas<5,JSON.stringify(m));
  }
  await page.evaluate(()=>resizePane(480));
  await page.waitForFunction(()=>metrics().panel===480&&metrics().narrow==='yes');
  await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
  const wheel=await page.evaluate(()=>{const e=el(),x=100,ratio=(e.scrollLeft+x)/e.scrollWidth,rect=e.getBoundingClientRect();const event=new WheelEvent('wheel',{ctrlKey:true,deltaY:-90,clientX:rect.left+x,cancelable:true,bubbles:true});e.dispatchEvent(event);return {ratio,prevented:event.defaultPrevented,z:metrics().z}});
  assert.ok(wheel.prevented);await page.waitForFunction(z=>metrics().z>z,wheel.z);
  m=await page.evaluate(()=>metrics());assert.ok(Math.abs((m.left+100)/m.canvas-wheel.ratio)*m.canvas<2);
  const pinch=await page.evaluate(()=>{const e=el(),r=e.getBoundingClientRect(),x=150,ratio=(e.scrollLeft+x)/e.scrollWidth,z=metrics().z;const dispatch=(type,coords)=>{const event=new Event(type,{bubbles:true,cancelable:true});Object.defineProperty(event,'touches',{value:coords.map(x=>({clientX:r.left+x,clientY:r.top+100}))});e.dispatchEvent(event);return event.defaultPrevented};const start=dispatch('touchstart',[100,200]),move=dispatch('touchmove',[75,225]);dispatch('touchend',[]);return {start,move,z,ratio}});
  assert.ok(pinch.start&&pinch.move);await page.waitForFunction(z=>Math.abs(metrics().z-z*1.5)<1e-7,pinch.z);
  m=await page.evaluate(()=>metrics());assert.ok(Math.abs((m.left+150)/m.canvas-pinch.ratio)*m.canvas<2);
  assert.deepEqual(errors,[]);
  console.log('Mobile zoom: seven scales, 20 batched increments, narrow pane drawer at desktop viewport, five pane widths, resize anchor, vertical offset, ctrl-wheel and synthetic touch pinch passed.');
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});

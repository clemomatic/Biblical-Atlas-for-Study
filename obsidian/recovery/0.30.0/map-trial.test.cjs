/* Native bundled marker effect + real Leaflet, in an isolated representative Atlas panel. */
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {chromium}=require(process.env.JWSD_PLAYWRIGHT);
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined,headless:true,args:['--no-sandbox']});
 try{
  const page=await browser.newPage({viewport:{width:1280,height:800}});
  const errors=[];page.on('pageerror',err=>errors.push(String(err)));
  const modules=path.dirname(path.dirname(require.resolve(process.env.JWSD_PLAYWRIGHT)));
  const leaflet=path.join(modules,'leaflet/dist');
  const css=JSON.parse(fs.readFileSync(__dirname+'/navigation.js','utf8').match(/const ATLAS_STYLE = (".*");\n/)[1]);
  assert.ok(css.includes(fs.readFileSync(__dirname+'/map-trial.css','utf8')));
  await page.setContent('<div id="atlas" data-jwsd-atlas-ux></div>');
  await page.addScriptTag({path:path.join(leaflet,'leaflet.js')});
  await page.addScriptTag({content:fs.readFileSync(process.argv[2],'utf8')});
  await page.evaluate(({css,leafletCss})=>{
    const sh=document.querySelector('#atlas').attachShadow({mode:'open'});
    sh.innerHTML='<div data-testid="map-view"><div id="map" style="width:760px;height:520px"></div></div>';
    const style=document.createElement('style');style.textContent=leafletCss+'\n.map-label{position:absolute;width:max-content;max-width:180px;left:50%;top:19px;transform:translateX(-50%);line-height:1.08;text-align:center}.map-label-host{background:none;border:0}\n'+css;sh.append(style);
    const el=sh.querySelector('#map');
    const map=L.map(el,{zoomControl:false,attributionControl:false,zoomAnimation:false,fadeAnimation:false,markerZoomAnimation:false}).setView([31.8,35.2],5);
    const layer=L.layerGroup().addTo(map);
    const place=(id,name,coordinates,level='local',extra={})=>({id,name,coordinates,mapLabelLevel:level,mapCategory:'biblical-site',description:'fixture',biblicalReferences:[],...extra});
    const places=[
      place('major-a','Jérusalem',[31.8,35.2],'major',{mapCategory:'ancient-city',coordinatePrecision:'site'}),
      place('major-b','Repère majeur B',[31.8,35.2],'major'),
      place('major-c','Repère majeur C',[31.802,35.202],'major'),
      place('major-d','Repère majeur D',[31.804,35.204],'major'),
      place('major-e','Repère majeur E',[31.806,35.206],'major'),
      place('major-f','Repère majeur F',[31.808,35.208],'major'),
      place('selected','Lieu étudié',[31.8,35.2],'local',{coordinatePrecision:'approximate'}),
      place('step','Étape active',[31.801,35.201]),
      place('event','Lieu associé',[31.803,35.203]),
      place('local-a','Site secondaire A',[31.8,35.2]),
      place('local-b','Site secondaire B',[31.81,35.21]),
      place('local-c','Site secondaire C',[31.82,35.22]),
      place('local-d','Site secondaire D',[31.83,35.23]),
      place('local-e','Site secondaire E',[31.84,35.24]),
      place('regional','Repère régional',[31.84,35.21],'regional')
    ];
    window.fixture={map,layer,places,el,sh,current:null,chosen:null};
    window.runMap=(width,zoom,dark,context=false)=>{
      const f=window.fixture;
      f.current?.cleanup?.();
      f.el.style.width=width+'px';
      document.body.classList.toggle('theme-dark',dark);
      f.map.invalidateSize({pan:false});f.map.setView([31.8,35.2],zoom,{animate:false});
      f.current=jwsdTestMount(f.map,f.layer,f.places,context?f.places.find(p=>p.id==='selected'):null,null,context?{points:[{placeId:'step'}]}:null,null,'',null,p=>f.chosen=p.id);
      return window.readMap();
    };
    window.readMap=()=>{
      const f=window.fixture,rect=f.el.getBoundingClientRect();
      const names=Object.entries(f.current.markers).map(([id,m])=>{
        const el=m.getElement(),label=el.querySelector('.map-label'),r=label?.getBoundingClientRect();
        return {id,label:label?.textContent||null,visible:!!label&&getComputedStyle(label).visibility!=='hidden',box:r?{left:r.left-rect.left,right:r.right-rect.left,top:r.top-rect.top,bottom:r.bottom-rect.top}:null,latlng:[m.getLatLng().lat,m.getLatLng().lng],symbol:el.querySelector('svg')!==null};
      });
      const groups=f.layer.getLayers().filter(m=>m.getElement()?.classList.contains('jwsd-map-cluster-host'));
      return {names,groups:groups.map(m=>({text:m.getElement().textContent,box:m.getElement().getBoundingClientRect().toJSON()})),count:f.current.count,filter:getComputedStyle(f.map.getPane('tilePane')).filter,markerFilter:getComputedStyle(f.map.getPane('markerPane')).filter,majorColor:getComputedStyle(f.current.markers['major-a'].getElement().querySelector('.map-label')).color,width:rect.width,height:rect.height};
    };
  },{css,leafletCss:fs.readFileSync(path.join(leaflet,'leaflet.css'),'utf8')});
  const reports=[];
  for(const width of [360,760,1200])for(const zoom of [3,5,7,10,14])for(const dark of [false,true]){
    const r=await page.evaluate(([w,z,d])=>window.runMap(w,z,d,true),[width,zoom,dark]);
    for(const id of ['major-a','major-b','major-c','major-d','major-e','major-f','selected','step']){
      const p=r.names.find(n=>n.id===id);assert.ok(p?.visible,id+' missing '+width+' z'+zoom);assert.ok(p.symbol);
      if(zoom<=7)assert.ok(p.box.left>=-1&&p.box.right<=r.width+1&&p.box.top>=-1&&p.box.bottom<=r.height+1,id+' outside panel '+JSON.stringify(p.box));
    }
    assert.equal(r.count,15);
    assert.equal(r.markerFilter,'none');
    assert.equal(r.majorColor,dark?'rgb(241, 245, 249)':'rgb(36, 48, 60)');
    assert.equal(r.filter==='none',!dark);
    const selected=r.names.find(n=>n.id==='selected');assert.deepEqual(selected.latlng,[31.8,35.2]);
    if(zoom===3)assert.ok(r.groups.length>0);
    if(zoom===14)assert.ok(r.names.filter(p=>p.id.startsWith('local-')).length>=4);
    if(zoom<=7){
      const required=r.names.filter(p=>p.id.startsWith('major-')||['selected','step'].includes(p.id));
      for(let i=0;i<required.length;i++)for(let j=i+1;j<required.length;j++){
        const a=required[i].box,b=required[j].box,overlap=Math.max(0,Math.min(a.right,b.right)-Math.max(a.left,b.left))*Math.max(0,Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top));
        assert.ok(overlap<2,'priority labels overlap: '+required[i].id+' / '+required[j].id+' '+width+' z'+zoom+' '+overlap);
      }
    }
    reports.push([width,zoom,dark?'dark':'light',r.groups.length,r.names.length]);
  }
  await page.evaluate(()=>window.runMap(360,3,false,true));
  const group=page.locator('.jwsd-map-cluster-host').first();
  await group.click();
  const popup=page.locator('.jwsd-map-cluster-list');
  await popup.waitFor({state:'visible'});
  await popup.getByRole('button',{name:'Site secondaire A',exact:true}).click();
  assert.equal(await page.evaluate(()=>window.fixture.chosen),'local-a');
  // Real resize listener: no remount, selected and major labels remain visible.
  await page.evaluate(()=>{window.fixture.el.style.width='760px';window.fixture.map.invalidateSize({pan:false})});
  const resized=await page.evaluate(()=>window.readMap());
  assert.equal(resized.width,760);assert.ok(resized.names.filter(p=>p.id.startsWith('major-')).every(p=>p.visible));
  assert.deepEqual(errors,[]);
  console.log('Map trial: '+reports.length+' real Leaflet configurations; priority names, viewport bounds, low-zoom cluster, high-zoom reveal, route/selection, theme isolation, direct popup and resize passed');
  console.log(JSON.stringify(reports));
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});

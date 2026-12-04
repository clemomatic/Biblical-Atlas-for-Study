from pathlib import Path
import zipfile,sys
from patch_map_discovery import MAP_DISCOVERY_HELPER
from patch_map_identity import MAP_IDENTITY_HELPER
from patch_map_trial import MAP_TRIAL_HELPER
s=zipfile.ZipFile(sys.argv[1]).read('atlas-biblique/main.js').decode()
for helper in (MAP_DISCOVERY_HELPER,MAP_IDENTITY_HELPER,MAP_TRIAL_HELPER):
    assert helper in s
start=s.index('$.useEffect(()=>{const oe=R.current;if(!oe)return;oe.clearLayers(),Z.current={};')
end=s.index('},[t,a,i,n,o,p,be,d,y,l,jwsdHub?.graph])',start)+len('},[t,a,i,n,o,p,be,d,y,l,jwsdHub?.graph])')
effect=s[start:end]
assert 'jwsdMapTrialLayout' in effect and 'jwsdMapClusterOffset' in effect
Path(sys.argv[2]).write_text('\n'.join([MAP_DISCOVERY_HELPER,MAP_IDENTITY_HELPER,MAP_TRIAL_HELPER,
'''function jwsdTestMount(map,layer,places,selected,event,route,period,query,editing,select){
 const Qt=L,R={current:layer},Z={current:{}},M={current:map},t=places,a=selected,i=event,n=route,o=period,p=query,y=editing,l=true,be=map.getZoom(),d=select,jwsdHub=null;
 const Cw=Object.fromEntries(["ancient-city","biblical-site","summit","river","body-of-water","spring"].map(k=>[k,{label:k,color:"#405871",background:"#fff",symbol:"●"}])),Sg={major:4,regional:6,study:8,local:10};
 const Rg=(start,end,period)=>!period||(start??-Infinity)<=period.endYear&&(end??Infinity)>=period.startYear;
 const jn=x=>String(x).replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;");
 let count=0,cleanup;
 const qe=value=>count=value,$={useEffect:fn=>{cleanup=fn()}};
 '''+effect+''';
 return {markers:Z.current,count,cleanup};
}''']))

#!/usr/bin/env python3
"""Recover stable bundle, apply guarded reference and native navigation edits, then package."""
from pathlib import Path
import base64, hashlib, json, subprocess, sys, tempfile, zipfile
from patch_study import patch_study
from patch_atlas import patch_atlas
from patch_consultation import patch_consultation
from patch_timeline_theme import patch_timeline_theme
from patch_timeline_objects import patch_timeline_objects
from patch_timeline_typography import patch_timeline_typography, TYPOGRAPHY_HELPER
from patch_timeline_composition import patch_timeline_composition
from patch_timeline_discovery import patch_timeline_discovery, DISCOVERY_HELPER
from patch_timeline_collision import patch_timeline_collision, COLLISION_HELPER
from patch_map_render import patch_map_render, MAP_RENDER_HELPER
from patch_terrain import patch_terrain, TERRAIN_HELPER
from patch_map_discovery import patch_map_discovery, MAP_DISCOVERY_HELPER
from patch_map_identity import patch_map_identity, MAP_IDENTITY_HELPER
from patch_map_trial import patch_map_trial, MAP_TRIAL_HELPER
from patch_atlas_float import patch_atlas_float, ATLAS_FLOAT_BRIDGE
from patch_note_study import patch_note_study, NOTE_STUDY_HELPER
from patch_discovery_insert import patch_discovery_insert, DISCOVERY_INSERT_HELPER
from patch_inline_search import patch_inline_search, SEARCH_HELPER
from patch_search_roadmap import patch_search_roadmap, SEARCH_ROADMAP
from patch_timeline_rebuild import patch_timeline_rebuild, TIMELINE_REBUILD
from patch_timeline_mobile import patch_timeline_mobile, TIMELINE_MOBILE_HELPER
from patch_dossier import patch_dossier, DOSSIER_HELPER
from patch_connected import patch_connected, CONNECTED_HELPER
from patch_consolidation import patch_consolidation, CONSOLIDATION_HELPER
from patch_study_desk import patch_study_desk, STUDY_DESK_HELPER
from patch_interactions import patch_interactions, YEAR_HELPER
from patch_context import patch_context, CONTEXT_HELPER
from patch_speaker import patch_speaker, SPEAKER_HELPER, SPEAKER_CSS
ROOT = Path(__file__).resolve().parent
speaker_only = '--speaker-only' in sys.argv
VERSION = '0.22.11' if speaker_only else '0.30.0-alpha.62'
PREFIX = 'atlas-biblique/'
MAIN, CSS, MANIFEST = (PREFIX+x for x in ('main.js','styles.css','manifest.json'))
SUMS = PREFIX+'SHA256SUMS.txt'
EXPECTED = 'd8fea56c79809c6f39368d89c17adab785bf7a7f2c47803e54a81b0b2bb0fb6b'
sha = lambda b: hashlib.sha256(b).hexdigest()
args = [arg for arg in sys.argv[1:] if arg != '--speaker-only']
out = Path(args[0]) if args else ROOT / ('JW-Study-Desk-'+VERSION+'.zip')
with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    parts = sorted((ROOT.parent/'0.22.9/zip-b64').glob('part-*.b64'))
    assert [p.name for p in parts] == [f'part-{i:02}.b64' for i in range(1,31)]
    original = d/'original.zip'
    original.write_bytes(base64.b64decode(''.join(p.read_text().strip() for p in parts), validate=True))
    assert sha(original.read_bytes()) == EXPECTED, 'Original archive checksum mismatch'
    stable = d/'stable.zip'
    subprocess.run([sys.executable, str(ROOT.parent/'0.22.10/patch_references.py'), str(original), str(stable)], check=True)
    with zipfile.ZipFile(stable) as z:
        assert z.testzip() is None
        files = {i.filename:z.read(i.filename) for i in z.infolist()}
    before = files.copy()
    manifest = json.loads(files[MANIFEST])
    assert manifest['id'] == 'atlas-biblique' and manifest['version'] == '0.22.10'
    assert b'module.exports=EN;' in files[MAIN][-100:], 'Unexpected plugin entry point'
    assert b'JwsdExplorerPlugin' not in files[MAIN] and b'jwsd-wol-explorer-023' not in files[MAIN]
    # The beta overlay is never loaded or copied. Existing explorer-023.json is not accessed.
    assert b'openAtlas' in files[MAIN] and b'openBibleLab' in files[MAIN]
    assert b'bible-lab-sidebar' in files[MAIN], 'Study view ID needs revalidation'
    # Confirm the target selectors exist in the recovered bundle, not just the old TS.
    for marker in ('atlas-obsidian-surface','atlas-vault-toolbar','atlas-plugin-workspace','atlas-age-probe','atlas-selection-bar','Vue principale','timeline-view','map-view','detail-panel','À ce moment-là','Ouvrir la recherche globale'):
        assert marker.encode() in files[MAIN], 'Atlas marker missing: '+marker
    # These are the recovered 0.22.9 entry points, not assumptions from the older TS tree.
    for marker in ('biblelab-side-header','biblelab-focus-nav','biblelab-scroller','openStudyDesk','openDeskPanel','openVisualLibrary','openTalkStudio','setTab','renderWol'):
        assert marker.encode() in files[MAIN], 'Study module marker missing: '+marker
    patched_main = patch_speaker(files[MAIN] if speaker_only else patch_study_desk(patch_consolidation(patch_connected(patch_dossier(patch_timeline_mobile(patch_timeline_rebuild(patch_search_roadmap(patch_inline_search(patch_discovery_insert(patch_note_study(patch_atlas_float(patch_map_trial(patch_map_identity(patch_map_discovery(patch_terrain(patch_map_render(patch_timeline_collision(patch_timeline_discovery(patch_timeline_composition(patch_timeline_typography(patch_timeline_objects(patch_timeline_theme(patch_consultation(patch_context(patch_interactions(patch_atlas(patch_study(files[MAIN]))))))))))))))))))))))))))))
    assert patched_main != before[MAIN]
    files[MAIN] = patched_main
    files[CSS] += SPEAKER_CSS.encode()
    if not speaker_only:
        files[MAIN] += b'\n\n'+(ROOT/'atlas-float.js').read_bytes()+b'\n'+(ROOT/'navigation.js').read_bytes()+b'\n'
        files[CSS] += b'\n\n'+(ROOT/'navigation.css').read_bytes()+b'\n'+(ROOT/'design-system.css').read_bytes()+b'\n'+(ROOT/'study-desk.css').read_bytes()+b'\n'
    manifest['version'] = VERSION
    files[MANIFEST] = (json.dumps(manifest,ensure_ascii=False,indent=2)+'\n').encode()
    if SUMS in files:
        rows=[]
        for line in files[SUMS].decode().splitlines():
            p=line.split(maxsplit=1)
            if len(p)==2:
                name=p[1].strip().lstrip('*')
                key=name if name in files else PREFIX+name
                if key in files and key!=SUMS:
                    line=sha(files[key])+(' *' if p[1].startswith('*') else '  ')+name
            rows.append(line)
        files[SUMS]=('\n'.join(rows)+'\n').encode()
    assert files[MAIN].startswith(patched_main)
    assert files[CSS].startswith(before[CSS])
    assert {k for k in files if files[k]!=before[k]} <= {MAIN,CSS,MANIFEST,SUMS}
    assert set(files) == set(before)
    # Exercise the exact year conversion function included in the release.
    year_test = d/'year-test.cjs'
    year_test.write_text(YEAR_HELPER + """
const assert=require('node:assert/strict');
assert.equal(jwsdYearPosition('1','bce',-10,20),9.5/20);
assert.equal(jwsdYearPosition('1','ce',-10,20),10.5/20);
assert.equal(jwsdYearPosition('607','bce',-1000,2000),393.5/2000);
for(const value of ['0','-1','1.5','','1e2','99999']) assert.equal(jwsdYearPosition(value,'bce',-1000,2000),null);
assert.equal(jwsdYearPosition('1','bad',-10,20),null);
""")
    subprocess.run(['node',str(year_test)],check=True)
    context_test = d/'context-test.cjs'
    context_test.write_text(CONTEXT_HELPER + """
const assert=require('node:assert/strict');
const span={start:{yearMin:-607,yearMax:-606,certainty:'probable'},displayLabel:'Période approximative'};
assert.equal(jwsdEventContext({text:'Événement',temporalSpan:span}).span,span);
assert.deepEqual(jwsdEventContext({startPos:-607,endPos:-606,isPoint:true}).period,{startYear:-607,endYear:-607});
assert.equal(jwsdEventContext({startPos:-607,endPos:-606}).approximate,true);
assert.equal(jwsdEventContext({startPos:1,endPos:0}),null);
assert.equal(jwsdEventContext({startPos:0,endPos:10,historicalOpenEnd:true}),null);
assert.equal(jwsdEventContext(null),null);
""")
    subprocess.run(['node',str(context_test)],check=True)
    speaker_test = d/'speaker-test.cjs'
    speaker_test.write_text(SPEAKER_HELPER + """
const assert=require('node:assert/strict');
function jwsdVerseIndicator(code){return 'v. '+code}
(async()=>{
  const calls=[];
  const provider={fetchNotes:async(lang,range)=>{
    calls.push([lang,range]);
    if(range==='error')throw Error('offline');
    return [{id:'a',verse:'13:14',html:'Note existante'},{id:'b',verse:'13:15',html:'Note complémentaire'}];
  }};
  const result=await jwsdSpeakerNotes(provider,['one','two','error'],[{text:'Note existante',source:'13:14'}],x=>x);
  assert.equal(result.notes.length,2);
  assert.equal(result.failures,1);
  assert.ok(calls.every(call=>call[0]==='fr'));
  assert.equal(result.notes[1].verse,'v. 13:15');
  const empty=await jwsdSpeakerNotes({fetchNotes:async()=>[]},['one'],[],x=>x);
  assert.deepEqual(empty,{notes:[],failures:0});
  console.log('Speaker study notes: French, duplicates, partial failure, empty results passed');
})().catch(error=>{console.error(error);process.exitCode=1});
""")
    subprocess.run(['node',str(speaker_test)],check=True)
    if speaker_only:
        assert b'jwsdSpeakerStudy' in files[MAIN] and b'class StudyDeskUX' not in files[MAIN]
    typography_test = d/'typography-test.cjs'
    typography_test.write_text(TYPOGRAPHY_HELPER + """
const assert=require('node:assert/strict');
const Ea=y=>String(y);
const I={jsx:(tag,props)=>({tag,props})};
assert.equal(jwsdTimelineKind('period-journeys'),'route');
assert.equal(jwsdTimelineKind('point-writing'),'book');
assert.equal(jwsdTimelineKind(null,'prophets'),'scroll');
assert.equal(jwsdTimelineKind(null,'judah-kings'),'crown');
assert.equal(jwsdTimelineKind(null,'unknown'),'person');
assert.equal(jwsdTimelineIcon('person').props['aria-hidden'],'true');
assert.equal(jwsdTimelineDate({temporalSpan:{displayLabel:'Vers 607 av. n. è.'},fuzzyStart:true}),'Vers 607 av. n. è.');
assert.equal(jwsdTimelineDate({startYear:-607,endYear:-607,certainty:'probable'}),'Datation incertaine');
assert.equal(jwsdTimelineDate({startYear:-607,endYear:-607,isPoint:true}),'-607');
assert.equal(jwsdTimelineDate({startYear:-607,endYear:-537}),'-607 – -537');
assert.equal(jwsdTimelineDate({}),'');
""")
    subprocess.run(['node',str(typography_test)],check=True)
    discovery_test = d/'discovery-test.cjs'
    discovery_test.write_text(DISCOVERY_HELPER + """
const assert=require('node:assert/strict');
const point=(id,x,extra={})=>({id,startPos:x,isPoint:true,timelineLevel:'study',...extra});
const input=[point('a',100),point('b',120),point('b',120),point('c',170),point('d',205,{timelineLevel:'detail'}),point('shown',125),point('selected',126),point('far',900),point('range',133,{isPoint:false}),point('expired',140,{timelinePresentation:{zoomMin:0,zoomMax:0}})];
const before=JSON.stringify(input);
const result=jwsdDiscoveryClusters(input,[point('shown',125)],x=>x,0,500,'selected',0);
assert.deepEqual(result.map(g=>g.events.map(e=>e.id)),[['a','b','c'],['d']]);
assert.deepEqual(result.map(g=>g.nextScale),[.75,8]);
assert.equal(result[0].x,135);
assert.equal(JSON.stringify(input),before);
assert.equal(jwsdDiscoveryNextScale(point('x',1,{timelinePresentation:{zoomMin:2,zoomMax:2}}),0),2.4);
assert.equal(jwsdDiscoveryNextScale(point('x',1,{timelinePresentation:{zoomMin:0,zoomMax:1}}),2),null);
assert.equal(jwsdDiscoveryNextScale(point('x',1),4),null);
assert.equal(jwsdDiscoveryClusters(input,input,x=>x,0,500,null,0).length,0);
assert.equal(jwsdDiscoveryClusters(input,[],x=>x,0,500,null,4).length,0);
console.log('Discovery: count, deduplication, bounded groups, selection exclusion, future zoom and immutable input passed');
""")
    subprocess.run(['node',str(discovery_test)],check=True)
    collision_test = d/'collision-test.cjs'
    collision_test.write_text(COLLISION_HELPER + """
const assert=require('node:assert/strict');
const item=(id,x,track=0,isPoint=true)=>({startX:x,sublaneIndex:track,primaryEvent:{id,isPoint,text:id}});
const input=[item('c',100),item('a',100),item('b',104),item('far',130),item('other-track',100,1),item('period',100,0,false)];
const before=JSON.stringify(input);
const result=jwsdCoincidentPoints(input,null);
assert.deepEqual([...result.groups.keys()],['a']);
assert.deepEqual(result.groups.get('a').events.map(e=>e.id),['a','c','b']);
assert.deepEqual([...result.hidden],['c','b']);
assert.equal(result.groups.get('a').x,102);
assert.equal(jwsdCoincidentPoints(input,'c').groups.size,0);
assert.equal(jwsdCoincidentPoints([item('x',10),item('y',10,1)],null).groups.size,0);
assert.equal(JSON.stringify(input),before);
console.log('Coincident points: same-date records, independent tracks, selection and immutable input passed');
""")
    subprocess.run(['node',str(collision_test)],check=True)
    if not speaker_only:
        assert COLLISION_HELPER.encode() in files[MAIN]
    terrain_test = d/'terrain-test.cjs'
    terrain_test.write_text(TERRAIN_HELPER + """
const assert=require('node:assert/strict');
assert.equal(jwsdTerrainUrl(12,2450,1600),'https://tiles.mapterhorn.com/12/2450/1600.webp');
assert.equal(jwsdTerrarium(128,0,0),0);
assert.equal(jwsdTerrarium(127,0,0),-256);
assert.equal(jwsdTerrarium(128,100,128),100.5);
assert.ok(!jwsdValidTerrain(new Uint8Array(20).buffer));
const header=Uint8Array.from([82,73,70,70,0,0,0,0,87,69,66,80,86,80,56,76]);assert.ok(jwsdValidTerrain(header.buffer));
const raster=(heightFn)=>{const a=new Uint8ClampedArray(16*16*4);for(let y=0;y<16;y++)for(let x=0;x<16;x++){const e=heightFn(x,y)+32768,k=(y*16+x)*4;a[k]=Math.floor(e/256);a[k+1]=Math.floor(e%256);a[k+2]=Math.floor((e%1)*256);a[k+3]=255}return a};
const flat=jwsdTerrainShade(raster(()=>-400),16,16,12,1650);
assert.ok(flat.every((v,i)=>i%4!==3||v===0));
const a=jwsdTerrainShade(raster((x,y)=>x*120),16,16,12,1650);
const b=jwsdTerrainShade(raster((x,y)=>-x*120),16,16,12,1650);
assert.ok(a[3]>0&&b[3]>0);
assert.notEqual(a[0],b[0]);
assert.throws(()=>jwsdTerrainShade(new Uint8Array(2),16,16,12,1650));
console.log('Terrain: Terrarium decoding, negative elevation, flat surface, slope illumination and raster validation passed');
""")
    subprocess.run(['node',str(terrain_test)],check=True)
    map_discovery_test = d/'map-discovery-test.cjs'
    map_discovery_test.write_text(MAP_DISCOVERY_HELPER + """
const assert=require('node:assert/strict');
const place=(id,x,y,level='local')=>({id,name:id,coordinates:[x,y],mapLabelLevel:level});
const major=place('major',10,10,'major'),regional=place('regional',11,10,'regional'),selected=place('selected',12,10),event=place('event',13,10),route=place('route',14,10),routeCoord=place('route-coord',15,10),a=place('a',16,10),b=place('b',17,10),far=place('far',100,10);
const input=[major,regional,selected,event,route,routeCoord,a,b,far,b];
const context={associatedLocationIds:['event']},itinerary={points:[{placeId:'route'},{coordinates:routeCoord.coordinates}]};
const project=coords=>({x:coords[0],y:coords[1]});
const protectedAt=zoom=>p=>jwsdMapProtected(p,zoom,selected,context,itinerary,'',false);
const snapshot=JSON.stringify(input);
for(const zoom of [2,4,6,9,15,19]){
 const result=jwsdMapGroups(input,project,zoom,protectedAt(zoom));
 const names=result.anchors.map(p=>p.id);
 for(const id of ['major','selected','event','route','route-coord'])assert.ok(names.includes(id),id+' hidden at '+zoom);
 if(zoom>=6)assert.ok(names.includes('regional'));
 assert.equal(new Set([...names,...result.clusters.flatMap(g=>g.places.map(p=>p.id))]).size,9);
 assert.equal(names.length+result.clusters.reduce((sum,g)=>sum+g.places.length,0),9);
 assert.ok(result.clusters.every(g=>g.places.every(p=>!protectedAt(zoom)(p))));
}
const zoomed=jwsdMapGroups(input,c=>({x:c[0]*100,y:c[1]*100}),12,protectedAt(12));
assert.equal(zoomed.clusters.length,0);
for(const [query,editing] of [['Jérusalem',false],['',true]]){
 assert.equal(jwsdMapGroups(input,project,3,p=>jwsdMapProtected(p,3,null,null,null,query,editing)).clusters.length,0);
}
assert.equal(JSON.stringify(input),snapshot);
console.log('Map discovery: major locations protected at all scales, regional anchors, route and event context, deduplication and search/editing passed');
""")
    subprocess.run(['node',str(map_discovery_test)],check=True)
    bundle = d/'main.js'
    bundle.write_bytes(files[MAIN])
    subprocess.run(['node','--check',str(bundle)],check=True)
    out.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
        for name,data in files.items(): z.writestr(name,data)
    with zipfile.ZipFile(out) as z:
        assert z.testzip() is None
        assert json.loads(z.read(MANIFEST))['version']==VERSION
    print('Built', out, sha(out.read_bytes()))

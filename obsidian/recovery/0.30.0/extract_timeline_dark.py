from pathlib import Path
import re,sys,zipfile
from patch_timeline_typography import TYPOGRAPHY_HELPER
from patch_timeline_rebuild import TIMELINE_REBUILD
s=zipfile.ZipFile(sys.argv[1]).read('atlas-biblique/main.js').decode()
# Extract actual original CSS strings and actual native renderer from the release.
parts=[]
for name in ['Tj','Jj','Pj']:
    pattern=r"\b"+name+r"=('(?:\\.|[^'\\])*')"
    matches=list(re.finditer(pattern,s))
    assert len(matches)==1,name
    parts.append('const '+name+'='+matches[0].group(1)+';')
parts.append('const ey="";')
a=s.index('function CN(){');b=s.index('class bN extends',a)
parts.append(s[a:b])
a=s.index('Rn={lifespan:');b=s.index(',ED=t=>Rn[t]',a)
parts.append('const '+s[a:b]+';')
a=s.index('fD=t=>{');b=s.index('function jD({event:',a)
parts.append('const '+s[a:b])
a=b;b=s.index('function xD({event:',a)
parts.append(s[a:b])
assert TIMELINE_REBUILD in s and TYPOGRAPHY_HELPER in s
parts.extend([TYPOGRAPHY_HELPER,TIMELINE_REBUILD])
Path(sys.argv[2]).write_text('\n'.join(parts))

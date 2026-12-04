from pathlib import Path
import zipfile,sys
from patch_search_roadmap import SEARCH_ROADMAP
s=zipfile.ZipFile(sys.argv[1]).read('atlas-biblique/main.js').decode()
start=s.index('const jwsdSearchSessions=new WeakMap();')
end=s.index(SEARCH_ROADMAP,start)+len(SEARCH_ROADMAP)
helper=s[start:end]
assert 'jwsdRequestPage(view,url)' in helper and 'jwsdSearchLocal' in helper
a=s.index('function Vw(');b=s.index('function AR(',a)
Path(sys.argv[2]).write_text(s[a:b]+'\n'+helper)

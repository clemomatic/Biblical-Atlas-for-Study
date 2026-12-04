from pathlib import Path
import sys,zipfile
from patch_connected import CONNECTED_HELPER
s=zipfile.ZipFile(sys.argv[1]).read('atlas-biblique/main.js').decode()
assert CONNECTED_HELPER in s
def section(a,b):
    start=s.index(a);end=s.index(b,start)
    return s[start:end]
parts=[
    section('function _d(t){','function $d(t){'),
    section('function Xf(t,e=0){','function rL(t,e){'),
    section('Zh=t=>','class z8{'),
]
# These are the compiled native parsing, validation, projection and YAML functions.
# Inject only host API/date adapters, not replacements of the functions under test.
parts[2]='const '+parts[2]+';'
Path(sys.argv[2]).write_text('\n'.join(parts)+'\n'+CONNECTED_HELPER)

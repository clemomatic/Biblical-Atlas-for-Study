from pathlib import Path
import zipfile,sys
from patch_note_study import NOTE_STUDY_HELPER
s=zipfile.ZipFile(sys.argv[1]).read('atlas-biblique/main.js').decode()
start=s.index('EN.prototype._uxCreateNativeAtlas=function(')
end=s.index('\n};',start)+3
bridge=s[start:end]
assert 'studySearch' in bridge and 'search(query)' in bridge
assert NOTE_STUDY_HELPER in s
assert 'const request=t?.studySearch;if(!request)return;_(request.query),be(!0)' in s
Path(sys.argv[2]).write_text(bridge+'\n'+NOTE_STUDY_HELPER)

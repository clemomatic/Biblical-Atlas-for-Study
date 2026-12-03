"""Extract only the exact shipped speaker reader for integration testing."""
import sys,zipfile
from pathlib import Path
with zipfile.ZipFile(sys.argv[1]) as z:
    s=z.read('atlas-biblique/main.js').decode()
start='function AQ(t){'
end='/* JW Study Desk 0.22.7 - read-only JW Library playlist bridge. */'
assert s.count(start)==1 and s.count(end)==1
reader=s[s.index(start):s.index(end)]
assert 'class v9{' in reader and 'jwsdSpeakerStudy(this,w,R,' in reader
helper_start='async function jwsdSpeakerNotes('
assert s.count(helper_start)==1
helper=s[s.index(helper_start):]
# The helper ends before the navigation overlay IIFE (if present).
overlay=helper.find('\n\n')
# Avoid assuming whitespace in the helper; use the complete source from its patch module as boundary.
from patch_speaker import SPEAKER_HELPER
assert helper.startswith(SPEAKER_HELPER)
Path(sys.argv[2]).write_text(reader+'\n'+SPEAKER_HELPER,encoding='utf-8')

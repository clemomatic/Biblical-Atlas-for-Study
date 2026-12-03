from pathlib import Path
import zipfile,re,sys
z=zipfile.ZipFile(Path(sys.argv[1]))
s=z.read('atlas-biblique/main.js').decode()
for token in ['biblelab-tabs','biblelab-nav-primary','biblelab-nav-secondary','biblelab-side-header','biblelab-wordmark','biblelab-scroller','Atelier discours','openTalkStudio','openTalk','desk-nav','desk-tab','Parcours d’étude','Outils complémentaires','biblelab-tab','openBibleLab','openAtlas']:
    print('\nMARKER',token,'COUNT',s.count(token))
    for m in list(re.finditer(re.escape(token),s))[:3]:
        print(s[max(0,m.start()-250):m.end()+350])

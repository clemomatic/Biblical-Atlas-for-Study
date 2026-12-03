from pathlib import Path
import zipfile,re,sys
s=zipfile.ZipFile(Path(sys.argv[1])).read('atlas-biblique/main.js').decode()
for token,before,after in [
 ('marker--selected',3000,3500),
 ('major:',150,400),
 ('markersRef',100,500),
 ('"zoomend"',1300,1000),
 ('"dragend"',2200,1400),
 ('"Période de la frise"',200,400)
]:
 print('\nMARKER',token,'COUNT',s.count(token))
 for m in list(re.finditer(re.escape(token),s))[:3]:
  print(s[max(0,m.start()-before):m.end()+after])

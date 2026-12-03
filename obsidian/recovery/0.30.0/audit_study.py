from pathlib import Path
import zipfile,re,sys
s=zipfile.ZipFile(Path(sys.argv[1])).read('atlas-biblique/main.js').decode()
for token,n,before,after in [
 ('"data-testid":"timeline-view"',1,150,7500),
 ('"data-testid":"map-view"',1,150,4500),
 ('"aria-label":"Vue principale"',1,2000,3500),
 ('"aria-label":"Légende et filtres de consultation"',1,1000,2200),
 ('"aria-label":"Ouvrir les filtres"',1,200,600),
 ('"data-testid":"detail-panel"',1,200,2000),
 ('"Période visible"',3,350,450)]:
 print('\nMARKER',token,'COUNT',s.count(token))
 for m in list(re.finditer(re.escape(token),s))[:n]:
  print(s[max(0,m.start()-before):m.end()+after])

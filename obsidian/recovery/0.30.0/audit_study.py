from pathlib import Path
import zipfile,re,sys
s=zipfile.ZipFile(Path(sys.argv[1])).read('atlas-biblique/main.js').decode()
for token,before,after in [
 ('presentation.zoomMin',1000,2200),
 ('zoomMin||',1800,3000),
 ('timelineLevel||"study"',2200,4000),
 ('"data-testid":"timeline-view"',300,800),
 ('jwsd-tl-canvas-lanes',3000,3500),
 ('"aria-label":"Règle chronologique"',900,1800),
 ('function jwsdYearPosition',100,500),
 ('"Légende et repères"',300,500)
]:
 print('\nMARKER',token,'COUNT',s.count(token))
 for m in list(re.finditer(re.escape(token),s))[:1]:
  print(s[max(0,m.start()-before):m.end()+after])

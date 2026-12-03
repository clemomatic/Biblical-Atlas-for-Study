from pathlib import Path
import zipfile,re,sys
s=zipfile.ZipFile(Path(sys.argv[1])).read('atlas-biblique/main.js').decode()
for token,before,after in [
 ('["landcover","landuse","water","waterway","building"]',1000,4300),
 ('maxNativeZoom:6',200,1500),
 ('maxNativeZoom:12',200,1800),
 ('natural_earth/ne2sr/',1200,1200),
 ('"aria-label":"Fond de carte"',1800,3000),
 ('"data-testid":"map-view"',100,1600),
 ('className:"leaflet',100,500),
 ('tiles.openfreemap.org/planet',1000,1800)
]:
 print('\nMARKER',token,'COUNT',s.count(token))
 for m in list(re.finditer(re.escape(token),s))[:1]:
  print(s[max(0,m.start()-before):m.end()+after])

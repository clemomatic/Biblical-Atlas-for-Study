from pathlib import Path
import zipfile,re,sys
s=zipfile.ZipFile(Path(sys.argv[1])).read('atlas-biblique/main.js').decode()
for token,n,before,after in [
 ('className:"atlas-vault-toolbar"',1,700,4600),
 ('className:"atlas-age-probe"',1,500,2800),
 ('className:"atlas-selection-bar"',1,600,2200),
 ('"aria-label":"Vue principale"',1,900,1300),
 ('"aria-label":"À ce moment-là"',1,500,1000)
]:
 print('\nMARKER',token,'COUNT',s.count(token))
 for m in list(re.finditer(re.escape(token),s))[:n]:
  print(s[max(0,m.start()-before):m.end()+after])

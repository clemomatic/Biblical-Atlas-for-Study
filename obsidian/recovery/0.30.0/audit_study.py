from pathlib import Path
import zipfile,re,sys
s=zipfile.ZipFile(Path(sys.argv[1])).read('atlas-biblique/main.js').decode()
for token,before,after in [
 ('jwsd-timeline-item group pointer-events-auto',3600,6500),
 ('"data-testid":"biographical-ribbon"',1500,4800),
 ('children:"Lecture d’un ruban :"',500,2400),
 ('"Dans la période :"',650,2500),
 ('jwsd-timeline-life absolute',700,1600)
]:
 print('\nMARKER',token,'COUNT',s.count(token))
 for m in list(re.finditer(re.escape(token),s))[:1]:
  print(s[max(0,m.start()-before):m.end()+after])

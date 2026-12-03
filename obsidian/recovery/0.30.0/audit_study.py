from pathlib import Path
import zipfile,re,sys
s=zipfile.ZipFile(Path(sys.argv[1])).read('atlas-biblique/main.js').decode()
for token,n,before,after in [
 ('class v9',1,500,14500),('jwsd-talk-reader-extras',3,300,1200),
 ('Notes d’étude',6,500,1300),("notes d’étude",6,500,1300),
 ('studyNotes',6,350,700),('studyNote',10,250,500),
 ('renderStudySupplements',4,300,900)
]:
 print('\nMARKER',token,'COUNT',s.count(token))
 for m in list(re.finditer(re.escape(token),s))[:n]:
  print(s[max(0,m.start()-before):m.end()+after])

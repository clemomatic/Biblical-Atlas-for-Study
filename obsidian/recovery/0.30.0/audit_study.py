from pathlib import Path
import zipfile,re,sys
s=zipfile.ZipFile(Path(sys.argv[1])).read('atlas-biblique/main.js').decode()
for token,n,before,after in [
 ('renderHome(){const e=this.scroller.createDiv',1,0,5000),
 ('renderStudySearch(',3,0,3500),
 ('renderWol(){',1,0,6000),
 ('renderRefs(){',1,0,6500),
 ('renderCollection(){',1,0,2500),
 ('this.openTalkStudio=',1,0,500),
 ('this.host.openAtlas()',2,100,150),
 ('class ln extends',1,0,1600)
]:
 print('\nMARKER',token,'COUNT',s.count(token))
 for m in list(re.finditer(re.escape(token),s))[:n]:
  print(s[max(0,m.start()-before):m.end()+after])

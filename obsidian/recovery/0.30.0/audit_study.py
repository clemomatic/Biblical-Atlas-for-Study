from pathlib import Path
import zipfile,re,sys
z=zipfile.ZipFile(Path(sys.argv[1]))
s=z.read('atlas-biblique/main.js').decode()
for token,n,before,after in [
 ('this.openStudyDesk=async',1,0,3500),('this.openDeskPanel=async',1,0,2400),('this.openTalkStudio=async',1,0,1300),
 ('biblelab-focus-nav',3,300,2100),('renderHome(){',5,0,2800),('searchFromDesk(',3,80,900),
 ('jwsd-insight',4,250,450),('jwsd-home',5,200,600),('jwsd-recent',4,200,600),('getDisplayText(){return"JW Study Desk',5,100,1400)]:
 print('\nMARKER',token,'COUNT',s.count(token))
 for m in list(re.finditer(re.escape(token),s))[:n]:
  print(s[max(0,m.start()-before):m.end()+after])

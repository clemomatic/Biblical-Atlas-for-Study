from pathlib import Path
import zipfile,re,sys
s=zipfile.ZipFile(Path(sys.argv[1])).read('atlas-biblique/main.js').decode()
for token,n,before,after in [
 ('"data-testid":"at-this-moment-panel"',1,4500,6500),
 ('onOpenAtThisMoment:',3,400,700),
 ('onSwitchTab:',3,350,400),
 ('snapshotForPeriod:',5,350,900),
 ('jwsd-atlas-event-actions',1,850,1700),
 ('Année centrale de la frise',1,800,2300),
 ('timelinePeriodToTemporalSpan',2,100,300)
]:
 print('\nMARKER',token,'COUNT',s.count(token))
 for m in list(re.finditer(re.escape(token),s))[:n]:
  print(s[max(0,m.start()-before):m.end()+after])

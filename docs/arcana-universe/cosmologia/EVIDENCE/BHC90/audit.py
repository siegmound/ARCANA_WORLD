from pathlib import Path
import zipfile,re,sys,hashlib
z=zipfile.ZipFile(sys.argv[1])
for f in sorted(z.namelist()):
 if '/CANON/' not in '/'+f or not f.endswith('.md'):continue
 data=z.read(f);lines=data.decode('utf-8-sig').splitlines()
 matches=[(i,s) for i,s in enumerate(lines,1) if re.search(r'w_\{?M\}?\s*\(|localiz\w* (?:profile|action|operator|potential|field)|confinement|localizzazione (?:materiale|della materia)|locali[sz]\w* near|brane tension|brane thickness|domain.wall|localizer|materia (?:ordinaria )?(?:è|resta) localizzata|localization coupling|material.locali[sz]',s,re.I)]
 if matches:
  print(Path(f).name.split('_')[0],len(matches),matches[0][1][:95])

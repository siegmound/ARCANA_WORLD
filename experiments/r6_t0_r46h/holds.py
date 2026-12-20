from inventory import *
def overview(tag):
 tree=read(W/'git_worktrees.json')
 rows=list(csv.DictReader((W/f'{tag}.csv').open()))
 totals=Counter();deep=Counter();counts=Counter()
 with gzip.open(W/f'{tag}_paths.csv.gz','rt') as f:
  for row in csv.DictReader(f):
   p=row['path'].split('/');b=int(row['blocks512'])*512
   if len(p)>=2 and p[0].startswith(('ARCANA_R6_T0','ARCANA_G47','ARCANA_R45C')):deep['/'.join(p[:min(len(p),3 if p[1]=='work' else 2)])]+=b
   for k in ('__pycache__','.pytest_cache','node_modules','pytest-restored','fair-stage','work','fair-fresh-restore','github-remote-fresh'):
    if k in p:
     totals[k]+=b
     if p[-1]==k:counts[k]+=1
 for r in rows:
  d=r['root']
  if str(BASE/d) in tree:r['disposition']='KEEP_REFERENCE' if not tree[str(BASE/d)]['dirty'] else 'REVIEW_UNKNOWN'
  if 'TOOLS' in d:r['disposition']='KEEP_REUSABLE'
  r['hold']=dict(KEEP_RUNTIME='live dependency, QA or local custody',KEEP_AUTHORITY='protected evidence, no unique deletion',KEEP_REFERENCE='registered git branch or dependency',KEEP_REUSABLE='shared toolchain',REVIEW_UNKNOWN='unresolved content or dependency')[r['disposition']]
 put(tag+'_disposition.json',rows)
 put(tag+'_counts.json',dict(allocated=totals,counts=counts,largest=deep.most_common(100)))
if __name__=='__main__':overview(sys.argv[1])

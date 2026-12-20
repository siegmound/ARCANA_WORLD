from inventory import *
def trees():
 entries={}
 for parent in (BASE/'ARCANA_WORLD',Path.cwd()):
  for block in git(parent,'worktree','list','--porcelain').split('\n\n'):
   lines=block.splitlines();p=Path(lines[0][9:]);head=lines[1][5:];assert p.is_relative_to(BASE)
   status=git(p,'--no-optional-locks','status','--porcelain','--ignored','--untracked-files=all')
   refs=git(p,'for-each-ref','--contains',head,'--format=%(refname)','refs/heads','refs/remotes','refs/tags').splitlines()
   db=git(p,'rev-parse','--path-format=absolute','--git-common-dir')
   alt=Path(db)/'objects/info/alternates'
   info=dict(head=head,refs=refs,registration=lines,gitdir=db,alternate=alt.read_text().strip() if alt.is_file() else None,dirty=len(status.splitlines()),sample=status.splitlines()[:8],submodules=(p/'.gitmodules').exists())
   entries[str(p)]=info
   print(p.name,info['dirty'],len(refs),info['submodules'],flush=True)
 put('git_worktrees.json',entries)
if __name__=='__main__':trees()

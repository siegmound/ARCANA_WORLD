"""FAIR-only records remain separate from the bounded public evidence."""
from restore import sha,verify
import os,json,shutil,subprocess
from pathlib import Path
W=Path(os.environ['W'])
D=W.parent
TAG='R6_T0_P1R45C_20261220_NEW01'
PUBLIC="""contract.json REPORT.md entropy_model_report.md summary.json metrics.json geometry.jsonl
field_inventory.csv qualified_fields.csv entropy.csv codec_benchmarks.csv column_coupon.csv
value_tier.csv migration.jsonl standalone.json numerical.json numerical-replay.json
successor-0.json successor-3.json successor-24.json successor-42.json schedule.json
horizon_budget.json horizons.png cleanup_receipt.json viewer.json dependencies.json pins.json
replay-pre.json replay-post.json validation.json""".split()
PRIVATE="""custody_inventory.csv custody_inventory.json allocated_before.csv allocated_before.json
post_cleanup.csv post_cleanup.json cleanup_plan.json reviewed.json release.jsonl temporary_plan.json
snapshot.json check_review.py isolate.py release.py wait-proof.sh resources.jsonl isolation.json
lfs.txt worktrees.txt schedule.zst models.npz events-pre.json events-post.json cleanup_table.md
msrs_v2 heldout41 numerical rejected-v1 rejected-v1.jsonl receipts.py ledger.py""".split()

def link(src,dst):
    if src.is_symlink():raise ValueError(src)
    if src.is_dir():
        dst.mkdir()
        for x in src.iterdir():link(x,dst/x.name)
    else:os.link(src,dst)
def seal(which):
    root=D/(which+'-stage')/TAG
    root.mkdir(parents=True)
    for name in PUBLIC:
        src=W/name
        if which=='github':shutil.copyfile(src,root/name)
        else:link(src,root/name)
    if which=='fair':
        for name in PRIVATE:
            if name=='resources.jsonl':shutil.copyfile(W/name,root/name)
            else:link(W/name,root/name)
        for log in W.glob('*.log'):link(log,root/log.name)
        shutil.copytree(Path(__file__).parent,root/'source',ignore=shutil.ignore_patterns('__pycache__'))
    files={str(p.relative_to(root)):sha(p) for p in sorted(root.rglob('*')) if p.is_file()}
    if which=='github':
        assert set(files)==set(PUBLIC)
        assert sum((root/k).stat().st_size for k in files)<30000000
        import re
        for k in files:
            if k.endswith('.png'):continue
            if re.search(rb'/home/|BEGIN [A-Z ]*PRIVATE KEY|github_pat_|gh[pousr]_[A-Za-z0-9]{20,}|AKIA[A-Z0-9]{16}|password\s*=|access_token\s*=|https?://[^/\s]+@', (root/k).read_bytes(),re.I):
                raise ValueError(k)
    manifest=root/'MANIFEST.json'
    manifest.write_text(json.dumps(dict(schema='ARCANA_R6_EVIDENCE_EXACT_SHA256_V1',files=files),indent=2)+'\n')
    h=sha(manifest)
    a=D/('r45c-'+which+'.tar.zst')
    if a.exists():raise FileExistsError(a)
    subprocess.run(['tar','--sort=name','--hard-dereference','--owner=0','--group=0','-I','zstd -T4 -3','-cf',str(a),'-C',str(root.parent),TAG],check=True)
    out=D/(which+'-restore')
    out.mkdir()
    subprocess.run(['tar','--zstd','-xf',str(a),'-C',str(out)],check=True)
    verify(out/TAG,h)
    receipt=dict(root=TAG,files=len(files),manifest_sha256=h,archive_sha256=sha(a),archive_bytes=a.stat().st_size,
                 bytes=sum((root/k).stat().st_size for k in files),exact_inventory_and_every_sha256=True)
    (D/(which+'-receipt.json')).write_text(json.dumps(receipt,indent=2))
    print(receipt)
if __name__=='__main__':
    seal('github')
    seal('fair')

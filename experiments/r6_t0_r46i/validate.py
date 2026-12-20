"""Verify maintained navigation against the Git tree, including sparse paths."""
import json
import posixpath
import re
import subprocess
from pathlib import Path


def git(*args):
    return subprocess.check_output(['git', *args]).decode()


def check():
    files = set(git('ls-files', '-z').split('\0'))
    nav = ['README.md', 'ARCANA_WORLD_CURRENT_STATE.md', 'ARCANA_WORLD_CURRENT_STATE_R46I.md',
           'VIEWER_DATA_INDEX.md', 'docs/arcana/ARCANA_BOOTSTRAP.md',
           'docs/arcana/ARCANA_CURRENT_STATE.md', 'experiments/r6_t0_r46i/RESTORE.md',
           'docs/arcana/R6_R46I_ORGANIZATION_INDEX_20261220.md']
    nav += ['PROJECT_LEDGER/'+k+'.md' for k in
            'CURRENT_STATE README PROCEDURE NEW_CHAT NEXT_ACTION ROADMAP OPEN_GATES LOG INDEX EVIDENCE_INDEX'.split()]
    count = 0
    historical = set()
    for page in nav:
        doc = Path(page).read_text()
        for link in re.findall(r'\]\(([^)]+)\)', doc):
            if link.startswith('https://github.com/siegmound/ARCANA_WORLD/blob/'):
                target = link.split('/blob/')[1]
                target = re.sub('^r6/g36r2-fair-repair-20261127/', '', target)
                if re.match('^[0-9a-f]{40}/', target):
                    historical.add(target[:40])
                    if not subprocess.run(['git','cat-file','-e',target[:40]], capture_output=True).returncode:
                        git('cat-file','-t',target[:40]+':'+target[41:])
                    target = target[41:]
            else:
                target = posixpath.normpath(posixpath.join(posixpath.dirname(page),link))
            if target not in files and not any(p.startswith(target+'/') for p in files):
                raise ValueError((page, target))
            count += 1
    state = json.loads(Path('CONTINUATION_STATE.json').read_bytes())
    if state['checkpoint_id'] != json.loads(Path('experiments/r6_t0_r46i/catalog.json').read_bytes())['checkpoints'][-1]['checkpoint']:
        raise ValueError('endpoint')
    for pin in historical:
        # A shallow clone may only be able to check the current paths.
        if subprocess.run(['git','cat-file','-e',pin],capture_output=True).returncode:
            print('Historical object not local',pin)
    print(json.dumps(dict(pages=len(nav), links=count, broken_targets=0, pins=sorted(historical))))


if __name__ == '__main__':
    check()

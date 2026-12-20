"""Portable, read-only metadata and Git content checks. No solver entry points."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

BASE = '1fdf8b86477d502318972ef73305e6ed611e17fa'
HERE = Path(__file__).parent
ANCHOR = '6e39b2aac2d82a3ef71c751c9f133d4354fde9b1:R5_17_B7_A3F2_P7Q_HRAB_BUILD_HIGH_RESOLUTION_ANCHORBRIDGE.py'


def git(*args):
    return subprocess.check_output(['git', *args])


def require(condition, label):
    if not condition:
        raise ValueError(label)


def run():
    require(len(git('ls-tree', '-rz', BASE).split(b'\0')) == 51142, 'baseline')
    require(git('rev-parse', ANCHOR).strip() == b'3433a1c60c297370f75af5f19d4a8f5d471b4655', 'AnchorBridge')
    for path, digest in json.loads((HERE/'source_lock.json').read_bytes()).items():
        b = git('show', BASE + ':' + path)
        require(hashlib.sha256(b).hexdigest() == digest and b == git('show','HEAD:' + path), path)
        if path.endswith('.feg'):
            lines = b.splitlines()
            require(int(lines[1].split()[0]) == 64442 and int(lines[64444]) == 128880, 'FEG')
    print('BASELINE_AND_SOURCE_VERIFIED', flush=True)
    with tempfile.TemporaryDirectory() as tmp:
        db = Path(tmp)/'index'
        cmd = [sys.executable,'scripts/arcana_index.py','--db',db]
        subprocess.run(cmd+['build'],check=True)
        subprocess.run(cmd+['verify'],check=True)
        output = subprocess.check_output(cmd+['export','--public'])
        require(hashlib.sha256(output).hexdigest() == 'e4ec2bb1069e6d2cc537cc0cac02a45780332d3aa519b18e8538618f009b2cca', 'historical export')
        print('INDEX_VERIFIED')


def verify_viewer():
    base = 'visualization/exports/VIEW1B_T0_V1/'
    manifest = json.loads(git('show',BASE+':'+base+'manifest.json'))
    require(len(manifest['arrays'])==30,'viewer array count')
    for item in manifest['arrays']:
        f = item['file']
        raw = git('show',BASE+':'+base+f['path'])
        require(len(raw)==f['bytes'] and hashlib.sha256(raw).hexdigest()==f['sha256'],f['path'])
    print('VIEWER_T0_DEMO_30_PASS')


if __name__ == '__main__':
    run()
    verify_viewer()

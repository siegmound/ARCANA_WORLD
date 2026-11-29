from pathlib import Path
import json, sys, hashlib
CODE = Path(__file__).resolve().parent
CON = json.loads((CODE/'contract.json').read_text())
ROOT = Path(CON['root'])
EV = ROOT.parent
sys.path.insert(0,str(CODE.parent/'p1r2_g48_history_v1'))
from common import sha, plain, bounded

def parent(key):
    name, = [x for x in CON['parents'] if key in x]
    root = EV/name
    assert sha(root/'MANIFEST.json') == CON['parents'][name]
    return root

def report(name, payload):
    assert not (ROOT/'MANIFEST.json').exists()
    with (ROOT/name).open('x') as f:
        json.dump(payload,f,indent=2,default=plain,allow_nan=False)

"""Cross-check the current metadata with original R44, without loading state arrays."""
import hashlib
import json
import sys
from pathlib import Path


def checked(path, expected=None):
    raw = path.read_bytes()
    if expected and hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError(path.name)
    return json.loads(raw)


def verify(root, work):
    pin = checked(work / 'freeze.json')
    old = checked(root / 'catalog.json', pin['catalog'])
    enriched = checked(work / 'catalog.json', checked(work / 'segment.json')['catalog'])
    public = checked(Path(__file__).with_name('catalog.json'))['checkpoints']
    result = checked(root / 'guard-transfer/result.json', pin['schedule'])
    archive = root / 'guard-transfer/archive'
    if len(old) != 149 or len(result['checkpoints']) != 44:
        raise ValueError('inventory')
    for row, hch, display in zip(old, enriched, public, strict=True):
        if any(hch[k] != v for k, v in row.items()):
            raise ValueError('historical drift')
        if any(display[k] != v for k, v in hch.items() if k != 'original_payloads'):
            raise ValueError('display drift')
    manifests = 0
    for cp, observed in zip(old[105:], result['checkpoints'], strict=True):
        key = cp['checkpoint']
        if (key, cp['parent_checkpoint'], cp['clock_s'], cp['causal_manifests']) != (
                observed['checkpoint'], observed['parent'], observed['clock_s'], observed['manifests']):
            raise ValueError(key)
        checked(archive / 'committed' / (key + '.json'), cp['common_commit_sha256'])
        for digest in observed['manifests'].values():
            checked(archive / 'causal/manifests' / (digest + '.json'), digest)
            manifests += 1
    if manifests != 132 or result['final_checkpoint'] != pin['checkpoint']:
        raise ValueError('R44 endpoint')
    print(json.dumps(dict(catalog=len(old), common=44, manifests=manifests,
                          final=pin['checkpoint'], clock_s=result['clock_s'])))


if __name__ == '__main__':
    verify(*map(Path, sys.argv[1:]))

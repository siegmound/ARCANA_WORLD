"""Read-only verification of the sixteen R40–R46-H delivery containers."""
import hashlib
import json
from pathlib import Path

for name in '40 40_continuation 41 42 43s 44 45c 46h'.split():
    receipt = Path('experiments/r6_t0_r' + name) / 'receipt.json'
    for role, pin in json.loads(receipt.read_bytes())['archives'].items():
        filename = 'r' + name.replace('_', '-') + '-' + role + '.tar.zst'
        paths = list(Path('..').glob('ARCANA_*/' + filename))
        if len(paths) != 1 or paths[0].is_symlink():
            raise ValueError(filename)
        with paths[0].open('rb') as stream:
            digest = hashlib.file_digest(stream, 'sha256').hexdigest()
        if digest != pin['archive_sha256'] or paths[0].stat().st_size != pin['archive_bytes']:
            raise ValueError(filename)
        print(digest, filename, flush=True)

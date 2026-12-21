"""Verifica il contenuto originale v0.3.74–99. --estrai ricostruisce i dati."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parent

def check(ok, path):
    if not ok:
        raise ValueError(f'Contenuto inatteso o alterato: {path}')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--estrai', action='store_true')
    args = parser.parse_args()
    expected = json.loads((ROOT / 'origini.json').read_text(encoding='utf8'))['files']
    packed = {}
    for archive in sorted((ROOT / 'dati').glob('*.zip')):
        version = archive.stem.split('-')[0]
        with zipfile.ZipFile(archive) as z:
            for name in z.namelist():
                check(name.startswith(f'EVIDENCE/{version}/') and
                      name in expected and name not in packed, name)
                check(hashlib.sha256(z.read(name)).hexdigest() == expected[name], name)
                packed[name] = archive
    pending = []
    for name, digest in expected.items():
        dest = ROOT / name
        check(not dest.is_symlink() and dest.resolve().is_relative_to(ROOT), name)
        if dest.exists() or name not in packed:
            check(dest.is_file() and hashlib.sha256(dest.read_bytes()).hexdigest() == digest, name)
        else:
            pending.append(name)
    if args.estrai:
        for name in pending:
            with zipfile.ZipFile(packed[name]) as z:
                data = z.read(name)
            check(hashlib.sha256(data).hexdigest() == expected[name], name)
            with (ROOT / name).open('xb') as f:
                f.write(data)
    print(f'OK · {len(expected)} file verificati, {len(packed)} in archivio, '
          f'{len(pending) if args.estrai else 0} estratti')

if __name__ == '__main__':
    main()

"""Offline acceptance checks, using a distinct scratch DB and committed Git data."""
import json
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
import arcana_index as idx


def run(db, *args, fail=False):
    p = subprocess.run([sys.executable, idx.__file__, '--db', db, *args],
                       capture_output=True, cwd=ROOT, text=True)
    assert (p.returncode != 0) == fail, p.stderr
    return p.stdout


@pytest.fixture(scope='module')
def database(tmp_path_factory):
    db = tmp_path_factory.mktemp('arcana') / 'test'
    run(db, 'build')
    return db


def test_rebuild(database):
    first = idx.digest(database)
    assert run(database, 'update').strip() == 'UNCHANGED'
    run(database, 'build')
    assert first == idx.digest(database)
    stats = json.loads(run(database, 'verify'))['counts']
    assert stats['tracked'] == len(idx.git('ls-files', '-z').split(b'\0'))-1


def test_queries(database):
    row = run(database, 'checkpoint', idx.FINAL)
    assert row == run(database, 'checkpoint', '1047434469304.6006')
    assert row == run(database, 'checkpoint', '0x1.e7bfeb3f71338p+39')
    assert len(run(database, 'search', '', '--phase', 'R44', '--field', 'stress',
                   '--fidelity', 'RAW_EXACT').splitlines()) == 44
    assert len(run(database, 'search', '', '--status', 'ELIGIBILITY', '--domain', 'SOURCE').splitlines()) == 163
    assert 'pivot/' in run(database, 'dependencies', idx.FINAL)
    assert 'RESTORE.md' in run(database, 'restore-plan', idx.FINAL)
    assert 'R34/work' in run(database, 'holds')
    assert len(run(database, 'search', 'receipt.json').splitlines()) > 8
    for q in ['P03/P09', 'AnchorBridge', 'irreversible']:
        assert q in run(database, 'search', q)
    run(database, 'artifact', 'absent-id', fail=True)
    run(database, 'checkpoint', '1047434469304.6', fail=True)
    run(database, 'search', 'AnchorBridge', '--phase', 'R3', fail=True)
    sha = '1e0809e0e2e1023dab9d55342a6b9e7cc961fa65c6e33571a08abcb638dee704'
    assert 'R46-H/FAIR' in run(database, 'artifact', sha)


def test_redaction_and_fallback(database, tmp_path):
    other = tmp_path / 'fallback'
    run(other, 'build', '--no-fts')
    raw = run(database, 'export', '--public')
    assert raw == run(other, 'export', '--public')
    assert 'AnchorBridge' in run(other, 'search', 'AnchorBridge')
    for word in ['/home/', '/tmp/', 'PRIVATE KEY', 'ghp_', 'github_pat_', 'password=', 'file://']:
        assert word not in raw
    assert all(json.loads(r)['table'] in ('search_docs', 'edges') for r in raw.splitlines())


def test_graph_fail_closed(database):
    with sqlite3.connect(database) as db:
        for target in ['unknown', idx.FINAL]:
            db.execute("INSERT INTO edges VALUES (?,?,'uses','README.md','TEST')", (idx.FINAL,target))
            with pytest.raises(ValueError):
                idx.validate(db)
            db.rollback()


def test_reconcile(tmp_path, monkeypatch):
    # Simulate successive committed trees without mutating a real checkout.
    original = idx.git
    path = ['a.txt']
    def git(*args):
        data = original(*args)
        if args[0] == 'ls-tree' and path:
            data += b'100644 blob ' + b'0'*40 + b' 2\t' + path[0].encode() + b'\0'
        if args[0] == 'rev-parse':
            return (data.strip() + str(path).encode())
        return data
    monkeypatch.setattr(idx, 'git', git)
    def snapshot(*args):
        if args[0] == 'show':
            return original('show', 'HEAD:' + args[1].split(':',1)[1])
        if args[0] == 'ls-tree':
            return git('ls-tree','-rlz','HEAD')
        return git(*args)
    monkeypatch.setattr(idx, 'git', snapshot)
    for paths in (['a.txt'],['b.txt'],[]):
        path[:] = paths
        db = tmp_path / 'delta'
        monkeypatch.setattr(sys, 'argv', ['index','--db',str(db),'update'])
        idx.main()
        with sqlite3.connect(db) as con:
            assert [v for v, in con.execute("SELECT path FROM tracked WHERE path IN ('a.txt','b.txt')")] == paths

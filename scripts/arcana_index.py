"""ARCANA read-only historical queries. Build/update snapshot committed HEAD."""
import argparse
import csv
import fcntl
import gzip
import hashlib
import json
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
I = 'experiments/r6_t0_r46i'
PIN = '431f865c880a79ee2ecf6b4ed8aab7f7cae86ae26fefb618ebfe6be7969af324'
FINAL = 'r6checkpoint_ad7337d039d61a10f3bf31901e5e0a091521454648da8a0d9a12d8d76eea80be'
TABLES = 'campaigns artifacts checkpoints events decisions gates tests tools documents cleanup_receipts holds'.split()
UNKNOWN = 'UNKNOWN'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, env=dict(
        os.environ, GIT_NO_LAZY_FETCH='1', GIT_ALLOW_PROTOCOL='file'))


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def encode(record):
    return json.dumps(record, sort_keys=True, ensure_ascii=False)


def records(db, head):
    def read(path):
        data = git('show', head + ':' + path)
        if path == I + '/catalog.json':
            require(hashlib.sha256(data).hexdigest() == PIN, 'catalog digest')
        return json.loads(data)

    def add(kind, key, phase, domain, status, locator, fidelity='REFERENCE',
            availability='NOT_CHECKED', **detail):
        db.execute('INSERT INTO search_docs VALUES (?,?,?,?,?,?,?,?,?)',
                   (key, kind, phase, domain, status, locator, fidelity, availability, encode(detail)))

    def edge(src, dst, kind, ref):
        db.execute('INSERT INTO edges VALUES (?,?,?,?,?)', (src, dst, kind, ref, 'DOCUMENTED'))

    phases = ['R40', 'R40-continuation', 'R41', 'R42', 'R43-S', 'R44', 'R45-C', 'R46-H']
    paths = ['experiments/r6_t0_r' + n for n in
             '40 40_continuation 41 42 43s 44 45c 46h'.split()]
    receipts = [read(p + '/receipt.json') for p in paths]
    closures = [receipts[1]['original_closure_commit']] + [
        r['parent_closure_commit'] for r in receipts[2:6]] + [
        receipts[6]['baseline'], receipts[7]['parent'], '277ea4fc0f919f2313a84ab12a77eb5f29dafe7d']
    catalog = read(I + '/catalog.json')
    for i, (phase, path, r) in enumerate(zip(phases, paths, receipts)):
        restore = path + ('/README.md' if phase == 'R45-C' else '/RESTORE.md')
        src = path + '/receipt.json'
        clocks = [c['clock_s'] for c in catalog['checkpoints']
                  if c['stage'] == phase.replace('-continuation', '') and i != 0]
        add('campaigns', phase, phase, 'R6', str(r.get('status', 'HISTORICAL')), src,
            lineage='experimental', parent=phases[i-1] if i else r['baseline'],
            campaign_date=r['campaign'].split('_')[-2],
            execution='NOT_AUTHORIZED', science=r.get('scientific_commit',
            'ed640442dd16f03a19cdafbcc11a413f378b1496'), closure=closures[i],
            evidence=r['evidence_commit'], restore=restore, gates=r.get('gates', UNKNOWN),
            last_new_clock=max(clocks, default=None))
        if i:
            edge(phase, phases[i-1], 'parent', src)
        for role, a in r['archives'].items():
            key = phase + '/' + role.upper()
            add('artifacts', key, phase, 'custody', 'RECEIPT', src,
                'DERIVED' if role == 'github' else 'ARCHIVE',
                filename=path.split('/')[-1][6:].replace('_','-') + '-' + role + '.tar.zst',
                role=role, visibility='private' if role == 'fair' else 'public',
                restore=restore, hash_status='RECEIPT', **{k: a.get(k, UNKNOWN) for k in
                ('archive_sha256', 'manifest_sha256', 'archive_bytes', 'files', 'root')})
            edge(key, phase, 'produced_by', src)
    for k, v in receipts[-1]['gates'].items():
        add('gates', 'R46-H/' + k, 'R46-H', 'history', v, src)
    for k, v in receipts[-1]['tests'].items():
        add('tests', 'QA/' + k, 'R46-H', 'verification', 'RECORDED', src, result=v)
    for path, in db.execute("SELECT path FROM tracked WHERE path LIKE 'docs/arcana/R6%R4%202612%.md' ORDER BY path"):
        match = re.search(r'_R(40_CONTINUATION|4[0-6][SCHI]?)_', path)
        if match:
            tag = match[1]
            phase = {'40_CONTINUATION':'R40-continuation','43S':'R43-S','45C':'R45-C',
                     '46H':'R46-H','46I':'R46-I'}.get(tag,'R'+tag)
            add('documents', path, phase, 'report', 'REFERENCE', path)
            if phase in phases:
                edge(path,phase,'documents',path)
    for phase, path in [('R3', 'outputs/v0_6D1_R3_26/R3_26_H3_CANONICAL_BRIDGE_AUTHORITY.json'),
                        ('R4', 'contracts/R4_34_GEONOMICS_RUNTIME_SELECTOR_AUTHORITY_FREEZE_NATIVE_PARAMETER_MATERIALIZATION_PREFLIGHT_CONTRACT.json'),
                        ('R5', 'R5_7_FINAL_BLOCK_SEAL_AUTHORITY.json')]:
        add('documents', phase, phase, 'authority', 'LINEAGE_ONLY', path)
    for k in ('D-024', 'D-025', 'D-R46I'):
        add('decisions', k, 'R6', 'governance', 'SCOPED', 'PROJECT_LEDGER/DECISIONS.md')
    for k in ('writer', 'controller', 'P03/P09', 'irreversible', 'forcing', 'replica', 'solver'):
        add('gates', k, 'R47-P', 'production', 'OPEN', 'PROJECT_LEDGER/OPEN_GATES.md')
    add('documents', 'AnchorBridge', 'R5', 'design', 'REFERENCE_ONLY', 'PROJECT_LEDGER/INDEX.md')
    add('tools', 'index', 'R46-I', 'history', 'READ_ONLY', 'scripts/arcana_index.py')
    add('tools', 'viewer', 'R46-I', 'history', 'DERIVED', 'VIEWER_DATA_INDEX.md')
    add('cleanup_receipts', 'R46-I', 'R46-I', 'custody', 'PARTIAL', I + '/RESTORE.md')
    add('holds', 'R34/work/regression/job.json', 'R34', 'tests', 'KEEP_RUNTIME',
        I + '/regression.txt', sha256='ffb0f694948c354733f797b8c73e54518e99a4f136dd1e51dcdc23fd2a134363')
    edge('R40-continuation', 'R34/work/regression/job.json', 'uses', I + '/RESTORE.md')
    for key in ('shared Git and LFS', 'unclassified caches', 'dirty worktrees', 'raw custody'):
        add('holds', key, 'R46-I', 'custody', 'HOLD', I + '/RESTORE.md')
    src = I + '/catalog.json'
    for cp in catalog['checkpoints']:
        key, phase = cp['checkpoint'], cp['stage']
        add('checkpoints', key, phase, 'mechanics', 'ACCEPTED', src, cp['fidelity'],
            state=cp, schedule=catalog['schedule'] if phase == 'R44' else UNKNOWN)
        if cp['parent_checkpoint']:
            edge(key, cp['parent_checkpoint'], 'parent', src)
        raw = 'R40-continuation' if phase == 'R40' else phase
        edge(key, raw + '/FAIR', 'restore_requires', src)
        if 'pivot' in cp:
            if key == cp['pivot']:
                add('artifacts', 'pivot/' + key, 'R46-H', 'history', 'PIVOT', src,
                    'SAME_ABI_NUMERIC', abi=cp['abi'], oracle=catalog['oracle'])
                edge('pivot/' + key, 'R46-H/FAIR', 'restore_requires', src)
            edge(key, 'pivot/' + cp['pivot'], 'numeric_query', src)
    edge('viewer', catalog['checkpoints'][104]['checkpoint'], 'viewer_reads', 'VIEWER_DATA_INDEX.md')
    for kind in ('events', 'rejected', 'accepted'):
        for i, event in enumerate(catalog[kind]):
            key = f'R44/{kind}/{i:03}'
            add('events', key, 'R44', 'SOURCE' if kind == 'events' else 'mechanics',
                'ELIGIBILITY' if kind == 'events' else kind.upper(), src,
                schedule=catalog['schedule'], **event)
            for field in ('checkpoint', 'preceding_checkpoint'):
                if field in event:
                    edge(key, event[field], field, src)
            edge(key, 'R44/FAIR', 'uses', src)


def validate(db):
    require(db.execute('PRAGMA integrity_check').fetchone()[0] == 'ok', 'sqlite')
    require(db.execute('PRAGMA user_version').fetchone()[0] == 1, 'schema')
    keys = set(k for k, in db.execute('SELECT id FROM search_docs'))
    graph = {k: [] for k in keys}
    for a, b in db.execute('SELECT src,dst FROM edges'):
        require(a in keys and b in keys, 'dangling edge')
        graph[a].append(b)
    done = set()

    def visit(k, path):
        require(k not in path, 'cycle')
        if k not in done:
            for dep in graph[k]:
                visit(dep, path | {k})
            done.add(k)

    for k in graph:
        visit(k, set())
    files = set(k for k, in db.execute('SELECT path FROM tracked'))
    for ref, in db.execute('SELECT DISTINCT evidence FROM edges'):
        require(ref in files, 'missing edge evidence')
    for path, data in db.execute('SELECT locator,detail FROM search_docs'):
        require(path in files and json.loads(data).get('restore', path) in files, path)
    states = sorted((json.loads(v)['state'] for v, in db.execute('SELECT detail FROM checkpoints')),
                    key=lambda x: x['clock_s'])
    require(len(states) == 149 and states[-1]['checkpoint'] == FINAL and
            states[-1]['clock_s'] == 1047434469304.6006, 'endpoint')
    parents = set(map(tuple, db.execute("SELECT src,dst FROM edges WHERE kind='parent'")))
    prev, clock = None, -1
    for cp in states:
        require((cp['checkpoint'], cp['parent_checkpoint']) in parents or prev is None, 'parent graph')
        require(cp['parent_checkpoint'] == prev and cp['clock_s'] > clock and
                float.fromhex(cp['clock_hex']) == cp['clock_s'], 'lineage')
        modes = {'nominal', 'lower_viscosity', 'upper_viscosity'}
        require(set(cp['modes']) == modes and set(cp.get('fields', modes)) == modes, 'branches')
        prev, clock = cp['checkpoint'], cp['clock_s']
    require(dict(db.execute('SELECT status,count(*) FROM events GROUP BY status')) ==
            dict(ACCEPTED=44, REJECTED=8, ELIGIBILITY=163), 'events')
    require(db.execute("SELECT count(*) FROM artifacts WHERE status='PIVOT'").fetchone()[0] == 9, 'pivots')


def reconcile(db, meta):
    # Compare object identities without reading scientific blobs.
    previous = dict(db.execute('SELECT path,oid FROM tracked'))
    for item in git('ls-tree', '-rlz', meta['head']).split(b'\0')[:-1]:
        info, path = item.decode().split('\t', 1)
        mode, _, oid, size = info.split()
        if previous.pop(path, None) == oid:
            continue
        group = path.split('/')[0]
        category = {'src':'runtime', 'scripts':'tools', 'docs':'documents',
                    'tests':'tests', 'experiments':'historical', 'contracts':'authority',
                    'PROJECT_LEDGER':'ledger'}.get(group, 'reference')
        db.execute('INSERT OR REPLACE INTO tracked VALUES (?,?,?,?)',
                   (path, oid, None if size == '-' else int(size), category))
    db.executemany('DELETE FROM tracked WHERE path=?', [(k,) for k in previous])


def snapshot(db, meta, inventory, no_fts):
    db.executescript("""
    PRAGMA user_version=1;
    CREATE TABLE meta(snapshot);
    CREATE TABLE tracked(path TEXT PRIMARY KEY,oid,logical_size,category);
    CREATE TABLE search_docs(id TEXT PRIMARY KEY,kind,phase,domain,status,locator,fidelity,availability,detail);
    CREATE TABLE edges(src,dst,kind,evidence,admission,PRIMARY KEY(src,dst,kind));
    CREATE TABLE locations(path,device INTEGER,inode INTEGER,logical_size INTEGER,
        allocated_size INTEGER,mtime_ns INTEGER,artifact_id TEXT,hash_status DEFAULT 'NOT_CHECKED');
    """)
    db.execute('INSERT INTO meta VALUES (?)', (encode(meta),))
    for table in TABLES:
        db.execute(f"CREATE VIEW {table} AS SELECT * FROM search_docs WHERE kind='{table}'")
    reconcile(db, meta)
    records(db, meta['head'])
    if inventory:
        names = {json.loads(v)['filename']: k for k,v in db.execute(
            "SELECT id,detail FROM artifacts WHERE status='RECEIPT'")}
        with gzip.open(inventory, 'rt') as stream:
            for r in csv.DictReader(stream):
                path = Path(r['path'])
                require(not path.is_absolute() and '..' not in path.parts, 'unsafe inventory')
                if meta['scope'] == 'campaign' and not path.parts[0].startswith((
                        'ARCANA_R6_T0_R40_', 'ARCANA_R6_T0_R41_', 'ARCANA_R6_T0_R42_',
                        'ARCANA_R6_T0_R43S_', 'ARCANA_R6_T0_R44_', 'ARCANA_Viewer_R4',
                        'ARCANA_WORLD_R46H_DEV', 'ARCANA_WORLD_R44_DEV', 'ARCANA_R45C',
                        'ARCANA_R46H', 'ARCANA_R46I')):
                    continue
                db.execute("INSERT INTO locations VALUES (?,?,?,?,?,?,?,'NOT_CHECKED')",
                           (str(path), r['dev'], r['ino'], r['bytes'], int(r['blocks512'])*512, r['mtime_ns'], names.get(path.name) if len(path.parts)==2 else None))
        db.execute('CREATE INDEX by_artifact ON locations(artifact_id) WHERE artifact_id IS NOT NULL')
    db.execute("""CREATE VIEW archive_locations AS
        SELECT id, path, device, inode, logical_size, allocated_size, hash_status,
        CASE WHEN path IS NULL THEN 'NOT_CHECKED' ELSE 'INVENTORIED' END AS presence
        FROM artifacts LEFT JOIN locations ON
        artifact_id=id WHERE status='RECEIPT'""")
    if not no_fts and db.execute("SELECT sqlite_compileoption_used('ENABLE_FTS5')").fetchone()[0]:
        db.execute('CREATE VIRTUAL TABLE keywords USING fts5(title)')
        db.execute("INSERT INTO keywords(rowid,title) SELECT rowid,id||' '||phase||' '||domain||' '||status FROM search_docs")
    validate(db)


def update(old, db, meta):
    """Reuse the immutable inventory and change only added, changed or absent paths."""
    old.backup(db)
    db.execute('UPDATE meta SET snapshot=?', (encode(meta),))
    reconcile(db, meta)
    db.execute('DELETE FROM edges')
    db.execute('DELETE FROM search_docs')
    records(db, meta['head'])
    if db.execute("SELECT 1 FROM sqlite_master WHERE name='keywords'").fetchone():
        db.execute('DELETE FROM keywords')
        db.execute("INSERT INTO keywords(rowid,title) SELECT rowid,id||' '||phase||' '||domain||' '||status FROM search_docs")
    validate(db)


def build(args):
    db = args.db
    inventory = args.inventory
    meta = dict(head=git('rev-parse', 'HEAD').decode().strip(), scope=args.scope,
                inventory=digest(inventory) if inventory else None, schema=1, no_fts=args.no_fts)
    with Path(str(db) + '.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        reuse = False
        if db.exists():
            old = sqlite3.connect(db.resolve().as_uri() + '?mode=ro', uri=True)
            before = json.loads(old.execute('SELECT snapshot FROM meta').fetchone()[0])
            require(not before['inventory'] or inventory, 'supply private inventory')
            if args.command == 'update' and before == meta:
                validate(old)
                print('UNCHANGED')
                return
            reuse = args.command == 'update' and dict(before, head=meta['head']) == meta
            if reuse:
                validate(old)
            else:
                old.close()
        with tempfile.NamedTemporaryFile(dir=db.parent, delete=False) as out:
            path = Path(out.name)
        try:
            conn = sqlite3.connect(path)
            with conn:
                if reuse:
                    update(old, conn, meta)
                    old.close()
                else:
                    snapshot(conn, meta, inventory, args.no_fts)
            conn.close()
            os.replace(path, db)
        finally:
            path.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--db', type=Path, default=Path('arcana.sqlite'))
    parser.add_argument('command', choices='build update verify stats search checkpoint artifact dependencies restore-plan holds export'.split())
    parser.add_argument('query', nargs='?', default='')
    parser.add_argument('--inventory', type=Path)
    parser.add_argument('--scope', choices=['tree', 'campaign'], default='campaign')
    parser.add_argument('--no-fts', action='store_true')
    for key in ('phase', 'domain', 'status', 'fidelity', 'availability', 'field', 'kind'):
        parser.add_argument('--' + key)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--private', action='store_true')
    group.add_argument('--public', action='store_true')
    parser.add_argument('--csv', action='store_true')
    args = parser.parse_args()
    cmd, q = args.command, args.query
    if cmd in ('build', 'update'):
        build(args)
        return
    db = sqlite3.connect(args.db.resolve().as_uri() + '?mode=ro', uri=True)
    db.row_factory = sqlite3.Row
    meta = json.loads(db.execute('SELECT snapshot FROM meta').fetchone()[0])
    if cmd in ('verify', 'stats'):
        if cmd == 'verify':
            validate(db)
            require(meta['head'] == git('rev-parse', 'HEAD').decode().strip(), 'stale HEAD')
            expected = sqlite3.connect(':memory:')
            with expected:
                snapshot(expected, meta, None, True)
            for table in ('tracked', 'search_docs', 'edges'):
                sql = f'SELECT * FROM {table} ORDER BY 1,2,3'
                require([tuple(x) for x in db.execute(sql)] == expected.execute(sql).fetchall(), table)
            if args.inventory:
                require(digest(args.inventory) == meta['inventory'], 'inventory')
                with gzip.open(args.inventory, 'rt') as stream:
                    if meta['scope'] == 'tree':
                        rows = iter(db.execute('SELECT path,device,inode,logical_size,allocated_size,mtime_ns FROM locations ORDER BY rowid'))
                        for r in csv.DictReader(stream):
                            require(tuple(next(rows)) == (r['path'], int(r['dev']), int(r['ino']),
                                    int(r['bytes']), int(r['blocks512'])*512, int(r['mtime_ns'])), 'locator')
                        require(next(rows, None) is None, 'extra path')
        print(encode(dict(meta=meta, counts={t: db.execute(f'SELECT count(*) FROM {t}').fetchone()[0]
                     for t in TABLES + ['tracked', 'locations', 'edges']})))
        return
    if cmd == 'export':
        require(args.public or args.private, 'choose visibility')
        writer = csv.writer(sys.stdout) if args.csv else None
        if writer:
            writer.writerow(['table', 'json'])
        for t in ['search_docs', 'edges'] + (['tracked', 'locations'] if args.private else []):
            order = 'path' if t == 'tracked' else 'rowid'
            for row in db.execute(f'SELECT * FROM {t} ORDER BY {order}'):
                data = dict(row)
                if 'detail' in data:
                    data['detail'] = json.loads(data['detail'])
                if writer:
                    writer.writerow([t, encode(data)])
                else:
                    print(encode(dict(table=t, **data)))
        return
    if cmd in ('dependencies', 'restore-plan'):
        require(db.execute('SELECT 1 FROM search_docs WHERE id=?', (q,)).fetchone(), 'missing ID')
        if cmd == 'dependencies':
            rows = db.execute('SELECT * FROM edges WHERE src=? OR dst=? ORDER BY src,dst', (q,q))
        else:
            rows = db.execute("""WITH RECURSIVE deps(id) AS
                (SELECT ? UNION SELECT dst FROM edges JOIN deps ON src=deps.id
                WHERE kind!='parent' OR src LIKE 'r6checkpoint_%')
                SELECT DISTINCT locator,json_extract(detail,'$.restore') AS instructions
                FROM search_docs JOIN deps USING(id) ORDER BY locator""", (q,))
        for row in rows:
            print(encode(dict(row)))
        return
    sql, params = ['1'], []
    if cmd == 'checkpoint':
        sql.append("kind='checkpoints' AND (id=? OR json_extract(detail,'$.state.time_key')=? OR json_extract(detail,'$.state.clock_hex')=?)")
        params.extend([q]*3)
    if cmd == 'artifact' and args.private:
        for location in db.execute('SELECT * FROM archive_locations WHERE id=?',(q,)):
            print(encode(dict(location)))
    if cmd == 'holds':
        sql.append("kind='holds'")
    if cmd == 'artifact' or re.fullmatch('[a-f0-9]{40}|[a-f0-9]{64}|r6checkpoint_[a-f0-9]{64}', q):
        require(bool(q), 'empty lookup')
        sql.append('(id=? OR instr(detail,?)>0)')
        params.extend([q, encode(q)])
    elif cmd == 'search':
        clause = "instr(lower(id||' '||locator||' '||domain||' '||phase||' '||status||' '||detail),lower(?))"
        params.append(q)
        if q.isalnum() and db.execute("SELECT 1 FROM sqlite_master WHERE name='keywords'").fetchone():
            clause += ' OR rowid IN (SELECT rowid FROM keywords WHERE keywords MATCH ?)'
            params.append('"' + q + '"')
        sql.append('(' + clause + ')')
    for key in ('phase', 'domain', 'status', 'fidelity', 'availability', 'kind'):
        if getattr(args, key):
            sql.append(key + '=?')
            params.append(getattr(args, key))
    if args.field:
        sql.append("EXISTS (SELECT 1 FROM json_tree(detail,'$.state.fields') WHERE key=?)")
        params.append(args.field)
    rows = db.execute('SELECT * FROM search_docs WHERE ' + ' AND '.join(sql) +
                      ' ORDER BY id=? DESC,kind,id', params+[q])
    count = 0
    for row in rows:
        print(encode(dict(dict(row), detail=json.loads(row['detail']))))
        count += 1
    if cmd == 'search' and q and not any((args.phase,args.status,args.domain,args.field,args.fidelity,args.availability,args.kind)):
        for row in db.execute("SELECT * FROM tracked WHERE instr(lower(path),lower(?)) OR oid=? ORDER BY path", (q,q)):
            print(encode(dict(row)))
            count += 1
        if args.private:
            for row in db.execute("SELECT * FROM locations WHERE instr(path,?) ORDER BY path", (q,)):
                print(encode(dict(row)))
                count += 1
    if not count:
        sys.exit('NOT_FOUND')


if __name__ == '__main__':
    main()


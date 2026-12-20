"""Regenerate the metadata subset from authenticated custody, never run a solver."""
import hashlib
import json
import sys
from pathlib import Path


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def extract(work, result):
    def read(name):
        return json.loads((work / name).read_bytes())

    freeze = read('freeze.json')
    if sha(result) != freeze['schedule'] or sha(work / 'catalog.json') != read('segment.json')['catalog']:
        raise ValueError('schedule or HCH catalog')
    for key, name in [('oracle', 'oracle.jsonl')]:
        if sha(work / name) != freeze[key]:
            raise ValueError(name)
    checkpoints = read('catalog.json')
    pivots = read('pivots.json')['indices']
    oracle = {}
    for line in (work / 'oracle.jsonl').read_text().splitlines():
        row = json.loads(line)
        oracle.setdefault(row['i'], {})[row['mode']] = row['fields']
    history = json.loads(result.read_bytes())
    if history['final_checkpoint'] != checkpoints[-1]['checkpoint']:
        raise ValueError('history')
    for i, cp in enumerate(checkpoints):
        for ref in cp.get('original_payloads', {}).values():
            ref.pop('file', None)
            ref.pop('save_s', None)
        if cp['stage'] == 'R44':
            j = i - 105
            cp['fields'] = oracle[j]
            cp['pivot'] = checkpoints[105 + max(k for k in pivots if k <= j)]['checkpoint']
    events = {}
    for key, fields in [('events', None), ('rejected', 'clock_s dt_s reasons'),
                        ('accepted', 'clock_s dt_s checkpoint forcing_segment_start_s forcing_segment_end_s')]:
        events[key] = [row if fields is None else {k: row[k] for k in fields.split()}
                       for row in history[key]]
    return dict(checkpoints=checkpoints, schedule=freeze['schedule'], result=sha(result),
                catalog=read('segment.json')['catalog'], oracle=freeze['oracle'], **events)


if __name__ == '__main__':
    print(json.dumps(extract(*map(Path, sys.argv[1:])), sort_keys=True, indent=1))

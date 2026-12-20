"""Read-only validation of the optional three-mode R44 extract, from its root."""
import hashlib
import json
from pathlib import Path
import sys
import numpy as np

for phase in ('42','43s','44'):
    sys.path.insert(0,str(Path('code/experiments/r6_t0_r'+phase).resolve()))
from restart_writer import RestartWriter, MODES
from msrs import numeric_bits

KEY = 'r6checkpoint_ad7337d039d61a10f3bf31901e5e0a091521454648da8a0d9a12d8d76eea80be'


def require(value, label):
    if not value:
        raise ValueError(label)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads(Path(path).read_bytes())


def check():
    require(sys.byteorder=='little' and np.finfo(np.longdouble).nmant==63 and
            np.dtype(np.longdouble).itemsize==16,'FP80 ABI')
    catalog = read('code/experiments/r6_t0_r46i/catalog.json')
    cp = catalog['checkpoints'][-1]
    require(cp['checkpoint']==KEY and cp['clock_s']==1047434469304.6006,'endpoint')
    require(digest(Path('archive/committed',KEY+'.json').read_bytes())==cp['common_commit_sha256'],'common marker')
    require(digest(Path('history/R44/result.json').read_bytes())==catalog['schedule'],'schedule')
    writer = RestartWriter(Path('archive'),readonly=True)
    metadata = writer.committed(KEY)
    require(metadata['manifests']==cp['causal_manifests'] and set(metadata['manifests'])==set(MODES),'manifests')
    count = 0
    envelopes = []
    try:
        db = writer.archive.db
        require(not db.execute('pragma foreign_key_check').fetchall(),'sqlite')
        for mode, key in metadata['manifests'].items():
            fields = writer.archive.manifest(key)
            require(set(fields)==set(cp['fields'][mode])|{'restart_envelope'},mode)
            for name in fields:
                data = writer.query(KEY,mode,name)
                if name == 'restart_envelope':
                    envelope = json.loads(data.tobytes())
                    require(envelope['controller']['clock_s']==cp['clock_s'] and
                            envelope['controller']['accepted_steps']==44,'controller')
                    require(all(k in envelope for k in ('forcing','event_state','operator_sha256','mesh_sha256')),'envelope')
                    envelopes.append(digest(data.tobytes()))
                else:
                    require(digest(numeric_bits(data))==cp['fields'][mode][name],mode+'/'+name)
                    count += 1
        require(len(envelopes)==3,'envelopes')
        print(json.dumps(dict(checkpoint=KEY, numeric_fields=count, envelope_sha256=envelopes,
                              objects=db.execute('select count(*) from objects').fetchone()[0],
                              physical_advances=0, status='READ_ONLY_DECODE')))
    finally:
        writer.close()


if __name__ == '__main__':
    check()

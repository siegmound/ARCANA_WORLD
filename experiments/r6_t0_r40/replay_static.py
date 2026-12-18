"""Fresh SOURCE replay of the conditional initialization and elastic screen."""
from pathlib import Path
import json
import resource
import subprocess
import sys
import threading
import time

import numpy as np


def main(original, output):
    root=Path(__file__).resolve().parent
    resource.setrlimit(resource.RLIMIT_AS,(16*1024**3,16*1024**3))
    resource.setrlimit(resource.RLIMIT_FSIZE,(1024**3,1024**3))
    campaign=output.parent
    done=threading.Event()
    disk_samples=[]
    disk_abort=threading.Event()
    def monitor():
        while not done.is_set():
            size=sum(p.stat().st_size for p in campaign.rglob('*') if p.is_file())
            disk_samples.append(size)
            if size>400_000_000_000:
                disk_abort.set()
                return
            done.wait(.5)
    thread=threading.Thread(target=monitor,daemon=True);thread.start()
    orders=[('global_initialization.py','stock_conserving',[]),
            ('spherical_inventory.py','spherical',[output/'stock_conserving']),
            ('diffuse_contact.py','contact',[]),
            ('elastic_screen.py','elastic',[output/'stock_conserving',output/'spherical'])]
    try:
        for program,name,args in orders:
            path=output/name;path.mkdir()
            command=[sys.executable,str(root/program),str(path),*map(str,args)]
            child=subprocess.Popen(command)
            expires=time.monotonic()+300
            try:
                while child.poll() is None:
                    if disk_abort.is_set() or time.monotonic()>expires:
                        raise RuntimeError('CAMPAIGN_DISK_OR_EXECUTION_SAFETY_LIMIT')
                    time.sleep(.25)
                if child.returncode:
                    raise subprocess.CalledProcessError(child.returncode,command)
            finally:
                if child.poll() is None:
                    child.terminate()
                    try:
                        child.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        child.kill();child.wait()
        checked=[]
        for path in sorted(output.rglob('*.npz')):
            reference=original/path.relative_to(output)
            with np.load(path) as a,np.load(reference) as b:
                assert a.files==b.files
                assert all(np.array_equal(a[k],b[k]) for k in a.files),str(path)
            checked.append(str(path.relative_to(output)))
        assert len(checked)==6
    finally:
        done.set();thread.join()
    (output/'replay.json').write_text(json.dumps({'verdict':'PASS_BITWISE_ARRAY_REPLAY','state_files':checked,'peak_sampled_campaign_disk_bytes':max(disk_samples),'disk_samples':len(disk_samples)},indent=2)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))

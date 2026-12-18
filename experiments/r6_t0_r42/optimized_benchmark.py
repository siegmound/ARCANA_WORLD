"""End-to-end physical comparisons of the six-job optimized launch."""
from run_r42 import *
import run_r42 as campaign42
def main(parent,r41,library,out):
    profile.setup(parent,r41);campaign42.MODEL=profile.MODEL;campaign42.STATES=profile.STATES;campaign42.LIBRARY=library
    rows=[];baseline=None
    for threads in (1,2,4,8):
        campaign42.THREADS=threads
        start=time.monotonic()
        jobs=[(k,tag,50*YEAR) for k in MODES for tag in ("whole","half")]
        with ProcessPoolExecutor(max_workers=6,mp_context=mp.get_context("fork"),initializer=init_worker) as pool:
            result=list(pool.map(trial,jobs))
        assert not any(v[3] for v in result),[v[3] for v in result]
        digests={str(v[0]):profile.digest(v[1]) for v in result}
        if baseline is None:baseline=digests
        assert digests==baseline
        row={"threads_per_job":threads,"max_logical_workers":6*threads,"wall_s":time.monotonic()-start,"job_wall_s":{str(v[0]):v[4] for v in result},"bitwise_parity":"PASS","jobs":6,"operator_invocations":9}
        rows.append(row);write(out/"optimized_scaling.json",rows);print(row,flush=True)
    best=min(rows,key=lambda x:x["wall_s"])
    write(out/"selected_configuration.json",best)
if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))

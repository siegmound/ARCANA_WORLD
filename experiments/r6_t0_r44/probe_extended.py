"""Real-field parity and timing for the extended point kernel."""
from pathlib import Path
import sys,time
import numpy as np
from run_r44 import unpack
from restart_writer import RestartWriter
from run_r41 import read,write,MODES
from guard_audit import paths
from endpoint_projection import ProjectedCentennial
from native_return import reference
from extended_kernel import load
from msrs import numeric_bits
def main(root,lib,out):
    r=read(root/"result.json")
    r40,_=paths("R40_CONTINUATION","R6_T0_P1R40_CONTINUATION_20261218_NEW01","r40-continuation-fair.tar.zst")
    m=ProjectedCentennial(r40/"phase_reference",r40/"prestress_volume16")
    writer=RestartWriter(root/"archive",readonly=True);native=load(lib,8);rows=[]
    for mode,factor in MODES.items():
        state=unpack(writer,r["final_checkpoint"],mode)
        # Actual endpoint projection scales, plus the active strain branch.
        strain=m.m.strain(state["v"]*31557600*1e-5).astype(np.longdouble)
        for i in (0,15,16,31,32,47,63):
            C,cap,w,T,P,margin,V=m.coefficients(m.samples[i],state["geo"],state["heat"]/m.capacity,factor)
            C=np.asarray(C,dtype=np.longdouble);cap=np.asarray(cap,dtype=np.longdouble)
            old=np.asarray(state["stress"][i],dtype=np.longdouble)
            for tag,s in (("zero",np.zeros_like(strain)),("increment",strain)):
                args=(old+C*s,1/C,cap,True)
                start=time.monotonic();a=reference(*args);ref_s=time.monotonic()-start
                start=time.monotonic();b=native(*args);native_s=time.monotonic()-start
                parity=[numeric_bits(x)==numeric_bits(y) for x,y in zip(a,b)]
                errors=[float(np.max(abs(x-y)/np.maximum(abs(x),1),initial=0)) for x,y in zip(a,b)]
                rows.append({"mode":mode,"sample":i,"case":tag,"points":len(cap),"numeric_bits":parity,"max_scaled_difference":errors,"reference_s":ref_s,"native_s":native_s})
                print("EXTENDED",mode,i,tag,parity,ref_s,native_s,flush=True)
    writer.close()
    write(out,{"checkpoint":r["final_checkpoint"],"rows":rows,"all_numeric_bits_exact":all(all(r["numeric_bits"]) for r in rows),"reference_s":sum(r["reference_s"] for r in rows),"native_s":sum(r["native_s"] for r in rows)})
if __name__=="__main__":main(*map(Path,sys.argv[1:]))

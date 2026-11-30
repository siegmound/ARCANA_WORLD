"""Use the R18 metric audit for one R19 manufactured case."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"r6_t0_r18"))
from postflight_fgmres import postflight

if __name__=="__main__":
    postflight(*(Path(arg).resolve() for arg in sys.argv[1:7]),sys.argv[9],
               base=int(sys.argv[7]),rank=int(sys.argv[8]))

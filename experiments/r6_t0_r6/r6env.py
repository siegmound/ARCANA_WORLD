from pathlib import Path
import sys
import json

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"r6_t0_r5"))
sys.path.insert(0,str(HERE.parent/"r6_t0_r4"))
from context import Executor,Task,save
CON=json.loads((HERE/"contract.json").read_text())

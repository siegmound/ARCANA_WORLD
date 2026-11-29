from pathlib import Path
import sys
import json

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"r6_parallel"))
from local import Executor, Task, topology
from setup import save

CON=json.loads((HERE/"contract.json").read_text())

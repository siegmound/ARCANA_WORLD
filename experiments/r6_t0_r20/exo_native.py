"""Execute one isolated ExoPlaSim aquaplanet using its native driver."""
import json
from pathlib import Path
import sys

import exoplasim

def main(contract_path, output):
    contract = json.loads(contract_path.read_text())
    model = exoplasim.Model(**contract["grid"], workdir=str(output / "model"), outputtype=".npz")
    model.configure(**contract["forcing"])
    model.run(years=contract["native_years"], postprocess=False, crashifbroken=True, clean=False)

if __name__ == "__main__":
    main(*(Path(value).resolve() for value in sys.argv[1:]))

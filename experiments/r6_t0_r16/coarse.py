"""Measure representation by archived GAMG transfer operators."""
import json
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import solve


HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / item) for item in ("r6_t0_r14", "r6_t0_r12")]
from hierarchy import matrix
from gravity import sealed


def analyze(root):
    digest = json.loads((HERE / "contract.json").read_text())["R15_manifest"]

    def artifact(variant, name):
        return sealed(root, f"{variant}/{name}", digest)

    probe = "bounded_exact.probe"
    fine = matrix(artifact("gamg_three", f"{probe}.A2"))
    p2, p1 = [matrix(artifact("gamg_three", f"{probe}.P{i}")) for i in (2, 1)]
    middle_six = matrix(artifact("gamg", f"{probe}.A1"))
    modes = np.loadtxt(artifact("gamg", "buildsrc/modes.txt"))
    report = {}
    for level, basis in (("intermediate", p2), ("coarse", p2 @ p1)):
        multiply = fine @ basis
        projected = basis @ solve((basis.T @ multiply).toarray(), multiply.T @ modes, assume_a="pos")
        error = modes - projected
        euclidean = np.linalg.norm(error, axis=0) / np.linalg.norm(modes, axis=0)

        def energy_squared(x):
            return np.sum(x * (fine @ x), axis=0)

        report[level] = dict(dofs=basis.shape[1], L2_relative=euclidean.tolist(),
                             energy_relative=np.sqrt(energy_squared(error) / energy_squared(modes)).tolist())
    return dict(fine_dofs=fine.shape[0], modes=["Tx", "Ty", "Tz", "Rx", "Ry", "Rz"],
                three_mode_interpolation=report, six_mode_intermediate=dict(
                    dofs=middle_six.shape[0], min_diagonal=float(middle_six.diagonal().min()),
                    nonpositive_diagonals=int(np.count_nonzero(middle_six.diagonal() <= 0))),
                new_solves=0, scope="archived finite-element GAMG hierarchy")


if __name__ == "__main__":
    with Path(sys.argv[1]).open("x") as output:
        json.dump(analyze(Path(sys.argv[2])), output, indent=2, allow_nan=False)

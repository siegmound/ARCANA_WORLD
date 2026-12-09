"""Evaluate binary coast sensitivity and size illustrative R6 planning scenarios."""
import json
from pathlib import Path
import sys
import numpy as np
from arcana_worldsim.r6.planning import required_dependencies

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"r6_t0_r20"))
from launch_exo import sha

PARENT = "fb45e4d0e041d61400c04e596d628eac7999e8a3b13b56de491d3c8d4fb8b3a2"

def main(parent, target):
    if sha(parent/"MANIFEST.json") != PARENT:
        raise ValueError("R20 parent digest")
    manifest = json.loads((parent/"MANIFEST.json").read_text())["files"]
    def sealed(name):
        p = parent/name
        if sha(p)!=manifest[name]:
            raise ValueError(f"R20 artifact {name} changed")
        return p
    rows = {}
    for grid in ("T21","T42"):
        with np.load(sealed(f"remap_NEW02/{grid}.npz"),allow_pickle=False) as data:
            land = data["land_area_m2"]
            wet = data["known_wet_area_m2"] + data["unknown_wet_area_m2"]
            total = data["total_area_m2"]
            if np.any(land<0) or not np.allclose(total,land+wet):
                raise ValueError("R20 coast support partition")
            mixed = (land>0)&(wet>0)
            rules = {"any_land":land>0, "strict_majority":land>wet, "all_land":wet==0}
            rows[grid] = {"mixed_cells":int(mixed.sum()),"mixed_support_m2":float(total[mixed].sum()),
             "thresholds":{key:{"land_area_bias_m2":float((total*mask-land).sum()),
                            "misclassified_subcell_area_m2":float(np.abs(total*mask-land).sum()),
                            "land_area_bias_percent":float(100*(total*mask-land).sum()/land.sum())}
                           for key,mask in rules.items()}}
    monthly = sealed("exo_archive_NEW02/adapter/monthly.npz").stat().st_size
    raw = sealed("exo_native_NEW01/MOST_EXP_crashed/MOST.00000").stat().st_size
    native_restart = sealed("exo_native_NEW01/MOST_EXP_crashed/MOST_REST.00000").stat().st_size
    r20 = json.loads(sealed("exo_native_NEW01/RUN_EXIT.json").read_text())
    seconds = r20["wall_s"]
    cases = []
    for anchors, external_years in ((12,1),(60,5),(240,20)):
        count = anchors*external_years
        cases.append({"illustrative_anchors":anchors,"external_model_years_per_anchor":external_years,
             "external_years":count,"T21_model_wall_s_at_single_R20_measurement":count*seconds,
             "monthly_diagnostics_bytes":count*monthly,"raw_regular_bytes":count*raw,
             "one_restart_per_anchor_bytes":anchors*native_restart,
             "excluded_costs":["coupled ocean/land/biome and spin-up","schedule/setup/staging","changing realms","uncertainty ensembles","I/O contention"]})
    cone = required_dependencies(["climate","hydrology_freshwater","parent_material_soil","flora","aquatic_ecology"])
    result = {"R20_parent_manifest":PARENT,"coast":rows,
              "native_mask":{"support":"ExoPlaSim landmap .sra; native land/ocean paths branch on dls around 0.5",
                  "not_qualified":"Fractional land/ocean surface flux semantics absent in this fixture. Use mixed-cell mask uncertainty, conservative exchanges and independent review.",
                  "threshold_selected":None},
              "cost":{"measured":{"T21_1_core_year_wall_s":seconds,"monthly_npz_B":monthly,
                                    "regular_native_B":raw,"one_checkpoint_B":native_restart},
                      "projected_scenarios":cases,"production_cadence":None,"T42_or_MPI_projection":None},
              "causal_dependencies":cone.to_dict(),"case_selected":None,"physical_authority":False}
    with target.open("x") as stream:
        json.dump(result,stream,indent=2,allow_nan=False)

if __name__ == "__main__":
    main(*(Path(x).resolve() for x in sys.argv[1:]))

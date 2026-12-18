"""Evaluate the SOURCE earliest eligibility envelope at the retained endpoint.

The precommitted latent progress law is diagnostic and separate from the
actual continuum deformation. No threshold sample or topology is created.
"""
from run_r42 import *
def main(root,out):
    r=read(root/"result.json");clock=r["clock_s"]/YEAR
    census=read(SOURCE/"R6_T0_EVENT_ELIGIBILITY_CENSUS_V3.json")
    law=read(SOURCE/"R6_RIFT_INITIATION_AND_EVENT_GUARD_LAW_BINDING.json")
    lower=law["threshold_authority"]["lower_guard_bound_m"];upper=law["threshold_authority"]["upper_bound_m"]
    rows=[]
    for row in census["candidates"]:
        rate=row["progress_rate_upper_bound_m_per_year"]
        if rate is None:continue
        progress=float(rate)*clock
        rows.append({"pair_id":row["pair_id"],"conditional_progress_upper_bound_m":progress,"lower_threshold_m":lower,"upper_threshold_m":upper,"eligibility":"LOWER_ENVELOPE_REACHED" if progress>=lower-1e-8 else "BELOW_LOWER_ENVELOPE","physical_rift_state":None})
    bound=min(float(x["earliest_modeled_initiation_elapsed_years"]) for x in census["candidates"] if x["earliest_modeled_initiation_elapsed_years"] is not None)
    write(out,{"clock_s":r["clock_s"],"checkpoint":r["final_checkpoint"],"earliest_guard_year":bound,"guard_reached":clock>=bound-1e-8,"candidate_progress_envelopes":rows,"threshold_sampled":False,"physical_event_applied":False,"motion_renewal":law["first_segment_policy"]["motion_renewal"],"post_event_transfer":law["p09_semantics"],"physical_contact":"conforming shared trace, no admitted sharp separation","remaining_physical_decision":"qualify successor basal forcing and explicit rift-state/geometry transfer, or requalify a physically supported nonactivation continuation with its own event guard; the fixed T0 SOURCE segment provides no successor law"})
if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))

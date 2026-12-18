"""Reevaluate the admitted upper branch and the original rejected durations."""
from recovery import *
def main(work,parent):
    contract=read(parent/"extension_contract.json")
    result=read(parent/"continuation_result.json")
    _,_,payload=reopen(parent,contract,result["last_checkpoint"])
    rows=[]
    for digits in (55,85):
        c=DiagnosticAdaptive(parent)
        c.precision=digits
        c.authorized_horizon=contract["updated_limits"]["conservative_proposed_absolute_horizon_s"]
        for h in (.0027472338046432036,.001,.0001):
            c.observations=[]
            try:
                after,_=c.single(decode(payload["upper"]),h,"upper")
                status="PASS"
            except StepRejected as exc:
                status=str(exc)
            rows.append({"precision_digits":digits,"dt_s":h,"status":status,"evaluations":c.observations})
    write(work/"precision.json",rows)
if __name__=="__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]))

"""Read-only historical provider API for R43-V and future causal consumers."""
from dataclasses import dataclass
from pathlib import Path
from causal_archive import CausalArchive

@dataclass(frozen=True)
class HistoricalRequest:
    history_id:str
    branch_id:str
    rheology_mode:str
    clock_s:float
    field:str
    flattened_indices:tuple[int,...]|None=None
    domain:str="geodynamics"
    support_id:str="SOURCE_global"
    resolution_level:int=0

class HistoricalProvider:
    """Return exact materialized fields or an explicit reconstruction plan."""
    def __init__(self,archive_root,columns=None):
        self.archive=CausalArchive(Path(archive_root),readonly=True)
        self.columns=columns
    def query(self,request):
        key=(request.history_id,request.branch_id,request.rheology_mode,request.domain,request.support_id,request.resolution_level,request.clock_s)
        try:
            row=self.archive.domain_query(*key,exact=True)
        except KeyError:
            try:parent=self.archive.domain_query(*key,exact=False)
            except KeyError:return {"authority":"UNKNOWN","reason":"no preceding compatible anchor","requested_clock_s":request.clock_s}
            return {"authority":"UNKNOWN","reason":"requested instant has no materialized physical state; replay or new qualified solve required","requested_clock_s":request.clock_s,"preceding_anchor":parent}
        fields=self.archive.manifest(row["manifest"])
        numerical_reconstruction=False
        if request.field not in fields:
            if self.columns is None or request.domain!="geodynamics" or not request.field.startswith("geo/") or not {"u","geo/b","geo/sea","geo/mass"}<=set(fields):
                return {"authority":"UNKNOWN","reason":"field unavailable under the selected authority","checkpoint":row["checkpoint"],"requested_clock_s":request.clock_s}
            from msrs import reconstruct
            import numpy as np
            state={"u":self.archive.read_field(row["manifest"],"u"),"geo":{k:self.archive.read_field(row["manifest"],"geo/"+k) for k in ("b","sea","mass")}}
            geo=reconstruct(state,self.columns)["geo"]
            parts=request.field.split("/")
            if parts[1] not in geo:return {"authority":"UNKNOWN","reason":"unknown geometry field","checkpoint":row["checkpoint"]}
            values=np.asarray(geo[parts[1]] if len(parts)==2 else geo[parts[1]][int(parts[2])])
            if request.flattened_indices is not None:values=values.ravel()[list(request.flattened_indices)]
            numerical_reconstruction=True
        else:values=self.archive.read_field(row["manifest"],request.field,request.flattened_indices)
        authority="EXACT_RECONSTRUCTED_STATE" if row["authority"] in ("EXACT_ACCEPTED_STATE","EXACT_RECONSTRUCTED_STATE") else row["authority"]
        return {"authority":authority,"original_authority":row["authority"],"checkpoint":row["checkpoint"],"history_id":request.history_id,"branch_id":request.branch_id,"rheology_mode":request.rheology_mode,"clock_s":row["clock"],"domain":request.domain,"support_id":request.support_id,"resolution_level":request.resolution_level,"field":request.field,"manifest_sha256":row["manifest"],"numerical_reconstruction":numerical_reconstruction,"values":values}

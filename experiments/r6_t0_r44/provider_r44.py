"""Read-only access to R44 common-committed anchors, with explicit UNKNOWN."""
import importlib.util
from pathlib import Path
from restart_writer import RestartWriter,MODES

# The public request type remains the R43-S interface.
_spec=importlib.util.spec_from_file_location("r43_historical_provider",Path(__file__).resolve().parents[1]/"r6_t0_r43s/historical_provider.py")
_parent=importlib.util.module_from_spec(_spec)
import sys
sys.modules[_spec.name]=_parent
_spec.loader.exec_module(_parent)
HistoricalRequest=_parent.HistoricalRequest

class HistoricalProvider:
    def __init__(self,archive_root,parent_archive=None,columns=None):
        self.writer=RestartWriter(archive_root,readonly=True)
        self.parent=_parent.HistoricalProvider(parent_archive,columns) if parent_archive else None
        self.catalog=sorted((self.writer.committed(path.stem) for path in (Path(archive_root)/"committed").glob("*.json")),key=lambda row:row["clock_s"])
        self.exact={(r["history"],r["branch"],r["clock_s"]):r for r in self.catalog}

    def close(self):
        self.writer.close()
        if self.parent:self.parent.archive.close()

    def query(self,request):
        if request.domain!="geodynamics" or request.support_id!="SOURCE_global" or request.resolution_level!=0 or request.rheology_mode not in MODES:
            return {"authority":"UNKNOWN","reason":"unsupported domain/support/resolution or rheology mode"}
        row=self.exact.get((request.history_id,request.branch_id,request.clock_s))
        if row is None:
            if self.parent and self.catalog and request.clock_s<self.catalog[0]["clock_s"]:
                return self.parent.query(request)
            preceding=next((x for x in reversed(self.catalog) if x["history"]==request.history_id and x["branch"]==request.branch_id and x["clock_s"]<=request.clock_s),None)
            return {"authority":"UNKNOWN","reason":"time not materialized in a common-committed checkpoint","requested_clock_s":request.clock_s,"preceding_anchor":preceding}
        try:
            values=self.writer.query(row["checkpoint"],request.rheology_mode,request.field,request.flattened_indices)
        except KeyError:
            return {"authority":"UNKNOWN","reason":"field not available","checkpoint":row["checkpoint"]}
        return {"authority":"EXACT_RECONSTRUCTED_STATE","original_authority":"EXACT_ACCEPTED_STATE","checkpoint":row["checkpoint"],"history_id":request.history_id,"branch_id":request.branch_id,"rheology_mode":request.rheology_mode,"clock_s":row["clock_s"],"domain":request.domain,"support_id":request.support_id,"resolution_level":request.resolution_level,"field":request.field,"manifest_sha256":row["manifests"][request.rheology_mode],"numerical_reconstruction":False,"values":values}

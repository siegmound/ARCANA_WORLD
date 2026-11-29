from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "r6_r3"), str(HERE.parent / "p1r2_g48_history_v1")]
CONTRACT = json.loads((HERE / "contract.json").read_text())


def metrics(executor, started, count):
    import time
    seconds = time.perf_counter()-started
    return {"seconds": seconds, "items_per_second": count/seconds,
            "items": count, "processes": len(executor.stats),
            "summed_worker_peak_RSS_KiB": sum(x[2] for x in executor.stats.values()),
            "worker_service_seconds": sum(x[1] for x in executor.stats.values()),
            "worker_task_counts": [x[0] for x in executor.stats.values()],
            "affinity": executor.cores}


def scalar(value):
    if hasattr(value,"item"):
        return value.item()
    raise TypeError(type(value).__name__)


def save(path, result):
    with path.open("x") as handle:
        json.dump(result, handle, indent=2, allow_nan=False, default=scalar)
        handle.write("\n")

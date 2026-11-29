"""Bounded local execution for independent pure worker tasks on Linux."""
import ctypes
import hashlib
import json
import multiprocessing as mp
import os
import resource
import signal
import subprocess
import time
from collections import defaultdict, deque
from contextlib import contextmanager
from dataclasses import dataclass

THREAD_VARS = ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
               "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS")
for name in THREAD_VARS:
    os.environ[name] = "1"


def topology():
    if any(int(os.environ.get(key, "1")) > 1 for key in ("OMPI_COMM_WORLD_SIZE", "PMI_SIZE")):
        raise RuntimeError("NESTED_MPI")
    groups = defaultdict(list)
    seen = set()
    allowed = os.sched_getaffinity(0)
    records = subprocess.check_output(
        ["lscpu", "-p=CPU,CORE,SOCKET,NODE,ONLINE"], text=True)
    for line in records.splitlines():
        if line.startswith("#"):
            continue
        cpu, core, socket, node, online = line.split(",")
        key = (socket, core)
        if int(cpu) in allowed and online == "Y" and key not in seen:
            seen.add(key)
            groups[int(node)].append(int(cpu))
    result = []
    while any(groups.values()):
        for node, cpus in sorted(groups.items()):
            if cpus:
                result.append((node, cpus.pop(0)))
    return result


@dataclass(frozen=True)
class Task:
    key: tuple
    payload: object

    @property
    def id(self):
        key = json.dumps(self.key, separators=(",", ":"), allow_nan=False)
        return hashlib.sha256(key.encode()).hexdigest()


class Budget:
    def __init__(self, context, maximum):
        self.remaining = context.Value("q", maximum)

    def charge(self):
        with self.remaining.get_lock():
            if self.remaining.value <= 0:
                raise RuntimeError("TASK_BUDGET")
            self.remaining.value -= 1


_worker_function = None
_worker_budget = None


def _init(queue, parent, function, budget, memory):
    global _worker_function, _worker_budget
    libc = ctypes.CDLL(None, use_errno=True)
    if libc.prctl(1, signal.SIGKILL, 0, 0, 0) != 0 or os.getppid() != parent:
        os._exit(70)
    _, cpu = queue.get(timeout=5)
    os.sched_setaffinity(0, {cpu})
    _, maximum = resource.getrlimit(resource.RLIMIT_AS)
    resource.setrlimit(resource.RLIMIT_AS, (min(memory, maximum) if maximum >= 0 else memory, maximum))
    _worker_function, _worker_budget = function, budget


def _perform(function, budget, task):
    budget.charge()
    start = time.perf_counter()
    value = function(task.payload)
    return task.id, value, time.perf_counter()-start, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, os.getpid()


def _work(task):
    return _perform(_worker_function, _worker_budget, task)


def available_memory():
    with open("/proc/meminfo") as handle:
        return next(int(row.split()[1])*1024 for row in handle if row.startswith("MemAvailable:"))


class Executor:
    """Ordered streaming, bounded submission and atomic invocation count.

    Worker contracts permit no subprocesses, MPI ranks or nested worker pools.
    Scope exhaustion aborts remaining work. The caller owns any persistent writes.
    """
    def __init__(self, function, workers, maximum, seconds=360, serial=False,
                 memory=3*2**30, cores=None):
        allowed = topology()
        self.cores = (allowed if cores is None else list(cores))[:workers]
        if (workers < 1 or len(self.cores) != workers or len(set(self.cores)) != workers
                or not set(self.cores).issubset(allowed) or (serial and workers != 1)
                or available_memory() < workers*memory):
            raise RuntimeError("RESOURCE_ADMISSION")
        self.serial, self.workers = serial, workers
        self.function, self.memory, self.seconds = function, memory, seconds
        self.context = mp.get_context("spawn")
        self.budget = Budget(self.context, maximum)
        self.pool = None
        self.stats = {}

    def __enter__(self):
        self.deadline = time.monotonic()+self.seconds
        if not self.serial:
            self.queue = self.context.Queue()
            for core in self.cores:
                self.queue.put(core)
            self.pool = self.context.Pool(self.workers, _init,
                (self.queue, os.getpid(), self.function, self.budget, self.memory))
            self.pids = [proc.pid for proc in self.pool._pool]
        else:
            self.affinity = os.sched_getaffinity(0)
            os.sched_setaffinity(0, {self.cores[0][1]})
        return self

    def _health(self):
        if time.monotonic() >= self.deadline:
            raise TimeoutError("EXECUTOR_DEADLINE")
        if self.pool and [proc.pid for proc in self.pool._pool] != self.pids:
            raise RuntimeError("WORKER_LOST")

    def map(self, tasks):
        pending = deque()
        ids = set()
        def next_result():
            if self.pool:
                future = pending.popleft()
                while True:
                    self._health()
                    try:
                        result = future.get(timeout=min(.25, max(.001, self.deadline-time.monotonic())))
                        break
                    except mp.TimeoutError:
                        continue
            else:
                result = _perform(self.function, self.budget, pending.popleft())
                self._health()
            key, value, seconds, rss, pid = result
            count, previous, peak = self.stats.get(pid, (0, 0., 0))
            self.stats[pid] = (count+1, previous+seconds, max(rss, peak))
            return key, value
        for task in tasks:
            self._health()
            if task.id in ids:
                raise ValueError("DUPLICATE_TASK_ID")
            ids.add(task.id)
            pending.append(self.pool.apply_async(_work, (task,)) if self.pool else task)
            if len(pending) == 2*self.workers:
                yield next_result()
        while pending:
            yield next_result()

    def __exit__(self, kind, *_):
        if self.pool:
            self.pool.terminate() if kind else self.pool.close()
            self.pool.join()
            self.queue.close()
        else:
            os.sched_setaffinity(0, self.affinity)

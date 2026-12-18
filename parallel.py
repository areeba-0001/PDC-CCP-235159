"""Linux fork pool: read-only input inherited; worker-local integer accumulators."""
import argparse
import multiprocessing as mp
from time import perf_counter
from common import load, accumulate, finalize, write_results

_DATA=None

def worker(bounds):
    return accumulate(_DATA,*bounds)

def process(data,workers):
    global _DATA
    if workers<1:
        raise ValueError("Workers must be positive")
    _DATA=data
    n=len(data[0])
    bounds=[(i*n//workers,(i+1)*n//workers) for i in range(workers)]
    try:
        with mp.get_context("fork").Pool(workers) as pool:
            partials=pool.map(worker,bounds)
        return finalize(data,partials)
    finally:
        _DATA=None

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--input",default="input.csv"); p.add_argument("--out",default="parallel_output")
    p.add_argument("--workers",type=int,required=True)
    a=p.parse_args(); data=load(a.input)
    start=perf_counter(); results=process(data,a.workers); elapsed=perf_counter()-start
    print(f"Parallel ({a.workers} workers): {elapsed:.6f} seconds; N={len(data[0]):,}")
    write_results(data,results,a.out)

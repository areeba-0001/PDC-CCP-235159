"""Measure effect of worker-local counters vs shared locked counters on a fixed prefix."""
import argparse
import csv
import multiprocessing as mp
import statistics
from pathlib import Path
from time import perf_counter
from common import load,GRADE_INDEX
from array import array

DATA=None
SHARED=None

def local(bounds):
    start,end=bounds; c=DATA[1]; marks=DATA[3]
    counts=array("I",[0])*360
    for course,m in zip(memoryview(c)[start:end],memoryview(marks)[start:end]):
        counts[course*9+GRADE_INDEX[m]]+=1
    return counts

def locked(bounds):
    start,end=bounds; c=DATA[1]; marks=DATA[3]
    lock=SHARED.get_lock(); raw=SHARED.get_obj()
    for course,m in zip(memoryview(c)[start:end],memoryview(marks)[start:end]):
        with lock: raw[course*9+GRADE_INDEX[m]]+=1

def main():
    global DATA,SHARED
    p=argparse.ArgumentParser(); p.add_argument("--input",default="input.csv"); p.add_argument("--records",type=int,default=200000); p.add_argument("--output",default="evidence/counters.csv"); a=p.parse_args()
    DATA=load(a.input); n=min(a.records,len(DATA[0])); k=4
    bounds=[(i*n//k,(i+1)*n//k) for i in range(k)]
    ctx=mp.get_context("fork"); rows=[]
    reference=list(local((0,n)))
    for run in range(1,4):
        for method in ("local","locked"):
            start=perf_counter()
            if method=="local":
                with ctx.Pool(k) as pool: result=pool.map(local,bounds)
                actual=[sum(x) for x in zip(*result)]
            else:
                SHARED=ctx.Array("I",360,lock=True)
                with ctx.Pool(k) as pool: pool.map(locked,bounds)
                actual=list(SHARED)
            elapsed=perf_counter()-start
            assert actual==reference
            rows.append([method,run,n,k,elapsed])
            print(f"{method} run {run}, records={n}, workers={k}: {elapsed:.6f}s; count match")
    output=Path(a.output); output.parent.mkdir(exist_ok=True,parents=True)
    with output.open("w",newline="") as f:
        w=csv.writer(f);w.writerow(["method","run","records","workers","seconds"]);w.writerows(rows)

if __name__=="__main__": main()

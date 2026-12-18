"""Five measured runs per configuration, output verification, profiling and memory."""
import argparse
import csv
import cProfile
import os
import pstats
import statistics
import subprocess
import threading
from pathlib import Path
from time import perf_counter
import psutil
import serial, parallel
from common import load,write_results

class PeakRSS:
    """Conservative aggregate RSS (shared pages may be counted more than once)."""
    def __init__(self):
        self.peak=0
        self.stop=threading.Event()
        self.thread=threading.Thread(target=self.sample,daemon=True)
    def sample(self):
        parent=psutil.Process()
        while not self.stop.is_set():
            total=0
            for p in [parent]+parent.children(recursive=True):
                try: total+=p.memory_info().rss
                except (psutil.NoSuchProcess,psutil.AccessDenied): pass
            self.peak=max(self.peak,total)
            self.stop.wait(.02)
    def __enter__(self):
        self.thread.start(); return self
    def __exit__(self,*args):
        self.stop.set(); self.thread.join()

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input",default="input.csv"); p.add_argument("--output",default="evidence")
    a=p.parse_args(); dest=Path(a.output); dest.mkdir(exist_ok=True,parents=True)
    with PeakRSS() as loading:
        data=load(a.input)
    n=len(data[0])
    print(f"N={n:,}; student count={len(data[4]):,}; input peak RSS={loading.peak/1e6:.2f} MB",flush=True)
    rows=[]; verification=[]
    for mode,workers in [("serial",0),("parallel",1),("parallel",2),("parallel",4),("parallel",8)]:
        folder=dest/(mode if not workers else f"parallel_{workers}")
        for run in range(1,6):
            with PeakRSS() as memory:
                start=perf_counter()
                result=serial.process(data) if not workers else parallel.process(data,workers)
                seconds=perf_counter()-start
                if run==5: write_results(data,result,folder)
            rows.append([mode,workers,run,seconds,max(memory.peak,loading.peak)])
            print(f"{mode:8} workers={workers} run={run}: {seconds:.6f} s; peak aggregate RSS={rows[-1][-1]/1e6:.2f} MB",flush=True)
            del result
        if workers:
            for filename in ("gpa.csv","ranks.csv","distribution.csv"):
                cmd=["diff","-q",str(dest/"serial"/filename),str(folder/filename)]
                v=subprocess.run(cmd,capture_output=True,text=True)
                verification.append([workers,filename,v.returncode,v.stdout.strip(),v.stderr.strip()])
                if v.returncode: raise RuntimeError(f"Verification failed: {cmd}")
    with open(dest/"timings.csv","w",newline="") as f:
        w=csv.writer(f); w.writerow(["mode","workers","run","seconds","peak_rss_bytes"]); w.writerows(rows)
    with open(dest/"diff_results.csv","w",newline="") as f:
        w=csv.writer(f); w.writerow(["workers","file","exit_code","stdout","stderr"]); w.writerows(verification)
    base=statistics.median(r[3] for r in rows if r[0]=="serial")
    with open(dest/"summary.csv","w",newline="") as f:
        w=csv.writer(f); w.writerow(["mode","workers","median_s","speedup","efficiency","peak_rss_mb"])
        for mode,k in [("serial",0),("parallel",1),("parallel",2),("parallel",4),("parallel",8)]:
            group=[r for r in rows if r[:2]==[mode,k]]
            t=statistics.median(r[3] for r in group); speed=base/t
            w.writerow([mode,k,t,speed,speed/k if k else 1,max(r[4] for r in group)/1e6])
    print("All twelve diff checks returned exit 0.",flush=True)
    profile=cProfile.Profile(); profile.enable(); serial.process(data); profile.disable()
    with open(dest/"profile.txt","w") as f:
        pstats.Stats(profile,stream=f).sort_stats("cumulative").print_stats(20)
    print("cProfile saved; benchmark complete.",flush=True)

if __name__=="__main__": main()

"""One process, one thread reference implementation."""
import argparse
from time import perf_counter
from common import load, accumulate, finalize, write_results

def process(data):
    return finalize(data,[accumulate(data,0,len(data[0]))])

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--input",default="input.csv"); p.add_argument("--out",default="serial_output")
    a=p.parse_args(); data=load(a.input)
    start=perf_counter(); results=process(data); elapsed=perf_counter()-start
    print(f"Serial processing: {elapsed:.6f} seconds; N={len(data[0]):,}")
    write_results(data,results,a.out)

"""Validate generated dataset structure and all output totals."""
import argparse
import numpy as np
from common import load
from pathlib import Path
import csv

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--input",default="input.csv");p.add_argument("--out",default="evidence/serial");a=p.parse_args()
    data=load(a.input);ids,courses,credits,marks,classes=data
    n=len(ids); s=len(classes)
    # Student/course pair uniqueness: sort encoded pairs; no duplicates means 5 distinct courses.
    counts=np.bincount(np.asarray(ids),minlength=s)
    assert np.all(counts==5)
    pair=np.asarray(ids,dtype=np.uint32)*40+np.asarray(courses,dtype=np.uint32)
    pair.sort(); assert np.all(pair[1:]!=pair[:-1])
    root=Path(a.out)
    with (root/"distribution.csv").open() as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==360 and sum(int(r["count"]) for r in rows)==n
    for name in ("gpa.csv","ranks.csv"):
        with (root/name).open() as f:
            assert sum(1 for _ in f)-1==s
    print(f"PASS: {n:,} records; {s:,} students; exactly 5 distinct courses each.")
    print("PASS: consistent class, fixed credits and marks in 0..100 (input loader).")
    print(f"PASS: GPA and rank files each have {s:,} data rows.")
    print(f"PASS: distribution has 360 rows and counts total {n:,}.")

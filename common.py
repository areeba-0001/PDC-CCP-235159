"""Compact input, integer grade points, reduction, ranking and CSV output."""
import csv
from array import array
from pathlib import Path
import numpy as np

GRADES = ("A","A-","B+","B","B-","C+","C","C-","F")
POINTS = (400,367,333,300,267,233,200,167,0)
LIMITS = (85,80,75,70,65,60,55,50,0)
GRADE_INDEX = tuple(next(i for i,x in enumerate(LIMITS) if m>=x) for m in range(101))
GP = tuple(POINTS[g] for g in GRADE_INDEX)

def load(path):
    # Read once; compact 7 bytes per record, plus class per student.
    ids, courses, credits, marks = array("I"), array("B"), array("B"), array("B")
    classes = array("B")
    with open(path,newline="") as f:
        reader=csv.reader(f)
        if next(reader)!=["student_id","class_id","course_code","credit_hours","marks"]:
            raise ValueError("Unexpected CSV header")
        for s,c,k,h,m in reader:
            sid,cl,course,cr,mark=int(s)-1,int(c),int(k[1:])-1,int(h),int(m)
            if sid<0 or not 1<=cl<=20 or not 0<=course<40 or cr!=(course+1)%4+1 or not 0<=mark<=100:
                raise ValueError("Invalid record")
            if sid>=len(classes):
                classes.extend(bytes(sid+1-len(classes)))
            if classes[sid] not in (0,cl):
                raise ValueError("Inconsistent student class")
            classes[sid]=cl
            ids.append(sid); courses.append(course); credits.append(cr); marks.append(mark)
    if not ids or len(ids)!=5*len(classes) or 0 in classes:
        raise ValueError("Expected exactly five records per student and consecutive IDs")
    return ids,courses,credits,marks,classes

def accumulate(data,start,end):
    ids,courses,credits,marks,classes=data
    s=len(classes)
    weighted=array("I",[0])*s
    hours=array("I",[0])*s
    dist=array("I",[0])*360
    # memoryview slices avoid copying input ranges.
    for sid,c,h,m in zip(*(memoryview(a)[start:end] for a in (ids,courses,credits,marks))):
        weighted[sid]+=GP[m]*h
        hours[sid]+=h
        dist[c*9+GRADE_INDEX[m]]+=1
    return weighted,hours,dist

def finalize(data,partials):
    classes=np.asarray(data[4],dtype=np.uint8)
    s=len(classes)
    w=np.zeros(s,dtype=np.uint32); h=np.zeros(s,dtype=np.uint32); d=np.zeros(360,dtype=np.uint32)
    for weight,hours,dist in partials:
        w+=np.asarray(weight); h+=np.asarray(hours); d+=np.asarray(dist)
    if np.any(h==0):
        raise ValueError("Missing student records")
    # Integer GP points are hundredths: exact half-up division.
    gpa=((2*w+h)//(2*h)).astype(np.uint16)
    ids=np.arange(s,dtype=np.uint32)
    order=np.lexsort((ids,-gpa.astype(np.int32),classes))
    c=classes[order]; g=gpa[order]
    positions=np.arange(s,dtype=np.int32)
    class_start=np.empty(s,dtype=bool); class_start[0]=True; class_start[1:]=c[1:]!=c[:-1]
    group_start=class_start.copy(); group_start[1:] |= g[1:]!=g[:-1]
    base=np.maximum.accumulate(np.where(class_start,positions,0))
    first=np.maximum.accumulate(np.where(group_start,positions,0))
    ranks=first-base+1
    return gpa,order,ranks,d

def fmt(v):
    return f"{int(v)//100}.{int(v)%100:02d}"

def write_results(data,results,out):
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    gpa,order,ranks,dist=results
    classes=data[4]
    with open(out/"gpa.csv","w",newline="") as f:
        w=csv.writer(f,lineterminator="\n"); w.writerow(["student_id","gpa"])
        w.writerows((i+1,fmt(g)) for i,g in enumerate(gpa))
    with open(out/"ranks.csv","w",newline="") as f:
        w=csv.writer(f,lineterminator="\n"); w.writerow(["class_id","student_id","gpa","rank"])
        w.writerows((classes[i],int(i)+1,fmt(gpa[i]),int(r)) for i,r in zip(order,ranks))
    with open(out/"distribution.csv","w",newline="") as f:
        w=csv.writer(f,lineterminator="\n"); w.writerow(["course_code","grade","count"])
        w.writerows((f"C{c+1:02d}",g,int(dist[c*9+j])) for c in range(40) for j,g in enumerate(GRADES))

"""Generate the assignment input from the student's registration number."""
import argparse
import random
import numpy as np

def generate(reg, n, path):
    if not reg.isdigit() or n <= 0 or n % 5:
        raise ValueError("Use digits-only registration and positive N divisible by 5")
    rng = random.Random(int(reg))
    students = n // 5
    ids = np.repeat(np.arange(1, students + 1, dtype=np.uint32), 5)
    classes = np.empty(n, dtype=np.uint8)
    courses = np.empty(n, dtype=np.uint8)
    marks = np.empty(n, dtype=np.uint8)
    for i in range(students):
        k = 5*i
        classes[k:k+5] = rng.randint(1,20)
        courses[k:k+5] = rng.sample(range(1,41),5)
        marks[k:k+5] = [rng.randint(0,100) for _ in range(5)]
    order = np.arange(n, dtype=np.uint32)
    rng.shuffle(order)
    with open(path, "w", newline="") as f:
        f.write("student_id,class_id,course_code,credit_hours,marks\n")
        for start in range(0,n,100000):
            idx = order[start:start+100000]
            c = courses[idx]
            block = np.column_stack((ids[idx],classes[idx],c,c%4+1,marks[idx]))
            np.savetxt(f,block,fmt="%d,%d,C%02d,%d,%d")
    print(f"Reg#: {reg}; N={n:,}; students={students:,}; file={path}")

if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--reg",default="235159")
    p.add_argument("--n",type=int)
    p.add_argument("--output",default="input.csv")
    a=p.parse_args()
    generate(a.reg,a.n or (int(a.reg[-1])+1)*200000,a.output)

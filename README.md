# Parallel Result Processing for the Examination Branch
Student: Areeba (Reg# 235159). Course: PDC CS-426, Assignment 04, Fall 2026.

## Ubuntu setup and complete reproduction
Use Ubuntu (or Ubuntu under WSL), at least four CPU cores, and Python 3.10+.
Open a terminal in this directory. Install dependencies in a virtual environment:
```bash
sudo apt update
sudo apt install -y python3 python3-venv
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
bash run_ubuntu.sh
```
This runs the exact registration-based size rule starting at 2,000,000;
it increases N by 1,000,000 until serial processing reaches two seconds.
Use the final N selected on your Ubuntu computer for every configuration, not
necessarily the value in the included Debian validation logs. Close other heavy
apps before measuring. Do not upload input.csv. The provided validation data
was obtained on Debian, not Ubuntu, and is not a substitute for Ubuntu evidence.

## Individual commands (substitute the selected N)
```bash
python3 generator.py --reg 235159 --n 2000000
python3 serial.py --input input.csv --out serial_output
python3 parallel.py --input input.csv --workers 4 --out parallel_output
diff serial_output/gpa.csv parallel_output/gpa.csv
diff serial_output/ranks.csv parallel_output/ranks.csv
diff serial_output/distribution.csv parallel_output/distribution.csv
python3 -m unittest test_results -v
python3 benchmark.py
python3 counter_experiment.py
python3 charts.py
```
No output from diff means identical files. The benchmark runs 5 times each
for serial and parallel with 1, 2, 4 and 8 processes; it excludes reading and
writing from timing but includes pool creation, collecting partials and ranking.
It records all runs, median, speedup, efficiency, peak aggregate RSS, twelve
diff outcomes, and a cProfile listing in evidence/. It writes final-run output
files in evidence/serial and evidence/parallel_N for comparison. Graphs use the
measured summary. Aggregate RSS is conservative because shared pages can count
more than once; sampled peaks may miss short spikes.

## Ubuntu screenshots (capture actual terminal)
Set a recognizable prompt, then run the actual commands:
```bash
export PS1='Areeba@ubuntu:\w\$ '
cat /etc/os-release
lscpu
cat evidence/size_rule.log
cat evidence/benchmark.log
cat evidence/summary.csv
cat evidence/diff_terminal.log
head -25 evidence/profile.txt
```
Use Print Screen or Ubuntu Screenshot and insert actual screenshots in the Word
report. Update all result values and replace Debian evidence with this Ubuntu
run. A custom prompt is a display label, not a claim about the machine account.
For a five-minute viva, generate a smaller demonstration input in a separate
directory or show the required final N if time permits; never use the smaller
input for reported performance. Explain grading, exact half-up rounding, ties,
dependency barriers, local reduction, memory measurement and Amdahl's law.

## Design
generator.py creates five unique courses per student, fixed course credit
hours, uniformly random marks and shuffled CSV records. common.py loads compact
arrays and uses integer hundredths for GP points. serial.py runs one worker
function directly. parallel.py uses a Linux fork pool; each worker reads a
disjoint inherited range and creates local weighted totals, credit totals and
grade counters. The parent merges totals and computes GPA, then ranks. No
shared writable accumulator or locks; the pool completion is the barrier.
tests check grade boundaries, rank ties, half-up rounding and worker equality.
counter_experiment.py measures local vs locked counters on a fixed prefix only.

## Submission / version control
The assignment permits this source ZIP in GCR instead of sharing a private
GitHub repository. If using GitHub, create a private repository, commit code as
it evolves, add the instructor as collaborator, and put the repository URL in
the report. Do not commit generated datasets or output folders.

AI assistance: ChatGPT helped draft source code, tests, scripts, design and
report and execute the included validation. Review every line and verify the
Ubuntu run independently before submission/viva.

#!/usr/bin/env bash
# Ubuntu/WSL reproduction. Run from the source folder with requirements installed.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p evidence
echo 'Student: Areeba | Reg#: 235159'
cat /etc/os-release | tee evidence/os.txt
lscpu | tee evidence/lscpu.txt
python3 --version | tee evidence/python.txt
: > evidence/generator.log
: > evidence/size_rule.log
n=2000000
while true; do
  python3 generator.py --reg 235159 --n "$n" | tee -a evidence/generator.log
  python3 serial.py | tee -a evidence/size_rule.log
  if tail -1 evidence/size_rule.log | awk '{exit !($3>=2)}'; then break; fi
  n=$((n+1000000))
done
echo "$n" > evidence/final_n.txt
python3 -m unittest test_results -v 2>&1 | tee evidence/tests.log
python3 benchmark.py | tee evidence/benchmark.log
python3 counter_experiment.py | tee evidence/counter_experiment.log
python3 charts.py
python3 verify_dataset.py | tee evidence/dataset_validation.log
for p in 1 2 4 8; do
 for f in gpa.csv ranks.csv distribution.csv; do
  echo "diff evidence/serial/$f evidence/parallel_$p/$f"
  diff "evidence/serial/$f" "evidence/parallel_$p/$f"
  echo "identical (exit 0)"
 done
done | tee evidence/diff_terminal.log

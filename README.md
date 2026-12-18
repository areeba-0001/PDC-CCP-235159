
# Parallel Result Processing for the Examination Branch

## Student Information

- Name: Areeba
- Registration Number: 235159
- Course: Parallel and Distributed Computing (CS-426)
- Instructor: Dr. Umar Ishfaq
- Assignment: Complex Computing Problem (CCP)

## 1. Project Overview

This project implements a parallel examination result processing system using Python multiprocessing. Its objective is to reduce processing time while maintaining identical results between serial and parallel implementations.

## 2. Dataset

- Registration-based random seed: 235159
- Initial records: 2,000,000
- Final records: 6,000,000
- Total students: 1,200,000
- Total classes: 20
- Available courses: 40
- Courses per student: 5

The dataset is generated automatically using generator.py.

## 3. Project Structure

| File | Description |
|---|---|
| generator.py | Generates student examination records |
| common.py | Grade calculation, GPA and ranking logic |
| serial.py | Serial processing implementation |
| parallel.py | Multiprocessing implementation |
| benchmark.py | Performance and memory measurement |
| charts.py | Speedup and efficiency graphs |
| counter_experiment.py | Local and shared counter comparison |
| test_results.py | Correctness and unit testing |
| verify_dataset.py | Dataset and output validation |
| run_ubuntu.sh | Automated execution script |
| requirements.txt | Required Python libraries |

## 4. System Requirements

- Linux environment (Ubuntu recommended)
- Python 3.10 or later
- Minimum 4 CPU cores
- NumPy
- Matplotlib
- psutil

## 5. Installation and Execution

### Install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Generate dataset

```bash
python3 generator.py --reg 235159 --n 6000000
```

### Run serial processing

```bash
python3 serial.py
```

### Run parallel processing

```bash
python3 parallel.py --workers 4
```

### Run complete Ubuntu experiment

```bash
bash run_ubuntu.sh
```

### Run benchmarks and generate charts

```bash
python3 benchmark.py
python3 charts.py
```

## 6. Output Files

| Output File | Description |
|---|---|
| gpa.csv | Student-wise GPA |
| ranks.csv | Class-wise student ranks |
| distribution.csv | Course-wise grade distribution |

## 7. Correctness Verification

```bash
diff serial_output/gpa.csv parallel_output/gpa.csv
diff serial_output/ranks.csv parallel_output/ranks.csv
diff serial_output/distribution.csv parallel_output/distribution.csv
```

Identical files produce no output from the diff command.

## 8. Performance Results

| Configuration | Median Time (s) | Speedup |
|---|---:|---:|
| Serial | 2.3026 | 1.000 |
| 1 Worker | 3.4044 | 0.676

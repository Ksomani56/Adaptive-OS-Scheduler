import random
import csv
import sys
import os
import numpy as np

# Add parent directory to path to import algorithms
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from algorithms.fcfs import run_fcfs
from algorithms.sjf import run_sjf
from algorithms.round_robin import run_rr
from algorithms.priority import run_priority
from algorithms.srtf import run_srtf
from algorithms.preemptive_priority import run_preemptive_priority

NUM_SAMPLES = 1000
DATASET_PATH = os.path.join(os.path.dirname(__file__), 'scheduler_data.csv')
CONTEXT_SWITCH_PENALTY = 0.5  # Fixed CS penalty for dataset generation

def generate_random_processes(num_processes, max_arrival_gap=5, max_burst=20, max_priority=10):
    processes = []
    current_arrival = 0
    
    for i in range(num_processes):
        # Gap between arrivals
        arrival_gap = random.randint(0, max_arrival_gap)
        current_arrival += arrival_gap
        
        # Heavy-tailed burst time utilizing exponential distribution
        burst_time = int(np.random.exponential(scale=max_burst/3.0)) + 1
        burst_time = min(burst_time, max_burst * 2) # Cap outliers
        
        priority = random.randint(1, max_priority)  # 1 is highest priority
        
        processes.append({
            "pid": f"P{i+1}",
            "arrival_time": current_arrival,
            "burst_time": burst_time,
            "priority": priority
        })
    return processes

def extract_features(processes):
    burst_times = [p["burst_time"] for p in processes]
    arrival_times = sorted([p["arrival_time"] for p in processes])
    
    num_processes = len(processes)
    avg_burst = np.mean(burst_times)
    burst_variance = np.var(burst_times)
    
    if num_processes > 1:
        arrival_gaps = [arrival_times[i] - arrival_times[i-1] for i in range(1, num_processes)]
        avg_arrival_gap = np.mean(arrival_gaps)
    else:
        avg_arrival_gap = 0.0
        
    return {
        "avg_burst": round(avg_burst, 4),
        "burst_variance": round(burst_variance, 4),
        "num_processes": num_processes,
        "avg_arrival_gap": round(avg_arrival_gap, 4)
    }

def count_context_switches(gantt):
    return sum(1 for block in gantt if block[0] == "CS")

def generate_dataset(max_arrival_gap=5, max_burst=20, max_priority=10):
    print(f"Generating {NUM_SAMPLES} samples...")
    dataset = []
    
    for i in range(NUM_SAMPLES):
        if i % 100 == 0:
            print(f"Progress: {i}/{NUM_SAMPLES}")
            
        num_processes = random.randint(3, 20)
        processes = generate_random_processes(num_processes, max_arrival_gap, max_burst, max_priority)
        
        features = extract_features(processes)
        
        # 1. Sweep to find Optimal Time Quantum for RR
        rr_results = []
        for q in range(1, 11):
            awt, _, _, gantt = run_rr(processes, quantum=q, context_switch=CONTEXT_SWITCH_PENALTY, verbose=False)
            rr_results.append((q, awt, count_context_switches(gantt)))
            
        # Select best RR quantum minimizing AwT; tie breaker: least context switches
        best_rr = min(rr_results, key=lambda x: (x[1], x[2]))
        optimal_quantum = best_rr[0]
        best_rr_awt = best_rr[1]
        best_rr_cs = best_rr[2]
        
        # 2. Evaluate all other algorithms
        fcfs_awt, _, _, f_g = run_fcfs(processes, context_switch=CONTEXT_SWITCH_PENALTY, verbose=False)
        sjf_awt, _, _, s_g = run_sjf(processes, context_switch=CONTEXT_SWITCH_PENALTY, verbose=False)
        srtf_awt, _, _, sr_g = run_srtf(processes, context_switch=CONTEXT_SWITCH_PENALTY, verbose=False)
        prio_awt, _, _, p_g = run_priority(processes, context_switch=CONTEXT_SWITCH_PENALTY, verbose=False)
        pprio_awt, _, _, pp_g = run_preemptive_priority(processes, context_switch=CONTEXT_SWITCH_PENALTY, verbose=False)
        
        results = {
            "FCFS": (fcfs_awt, count_context_switches(f_g)),
            "SJF": (sjf_awt, count_context_switches(s_g)),
            "SRTF": (srtf_awt, count_context_switches(sr_g)),
            "RR": (best_rr_awt, best_rr_cs),
            "Priority": (prio_awt, count_context_switches(p_g)),
            "Preemptive Priority": (pprio_awt, count_context_switches(pp_g))
        }
        
        # Find best algorithm minimizing AWT; tie break: least CS
        best_algo = min(results, key=lambda k: (results[k][0], results[k][1]))
        
        features["best_algorithm"] = best_algo
        features["optimal_quantum"] = optimal_quantum
        dataset.append(features)
        
    os.makedirs(os.path.dirname(DATASET_PATH), exist_ok=True)
    with open(DATASET_PATH, mode='w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=["avg_burst", "burst_variance", "num_processes", "avg_arrival_gap", "best_algorithm", "optimal_quantum"])
        writer.writeheader()
        writer.writerows(dataset)
        
    print(f"Dataset generated and saved to {DATASET_PATH}")
    
if __name__ == "__main__":
    generate_dataset()

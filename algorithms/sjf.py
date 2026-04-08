"""
algorithms/sjf.py
Shortest Job First — Non-preemptive
"""
import copy
from utils.metrics import compute_metrics, print_results


def run_sjf(processes_input, context_switch=0.0, verbose=True):
    """
    Non-preemptive SJF: at each scheduling point pick the arrived
    process with the shortest burst time.
    Returns: (awt, att, processes_with_times, gantt)
    """
    processes = copy.deepcopy(processes_input)
    n = len(processes)
    done = [False] * n
    current_time = 0
    completed = 0
    result = []
    gantt = []
    last_pid = None

    while completed < n:
        # Find all processes that have arrived and are not done
        available = [
            i for i in range(n)
            if not done[i] and processes[i]["arrival_time"] <= current_time
        ]

        if not available:
            # CPU idle — jump to next arriving process
            next_arrival = min(
                processes[i]["arrival_time"] for i in range(n) if not done[i]
            )
            gantt.append(("IDLE", current_time, next_arrival))
            current_time = next_arrival
            continue

        # Pick shortest burst; ties broken by arrival time then numeric pid
        idx = min(
            available,
            key=lambda i: (processes[i]["burst_time"], processes[i]["arrival_time"], int(processes[i]["pid"][1:]))
        )
        p = processes[idx]
        
        # Context switch penalty
        if last_pid is not None and last_pid != p["pid"] and context_switch > 0:
            gantt.append(("CS", current_time, current_time + context_switch))
            current_time += context_switch

        p["start_time"] = current_time
        p["finish_time"] = current_time + p["burst_time"]
        gantt.append((p["pid"], current_time, p["finish_time"]))
        current_time = p["finish_time"]
        last_pid = p["pid"]
        done[idx] = True
        result.append(p)
        completed += 1

    awt, att = compute_metrics(result)
    if verbose:
        print_results("SJF (Non-Preemptive)", result, awt, att, gantt)
    return awt, att, result, gantt

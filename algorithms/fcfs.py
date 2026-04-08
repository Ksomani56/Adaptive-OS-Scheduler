"""
algorithms/fcfs.py
First Come First Serve (Non-preemptive)
"""
import copy
from utils.metrics import compute_metrics, print_results


def run_fcfs(processes_input, context_switch=0.0, verbose=True):
    """
    processes_input: list of dicts with keys pid, arrival_time, burst_time, priority
    Returns: (awt, att, processes_with_times, gantt)
    """
    processes = copy.deepcopy(processes_input)
    # Sort by arrival time (ties broken by numeric pid)
    processes.sort(key=lambda p: (p["arrival_time"], int(p["pid"][1:])))

    current_time = 0
    gantt = []
    last_pid = None

    for p in processes:
        start = max(current_time, p["arrival_time"])
        # Idle gap
        if start > current_time:
            gantt.append(("IDLE", current_time, start))
            current_time = start
            
        # Context switch overhead
        if last_pid is not None and last_pid != p["pid"] and context_switch > 0:
            gantt.append(("CS", current_time, current_time + context_switch))
            current_time += context_switch
            start = current_time

        finish = start + p["burst_time"]
        p["start_time"] = start
        p["finish_time"] = finish
        gantt.append((p["pid"], start, finish))
        current_time = finish
        last_pid = p["pid"]

    awt, att = compute_metrics(processes)
    if verbose:
        print_results("FCFS", processes, awt, att, gantt)
    return awt, att, processes, gantt

"""
algorithms/round_robin.py
Round Robin with configurable time quantum
"""
import copy
from collections import deque
from utils.metrics import compute_metrics, print_results

DEFAULT_QUANTUM = 3


def run_rr(processes_input, quantum=DEFAULT_QUANTUM, context_switch=0.0, verbose=True):
    """
    Round Robin scheduling.
    Returns: (awt, att, processes_with_times, gantt)
    """
    processes = copy.deepcopy(processes_input)
    n = len(processes)

    # Sort by arrival time initially (ties broken by numeric pid)
    processes.sort(key=lambda p: (p["arrival_time"], int(p["pid"][1:])))

    remaining = {p["pid"]: p["burst_time"] for p in processes}
    start_times = {}
    finish_times = {}
    gantt = []

    queue = deque()
    current_time = 0
    arrived_set = set()
    idx = 0  # pointer into arrival-sorted list
    last_pid = None

    # If first process hasn't arrived at time 0, cpu is idle
    if n > 0 and processes[0]["arrival_time"] > current_time:
        gantt.append(("IDLE", current_time, processes[0]["arrival_time"]))
        current_time = processes[0]["arrival_time"]

    # Seed the queue with processes arriving up to current_time
    while idx < n and processes[idx]["arrival_time"] <= current_time:
        queue.append(processes[idx])
        arrived_set.add(processes[idx]["pid"])
        idx += 1

    while queue:
        p = queue.popleft()
        pid = p["pid"]

        # Handle context switch penalty if changing process
        if last_pid is not None and last_pid != pid and context_switch > 0:
            gantt.append(("CS", current_time, current_time + context_switch))
            current_time += context_switch
            
            # Since time advanced during CS, admit newly arrived processes now
            while idx < n and processes[idx]["arrival_time"] <= current_time:
                if processes[idx]["pid"] not in arrived_set:
                    queue.append(processes[idx])
                    arrived_set.add(processes[idx]["pid"])
                idx += 1

        if pid not in start_times:
            start_times[pid] = current_time

        run_time = min(quantum, remaining[pid])
        gantt.append((pid, current_time, current_time + run_time))
        current_time += run_time
        remaining[pid] -= run_time
        last_pid = pid

        # Admit newly arrived processes during this slice
        while idx < n and processes[idx]["arrival_time"] <= current_time:
            if processes[idx]["pid"] not in arrived_set:
                queue.append(processes[idx])
                arrived_set.add(processes[idx]["pid"])
            idx += 1

        if remaining[pid] == 0:
            finish_times[pid] = current_time
        else:
            queue.append(p)

        # If queue is empty but processes still haven't arrived
        if not queue and idx < n:
            next_arrival = processes[idx]["arrival_time"]
            gantt.append(("IDLE", current_time, next_arrival))
            current_time = next_arrival
            while idx < n and processes[idx]["arrival_time"] <= current_time:
                if processes[idx]["pid"] not in arrived_set:
                    queue.append(processes[idx])
                    arrived_set.add(processes[idx]["pid"])
                idx += 1

    # Attach timing info back to process dicts
    result = []
    for p in processes:
        pc = copy.copy(p)
        pc["start_time"] = start_times.get(p["pid"], 0)
        pc["finish_time"] = finish_times.get(p["pid"], 0)
        result.append(pc)

    awt, att = compute_metrics(result)
    if verbose:
        print_results(f"Round Robin (quantum={quantum})", result, awt, att, gantt)
    return awt, att, result, gantt

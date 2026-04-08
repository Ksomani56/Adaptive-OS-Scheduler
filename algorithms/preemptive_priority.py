"""
algorithms/preemptive_priority.py
Preemptive Priority Scheduling
"""
import copy
from utils.metrics import compute_metrics, print_results

def run_preemptive_priority(processes_input, context_switch=0.0, verbose=True):
    """
    Preemptive Priority Scheduling. Lower number = higher priority.
    Returns: (awt, att, processes_with_times, gantt)
    """
    processes = copy.deepcopy(processes_input)
    n = len(processes)
    remaining = {p["pid"]: p["burst_time"] for p in processes}
    start_times = {}
    finish_times = {}
    gantt = []
    
    current_time = 0
    completed = 0
    last_pid = None
    
    while completed < n:
        available = [
            p for p in processes 
            if p["arrival_time"] <= current_time and remaining[p["pid"]] > 0
        ]
        
        if not available:
            future_arrivals = [p["arrival_time"] for p in processes if remaining[p["pid"]] > 0]
            if future_arrivals:
                next_time = min(future_arrivals)
                gantt.append(("IDLE", current_time, next_time))
                current_time = next_time
            continue

        # Find highest priority (lowest number)
        # Tie breakers: arrival, burst, numeric pid
        target = min(
            available,
            key=lambda p: (
                p["priority"], 
                p["arrival_time"], 
                p["burst_time"], 
                int(p["pid"][1:])
            )
        )
        pid = target["pid"]
        
        # Determine the next event time
        time_to_finish = current_time + remaining[pid]
        
        future_arrivals = [
            p["arrival_time"] for p in processes 
            if p["arrival_time"] > current_time and remaining[p["pid"]] > 0
        ]
        
        next_event_time = time_to_finish
        if future_arrivals:
            next_arrival = min(future_arrivals)
            if next_arrival < time_to_finish:
                next_event_time = next_arrival
                
        run_duration = next_event_time - current_time
        
        # Process switch?
        if last_pid is not None and last_pid != pid and context_switch > 0:
            gantt.append(("CS", current_time, current_time + context_switch))
            current_time += context_switch
            last_pid = pid
            continue
            
        if pid not in start_times:
            start_times[pid] = current_time
            
        gantt.append((pid, current_time, current_time + run_duration))
        current_time += run_duration
        remaining[pid] -= run_duration
        last_pid = pid
        
        if remaining[pid] == 0:
            finish_times[pid] = current_time
            completed += 1

    result = []
    for p in processes:
        p["start_time"] = start_times.get(p["pid"], 0)
        p["finish_time"] = finish_times.get(p["pid"], 0)
        result.append(p)
        
    awt, att = compute_metrics(result)
    
    # Merge contiguous Gantt blocks
    merged_gantt = []
    for item in gantt:
        if not merged_gantt:
            merged_gantt.append(item)
        else:
            last_item = merged_gantt[-1]
            if last_item[0] == item[0] and last_item[2] == item[1]:
                merged_gantt[-1] = (item[0], last_item[1], item[2])
            else:
                merged_gantt.append(item)
                
    if verbose:
        print_results("Priority (Preemptive)", result, awt, att, merged_gantt)
        
    return awt, att, result, merged_gantt

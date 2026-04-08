"""
algorithms/srtf.py
Shortest Remaining Time First (Preemptive SJF)
"""
import copy
from utils.metrics import compute_metrics, print_results

def run_srtf(processes_input, context_switch=0.0, verbose=True):
    """
    Preemptive Shortest Remaining Time First.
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
    
    # We simulate by jumping to the next "event" (either a completion or a new arrival)
    while completed < n:
        available = [
            p for p in processes 
            if p["arrival_time"] <= current_time and remaining[p["pid"]] > 0
        ]
        
        if not available:
            # Jump to the next arriving process
            future_arrivals = [p["arrival_time"] for p in processes if remaining[p["pid"]] > 0]
            if future_arrivals:
                next_time = min(future_arrivals)
                gantt.append(("IDLE", current_time, next_time))
                current_time = next_time
            continue

        # Find process with shortest remaining time
        # Tie breaker: arrival time, then numeric pid
        target = min(
            available,
            key=lambda p: (remaining[p["pid"]], p["arrival_time"], int(p["pid"][1:]))
        )
        pid = target["pid"]
        
        # Determine the next event time
        # 1. This process finishes
        time_to_finish = current_time + remaining[pid]
        
        # 2. A new process arrives AND it has a strictly shorter burst time than our remaining time at that point
        # However, to be perfectly precise, we can just jump to the very next arrival time 
        # and re-evaluate, or find the next arrival time that *could* preempt us.
        # Let's find the nearest future arrival time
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
            # Because time advanced, we must re-evaluate who is available and who is shortest
            # so we just loop again!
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

    # Attach timing back
    result = []
    for p in processes:
        p["start_time"] = start_times.get(p["pid"], 0)
        p["finish_time"] = finish_times.get(p["pid"], 0)
        result.append(p)
        
    awt, att = compute_metrics(result)
    
    # Merge contiguous Gantt blocks of the same PID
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
        print_results("SRTF (Preemptive)", result, awt, att, merged_gantt)
        
    return awt, att, result, merged_gantt

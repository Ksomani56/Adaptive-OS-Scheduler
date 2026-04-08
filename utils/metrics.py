"""
utils/metrics.py
Shared helpers: compute scheduling metrics and render Gantt charts.
"""


def compute_metrics(processes):
    """
    Given a list of process dicts with keys:
        pid, arrival_time, burst_time, start_time, finish_time
    Returns:
        avg_waiting_time, avg_turnaround_time
    """
    n = len(processes)
    if n == 0:
        return 0.0, 0.0

    total_wt = 0
    total_tat = 0
    for p in processes:
        tat = p["finish_time"] - p["arrival_time"]
        wt = tat - p["burst_time"]
        p["turnaround_time"] = tat
        p["waiting_time"] = wt
        total_tat += tat
        total_wt += wt

    return round(total_wt / n, 4), round(total_tat / n, 4)


def print_results(algo_name, processes, awt, att, gantt):
    """Pretty-print the scheduling results."""
    header = f"\n{'='*60}\n  Algorithm : {algo_name}\n{'='*60}"
    print(header)

    # Table header
    print(f"{'PID':<8}{'Arrival':>10}{'Burst':>8}{'Start':>8}{'Finish':>8}{'TAT':>8}{'WT':>8}")
    print("-" * 60)
    for p in processes:
        print(
            f"{p['pid']:<8}"
            f"{p['arrival_time']:>10}"
            f"{p['burst_time']:>8}"
            f"{p['start_time']:>8}"
            f"{p['finish_time']:>8}"
            f"{p['turnaround_time']:>8}"
            f"{p['waiting_time']:>8}"
        )
    print("-" * 60)
    print(f"  Average Waiting Time      : {awt}")
    print(f"  Average Turnaround Time   : {att}")

    # Gantt chart
    print("\n  Gantt Chart:")
    _print_gantt(gantt)


def _print_gantt(gantt):
    """
    gantt: list of (label, start, end) tuples
    """
    if not gantt:
        return

    top = "  +"
    mid = "  |"
    bot = "  +"
    times = f"  {gantt[0][1]}"

    for label, start, end in gantt:
        width = max(len(str(label)) + 2, (end - start) * 2 + 2)
        top += "-" * width + "+"
        mid += str(label).center(width) + "|"
        bot += "-" * width + "+"
        times += str(end).rjust(width + 1)

    print(top)
    print(mid)
    print(bot)
    print(times)
    print()

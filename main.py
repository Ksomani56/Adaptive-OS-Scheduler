import sys
import os

try:
    import matplotlib.pyplot as plt
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False

from dataset.generator import generate_dataset, generate_random_processes
from ml.train import train_model
from ml.predict import predict_best_algorithm
from algorithms.fcfs import run_fcfs
from algorithms.sjf import run_sjf
from algorithms.round_robin import run_rr
from algorithms.priority import run_priority

def print_menu():
    print("\n" + "="*50)
    print(" 🧠 Adaptive OS Scheduler using Machine Learning")
    print("="*50)
    print("1. Generate Dataset (Synthetic Workloads)")
    print("2. Train Decision Tree Model")
    print("3. Adaptive Run (ML Prediction Engine)")
    print("4. Compare All Algorithms")
    print("5. Exit")
    print("="*50)

def get_user_processes():
    print("\nHow do you want to input processes?")
    print("1. Auto-generate random workload")
    print("2. Enter manually")
    choice = input("Enter choice (1/2): ").strip()
    
    if choice == '1':
        num = int(input("Enter number of processes to generate: "))
        return generate_random_processes(num)
    elif choice == '2':
        num = int(input("Enter number of processes: "))
        processes = []
        for i in range(num):
            print(f"\n--- Process {i+1} ---")
            arr = int(input("Arrival Time: "))
            burst = int(input("Burst Time: "))
            prio = int(input("Priority (lower is higher priority, default 5): ") or "5")
            processes.append({
                "pid": f"P{i+1}",
                "arrival_time": arr,
                "burst_time": burst,
                "priority": prio
            })
        return processes
    else:
        print("Invalid choice, defaulting to 5 random processes.")
        return generate_random_processes(5)

def run_adaptive():
    try:
        processes = get_user_processes()
        print("\n[ML Engine] Predicting optimal scheduler...")
        
        best_algo = predict_best_algorithm(processes)
        print(f"\n[✔️] ML Prediction: The optimal algorithm is >> {best_algo} <<")
        print("\nExecuting predicted algorithm...\n")
        
        if best_algo == "FCFS":
            run_fcfs(processes)
        elif best_algo == "SJF":
            run_sjf(processes)
        elif best_algo == "RR":
            quantum = int(input("Enter Time Quantum for RR (default 3): ") or "3")
            run_rr(processes, quantum=quantum)
        elif best_algo == "Priority":
            run_priority(processes)
        else:
            print(f"Unknown algorithm: {best_algo}")
            
    except FileNotFoundError as e:
        print(f"\nError: {e}")
        print("Please run Option 2 to train the model first.")

def plot_comparison(results_dict):
    if not MATPLOTLIB_AVAILABLE:
        print("\n(Matplotlib not installed, skipping graphical comparison)")
        return
        
    names = list(results_dict.keys())
    awt_values = [v[0] for v in results_dict.values()]
    att_values = [v[1] for v in results_dict.values()]
    
    x = range(len(names))
    width = 0.35
    
    fig, ax = plt.subplots(figsize=(10, 6))
    rects1 = ax.bar([i - width/2 for i in x], awt_values, width, label='Avg Waiting Time')
    rects2 = ax.bar([i + width/2 for i in x], att_values, width, label='Avg Turnaround Time')
    
    ax.set_ylabel('TimeUnits')
    ax.set_title('Scheduling Algorithms Comparison')
    ax.set_xticks(list(x))
    ax.set_xticklabels(names)
    ax.legend()
    
    ax.bar_label(rects1, padding=3)
    ax.bar_label(rects2, padding=3)
    
    fig.tight_layout()
    plt.show()

def run_comparison():
    processes = get_user_processes()
    print("\nRunning all algorithms...\n")
    
    results = {}
    
    awt, att, _, _ = run_fcfs(processes)
    results["FCFS"] = (awt, att)
    
    awt, att, _, _ = run_sjf(processes)
    results["SJF"] = (awt, att)
    
    awt, att, _, _ = run_priority(processes)
    results["Priority"] = (awt, att)
    
    quantum = int(input("\nEnter Time Quantum for Round Robin (default 3): ") or "3")
    awt, att, _, _ = run_rr(processes, quantum=quantum)
    results["RR"] = (awt, att)
    
    print("\n--- Summary ---")
    best_awt = min(results, key=lambda k: results[k][0])
    print(f"Best Algorithm (lowest AWT): {best_awt}")
    
    plot_comparison(results)

def main():
    while True:
        print_menu()
        choice = input("Select an option: ").strip()
        
        if choice == '1':
            generate_dataset()
        elif choice == '2':
            train_model()
        elif choice == '3':
            run_adaptive()
        elif choice == '4':
            run_comparison()
        elif choice == '5':
            print("Exiting...")
            sys.exit(0)
        else:
            print("Invalid option. Please try again.")

if __name__ == "__main__":
    main()

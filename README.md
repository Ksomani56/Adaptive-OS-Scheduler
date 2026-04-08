# Adaptive OS Scheduler using Machine Learning

A Python-based simulation that implements multiple CPU scheduling algorithms and uses a Machine Learning Decision Tree model to **select the optimal scheduling algorithm dynamically** based on process workload characteristics.

## Algorithms Implemented
- First Come First Serve (FCFS)
- Shortest Job First (SJF) — Non-preemptive
- Round Robin (RR)
- Priority Scheduling — Non-preemptive

## ML Integration
The project generates synthetic workload data and computes the Average Waiting Time (AWT) for each algorithm. A Decision Tree classifier is trained on features like:
- Average burst time
- Burst time variance
- Number of processes
- Average arrival gap

When given a new workload, the model instantly predicts which scheduling algorithm will yield the lowest AWT, bypassing the need to run and compare all algorithms manually.

## Setup

1. Install Python 3.8+
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the **Streamlit Web Application**:
```bash
streamlit run app.py
```

### Menu Options
1. **Generate Dataset (Synthetic Workloads)**: Automatically creates `scheduler_data.csv` inside the `dataset` folder with 1000 workload samples.
2. **Train Decision Tree Model**: Reads the dataset, trains a Scikit-Learn Decision Tree, and saves the model as `scheduler_model.pkl`.
3. **Adaptive Run**: Input a new process workload (manual or random). The ML model predicts the best algorithm and automatically executes it with Gantt chart visualization.
4. **Compare All**: Runs all 4 algorithms consecutively for a given workload and outputs a graphical Matplotlib Comparison (if installed) highlighting the most optimal technique.

## Target Audience
- OS Lab Evaluators
- Computer Science Students
- Academic Demonstrations

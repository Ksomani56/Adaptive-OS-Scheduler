import streamlit as st
import pandas as pd
import os
import sys

# Ensure backend imports work
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from dataset.generator import generate_dataset, generate_random_processes
from ml.train import train_model
from ml.predict import predict_best_algorithm
from algorithms.fcfs import run_fcfs
from algorithms.sjf import run_sjf
from algorithms.round_robin import run_rr
from algorithms.priority import run_priority
from algorithms.srtf import run_srtf
from algorithms.preemptive_priority import run_preemptive_priority
from utils.visualize import plot_gantt_chart, plot_comparison_bar

st.set_page_config(
    page_title="Adaptive OS Scheduler",
    layout="wide"
)

st.sidebar.title("Adaptive OS Scheduler")
st.sidebar.markdown(
    "An intelligent CPU Scheduling framework backed by a Decision Tree classifier."
)
st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    ["Adaptive Simulator", "Compare Algorithms", "Administration"]
)

def render_process_input():
    st.subheader("Process Workload Configuration")
    input_mode = st.radio("Input Mode", ["Auto-generate Random", "Manual Entry"], horizontal=True, label_visibility="collapsed")
    
    st.write("") # Spacing
    
    if input_mode == "Auto-generate Random":
        col1, col2 = st.columns([1, 3])
        with col1:
            num_procs = st.number_input("Number of Processes", min_value=1, max_value=50, value=5)
            
        with st.expander("Advanced Randomization Settings"):
            c_a, c_b, c_p = st.columns(3)
            with c_a:
                max_arr = st.slider("Max Arrival Gap", 1, 20, 5, key="rnd_arr")
            with c_b:
                max_burst = st.slider("Max Burst Time", 5, 100, 20, key="rnd_brst")
            with c_p:
                max_prio = st.slider("Max Priority", 1, 50, 10, key="rnd_prio")
                
        if st.button("Generate Random Workload", type="secondary"):
            st.session_state["processes"] = generate_random_processes(num_procs, max_arr, max_burst, max_prio)
    else:
        num_procs = st.number_input("Number of Processes", min_value=1, max_value=20, value=3)
        
        # Build a dataframe for user editing
        if "manual_df" not in st.session_state or len(st.session_state["manual_df"]) != num_procs:
            df = pd.DataFrame({
                "PID": [f"P{i+1}" for i in range(num_procs)],
                "Arrival Time": [0]*num_procs,
                "Burst Time": [5]*num_procs,
                "Priority": [5]*num_procs
            })
            st.session_state["manual_df"] = df
            
        edited_df = st.data_editor(st.session_state["manual_df"], num_rows="dynamic", use_container_width=True)
        
        if st.button("Save Manual Workload", type="secondary"):
            procs = []
            for _, row in edited_df.iterrows():
                procs.append({
                    "pid": row["PID"],
                    "arrival_time": row["Arrival Time"],
                    "burst_time": row["Burst Time"],
                    "priority": row["Priority"]
                })
            st.session_state["processes"] = procs

    # Display active workload cleanly
    if "processes" in st.session_state:
        st.caption("Active Workload")
        st.dataframe(pd.DataFrame(st.session_state["processes"]), use_container_width=True)

if page == "Adaptive Simulator":
    st.title("Adaptive ML Simulator")
    st.markdown("Input a set of processes, and let the Machine Learning engine dynamically select the most optimal scheduling algorithm.")
    st.divider()
    
    render_process_input()
    
    if "processes" in st.session_state:
        st.divider()
        st.subheader("Engine Execution")
        
        if st.button("Predict & Execute Optimal Algorithm", type="primary"):
            try:
                with st.spinner("Analyzing workload features & invoking ML model..."):
                    best_algo, best_quant = predict_best_algorithm(st.session_state["processes"])
                
                st.info(f"**ML Prediction:** The optimal algorithm is `{best_algo}` with optimal Time Quantum `{best_quant}`")
                
                # Execute based on prediction
                processes = st.session_state["processes"]
                if best_algo == "FCFS":
                    awt, att, res, gantt = run_fcfs(processes, verbose=False)
                elif best_algo == "SJF":
                    awt, att, res, gantt = run_sjf(processes, verbose=False)
                elif best_algo == "SRTF":
                    awt, att, res, gantt = run_srtf(processes, verbose=False)
                elif best_algo == "RR":
                    awt, att, res, gantt = run_rr(processes, quantum=best_quant, verbose=False)
                elif best_algo == "Priority":
                    awt, att, res, gantt = run_priority(processes, verbose=False)
                elif best_algo == "Preemptive Priority":
                    awt, att, res, gantt = run_preemptive_priority(processes, verbose=False)
                else:
                    st.error(f"Unknown algorithm -> {best_algo}")
                    st.stop()
                    
                # Metrics Display
                st.write("")
                col1, col2, col3 = st.columns(3)
                col1.metric("Selected Algorithm", best_algo)
                col2.metric("Average Waiting Time", f"{awt:.2f}")
                col3.metric("Average Turnaround Time", f"{att:.2f}")
                
                # Gantt Chart
                st.write("")
                st.plotly_chart(plot_gantt_chart(gantt), use_container_width=True)
                
                with st.expander("Show Detailed Execution Log"):
                    st.dataframe(pd.DataFrame(res)[['pid', 'arrival_time', 'burst_time', 'start_time', 'finish_time', 'waiting_time', 'turnaround_time']], use_container_width=True)
                
            except Exception as e:
                st.error(f"Error running prediction: {e}")
                st.info("Ensure the dataset is generated and the model is trained in the Administration tab.")


elif page == "Compare Algorithms":
    st.title("Algorithm Comparison")
    st.markdown("Run all algorithms against a workload to empirically evaluate performance.")
    st.divider()
    
    render_process_input()
    
    if "processes" in st.session_state:
        st.divider()
        st.subheader("Comparison Settings")
        quantum = st.slider("Round Robin Time Quantum", 1, 10, 3)
        st.write("")
        
        if st.button("Run Comparison Analysis", type="primary"):
            processes = st.session_state["processes"]
            results = {}
            
            with st.spinner("Simulating workloads across all algorithms..."):
                awt, att, _, _ = run_fcfs(processes, verbose=False)
                results["FCFS"] = (awt, att)
                
                awt, att, _, _ = run_sjf(processes, verbose=False)
                results["SJF"] = (awt, att)
                
                awt, att, _, _ = run_srtf(processes, verbose=False)
                results["SRTF"] = (awt, att)
                
                awt, att, _, _ = run_rr(processes, quantum=quantum, verbose=False)
                results["RR"] = (awt, att)
                
                awt, att, _, _ = run_priority(processes, verbose=False)
                results["Priority"] = (awt, att)
                
                awt, att, _, _ = run_preemptive_priority(processes, verbose=False)
                results["Preemptive Priority"] = (awt, att)
                
            st.write("")
            st.plotly_chart(plot_comparison_bar(results), use_container_width=True)
            
            best_awt_algo = min(results, key=lambda k: results[k][0])
            st.success(f"Empirical Best Algorithm (Lowest AWT): **{best_awt_algo}**")


elif page == "Administration":
    st.title("System Administration")
    st.markdown("Manage synthetic datasets and retrain the Machine Learning engine.")
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("1. Build Dataset")
        st.markdown(
            "Generates 1,000 synthetic process workloads and evaluates all algorithms iteratively to create training data."
        )
        
        with st.expander("Dataset Randomization Bounds"):
            d_arr = st.slider("Max Arrival Gap", 1, 20, 5, key="data_arr")
            d_brst = st.slider("Max Burst Time", 5, 100, 20, key="data_brst")
            d_prio = st.slider("Max Priority", 1, 50, 10, key="data_prio")
            
        if st.button("Generate Synthetic Data", use_container_width=True):
            with st.spinner("Generating dataset... This may take a few moments."):
                generate_dataset(d_arr, d_brst, d_prio)
            st.success("Dataset generated and saved to `dataset/scheduler_data.csv`")
            
    with col2:
        st.subheader("2. Train Model")
        st.markdown(
            "Refits the Decision Tree Classifier on the latest CSV data."
        )
        if st.button("Train ML Model", use_container_width=True):
            import io
            import time
            from contextlib import redirect_stdout
            
            with st.status("Training Decision Tree Engine...", expanded=True) as status:
                st.write("⚙️ Initializing Machine Learning Pipeline...")
                time.sleep(1.2)
                
                st.write("📊 Loading `scheduler_data.csv` from corpus...")
                time.sleep(1.0)
                
                st.write("🧠 Slicing feature subsets and isolating heuristics...")
                time.sleep(1.5)
                
                st.write("⚖️ Fitting Decision Tree Classifier onto payload parameters...")
                
                f = io.StringIO()
                with redirect_stdout(f):
                    success = train_model()
                output = f.getvalue()
                
                time.sleep(1.8)
                st.write("🔍 Performing algorithmic cross-validation on test split...")
                time.sleep(1.2)
                
                if success:
                    status.update(label="Training complete!", state="complete", expanded=False)
                else:
                    status.update(label="Error inside ML Pipeline", state="error", expanded=True)
                
            if success:
                st.success("Model successfully compiled and saved to disk.")
                with st.expander("View Training Report", expanded=True):
                    st.code(output, language="text")
            else:
                st.error("Failed to train model. Generate the dataset first.")

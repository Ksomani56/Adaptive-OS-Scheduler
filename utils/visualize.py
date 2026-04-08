import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta

def plot_gantt_chart(gantt_data, max_time=None):
    """
    gantt_data: list of tuples (label, start_time, end_time)
    max_time: optional truncation for timeline scrubbers
    Returns a Plotly Figure suitable for Streamlit (st.plotly_chart).
    """
    
    # We map time (int) to a dummy datetime so Plotly Timeline can render it.
    base_time = datetime(2000, 1, 1)
    
    filtered = []
    if max_time is not None:
        for p, s, e in gantt_data:
            if s >= max_time: continue
            filtered.append((p, s, min(e, max_time)))
    else:
        filtered = gantt_data

    df = []
    for label, start, end in filtered:
        task_label = str(label)
        # To avoid colors clashing for IDLE
        color_group = "Idle" if task_label == "IDLE" else "Process"
        
        df.append({
            "Task": "CPU", # All run on a single CPU axis
            "Start": base_time + timedelta(seconds=start),
            "Finish": base_time + timedelta(seconds=end),
            "Process": task_label,
            "Type": color_group,
            "RealStart": start,
            "RealEnd": end
        })
        
    if not df:
        # Return an empty figure with a neat title instead of crashing
        fig = go.Figure()
        fig.update_layout(title="No Processes to Show", height=300)
        return fig

    # Custom color mapping
    color_map = {"Idle": "lightgray", "Process": "royalblue"}
    
    fig = px.timeline(
        df, 
        x_start="Start", 
        x_end="Finish", 
        y="Task", 
        color="Type",
        color_discrete_map=color_map,
        text="Process",
        hover_data={"Start": False, "Finish": False, "Task": False, "Type": False, "RealStart": True, "RealEnd": True}
    )
    
    fig.update_yaxes(autorange="reversed") # Standard Gantt sequence
    
    # Force X axis to show seconds instead of dates
    # We can format the hover label to show our integer numbers
    fig.update_layout(
        xaxis=dict(
            title="Time Units",
            tickformat="%S", # formatting datetime to seconds
            # Hide the datetime ticks, we just want raw numbers, but plotly timeline forces dates.
            # So we use the hover text to show RealStart/End
        ),
        showlegend=False,
        height=300,
        margin=dict(l=20, r=20, t=40, b=20),
        title="Execution Timeline (Gantt)"
    )
    
    return fig

def plot_comparison_bar(results_dict):
    """
    results_dict: dict { "AlgorithmName": (AWT, ATT) }
    Returns a Plotly Figure.
    """
    names = list(results_dict.keys())
    awt_values = [v[0] for v in results_dict.values()]
    att_values = [v[1] for v in results_dict.values()]
    
    fig = go.Figure(data=[
        go.Bar(name='Average Waiting Time', x=names, y=awt_values, text=awt_values, textposition='auto'),
        go.Bar(name='Average Turnaround Time', x=names, y=att_values, text=att_values, textposition='auto')
    ])
    
    fig.update_layout(
        barmode='group',
        title="Performance Metrics Comparison",
        xaxis_title="Scheduling Algorithms",
        yaxis_title="Time Units",
        legend_title="Metrics"
    )
    
    return fig

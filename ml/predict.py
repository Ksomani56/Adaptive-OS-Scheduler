import os
import pickle
import sys
import pandas as pd

# Add parent directory to path to import algorithms
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dataset.generator import extract_features

MODEL_PATH = os.path.join(os.path.dirname(__file__), 'scheduler_models.pkl')

def predict_best_algorithm(processes):
    """
    Predicts the best scheduling algorithm and optimal RR quantum for the given processes.
    
    Returns: (best_algo_string, optimal_quantum_int)
    """
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(f"Model file not found at {MODEL_PATH}. Please train the model first.")
        
    with open(MODEL_PATH, 'rb') as f:
        models = pickle.load(f)
        clf = models["classifier"]
        rgr = models["regressor"]
        
    features = extract_features(processes)
    print("\n[ML Prediction Engine] Extracted Features:")
    for k, v in features.items():
        print(f"  - {k}: {v}")
        
    X_new = pd.DataFrame([{
        'avg_burst': features['avg_burst'],
        'burst_variance': features['burst_variance'],
        'num_processes': features['num_processes'],
        'avg_arrival_gap': features['avg_arrival_gap']
    }])
    
    pred_algo = clf.predict(X_new)[0]
    pred_quant = int(round(rgr.predict(X_new)[0]))
    pred_quant = max(1, min(10, pred_quant)) # Bound to [1, 10]
    
    return pred_algo, pred_quant

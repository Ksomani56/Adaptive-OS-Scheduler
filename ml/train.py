import os
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
from sklearn.metrics import accuracy_score, classification_report, mean_squared_error
import pickle

DATASET_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'dataset', 'scheduler_data.csv')
MODEL_PATH = os.path.join(os.path.dirname(__file__), 'scheduler_models.pkl')

def train_model():
    if not os.path.exists(DATASET_PATH):
        print(f"Error: Dataset not found at {DATASET_PATH}. Please generate it first.")
        return False
        
    print("Loading dataset...")
    df = pd.read_csv(DATASET_PATH)
    
    if df.empty:
        print("Error: Dataset is empty.")
        return False
        
    X = df[['avg_burst', 'burst_variance', 'num_processes', 'avg_arrival_gap']]
    y_algo = df['best_algorithm']
    y_quant = df['optimal_quantum']
    
    print("Splitting dataset...")
    X_train, X_test, ya_train, ya_test, yq_train, yq_test = train_test_split(
        X, y_algo, y_quant, test_size=0.2, random_state=42
    )
    
    print("Training Decision Tree Classifier (Algorithm)...")
    clf = DecisionTreeClassifier(random_state=42, max_depth=10)
    clf.fit(X_train, ya_train)
    
    print("Training Decision Tree Regressor (Quantum)...")
    rgr = DecisionTreeRegressor(random_state=42, max_depth=8)
    rgr.fit(X_train, yq_train)
    
    print("Evaluating models...")
    ya_pred = clf.predict(X_test)
    acc = accuracy_score(ya_test, ya_pred)
    
    yq_pred = rgr.predict(X_test)
    mse = mean_squared_error(yq_test, yq_pred)
    
    print(f"\nClassifier Accuracy: {acc * 100:.2f}%\n")
    print(f"Regressor MSE: {mse:.4f}\n")
    print("Classification Report:")
    print(classification_report(ya_test, ya_pred, zero_division=0))
    
    # Save both models in a dictionary
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    with open(MODEL_PATH, 'wb') as f:
        pickle.dump({"classifier": clf, "regressor": rgr}, f)
        
    print(f"Models saved to {MODEL_PATH}")
    return True

if __name__ == "__main__":
    train_model()

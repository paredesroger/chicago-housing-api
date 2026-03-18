# Script to generate the model artifact
import xgboost as xgb
import numpy as np
from pathlib import Path

def train_and_save():
    # Generate random dummy data (e.g., sqft, bedrooms, age)
    X = np.random.rand(100, 3) * [3000, 5, 100] 
    y = X[:, 0] * 300 + X[:, 1] * 50000 - X[:, 2] * 1000 # Dummy price logic

    model = xgb.XGBRegressor(objective="reg:squarederror", n_estimators=10)
    model.fit(X, y)
    
    # Save to the src directory so the API can access it
    current_dir = Path(__file__).parent.parent
    model_path = current_dir / "src" / "model.json"
    model.save_model(str(model_path))
    print(f"Dummy model saved to {model_path}")

if __name__ == "__main__":
    train_and_save()
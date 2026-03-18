from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
import xgboost as xgb
from pathlib import Path
from .schemas import HouseFeatures, PredictionResponse

# Define the model path
MODEL_PATH = Path(__file__).parent / "model.json"
model = xgb.XGBRegressor()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- Startup Logic ---
    if MODEL_PATH.exists():
        model.load_model(str(MODEL_PATH))
        print("Model loaded successfully.")
    else:
        raise RuntimeError("Model file not found. Please run the training script.")
    
    yield # This yields control back to FastAPI to handle requests
    
    # --- Shutdown Logic ---
    # (If we had database connections or background threads, we would close them here)
    print("Shutting down API and cleaning up resources.")

# Initialize FastAPI with the lifespan manager
app = FastAPI(title="Chicago Housing Price API", version="1.0.0", lifespan=lifespan)

@app.get("/health")
def health_check():
    """Used by load balancers/container orchestration to check status."""
    return {"status": "healthy", "model_loaded": True}

@app.post("/predict", response_model=PredictionResponse)
def predict_price(features: HouseFeatures):
    try:
        # Convert Pydantic model to format expected by XGBoost
        data = [[features.sqft, features.bedrooms, features.age]]
        prediction = model.predict(data)[0]
        return PredictionResponse(predicted_price=float(prediction))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")
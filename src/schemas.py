from pydantic import BaseModel, Field

class HouseFeatures(BaseModel):
    sqft: float = Field(..., gt=0, description="Square footage of the house")
    bedrooms: int = Field(..., gt=0, description="Number of bedrooms")
    age: float = Field(..., ge=0, description="Age of the house in years")

class PredictionResponse(BaseModel):
    predicted_price: float
    currency: str = "USD"
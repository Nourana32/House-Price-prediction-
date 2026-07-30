from pydantic import BaseModel, Field


class PredictionRequest(BaseModel):
    """Matches the feature columns used to train house_price_model.pkl."""

    location: str = Field(..., description="Locality/area name; unknown values map to 'other'")
    carpet_area_sqft: float = Field(..., gt=0, description="Carpet area in square feet")
    super_area_sqft: float = Field(..., gt=0, description="Super area in square feet")
    floor_num: int = Field(..., description="Floor number (0 = ground, -1 = basement)")
    bathroom: int = Field(..., ge=0, description="Number of bathrooms")
    balcony: int = Field(..., ge=0, description="Number of balconies")
    furnishing: str = Field(..., description='"Furnished" | "Semi-Furnished" | "Unfurnished"')
    transaction: str = Field(..., description='"New Property" | "Resale"')
    ownership: str = Field(..., description="Ownership type, e.g. 'Freehold'")
    facing: str = Field(..., description="Direction the property faces, e.g. 'East'")

    model_config = {
        "json_schema_extra": {
            "example": {
                "location": "Wakad",
                "carpet_area_sqft": 950,
                "super_area_sqft": 1100,
                "floor_num": 3,
                "bathroom": 2,
                "balcony": 1,
                "furnishing": "Semi-Furnished",
                "transaction": "Resale",
                "ownership": "Freehold",
                "facing": "East",
            }
        }
    }


class PredictionResponse(BaseModel):
    predicted_price: float


class HealthResponse(BaseModel):
    status: str

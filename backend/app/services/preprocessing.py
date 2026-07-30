import json
from pathlib import Path

import pandas as pd

from app.schemas.prediction import PredictionRequest

# Column order/names must exactly match what the notebook trained on.
NUMERIC_FEATURES = ["carpet_area_sqft", "floor_num", "bathroom", "balcony", "super_area_sqft"]
CATEGORICAL_FEATURES = ["location_grouped", "Furnishing", "Transaction", "Ownership", "facing"]
ALL_FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES


def load_allowed_locations(locations_path: str) -> set[str]:
    path = Path(locations_path)
    if not path.exists():
        return set()
    with path.open() as f:
        return set(json.load(f))


def request_to_dataframe(payload: PredictionRequest, allowed_locations: set[str]) -> pd.DataFrame:
    """Build the exact one-row DataFrame the trained pipeline expects.

    Unknown locations (not seen during training) are mapped to "other",
    mirroring the location_grouped step done in the notebook.
    """
    location_grouped = payload.location if payload.location in allowed_locations else "other"

    row = {
        "carpet_area_sqft": payload.carpet_area_sqft,
        "floor_num": payload.floor_num,
        "bathroom": payload.bathroom,
        "balcony": payload.balcony,
        "super_area_sqft": payload.super_area_sqft,
        "location_grouped": location_grouped,
        "Furnishing": payload.furnishing,
        "Transaction": payload.transaction,
        "Ownership": payload.ownership,
        "facing": payload.facing,
    }

    return pd.DataFrame([row], columns=ALL_FEATURES)

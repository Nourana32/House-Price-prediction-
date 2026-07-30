import logging

from fastapi import APIRouter, HTTPException, Request

from app.schemas.prediction import HealthResponse, PredictionRequest, PredictionResponse
from app.services.preprocessing import request_to_dataframe

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@router.get("/locations", response_model=list[str])
def get_locations(request: Request) -> list[str]:
    return sorted(request.app.state.allowed_locations)


@router.post("/predict", response_model=PredictionResponse)
def predict(payload: PredictionRequest, request: Request) -> PredictionResponse:
    model_service = request.app.state.model_service
    allowed_locations = request.app.state.allowed_locations

    try:
        row = request_to_dataframe(payload, allowed_locations)
        price = model_service.predict(row)
    except Exception as exc:  # noqa: BLE001
        logger.exception("Prediction failed")
        raise HTTPException(status_code=500, detail="Prediction failed") from exc

    return PredictionResponse(predicted_price=price)

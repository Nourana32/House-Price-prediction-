import logging

import joblib
import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


class ModelService:
    """Wraps the trained sklearn Pipeline (.pkl).

    The pipeline was trained to predict log1p(price), so predictions
    are inverted with expm1 and floored at 0.
    """

    def __init__(self, model_path: str):
        self.model_path = model_path
        self.model = None

    def load(self) -> None:
        logger.info("Loading model from %s", self.model_path)
        self.model = joblib.load(self.model_path)
        logger.info("Model loaded successfully")

    def predict(self, row: pd.DataFrame) -> float:
        if self.model is None:
            raise RuntimeError("Model is not loaded yet")

        log_pred = self.model.predict(row)
        price = float(np.expm1(log_pred)[0])
        return max(price, 0.0)

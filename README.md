# House Price Prediction — End-to-End ML Web App

Predicts the market price of a residential property in India from details
like location, area, floor, furnishing, and ownership type. A scikit-learn
regression pipeline is trained in a notebook, served by a FastAPI backend,
and consumed by a React frontend.

## Overview

1. **`notebooks/`** — cleans the raw Kaggle listings, engineers features,
   trains and compares 3 regression models, and exports the winning model
   as a pickled scikit-learn `Pipeline`.
2. **`backend/`** — a FastAPI service that loads that pipeline once at
   startup and exposes `/predict`, `/locations`, and `/health`.
3. **`frontend/`** — a React + TypeScript + Vite form that collects
   property details and shows the predicted price.

## Architecture

```
┌──────────────┐        ┌────────────────────┐        ┌────────────────────┐
│   Browser    │  HTTP  │   FastAPI backend  │  load  │  house_price_model │
│  (React app) │ ─────▶ │   /predict         │ ─────▶ │  .pkl  (sklearn    │
│  port 5173   │ ◀───── │   /locations       │        │  Pipeline)         │
└──────────────┘  JSON  │   /health          │        └────────────────────┘
                        │   port 8000        │
                        └────────────────────┘
                                 ▲
                                 │ trained by
                                 │
                        ┌────────────────────┐
                        │ notebooks/          │
                        │ house_price_model    │
                        │ .ipynb               │
                        └────────────────────┘
```

## Tech stack

| Layer     | Tech                                                        |
|-----------|--------------------------------------------------------------|
| Modeling  | pandas, numpy, scikit-learn (Pipeline + ColumnTransformer)   |
| Backend   | FastAPI, Pydantic, uvicorn                                   |
| Frontend  | React 18, TypeScript, Vite, react-router-dom                |

## Project structure

```
house-price-app/
├── notebooks/
│   └── finalprojectiti_fixed.py      # convert to .ipynb, or run as a script
├── backend/
│   ├── app/
│   │   ├── main.py                   # FastAPI app, CORS, startup model load
│   │   ├── api/routes/prediction.py  # GET /health, GET /locations, POST /predict
│   │   ├── core/config.py            # settings from .env
│   │   ├── schemas/prediction.py     # request/response models
│   │   └── services/                 # preprocessing.py, inference.py
│   ├── models/                       # house_price_model.pkl + locations.json go here
│   ├── tests/test_prediction.py
│   ├── requirements.txt, .env.example, Dockerfile
├── frontend/
│   ├── src/
│   │   ├── api/predictionClient.ts
│   │   ├── components/PredictionForm.tsx
│   │   ├── pages/HomePage.tsx | ResultPage.tsx | NotFoundPage.tsx
│   │   └── App.tsx
│   ├── package.json, vite.config.ts, .env.example
└── README.md
```

## Dataset

[House Price](https://www.kaggle.com/datasets/juhibhojani/house-price) by
Juhi Bhojani on Kaggle (~187,000 Indian property listings).

```bash
pip install kaggle
# Kaggle → Settings → API → "Create New Token", save kaggle.json to
# ~/.kaggle/ (macOS/Linux) or C:\Users\<you>\.kaggle\ (Windows)
kaggle datasets download -d juhibhojani/house-price -p notebooks/data --unzip
```

## Running the notebook

```bash
cd notebooks
pip install pandas numpy scikit-learn matplotlib seaborn joblib
python finalprojectiti_fixed.py   # or open as a notebook and run all cells
```

This produces `house_price_model.pkl` and `locations.json`. Copy both into
`backend/models/` before starting the backend.

## Backend setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # .venv\Scripts\activate on Windows
pip install -r requirements.txt
cp .env.example .env

# copy your trained artifacts here first:
#   models/house_price_model.pkl
#   models/locations.json

uvicorn app.main:app --reload
# docs at http://localhost:8000/docs
```

### Backend environment variables

| Variable          | Default                        | Purpose                          |
|--------------------|---------------------------------|-----------------------------------|
| `MODEL_PATH`       | `models/house_price_model.pkl` | Path to the trained pipeline      |
| `LOCATIONS_PATH`   | `models/locations.json`        | Allowed location list             |
| `ALLOWED_ORIGINS`  | `http://localhost:5173`        | CORS origins, comma-separated     |
| `LOG_LEVEL`        | `INFO`                          | Logging level                     |

### Run tests

```bash
pytest tests/ -v
```

## Frontend setup

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
# app at http://localhost:5173
```

### Frontend environment variables

| Variable               | Default                  | Purpose                  |
|-------------------------|---------------------------|----------------------------|
| `VITE_API_BASE_URL`    | `http://localhost:8000`  | Backend base URL           |

## API reference

### `GET /health`
```bash
curl http://localhost:8000/health
# {"status":"ok"}
```

### `GET /locations`
```bash
curl http://localhost:8000/locations
# ["Baner","Hinjewadi","Kothrud","Wakad", ...]
```

### `POST /predict`
```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "location": "Wakad",
    "carpet_area_sqft": 950,
    "super_area_sqft": 1100,
    "floor_num": 3,
    "bathroom": 2,
    "balcony": 1,
    "furnishing": "Semi-Furnished",
    "transaction": "Resale",
    "ownership": "Freehold",
    "facing": "East"
  }'
# {"predicted_price": 4632548.98}
```

## Model metrics

_Fill in with your own notebook's results after training on the real
dataset (from the comparison table your notebook prints):_

| Model               | MAE | RMSE | R² |
|----------------------|-----|------|----|
| Linear Regression    |     |      |    |
| Random Forest        |     |      |    |
| Gradient Boosting     |     |      |    |

**Chosen model:** _fill in which model won and why._

## Screenshots

_Add screenshots of the running form and result page here once you've
run the app end-to-end with your real model._

## Notes

- The backend loads the model once at startup (FastAPI lifespan), not on
  every request.
- Predictions are trained on `log1p(price)` and inverted with `expm1` at
  serving time — make sure your notebook and `inference.py` agree on this.
- Pin `scikit-learn` in `requirements.txt` to the exact version printed by
  your notebook (`sklearn.__version__`) to avoid pickle load errors.

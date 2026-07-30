# -*- coding: utf-8 -*-
"""finalprojectITI_fixed.py

Fixed version — adds the missing cleaning / feature-engineering steps
(price parsing, area parsing, floor parsing), extra EDA plots, a
predicted-vs-actual plot, a model comparison table, and a reload
sanity check, per the project guide.
"""

# !pip install -q scikit-learn pandas numpy matplotlib seaborn joblib

import pandas as pd
import numpy as np

import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split, cross_val_score

from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline

from sklearn.impute import SimpleImputer

from sklearn.preprocessing import OneHotEncoder, StandardScaler

from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor

from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score

import joblib
import json
import sklearn

# ============================================================
# 2.1  Load & Inspect
# ============================================================

df = pd.read_csv("house_prices.csv")

print("Shape:", df.shape)
print(df.head())
print(df.info())
print(df.describe())
print(df.columns.tolist())
print("Missing % per column:\n", df.isnull().mean().sort_values(ascending=False) * 100)

# ============================================================
# 2.3  Cleaning & Feature Engineering
# ============================================================

# ---- 1) Price is text -> numeric price_clean --------------------------
def parse_amount(x):
    if not isinstance(x, str):
        return None
    x = x.strip().lower()
    try:
        if "lac" in x:
            return float(x.replace("lac", "").strip()) * 1e5
        if "cr" in x:
            return float(x.replace("cr", "").strip()) * 1e7
        return float(x.replace(",", ""))
    except ValueError:
        return None


df["price_clean"] = df["Amount(in rupees)"].apply(parse_amount)
df = df.dropna(subset=["price_clean"])

print("\nRows with usable price:", df.shape[0])

# ---- 2) Areas are text -> numeric sqft ---------------------------------
def parse_area_to_sqft(x):
    """Extract a numeric area and normalise sqm -> sqft."""
    if not isinstance(x, str):
        return None
    x = x.strip().lower().replace(",", "")
    try:
        # grab the first number in the string
        num_str = ""
        for ch in x:
            if ch.isdigit() or ch == ".":
                num_str += ch
            elif num_str:
                break
        if not num_str:
            return None
        value = float(num_str)

        if "sqm" in x or "sq. m" in x or "sq m" in x:
            value *= 10.764  # sqm -> sqft
        # "sqft" / "sq. ft" / no unit -> already sqft, leave as is
        return value
    except ValueError:
        return None


df["carpet_area_sqft"] = df["Carpet Area"].apply(parse_area_to_sqft)
df["super_area_sqft"] = df["Super Area"].apply(parse_area_to_sqft)

# ---- 3) Floor: "3 out of 10" -> floor_num ------------------------------
def parse_floor(x):
    if not isinstance(x, str):
        return None
    x = x.strip().lower()
    if "ground" in x:
        return 0
    if "basement" in x:
        return -1
    try:
        first_part = x.split("out of")[0].strip()
        return float(first_part)
    except (ValueError, IndexError):
        return None


df["floor_num"] = df["Floor"].apply(parse_floor)

# ---- 4) Bathroom / Balcony -> numeric -----------------------------------
df["bathroom"] = pd.to_numeric(df["Bathroom"], errors="coerce")
df["balcony"] = pd.to_numeric(df["Balcony"], errors="coerce")

# ---- 5) High-cardinality categorical: location -> top-50 + "other" -----
top_50_locations = (
    df["location"]
    .value_counts()
    .nlargest(50)
    .index
)

df["location_grouped"] = df["location"].apply(
    lambda x: x if x in top_50_locations else "other"
)

print("\nTop locations after grouping:\n", df["location_grouped"].value_counts().head())

# ---- 6) Drop useless / now-redundant columns ---------------------------
df = df.drop(
    columns=[
        "Index",
        "Title",
        "Description",
        "Dimensions",
        "Plot Area",
        "Carpet Area",
        "Super Area",
        "Amount(in rupees)",
        "Price (in rupees)",
        "Floor",
        "Bathroom",
        "Balcony",
        "location",
    ],
    errors="ignore",
)

print("\nColumns after cleanup:", df.columns.tolist())

# ============================================================
# 2.2  Exploratory Data Analysis (EDA) -- run after price_clean exists
# ============================================================

# Plot 1: price distribution
plt.figure(figsize=(8, 5))
sns.histplot(df["price_clean"], bins=30)
plt.title("Distribution of House Prices")
plt.xlabel("Price")
plt.ylabel("Count")
plt.show()

# Plot 2: price distribution, log scale
plt.figure(figsize=(8, 5))
sns.histplot(df["price_clean"], bins=30, log_scale=True)
plt.title("Price Distribution (Log Scale)")
plt.show()

# Plot 3: price vs carpet area (scatter)
plt.figure(figsize=(8, 5))
sns.scatterplot(x=df["carpet_area_sqft"], y=df["price_clean"], alpha=0.3)
plt.title("Price vs Carpet Area")
plt.xlabel("Carpet Area (sqft)")
plt.ylabel("Price")
plt.xlim(0, df["carpet_area_sqft"].quantile(0.99))
plt.ylim(0, df["price_clean"].quantile(0.99))
plt.show()

# Plot 4: average price by top-15 locations (bar chart)
top15_avg_price = (
    df.groupby("location_grouped")["price_clean"]
    .mean()
    .sort_values(ascending=False)
    .head(15)
)
plt.figure(figsize=(10, 6))
sns.barplot(x=top15_avg_price.values, y=top15_avg_price.index)
plt.title("Average Price by Top 15 Locations")
plt.xlabel("Average Price")
plt.ylabel("Location")
plt.show()

# Plot 5: price by furnishing status (box plot)
plt.figure(figsize=(8, 5))
sns.boxplot(x=df["Furnishing"], y=df["price_clean"])
plt.title("Price by Furnishing Status")
plt.ylim(0, df["price_clean"].quantile(0.95))
plt.show()

# Plot 6: price by number of bathrooms (box plot)
plt.figure(figsize=(8, 5))
sns.boxplot(x=df["bathroom"], y=df["price_clean"])
plt.title("Price by Number of Bathrooms")
plt.ylim(0, df["price_clean"].quantile(0.95))
plt.show()

# ============================================================
# 7) Remove outliers by price-per-sqft + area bounds
# ============================================================

df["price_per_sqft"] = df["price_clean"] / df["carpet_area_sqft"]

low_limit = df["price_per_sqft"].quantile(0.01)
high_limit = df["price_per_sqft"].quantile(0.99)

df_clean = df[
    (df["price_per_sqft"] >= low_limit)
    & (df["price_per_sqft"] <= high_limit)
    & (df["carpet_area_sqft"] >= 100)
    & (df["carpet_area_sqft"] <= 15000)
].copy()

print("\nBefore outlier removal:", df.shape)
print("After outlier removal:", df_clean.shape)

# ============================================================
# 2.4  Build a Pipeline & Train
# ============================================================

numeric_features = [
    "carpet_area_sqft",
    "floor_num",
    "bathroom",
    "balcony",
    "super_area_sqft",
]

categorical_features = [
    "location_grouped",
    "Furnishing",
    "Transaction",
    "Ownership",
    "facing",
]

preprocessor = ColumnTransformer(
    transformers=[
        (
            "num",
            Pipeline([
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler()),
            ]),
            numeric_features,
        ),
        (
            "cat",
            Pipeline([
                ("imputer", SimpleImputer(strategy="most_frequent")),
                ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
            ]),
            categorical_features,
        ),
    ]
)

X = df_clean[numeric_features + categorical_features]
y = df_clean["price_clean"]

# Train on log(price); invert with expm1 at prediction time
y_log = np.log1p(y)

X_train, X_test, y_train, y_test = train_test_split(
    X, y_log, test_size=0.2, random_state=42
)

y_test_real = np.expm1(y_test)

# ---- Linear Regression (baseline) ----
lr_model = Pipeline([
    ("prep", preprocessor),
    ("model", LinearRegression()),
])
lr_model.fit(X_train, y_train)
lr_predictions = np.maximum(np.expm1(lr_model.predict(X_test)), 0)

# ---- Random Forest ----
rf_model = Pipeline([
    ("prep", preprocessor),
    ("model", RandomForestRegressor(n_estimators=200, random_state=42, n_jobs=-1)),
])
rf_model.fit(X_train, y_train)
rf_predictions = np.maximum(np.expm1(rf_model.predict(X_test)), 0)

# ---- Gradient Boosting ----
gb_model = Pipeline([
    ("prep", preprocessor),
    ("model", GradientBoostingRegressor(n_estimators=200, random_state=42)),
])
gb_model.fit(X_train, y_train)
gb_predictions = np.maximum(np.expm1(gb_model.predict(X_test)), 0)

# ============================================================
# 2.5  Evaluate
# ============================================================

models = {
    "Linear Regression": lr_predictions,
    "Random Forest": rf_predictions,
    "Gradient Boosting": gb_predictions,
}

comparison_rows = []
for name, pred in models.items():
    mae = mean_absolute_error(y_test_real, pred)
    rmse = root_mean_squared_error(y_test_real, pred)
    r2 = r2_score(y_test_real, pred)
    comparison_rows.append({"Model": name, "MAE": mae, "RMSE": rmse, "R2": r2})
    print(f"\n{name}")
    print("MAE:", mae)
    print("RMSE:", rmse)
    print("R2:", r2)

comparison_table = pd.DataFrame(comparison_rows).sort_values("R2", ascending=False)
print("\nModel comparison table:\n", comparison_table)

# Predicted vs actual scatter plot for the best model (by R2)
best_name = comparison_table.iloc[0]["Model"]
best_predictions = models[best_name]

plt.figure(figsize=(8, 8))
plt.scatter(y_test_real, best_predictions, alpha=0.3)
max_val = max(y_test_real.max(), best_predictions.max())
plt.plot([0, max_val], [0, max_val], color="red", linestyle="--")
plt.title(f"Predicted vs Actual Price ({best_name})")
plt.xlabel("Actual Price")
plt.ylabel("Predicted Price")
plt.show()

# Optional: 5-fold cross-validation on the best model (on log target, neg RMSE)
best_model_map = {
    "Linear Regression": lr_model,
    "Random Forest": rf_model,
    "Gradient Boosting": gb_model,
}
best_model = best_model_map[best_name]

cv_scores = cross_val_score(
    best_model, X, y_log, cv=5, scoring="neg_root_mean_squared_error"
)
print(f"\n{best_name} 5-fold CV RMSE (log scale): {-cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")

# ============================================================
# 2.6  Export the Model
# ============================================================

joblib.dump(best_model, "house_price_model.pkl")

# Sanity check: reload and predict one sample
loaded = joblib.load("house_price_model.pkl")
sample = X_test.iloc[[0]]
reloaded_pred_log = loaded.predict(sample)
reloaded_pred_price = np.expm1(reloaded_pred_log)
print("\nReloaded model prediction (price):", reloaded_pred_price)
print("Actual price for that sample:", y_test_real.iloc[0])

allowed_locations = sorted(df_clean["location_grouped"].unique().tolist())

with open("locations.json", "w") as f:
    json.dump(allowed_locations, f)

print(f"\nBest model: {best_name}")
print("scikit-learn version used for training:", sklearn.__version__)
print("Best model saved successfully as house_price_model.pkl")

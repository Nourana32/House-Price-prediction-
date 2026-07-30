import { useLocation, useNavigate } from "react-router-dom";
import type { PredictionRequest } from "../types/prediction";

interface ResultState {
  predictedPrice: number;
  form: PredictionRequest;
}

function formatIndianPrice(value: number): string {
  if (value >= 1e7) return `₹${(value / 1e7).toFixed(2)} Cr`;
  if (value >= 1e5) return `₹${(value / 1e5).toFixed(2)} Lac`;
  return `₹${value.toLocaleString("en-IN")}`;
}

export default function ResultPage() {
  const location = useLocation();
  const navigate = useNavigate();
  const state = location.state as ResultState | undefined;

  if (!state) {
    return (
      <main className="page">
        <div className="ledger-card">
          <h1>No estimate to show</h1>
          <p className="subhead">Fill out the form first to get a valuation.</p>
          <button className="submit-button" onClick={() => navigate("/")}>
            Back to form
          </button>
        </div>
      </main>
    );
  }

  const { predictedPrice, form } = state;

  return (
    <main className="page">
      <div className="ledger-card result-card">
        <span className="eyebrow">Estimated value</span>
        <p className="price-figure">{formatIndianPrice(predictedPrice)}</p>
        <p className="price-raw">₹{Math.round(predictedPrice).toLocaleString("en-IN")}</p>

        <dl className="summary-list">
          <div>
            <dt>Location</dt>
            <dd>{form.location}</dd>
          </div>
          <div>
            <dt>Carpet area</dt>
            <dd>{form.carpet_area_sqft} sqft</dd>
          </div>
          <div>
            <dt>Super area</dt>
            <dd>{form.super_area_sqft} sqft</dd>
          </div>
          <div>
            <dt>Floor</dt>
            <dd>{form.floor_num}</dd>
          </div>
          <div>
            <dt>Bathrooms / Balconies</dt>
            <dd>
              {form.bathroom} / {form.balcony}
            </dd>
          </div>
          <div>
            <dt>Furnishing</dt>
            <dd>{form.furnishing}</dd>
          </div>
        </dl>

        <button className="submit-button" onClick={() => navigate("/")}>
          Value another property
        </button>
      </div>
    </main>
  );
}

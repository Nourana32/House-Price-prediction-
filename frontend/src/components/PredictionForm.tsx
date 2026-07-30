import { useEffect, useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { getLocations, predictPrice, ApiError } from "../api/predictionClient";
import {
  FURNISHING_OPTIONS,
  TRANSACTION_OPTIONS,
  OWNERSHIP_OPTIONS,
  FACING_OPTIONS,
  type PredictionRequest,
} from "../types/prediction";

type FormState = {
  location: string;
  carpet_area_sqft: string;
  super_area_sqft: string;
  floor_num: string;
  bathroom: string;
  balcony: string;
  furnishing: string;
  transaction: string;
  ownership: string;
  facing: string;
};

const initialState: FormState = {
  location: "",
  carpet_area_sqft: "",
  super_area_sqft: "",
  floor_num: "",
  bathroom: "",
  balcony: "",
  furnishing: FURNISHING_OPTIONS[0],
  transaction: TRANSACTION_OPTIONS[0],
  ownership: OWNERSHIP_OPTIONS[0],
  facing: FACING_OPTIONS[0],
};

export default function PredictionForm() {
  const navigate = useNavigate();
  const [form, setForm] = useState<FormState>(initialState);
  const [locations, setLocations] = useState<string[]>([]);
  const [locationsError, setLocationsError] = useState(false);
  const [errors, setErrors] = useState<Partial<Record<keyof FormState, string>>>({});
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    getLocations()
      .then(setLocations)
      .catch(() => setLocationsError(true));
  }, []);

  function update<K extends keyof FormState>(key: K, value: string) {
    setForm((prev) => ({ ...prev, [key]: value }));
  }

  function validate(): boolean {
    const next: Partial<Record<keyof FormState, string>> = {};

    if (!form.location.trim()) next.location = "Pick a location.";
    if (!form.carpet_area_sqft || Number(form.carpet_area_sqft) <= 0)
      next.carpet_area_sqft = "Enter a carpet area greater than 0.";
    if (!form.super_area_sqft || Number(form.super_area_sqft) <= 0)
      next.super_area_sqft = "Enter a super area greater than 0.";
    if (form.floor_num === "" || Number.isNaN(Number(form.floor_num)))
      next.floor_num = "Enter a floor number.";
    if (form.bathroom === "" || Number(form.bathroom) < 0)
      next.bathroom = "Enter the number of bathrooms.";
    if (form.balcony === "" || Number(form.balcony) < 0)
      next.balcony = "Enter the number of balconies.";

    setErrors(next);
    return Object.keys(next).length === 0;
  }

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setSubmitError(null);

    if (!validate()) return;

    const payload: PredictionRequest = {
      location: form.location,
      carpet_area_sqft: Number(form.carpet_area_sqft),
      super_area_sqft: Number(form.super_area_sqft),
      floor_num: Number(form.floor_num),
      bathroom: Number(form.bathroom),
      balcony: Number(form.balcony),
      furnishing: form.furnishing,
      transaction: form.transaction,
      ownership: form.ownership,
      facing: form.facing,
    };

    setLoading(true);
    try {
      const result = await predictPrice(payload);
      navigate("/result", { state: { predictedPrice: result.predicted_price, form: payload } });
    } catch (err) {
      const message = err instanceof ApiError ? err.message : "Something went wrong. Try again.";
      setSubmitError(message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <form className="valuation-form" onSubmit={handleSubmit} noValidate>
      <div className="form-grid">
        <label className="field">
          <span className="field-label">Location</span>
          {locationsError ? (
            <input
              type="text"
              value={form.location}
              onChange={(e) => update("location", e.target.value)}
              placeholder="e.g. Wakad"
            />
          ) : (
            <select value={form.location} onChange={(e) => update("location", e.target.value)}>
              <option value="" disabled>
                Select a location
              </option>
              {locations.map((loc) => (
                <option key={loc} value={loc}>
                  {loc}
                </option>
              ))}
            </select>
          )}
          {errors.location && <span className="field-error">{errors.location}</span>}
        </label>

        <label className="field">
          <span className="field-label">Carpet area (sqft)</span>
          <input
            type="number"
            min="1"
            value={form.carpet_area_sqft}
            onChange={(e) => update("carpet_area_sqft", e.target.value)}
            placeholder="950"
          />
          {errors.carpet_area_sqft && <span className="field-error">{errors.carpet_area_sqft}</span>}
        </label>

        <label className="field">
          <span className="field-label">Super area (sqft)</span>
          <input
            type="number"
            min="1"
            value={form.super_area_sqft}
            onChange={(e) => update("super_area_sqft", e.target.value)}
            placeholder="1100"
          />
          {errors.super_area_sqft && <span className="field-error">{errors.super_area_sqft}</span>}
        </label>

        <label className="field">
          <span className="field-label">Floor</span>
          <input
            type="number"
            value={form.floor_num}
            onChange={(e) => update("floor_num", e.target.value)}
            placeholder="3 (0 = ground, -1 = basement)"
          />
          {errors.floor_num && <span className="field-error">{errors.floor_num}</span>}
        </label>

        <label className="field">
          <span className="field-label">Bathrooms</span>
          <input
            type="number"
            min="0"
            value={form.bathroom}
            onChange={(e) => update("bathroom", e.target.value)}
            placeholder="2"
          />
          {errors.bathroom && <span className="field-error">{errors.bathroom}</span>}
        </label>

        <label className="field">
          <span className="field-label">Balconies</span>
          <input
            type="number"
            min="0"
            value={form.balcony}
            onChange={(e) => update("balcony", e.target.value)}
            placeholder="1"
          />
          {errors.balcony && <span className="field-error">{errors.balcony}</span>}
        </label>

        <label className="field">
          <span className="field-label">Furnishing</span>
          <select value={form.furnishing} onChange={(e) => update("furnishing", e.target.value)}>
            {FURNISHING_OPTIONS.map((opt) => (
              <option key={opt} value={opt}>
                {opt}
              </option>
            ))}
          </select>
        </label>

        <label className="field">
          <span className="field-label">Transaction</span>
          <select value={form.transaction} onChange={(e) => update("transaction", e.target.value)}>
            {TRANSACTION_OPTIONS.map((opt) => (
              <option key={opt} value={opt}>
                {opt}
              </option>
            ))}
          </select>
        </label>

        <label className="field">
          <span className="field-label">Ownership</span>
          <select value={form.ownership} onChange={(e) => update("ownership", e.target.value)}>
            {OWNERSHIP_OPTIONS.map((opt) => (
              <option key={opt} value={opt}>
                {opt}
              </option>
            ))}
          </select>
        </label>

        <label className="field">
          <span className="field-label">Facing</span>
          <select value={form.facing} onChange={(e) => update("facing", e.target.value)}>
            {FACING_OPTIONS.map((opt) => (
              <option key={opt} value={opt}>
                {opt}
              </option>
            ))}
          </select>
        </label>
      </div>

      {submitError && <p className="submit-error">{submitError}</p>}

      <button type="submit" className="submit-button" disabled={loading}>
        {loading ? "Valuing property…" : "Get estimate"}
      </button>
    </form>
  );
}

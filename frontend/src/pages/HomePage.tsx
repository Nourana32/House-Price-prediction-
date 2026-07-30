import PredictionForm from "../components/PredictionForm";

export default function HomePage() {
  return (
    <main className="page">
      <div className="ledger-card">
        <span className="eyebrow">Property valuation</span>
        <h1>What's this place actually worth?</h1>
        <p className="subhead">
          Enter the details below and the model will estimate a fair market price
          based on comparable listings.
        </p>
        <PredictionForm />
      </div>
    </main>
  );
}

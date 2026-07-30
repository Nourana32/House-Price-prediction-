import { Link } from "react-router-dom";

export default function NotFoundPage() {
  return (
    <main className="page">
      <div className="ledger-card">
        <span className="eyebrow">404</span>
        <h1>This address doesn't exist</h1>
        <p className="subhead">Check the URL, or head back to the valuation form.</p>
        <Link className="submit-button" to="/">
          Back home
        </Link>
      </div>
    </main>
  );
}

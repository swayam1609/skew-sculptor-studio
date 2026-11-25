
import React, { useState } from "react";

function RegimeAnalysis() {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const sampleData = Array.from({ length: 100 }, (_, index) => {
    const realizedVolatility =
      0.15 +
      0.05 * Math.sin(index / 8) +
      (index >= 35 && index <= 55 ? 0.18 : 0) +
      (index >= 75 ? 0.08 : 0);

    const skewSlope =
      -0.08 +
      0.025 * Math.sin(index / 6) +
      (index >= 35 && index <= 55 ? -0.09 : 0);

    return {
      date: index + 1,
      realized_volatility: realizedVolatility,
      skew_slope: skewSlope,
    };
  });

  const analyzeRegimes = async () => {
    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch("http://127.0.0.1:8000/api/regimes", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          data: sampleData,
          volatility_column: "realized_volatility",
          skew_column: "skew_slope",
          volatility_quantile: 0.75,
          skew_quantile: 0.75,
        }),
      });

      if (!response.ok) {
        throw new Error("Regime analysis request failed.");
      }

      const data = await response.json();
      setResult(data);
    } catch (err) {
      setError(err.message || "Unable to classify market regimes.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="chart-section">
      <h2>Market Regime Analysis</h2>

      <p>
        Classify observations using realized volatility and the absolute
        skew slope. Thresholds are estimated from the selected sample.
      </p>

      <button onClick={analyzeRegimes} disabled={loading}>
        {loading ? "Analyzing..." : "Classify Market Regimes"}
      </button>

      {error && <p className="error-message">{error}</p>}

      {result && (
        <div className="regime-results">
          <h3>Regime Summary</h3>

          <table>
            <thead>
              <tr>
                <th>Regime</th>
                <th>Observations</th>
                <th>Percentage</th>
              </tr>
            </thead>

            <tbody>
              {result.summary.map((item) => (
                <tr key={item.regime}>
                  <td>{item.regime}</td>
                  <td>{item.observations}</td>
                  <td>{Number(item.percentage).toFixed(2)}%</td>
                </tr>
              ))}
            </tbody>
          </table>

          <h3>Classified Observations</h3>

          <div className="regime-observations">
            {result.data.map((item) => (
              <div
                className="regime-observation"
                key={item.date}
                title={`Observation ${item.date}: ${item.regime}`}
              >
                <span>{item.date}</span>
                <strong>{item.regime}</strong>
              </div>
            ))}
          </div>
        </div>
      )}

      <p className="chart-note">
        Demonstration uses synthetic observations. This is a historical
        threshold-based classifier, not a predictive machine-learning model.
      </p>
    </section>
  );
}

export default RegimeAnalysis;

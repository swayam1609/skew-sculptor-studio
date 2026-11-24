
import React, { useState } from "react";

function CalibrationPanel() {
  const [optionType, setOptionType] = useState("asian");
  const [spotPrice, setSpotPrice] = useState(100);
  const [strikePrice, setStrikePrice] = useState(100);
  const [marketPrice, setMarketPrice] = useState(5.82);
  const [maturity, setMaturity] = useState(1);
  const [interestRate, setInterestRate] = useState(0.05);
  const [volatility, setVolatility] = useState(0.20);

  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleCalibration() {
    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch(
        "http://127.0.0.1:8000/api/calibrate",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            option_type: optionType,
            spot_price: Number(spotPrice),
            strike_price: Number(strikePrice),
            market_price: Number(marketPrice),
            maturity: Number(maturity),
            interest_rate: Number(interestRate),
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Calibration failed.");
      }

      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="chart-section">
      <h2>Volatility Calibration</h2>
      <p>
        Estimate the implied volatility that matches a target market option price.
      </p>

      <div className="calibration-form">
        <label>
          Option Model
          <select
            value={optionType}
            onChange={(event) => setOptionType(event.target.value)}
          >
            <option value="asian">Asian</option>
            <option value="lookback">Lookback</option>
            <option value="barrier">Barrier</option>
          </select>
        </label>

        <label>
          Spot Price
          <input
            type="number"
            value={spotPrice}
            onChange={(event) => setSpotPrice(event.target.value)}
          />
        </label>

        <label>
          Strike Price
          <input
            type="number"
            value={strikePrice}
            onChange={(event) => setStrikePrice(event.target.value)}
          />
        </label>

        <label>
          Market Option Price
          <input
            type="number"
            value={marketPrice}
            onChange={(event) => setMarketPrice(event.target.value)}
          />
        </label>

        <label>
          Maturity (Years)
          <input
            type="number"
            step="0.1"
            value={maturity}
            onChange={(event) => setMaturity(event.target.value)}
          />
        </label>

        <label>
          Interest Rate
          <input
            type="number"
            step="0.01"
            value={interestRate}
            onChange={(event) => setInterestRate(event.target.value)}
          />
        </label>
      </div>

      <button onClick={handleCalibration} disabled={loading}>
        {loading ? "Calibrating..." : "Calibrate Volatility"}
      </button>

      {error && <p className="error-message">{error}</p>}

      {result && (
        <div className="calibration-result">
          <h3>Calibration Result</h3>
          <p>
            Implied Volatility:{" "}
            <strong>
              {(result.calibrated_volatility * 100).toFixed(2)}%
            </strong>
          </p>
          <p>
            Model Price: {Number(result.model_price).toFixed(4)}
          </p>
        </div>
      )}
    </section>
  );
}

export default CalibrationPanel;

import React, { useEffect, useState } from "react";

const sampleOptionsData = [
    { strike: 80, maturity: 0.25, implied_volatility: 0.28 },
    { strike: 90, maturity: 0.25, implied_volatility: 0.23 },
    { strike: 100, maturity: 0.25, implied_volatility: 0.20 },
    { strike: 110, maturity: 0.25, implied_volatility: 0.21 },
    { strike: 120, maturity: 0.25, implied_volatility: 0.24 },

    { strike: 80, maturity: 0.5, implied_volatility: 0.27 },
    { strike: 90, maturity: 0.5, implied_volatility: 0.22 },
    { strike: 100, maturity: 0.5, implied_volatility: 0.19 },
    { strike: 110, maturity: 0.5, implied_volatility: 0.20 },
    { strike: 120, maturity: 0.5, implied_volatility: 0.23 },

    { strike: 80, maturity: 1.0, implied_volatility: 0.26 },
    { strike: 90, maturity: 1.0, implied_volatility: 0.21 },
    { strike: 100, maturity: 1.0, implied_volatility: 0.18 },
    { strike: 110, maturity: 1.0, implied_volatility: 0.19 },
    { strike: 120, maturity: 1.0, implied_volatility: 0.22 }
];

function SurfaceViewer() {
    const [surfaceData, setSurfaceData] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    useEffect(() => {
        async function loadSurface() {
            try {
                const response = await fetch(
                    "http://127.0.0.1:8000/api/volatility-surface",
                    {
                        method: "POST",
                        headers: {
                            "Content-Type": "application/json"
                        },
                        body: JSON.stringify({
                            spot_price: 100,
                            options_data: sampleOptionsData
                        })
                    }
                );

                if (!response.ok) {
                    throw new Error("Backend could not calculate the surface.");
                }

                const result = await response.json();
                setSurfaceData(result);
            } catch (err) {
                setError(err.message);
            } finally {
                setLoading(false);
            }
        }

        loadSurface();
    }, []);

    return (
        <section className="surface-viewer">
            <div className="section-heading">
                <h2>Implied Volatility Surface</h2>
                <p>
                    View how implied volatility changes across
                    strike prices and maturities.
                </p>
            </div>

            <div className="surface-placeholder">
                {loading && <p>Loading volatility surface...</p>}

                {error && <p>{error}</p>}

                {surfaceData && (
                    <div style={{ width: "100%", overflowX: "auto" }}>
                        <p style={{ marginBottom: "15px" }}>
                            Demonstration data — spot price: 100
                        </p>

                        <table
                            style={{
                                width: "100%",
                                borderCollapse: "collapse",
                                textAlign: "center"
                            }}
                        >
                            <thead>
                                <tr>
                                    <th style={{ padding: "10px" }}>
                                        Moneyness
                                    </th>

                                    {surfaceData.maturities.map((maturity, index) => (
                                        <th key={index} style={{ padding: "10px" }}>
                                            {Number(maturity).toFixed(2)} years
                                        </th>
                                    ))}
                                </tr>
                            </thead>

                            <tbody>
                                {surfaceData.moneyness.map((value, rowIndex) => (
                                    <tr key={rowIndex}>
                                        <td style={{ padding: "8px" }}>
                                            {Number(value).toFixed(2)}
                                        </td>

                                        {surfaceData.maturities.map((maturity, columnIndex) => (
                                            <td
                                                key={columnIndex}
                                                style={{ padding: "8px" }}
                                            >
                                                {(surfaceData.volatility[rowIndex][columnIndex] * 100).toFixed(2)}%
                                            </td>
                                        ))}
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                )}
            </div>
        </section>
    );
}

export default SurfaceViewer;

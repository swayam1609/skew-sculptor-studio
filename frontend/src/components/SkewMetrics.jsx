
import React, { useEffect, useState } from "react";

import {
    ResponsiveContainer,
    LineChart,
    Line,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    Legend
} from "recharts";

// Demonstration option data with signed option deltas.
const sampleOptionsData = [
    // 3-month maturity
    { maturity: 0.25, delta: -0.50, implied_volatility: 0.20 },
    { maturity: 0.25, delta: -0.25, implied_volatility: 0.25 },
    { maturity: 0.25, delta: 0.25, implied_volatility: 0.22 },
    { maturity: 0.25, delta: 0.50, implied_volatility: 0.19 },

    // 6-month maturity
    { maturity: 0.50, delta: -0.50, implied_volatility: 0.19 },
    { maturity: 0.50, delta: -0.25, implied_volatility: 0.23 },
    { maturity: 0.50, delta: 0.25, implied_volatility: 0.21 },
    { maturity: 0.50, delta: 0.50, implied_volatility: 0.18 },

    // 12-month maturity
    { maturity: 1.00, delta: -0.50, implied_volatility: 0.18 },
    { maturity: 1.00, delta: -0.25, implied_volatility: 0.22 },
    { maturity: 1.00, delta: 0.25, implied_volatility: 0.20 },
    { maturity: 1.00, delta: 0.50, implied_volatility: 0.17 }
];

function SkewMetrics() {
    const [metrics, setMetrics] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    useEffect(() => {
        async function loadSkewMetrics() {
            try {
                const response = await fetch(
                    "http://127.0.0.1:8000/api/skew-metrics",
                    {
                        method: "POST",
                        headers: {
                            "Content-Type": "application/json"
                        },
                        body: JSON.stringify({
                            options_data: sampleOptionsData
                        })
                    }
                );

                const data = await response.json();

                if (!response.ok) {
                    throw new Error(
                        data.detail || "Could not calculate skew metrics."
                    );
                }

                if (!Array.isArray(data.metrics)) {
                    throw new Error("Invalid skew metrics response.");
                }

                setMetrics(data.metrics);

            } catch (err) {
                setError(err.message);
            } finally {
                setLoading(false);
            }
        }

        loadSkewMetrics();
    }, []);

    return (
        <section className="chart-section">

            <h2>Volatility Skew Metrics</h2>

            <p>
                Measure 25-delta risk reversal, butterfly spreads,
                and skew slope across different option maturities.
            </p>

            {loading && (
                <p>Calculating volatility skew metrics...</p>
            )}

            {error && (
                <p className="error-message">{error}</p>
            )}

            {!loading && !error && metrics.length > 0 && (
                <>
                    <div className="surface-placeholder">
                        <table
                            style={{
                                width: "100%",
                                minWidth: "750px",
                                borderCollapse: "collapse",
                                textAlign: "center"
                            }}
                        >
                            <thead>
                                <tr>
                                    <th>Maturity</th>
                                    <th>25D Call IV</th>
                                    <th>25D Put IV</th>
                                    <th>ATM IV</th>
                                    <th>Risk Reversal</th>
                                    <th>Butterfly</th>
                                    <th>Skew Slope</th>
                                </tr>
                            </thead>

                            <tbody>
                                {metrics.map((item, index) => (
                                    <tr key={index}>
                                        <td>
                                            {Number(item.maturity).toFixed(2)} years
                                        </td>

                                        <td>
                                            {(item.call_25d_iv * 100).toFixed(2)}%
                                        </td>

                                        <td>
                                            {(item.put_25d_iv * 100).toFixed(2)}%
                                        </td>

                                        <td>
                                            {(item.atm_iv * 100).toFixed(2)}%
                                        </td>

                                        <td>
                                            {(item.risk_reversal * 100).toFixed(2)}%
                                        </td>

                                        <td>
                                            {(item.butterfly * 100).toFixed(2)}%
                                        </td>

                                        <td>
                                            {(item.skew_slope * 100).toFixed(2)}%
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>

                    <h3 style={{ marginTop: "30px" }}>
                        Risk Reversal and Butterfly
                    </h3>

                    <ResponsiveContainer width="100%" height={320}>
                        <LineChart
                            data={metrics}
                            margin={{
                                top: 15,
                                right: 25,
                                left: 15,
                                bottom: 20
                            }}
                        >
                            <CartesianGrid strokeDasharray="3 3" />

                            <XAxis
                                dataKey="maturity"
                                tickFormatter={(value) =>
                                    `${Number(value).toFixed(2)}Y`
                                }
                            />

                            <YAxis
                                tickFormatter={(value) =>
                                    `${(value * 100).toFixed(1)}%`
                                }
                            />

                            <Tooltip
                                formatter={(value) =>
                                    `${(Number(value) * 100).toFixed(2)}%`
                                }
                                labelFormatter={(value) =>
                                    `Maturity: ${value} years`
                                }
                            />

                            <Legend />

                            <Line
                                type="monotone"
                                dataKey="risk_reversal"
                                name="Risk Reversal"
                                stroke="#38bdf8"
                                strokeWidth={2.5}
                                dot={{ r: 4 }}
                            />

                            <Line
                                type="monotone"
                                dataKey="butterfly"
                                name="Butterfly"
                                stroke="#f59e0b"
                                strokeWidth={2.5}
                                dot={{ r: 4 }}
                            />
                        </LineChart>
                    </ResponsiveContainer>

                    <p style={{ fontSize: "13px", color: "#94a3b8" }}>
                        Risk Reversal = 25D Call IV − 25D Put IV.
                        Butterfly = Average 25D IV − ATM IV.
                        Values are calculated using linear interpolation
                        of the supplied demonstration observations.
                    </p>
                </>
            )}

        </section>
    );
}

export default SkewMetrics;


import React, { useState } from "react";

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

const sampleOptionsData = [
    { strike: 80, maturity: 0.5, implied_volatility: 0.25 },
    { strike: 90, maturity: 0.5, implied_volatility: 0.22 },
    { strike: 100, maturity: 0.5, implied_volatility: 0.19 },
    { strike: 110, maturity: 0.5, implied_volatility: 0.20 },
    { strike: 120, maturity: 0.5, implied_volatility: 0.23 }
];

function SmileDynamics() {
    const [method, setMethod] = useState("sticky_strike");
    const [newSpot, setNewSpot] = useState(105);

    const [dynamics, setDynamics] = useState([]);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");

    async function calculateDynamics() {
        setLoading(true);
        setError("");
        setDynamics([]);

        try {
            const response = await fetch(
                "http://127.0.0.1:8000/api/smile-dynamics",
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        options_data: sampleOptionsData,
                        old_spot: 100,
                        new_spot: Number(newSpot),
                        risk_free_rate: 0.05,
                        dividend_yield: 0,
                        option_type: "call",
                        method: method
                    })
                }
            );

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.detail || "Could not calculate smile dynamics."
                );
            }

            if (!Array.isArray(data.dynamics)) {
                throw new Error("Invalid smile dynamics response.");
            }

            setDynamics(data.dynamics);

        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    }

    const chartData = dynamics.map(item => ({
        strike: item.strike,
        original: item.original_iv * 100,
        adjusted: item.adjusted_iv * 100
    }));

    return (
        <section className="chart-section">

            <h2>Volatility Smile Dynamics</h2>

            <p>
                Examine how the implied volatility smile changes
                when the underlying asset price moves.
            </p>

            <div className="calibration-form">

                <label>
                    Smile Adjustment Method
                    <select
                        value={method}
                        onChange={(event) => setMethod(event.target.value)}
                    >
                        <option value="sticky_strike">Sticky Strike</option>
                        <option value="sticky_delta">Sticky Delta</option>
                    </select>
                </label>

                <label>
                    Original Spot Price
                    <input
                        type="number"
                        value={100}
                        disabled
                    />
                </label>

                <label>
                    New Spot Price
                    <input
                        type="number"
                        min="1"
                        value={newSpot}
                        onChange={(event) => setNewSpot(event.target.value)}
                    />
                </label>

            </div>

            <button
                onClick={calculateDynamics}
                disabled={loading || Number(newSpot) <= 0}
            >
                {loading ? "Calculating..." : "Calculate Smile Dynamics"}
            </button>

            {error && (
                <p className="error-message">{error}</p>
            )}

            {chartData.length > 0 && (
                <>
                    <h3 style={{ marginTop: "28px" }}>
                        Original and Adjusted Volatility Smile
                    </h3>

                    <ResponsiveContainer width="100%" height={350}>
                        <LineChart
                            data={chartData}
                            margin={{
                                top: 15,
                                right: 25,
                                left: 15,
                                bottom: 20
                            }}
                        >
                            <CartesianGrid strokeDasharray="3 3" />

                            <XAxis
                                dataKey="strike"
                                type="number"
                                domain={["dataMin", "dataMax"]}
                                label={{
                                    value: "Strike Price",
                                    position: "insideBottom",
                                    offset: -10
                                }}
                            />

                            <YAxis
                                tickFormatter={(value) =>
                                    `${Number(value).toFixed(1)}%`
                                }
                            />

                            <Tooltip
                                formatter={(value) =>
                                    `${Number(value).toFixed(2)}%`
                                }
                            />

                            <Legend />

                            <Line
                                type="monotone"
                                dataKey="original"
                                name="Original IV"
                                stroke="#38bdf8"
                                strokeWidth={2.5}
                                dot={{ r: 4 }}
                            />

                            <Line
                                type="monotone"
                                dataKey="adjusted"
                                name="Adjusted IV"
                                stroke="#f59e0b"
                                strokeWidth={2.5}
                                dot={{ r: 4 }}
                            />

                        </LineChart>
                    </ResponsiveContainer>

                    <p style={{ fontSize: "13px", color: "#94a3b8" }}>
                        {method === "sticky_strike"
                            ? "Sticky strike keeps implied volatility unchanged at each strike."
                            : "Sticky delta adjusts implied volatility using the original smile and the recalculated option deltas."}
                    </p>
                </>
            )}

        </section>
    );
}

export default SmileDynamics;

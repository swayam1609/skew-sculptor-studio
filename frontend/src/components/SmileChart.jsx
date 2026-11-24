
import React, { useEffect, useState } from "react";

import {
    LineChart,
    Line,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    ResponsiveContainer
} from "recharts";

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

function SmileChart() {
    const [chartData, setChartData] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    useEffect(() => {
        async function loadSmile() {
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
                    throw new Error(
                        "Could not load volatility smile."
                    );
                }

                const result = await response.json();

                if (
                    !result.maturities?.length ||
                    !result.moneyness?.length ||
                    !result.volatility?.length
                ) {
                    throw new Error(
                        "Invalid volatility surface data received."
                    );
                }

                const maturityIndex = result.maturities.reduce(
                    (closestIndex, maturity, index) => {
                        return Math.abs(maturity - 0.5) <
                            Math.abs(
                                result.maturities[closestIndex] - 0.5
                            )
                            ? index
                            : closestIndex;
                    },
                    0
                );

                const smile = result.moneyness.map(
                    (value, index) => ({
                        moneyness: Number(value),
                        volatility:
                            result.volatility[index][maturityIndex] * 100
                    })
                );

                setChartData(smile);

            } catch (err) {
                setError(err.message);
            } finally {
                setLoading(false);
            }
        }

        loadSmile();
    }, []);

    return (
        <section className="smile-chart">

            <div className="section-heading">
                <h2>Volatility Smile</h2>

                <p>
                    Examine the relationship between moneyness
                    and implied volatility at approximately six months.
                </p>
            </div>

            <div className="chart-placeholder">

                {loading && (
                    <p>Loading volatility smile...</p>
                )}

                {error && (
                    <p className="error-message">{error}</p>
                )}

                {!loading && !error && chartData.length > 0 && (
                    <div style={{ width: "100%", height: "350px" }}>

                        <ResponsiveContainer width="100%" height="100%">

                            <LineChart
                                data={chartData}
                                margin={{
                                    top: 15,
                                    right: 25,
                                    left: 15,
                                    bottom: 25
                                }}
                            >

                                <CartesianGrid
                                    strokeDasharray="3 3"
                                    stroke="#475569"
                                />

                                <XAxis
                                    dataKey="moneyness"
                                    type="number"
                                    domain={["dataMin", "dataMax"]}
                                    tickFormatter={(value) =>
                                        Number(value).toFixed(2)
                                    }
                                    interval={2}
                                    tick={{
                                        fontSize: 12,
                                        fill: "#cbd5e1"
                                    }}
                                    axisLine={{ stroke: "#64748b" }}
                                    tickLine={{ stroke: "#64748b" }}
                                    label={{
                                        value: "Moneyness",
                                        position: "insideBottom",
                                        offset: -15,
                                        fill: "#cbd5e1"
                                    }}
                                />

                                <YAxis
                                    tick={{
                                        fontSize: 12,
                                        fill: "#cbd5e1"
                                    }}
                                    axisLine={{ stroke: "#64748b" }}
                                    tickLine={{ stroke: "#64748b" }}
                                    tickFormatter={(value) =>
                                        `${Number(value).toFixed(0)}`
                                    }
                                    label={{
                                        value: "Implied Volatility (%)",
                                        angle: -90,
                                        position: "insideLeft",
                                        fill: "#cbd5e1"
                                    }}
                                />

                                <Tooltip
                                    contentStyle={{
                                        backgroundColor: "#0f172a",
                                        border: "1px solid #475569",
                                        borderRadius: "6px",
                                        color: "#f1f5f9"
                                    }}
                                    formatter={(value) => [
                                        `${Number(value).toFixed(2)}%`,
                                        "Implied Volatility"
                                    ]}
                                    labelFormatter={(value) =>
                                        `Moneyness: ${Number(value).toFixed(2)}`
                                    }
                                />

                                <Line
                                    type="monotone"
                                    dataKey="volatility"
                                    stroke="#38bdf8"
                                    strokeWidth={2.5}
                                    dot={{
                                        r: 3,
                                        fill: "#38bdf8"
                                    }}
                                    activeDot={{
                                        r: 6,
                                        fill: "#0ea5e9"
                                    }}
                                />

                            </LineChart>

                        </ResponsiveContainer>

                    </div>
                )}

            </div>

        </section>
    );
}

export default SmileChart;

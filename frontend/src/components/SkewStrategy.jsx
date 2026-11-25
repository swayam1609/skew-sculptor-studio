
import React, { useState } from "react";

import {
    ResponsiveContainer,
    LineChart,
    Line,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    Legend,
    BarChart,
    Bar
} from "recharts";

// Synthetic demonstration observations.
// forward_return represents the next-period return.
const sampleStrategyData = Array.from(
    { length: 100 },
    (_, index) => {
        const riskReversal =
            -0.025 +
            0.012 * Math.sin(index / 8) +
            0.004 * Math.cos(index / 3);

        const forwardReturn =
            0.002 * Math.sin(index / 5) +
            0.0015 * Math.cos(index / 9);

        return {
            date: index + 1,
            risk_reversal: riskReversal,
            forward_return: forwardReturn
        };
    }
);

function SkewStrategy() {
    const [lookback, setLookback] = useState(20);
    const [entryZscore, setEntryZscore] = useState(1.0);
    const [transactionCost, setTransactionCost] = useState(5);

    const [strategy, setStrategy] = useState([]);
    const [performance, setPerformance] = useState(null);

    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");

    async function runStrategy() {
        setLoading(true);
        setError("");
        setStrategy([]);
        setPerformance(null);

        try {
            const response = await fetch(
                "http://127.0.0.1:8000/api/skew-strategy",
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        data: sampleStrategyData,
                        metric_column: "risk_reversal",
                        return_column: "forward_return",
                        lookback: Number(lookback),
                        entry_zscore: Number(entryZscore),
                        transaction_cost_bps: Number(transactionCost)
                    })
                }
            );

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.detail || "Could not run skew strategy."
                );
            }

            if (
                !Array.isArray(data.strategy) ||
                !data.performance
            ) {
                throw new Error("Invalid strategy response.");
            }

            setStrategy(data.strategy);
            setPerformance(data.performance);

        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    }

    const chartData = strategy.map(item => ({
        date: item.date,
        cumulative_return: item.cumulative_return * 100,
        skew_zscore: item.skew_zscore,
        signal: item.signal
    }));

    return (
        <section className="chart-section">

            <h2>Skew Trading Strategy</h2>

            <p>
                Generate trading signals from rolling risk-reversal
                deviations and evaluate their historical performance
                after transaction costs.
            </p>

            <div className="calibration-form">

                <label>
                    Rolling Lookback
                    <input
                        type="number"
                        min="2"
                        value={lookback}
                        onChange={(event) => setLookback(event.target.value)}
                    />
                </label>

                <label>
                    Entry Z-Score
                    <input
                        type="number"
                        min="0.1"
                        step="0.1"
                        value={entryZscore}
                        onChange={(event) => setEntryZscore(event.target.value)}
                    />
                </label>

                <label>
                    Transaction Cost (bps)
                    <input
                        type="number"
                        min="0"
                        step="1"
                        value={transactionCost}
                        onChange={(event) => setTransactionCost(event.target.value)}
                    />
                </label>

            </div>

            <button
                onClick={runStrategy}
                disabled={
                    loading ||
                    Number(lookback) < 2 ||
                    Number(entryZscore) <= 0 ||
                    Number(transactionCost) < 0
                }
            >
                {loading ? "Running Strategy..." : "Run Skew Strategy"}
            </button>

            {error && (
                <p className="error-message">{error}</p>
            )}

            {performance && (
                <>
                    <div className="distribution-summary">

                        <div>
                            <span>Total Return</span>
                            <strong>
                                {(performance.total_return * 100).toFixed(2)}%
                            </strong>
                        </div>

                        <div>
                            <span>Annualized Volatility</span>
                            <strong>
                                {(performance.annualized_volatility * 100).toFixed(2)}%
                            </strong>
                        </div>

                        <div>
                            <span>Sharpe Ratio</span>
                            <strong>
                                {Number(performance.sharpe_ratio).toFixed(3)}
                            </strong>
                        </div>

                        <div>
                            <span>Maximum Drawdown</span>
                            <strong>
                                {(performance.maximum_drawdown * 100).toFixed(2)}%
                            </strong>
                        </div>

                        <div>
                            <span>Observations</span>
                            <strong>
                                {performance.number_of_observations}
                            </strong>
                        </div>

                    </div>

                    <h3 style={{ marginTop: "30px" }}>
                        Cumulative Strategy Return
                    </h3>

                    <ResponsiveContainer width="100%" height={320}>
                        <LineChart data={chartData}>
                            <CartesianGrid strokeDasharray="3 3" />

                            <XAxis
                                dataKey="date"
                                label={{
                                    value: "Observation",
                                    position: "insideBottom",
                                    offset: -5
                                }}
                            />

                            <YAxis
                                tickFormatter={(value) =>
                                    `${Number(value).toFixed(1)}%`
                                }
                            />

                            <Tooltip
                                formatter={(value) =>
                                    `${Number(value).toFixed(3)}%`
                                }
                            />

                            <Legend />

                            <Line
                                type="monotone"
                                dataKey="cumulative_return"
                                name="Cumulative Return"
                                stroke="#38bdf8"
                                strokeWidth={2.5}
                                dot={false}
                            />
                        </LineChart>
                    </ResponsiveContainer>

                    <h3 style={{ marginTop: "30px" }}>
                        Risk-Reversal Z-Score
                    </h3>

                    <ResponsiveContainer width="100%" height={280}>
                        <BarChart data={chartData}>
                            <CartesianGrid strokeDasharray="3 3" />

                            <XAxis dataKey="date" />

                            <YAxis />

                            <Tooltip />

                            <Legend />

                            <Bar
                                dataKey="skew_zscore"
                                name="Risk-Reversal Z-Score"
                                fill="#f59e0b"
                            />
                        </BarChart>
                    </ResponsiveContainer>

                    <p style={{ fontSize: "13px", color: "#94a3b8" }}>
                        Demonstration only: the input observations and
                        forward returns are synthetic. This simplified
                        backtest is not an options-leg execution model
                        or evidence of live trading profitability.
                    </p>
                </>
            )}

        </section>
    );
}

export default SkewStrategy;

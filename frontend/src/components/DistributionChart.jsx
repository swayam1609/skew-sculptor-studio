
import React, { useEffect, useState } from "react";

import {
    ResponsiveContainer,
    LineChart,
    Line,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    ReferenceLine
} from "recharts";


const sampleOptionsData = [
    { strike: 80, call_price: 22.5 },
    { strike: 85, call_price: 18.2 },
    { strike: 90, call_price: 14.5 },
    { strike: 95, call_price: 11.2 },
    { strike: 100, call_price: 8.5 },
    { strike: 105, call_price: 6.2 },
    { strike: 110, call_price: 4.4 },
    { strike: 115, call_price: 3.0 },
    { strike: 120, call_price: 2.0 }
];


function DistributionChart() {

    const [distributionData, setDistributionData] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    useEffect(() => {

        async function fetchDistribution() {

            try {

                const response = await fetch(
                    "http://127.0.0.1:8000/api/implied-distribution",
                    {
                        method: "POST",
                        headers: {
                            "Content-Type": "application/json"
                        },
                        body: JSON.stringify({
                            options_data: sampleOptionsData,
                            risk_free_rate: 0.05,
                            maturity: 1.0,
                            n_points: 100
                        })
                    }
                );

                const data = await response.json();

                if (!response.ok) {
                    throw new Error(
                        data.detail || "Could not calculate implied distribution."
                    );
                }

                const chartData = data.strike.map((strike, index) => ({
                    strike: strike,
                    probability_density: data.probability_density[index]
                }));

                setDistributionData(chartData);

            } catch (err) {

                setError(err.message);

            } finally {

                setLoading(false);

            }
        }

        fetchDistribution();

    }, []);


    if (loading) {
        return (
            <section className="chart-section">
                <h2>Risk-Neutral Implied Distribution</h2>
                <p>Calculating probability density...</p>
            </section>
        );
    }


    if (error) {
        return (
            <section className="chart-section">
                <h2>Risk-Neutral Implied Distribution</h2>
                <p className="error-message">{error}</p>
            </section>
        );
    }


    const densityValues = distributionData.map(
        item => item.probability_density
    );

    const minimumDensity = Math.min(...densityValues);
    const maximumDensity = Math.max(...densityValues);

    const negativeValues = densityValues.filter(
        value => value < -1e-10
    ).length;


    return (

        <section className="chart-section">

            <h2>Risk-Neutral Implied Distribution</h2>

            <p>
                Estimated probability density extracted from call option
                prices using the Breeden-Litzenberger relationship.
            </p>


            <div className="distribution-summary">

                <div>
                    <span>Minimum Density</span>
                    <strong>{minimumDensity.toFixed(6)}</strong>
                </div>

                <div>
                    <span>Maximum Density</span>
                    <strong>{maximumDensity.toFixed(6)}</strong>
                </div>

                <div>
                    <span>Negative Values</span>
                    <strong>{negativeValues}</strong>
                </div>

            </div>


            <ResponsiveContainer width="100%" height={350}>

                <LineChart data={distributionData}>

                    <CartesianGrid strokeDasharray="3 3" />

                    <XAxis
                        dataKey="strike"
                        type="number"
                        domain={["dataMin", "dataMax"]}
                        tickFormatter={(value) => value.toFixed(0)}
                        label={{
                            value: "Strike Price",
                            position: "insideBottom",
                            offset: -5
                        }}
                    />

                    <YAxis
                        domain={["auto", "auto"]}
                        tickFormatter={(value) => value.toFixed(3)}
                        label={{
                            value: "Probability Density",
                            angle: -90,
                            position: "insideLeft"
                        }}
                    />

                    <Tooltip
                        formatter={(value) => [
                            Number(value).toFixed(8),
                            "Probability Density"
                        ]}
                        labelFormatter={(value) =>
                            `Strike: ${Number(value).toFixed(2)}`
                        }
                    />

                    <ReferenceLine
                        y={0}
                        stroke="#f59e0b"
                        strokeDasharray="5 5"
                    />

                    <Line
                        type="linear"
                        dataKey="probability_density"
                        stroke="#38bdf8"
                        strokeWidth={2}
                        dot={false}
                        name="Probability Density"
                    />

                </LineChart>

            </ResponsiveContainer>


            {negativeValues > 0 && (
                <p className="distribution-warning">
                    Numerical warning: {negativeValues} observations have
                    negative estimated density values. A valid probability
                    density should be non-negative. These values have not
                    been removed or adjusted.
                </p>
            )}


            <p>
                Note: This estimate uses numerical second derivatives of
                interpolated option prices. It is not yet a validated
                risk-neutral probability distribution.
            </p>

        </section>

    );

}


export default DistributionChart;
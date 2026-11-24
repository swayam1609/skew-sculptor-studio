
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
    const [localVolData, setLocalVolData] = useState(null);

    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    useEffect(() => {
        async function loadSurfaces() {
            try {
                // Request the implied volatility surface.
                const surfaceResponse = await fetch(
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

                if (!surfaceResponse.ok) {
                    throw new Error(
                        "Could not calculate the implied volatility surface."
                    );
                }

                const surfaceResult = await surfaceResponse.json();
                setSurfaceData(surfaceResult);

                // Request the Dupire local volatility surface.
                const localResponse = await fetch(
                    "http://127.0.0.1:8000/api/local-volatility",
                    {
                        method: "POST",
                        headers: {
                            "Content-Type": "application/json"
                        },
                        body: JSON.stringify({
                            spot_price: 100,
                            risk_free_rate: 0.05,
                            dividend_yield: 0.0,
                            options_data: sampleOptionsData
                        })
                    }
                );

                if (!localResponse.ok) {
                    throw new Error(
                        "Could not calculate the local volatility surface."
                    );
                }

                const localResult = await localResponse.json();
                setLocalVolData(localResult);

            } catch (err) {
                setError(err.message);
            } finally {
                setLoading(false);
            }
        }

        loadSurfaces();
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

                {loading && (
                    <p>Loading volatility surfaces...</p>
                )}

                {error && (
                    <p>{error}</p>
                )}

                {surfaceData && (
                    <div style={{ width: "100%", overflowX: "auto" }}>

                        <p style={{ marginBottom: "15px" }}>
                            Demonstration data — Spot Price: 100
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

                                    {surfaceData.maturities.map(
                                        (maturity, index) => (
                                            <th
                                                key={index}
                                                style={{ padding: "10px" }}
                                            >
                                                {Number(maturity).toFixed(2)} years
                                            </th>
                                        )
                                    )}
                                </tr>
                            </thead>

                            <tbody>
                                {surfaceData.moneyness.map(
                                    (value, rowIndex) => (
                                        <tr key={rowIndex}>
                                            <td style={{ padding: "8px" }}>
                                                {Number(value).toFixed(2)}
                                            </td>

                                            {surfaceData.maturities.map(
                                                (maturity, columnIndex) => (
                                                    <td
                                                        key={columnIndex}
                                                        style={{ padding: "8px" }}
                                                    >
                                                        {(
                                                            surfaceData.volatility[rowIndex][columnIndex] * 100
                                                        ).toFixed(2)}%
                                                    </td>
                                                )
                                            )}
                                        </tr>
                                    )
                                )}
                            </tbody>
                        </table>
                    </div>
                )}

            </div>

            {localVolData && (
                <>
                    <div className="section-heading" style={{ marginTop: "35px" }}>
                        <h2>Dupire Local Volatility Surface</h2>

                        <p>
                            View estimated local volatility across
                            moneyness and time to maturity.
                        </p>
                    </div>

                    <div className="surface-placeholder">

                        <p style={{ marginBottom: "15px" }}>
                            Dupire Model — Spot Price: 100
                        </p>

                        <div style={{ width: "100%", overflowX: "auto" }}>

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

                                        {localVolData.maturities.map(
                                            (maturity, index) => (
                                                <th
                                                    key={index}
                                                    style={{ padding: "10px" }}
                                                >
                                                    {Number(maturity).toFixed(2)} years
                                                </th>
                                            )
                                        )}
                                    </tr>
                                </thead>

                                <tbody>
                                    {localVolData.moneyness.map(
                                        (value, rowIndex) => (
                                            <tr key={rowIndex}>
                                                <td style={{ padding: "8px" }}>
                                                    {Number(value).toFixed(2)}
                                                </td>

                                                {localVolData.maturities.map(
                                                    (maturity, columnIndex) => {
                                                        const volatility =
                                                            localVolData.local_volatility[rowIndex][columnIndex];

                                                        return (
                                                            <td
                                                                key={columnIndex}
                                                                style={{ padding: "8px" }}
                                                            >
                                                                {volatility === null
                                                                    ? "N/A"
                                                                    : `${(volatility * 100).toFixed(2)}%`}
                                                            </td>
                                                        );
                                                    }
                                                )}
                                            </tr>
                                        )
                                    )}
                                </tbody>
                            </table>

                        </div>

                        <p style={{ marginTop: "15px", fontSize: "13px" }}>
                            Local volatility is estimated numerically using
                            the Dupire formula. Results require numerical
                            stability and market-data validation.
                        </p>

                    </div>
                </>
            )}

        </section>
    );
}

export default SurfaceViewer;
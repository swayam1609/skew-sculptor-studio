
import React from "react";

import SurfaceViewer from "./components/SurfaceViewer";
import SmileChart from "./components/SmileChart";
import CalibrationPanel from "./components/CalibrationPanel";
import DistributionChart from "./components/DistributionChart";

import SkewMetrics from "./components/SkewMetrics";
import SmileDynamics from "./components/SmileDynamics";
import SkewStrategy from "./components/SkewStrategy";
import RegimeAnalysis from "./components/RegimeAnalysis";

function App() {
    return (
        <div className="app">

            <header className="header">
                <h1>Skew Sculptor Studio</h1>
                <p>
                    Exotic Derivatives Pricing & Volatility Analysis
                </p>
            </header>

            <main className="main-content">

                <section className="welcome-section">
                    <h2>Volatility Surface Explorer</h2>
                    <p>
                        Explore implied volatility, volatility smiles,
                        option pricing, and risk-neutral distributions.
                    </p>
                </section>

                <SurfaceViewer />

                <SmileChart />

                <CalibrationPanel />

                <DistributionChart />

                <SkewMetrics />

                <SmileDynamics />

                <SkewStrategy />

                <RegimeAnalysis />

            </main>

        </div>
    );
}

export default App;

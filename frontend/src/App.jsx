
import React from "react";
import SurfaceViewer from "./components/SurfaceViewer";
import SmileChart from "./components/SmileChart";

function App() {
    return (
        <div className="app">
            <header className="header">
                <h1>Skew Sculptor Studio</h1>
                <p>Exotic Derivatives Pricing & Volatility Analysis</p>
            </header>

            <main className="main-content">
                <section className="welcome-section">
                    <h2>Volatility Surface Explorer</h2>
                    <p>
                        Explore implied volatility, volatility smiles,
                        and exotic option pricing.
                    </p>
                </section>

                <SurfaceViewer />

                <SmileChart />
            </main>
        </div>
    );
}

export default App;

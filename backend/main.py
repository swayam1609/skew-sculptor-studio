
import pandas as pd

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.monte_carlo import simulate_gbm_paths

from backend.asian_option import price_asian_option
from backend.lookback_option import price_lookback_option
from backend.barrier_option import price_barrier_option

from backend.finite_difference import price_barrier_option_fd

from backend.greeks import calculate_greeks
from backend.calibration import calibrate_volatility

from backend.volatility_surface import build_volatility_surface
from backend.implied_distribution import extract_implied_distribution
from backend.local_volatility import calculate_local_volatility

from backend.sabr_model import calculate_sabr_volatility
from backend.heston_model import (
    simulate_heston_paths,
    price_heston_option
)


# Create the FastAPI application.
app = FastAPI(
    title="Skew Sculptor Studio API",
    description="Exotic derivatives pricing and volatility analysis",
    version="1.0.0"
)


# Allow the React frontend to communicate with this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Structure of the incoming option data.
class SurfaceRequest(BaseModel):
    spot_price: float
    options_data: list[dict[str, float]]


# Check whether the backend is running.
@app.get("/api/health")
def health_check():
    return {
        "status": "running",
        "application": "Skew Sculptor Studio"
    }


# Calculate and return the implied volatility surface.
@app.post("/api/volatility-surface")
def get_volatility_surface(request: SurfaceRequest):

    try:
        options_data = pd.DataFrame(request.options_data)

        surface = build_volatility_surface(
            options_data,
            request.spot_price
        )

        return {
            "moneyness": surface.index.tolist(),
            "maturities": surface.columns.tolist(),
            "volatility": surface.values.tolist()
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


def run_pricing_demo():
    """
    Run a basic demonstration of the pricing models.
    """

    initial_price = 100
    strike = 100
    risk_free_rate = 0.05
    volatility = 0.20
    time_to_maturity = 1.0

    # Generate simulated GBM price paths.
    price_paths = simulate_gbm_paths(
        initial_price,
        risk_free_rate,
        volatility,
        time_to_maturity,
        252,
        10000,
        seed=42
    )

    # Price the three exotic options.
    asian_price = price_asian_option(
        price_paths,
        strike,
        risk_free_rate,
        time_to_maturity,
        "call"
    )

    lookback_price = price_lookback_option(
        price_paths,
        risk_free_rate,
        time_to_maturity,
        "call"
    )

    barrier_price = price_barrier_option(
        price_paths,
        strike,
        90,
        risk_free_rate,
        time_to_maturity,
        "call",
        "down-and-out"
    )

    # Run the Heston model.
    heston_prices, heston_variances = simulate_heston_paths(
        initial_price,
        0.04,
        risk_free_rate,
        2.0,
        0.04,
        0.30,
        -0.70,
        time_to_maturity,
        252,
        10000,
        seed=42
    )

    heston_call = price_heston_option(
        heston_prices,
        strike,
        risk_free_rate,
        time_to_maturity,
        "call"
    )

    print("SKEW SCULPTOR STUDIO")
    print("--------------------")
    print("Asian Call:", round(asian_price, 4))
    print("Lookback Call:", round(lookback_price, 4))
    print("Down-and-Out Call:", round(barrier_price, 4))
    print("Heston Call:", round(heston_call, 4))


if __name__ == "__main__":
    run_pricing_demo()
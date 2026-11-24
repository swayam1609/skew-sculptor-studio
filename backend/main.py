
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


# Structure of the calibration request.
class CalibrationRequest(BaseModel):
    option_type: str
    spot_price: float
    strike_price: float
    market_price: float
    maturity: float
    interest_rate: float


# Structure of the implied distribution request.
class DistributionRequest(BaseModel):
    options_data: list[dict[str, float]]
    risk_free_rate: float
    maturity: float
    n_points: int = 100


# Structure of the local volatility request.
class LocalVolatilityRequest(BaseModel):
    spot_price: float
    risk_free_rate: float
    dividend_yield: float = 0.0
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

    if request.spot_price <= 0:
        raise HTTPException(
            status_code=400,
            detail="Spot price must be positive."
        )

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


# Calibrate volatility using the selected option model.
@app.post("/api/calibrate")
def get_calibrated_volatility(request: CalibrationRequest):

    if request.option_type not in ["asian", "lookback", "barrier"]:
        raise HTTPException(
            status_code=400,
            detail="Unsupported option model."
        )

    try:
        result = calibrate_volatility(
            market_price=request.market_price,
            initial_price=request.spot_price,
            strike=request.strike_price,
            risk_free_rate=request.interest_rate,
            time_to_maturity=request.maturity,
            option_model=request.option_type,
            option_type="call",
            barrier=90 if request.option_type == "barrier" else None,
            barrier_type="down-and-out"
        )

        return {
            "market_price": result["Market Price"],
            "calibrated_volatility": result["Calibrated Volatility"],
            "model_price": result["Model Price"]
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# Extract the risk-neutral implied distribution.
@app.post("/api/implied-distribution")
def get_implied_distribution(request: DistributionRequest):

    try:
        options_data = pd.DataFrame(request.options_data)

        distribution = extract_implied_distribution(
            options_data=options_data,
            risk_free_rate=request.risk_free_rate,
            time_to_maturity=request.maturity,
            n_points=request.n_points
        )

        return {
            "strike": distribution["strike"].tolist(),
            "call_price": distribution["call_price"].tolist(),
            "probability_density": distribution["probability_density"].tolist()
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# Calculate local volatility using the Dupire formula.
@app.post("/api/local-volatility")
def get_local_volatility(request: LocalVolatilityRequest):

    if request.spot_price <= 0:
        raise HTTPException(
            status_code=400,
            detail="Spot price must be positive."
        )

    try:
        options_data = pd.DataFrame(request.options_data)

        required_columns = {
            "strike",
            "maturity",
            "implied_volatility"
        }

        if not required_columns.issubset(options_data.columns):
            raise ValueError(
                "Data must contain strike, maturity, and implied_volatility."
            )

        # Build the implied volatility surface.
        volatility_surface = build_volatility_surface(
            options_data,
            request.spot_price
        )

        # Calculate local volatility.
        local_volatility = calculate_local_volatility(
            volatility_surface=volatility_surface,
            spot_price=request.spot_price,
            risk_free_rate=request.risk_free_rate,
            dividend_yield=request.dividend_yield
        )

        # Replace missing values with None for valid JSON output.
        clean_volatility = local_volatility.astype(object).where(
            pd.notna(local_volatility),
            None
        )

        return {
            "moneyness": local_volatility.index.tolist(),
            "maturities": local_volatility.columns.tolist(),
            "local_volatility": clean_volatility.values.tolist()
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
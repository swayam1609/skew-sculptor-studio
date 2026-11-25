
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

# New skew analysis modules.
from backend.skew_metrics import calculate_skew_metrics
from backend.smile_dynamics import calculate_smile_dynamics
from backend.skew_strategy import (
    generate_skew_signals,
    backtest_skew_strategy,
    calculate_strategy_performance
)
from backend.regime_classifier import (
    classify_market_regimes,
    summarize_regimes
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


# Convert DataFrame output into JSON-safe records.
def dataframe_to_records(data):
    clean_data = data.astype(object).where(
        pd.notna(data),
        None
    )

    return clean_data.to_dict(orient="records")


# -----------------------------
# Existing request models
# -----------------------------

class SurfaceRequest(BaseModel):
    spot_price: float
    options_data: list[dict[str, float]]


class CalibrationRequest(BaseModel):
    option_type: str
    spot_price: float
    strike_price: float
    market_price: float
    maturity: float
    interest_rate: float


class DistributionRequest(BaseModel):
    options_data: list[dict[str, float]]
    risk_free_rate: float
    maturity: float
    n_points: int = 100


class LocalVolatilityRequest(BaseModel):
    spot_price: float
    risk_free_rate: float
    dividend_yield: float = 0.0
    options_data: list[dict[str, float]]


# -----------------------------
# New request models
# -----------------------------

class SkewMetricsRequest(BaseModel):
    options_data: list[dict[str, float]]


class SmileDynamicsRequest(BaseModel):
    options_data: list[dict[str, float]]
    old_spot: float
    new_spot: float
    risk_free_rate: float = 0.0
    dividend_yield: float = 0.0
    option_type: str = "call"
    method: str = "sticky_strike"


class SkewStrategyRequest(BaseModel):
    data: list[dict[str, float]]
    metric_column: str = "risk_reversal"
    return_column: str = "forward_return"
    lookback: int = 60
    entry_zscore: float = 1.0
    transaction_cost_bps: float = 5.0


class RegimeRequest(BaseModel):
    data: list[dict[str, float]]
    volatility_column: str = "realized_volatility"
    skew_column: str = "skew_slope"
    volatility_quantile: float = 0.75
    skew_quantile: float = 0.75


# -----------------------------
# Health check
# -----------------------------

@app.get("/api/health")
def health_check():
    return {
        "status": "running",
        "application": "Skew Sculptor Studio"
    }


# -----------------------------
# Existing endpoints
# -----------------------------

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
            "probability_density": distribution[
                "probability_density"
            ].tolist()
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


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

        volatility_surface = build_volatility_surface(
            options_data,
            request.spot_price
        )

        local_volatility = calculate_local_volatility(
            volatility_surface=volatility_surface,
            spot_price=request.spot_price,
            risk_free_rate=request.risk_free_rate,
            dividend_yield=request.dividend_yield
        )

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


# -----------------------------
# New skew analysis endpoints
# -----------------------------

# Calculate risk reversal, butterfly and skew slope.
@app.post("/api/skew-metrics")
def get_skew_metrics(request: SkewMetricsRequest):

    try:
        options_data = pd.DataFrame(request.options_data)

        metrics = calculate_skew_metrics(options_data)

        return {
            "metrics": dataframe_to_records(metrics)
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# Compare sticky-strike and sticky-delta smile behaviour.
@app.post("/api/smile-dynamics")
def get_smile_dynamics(request: SmileDynamicsRequest):

    try:
        options_data = pd.DataFrame(request.options_data)

        dynamics = calculate_smile_dynamics(
            options_data=options_data,
            old_spot=request.old_spot,
            new_spot=request.new_spot,
            risk_free_rate=request.risk_free_rate,
            dividend_yield=request.dividend_yield,
            option_type=request.option_type,
            method=request.method
        )

        return {
            "method": request.method,
            "dynamics": dataframe_to_records(dynamics)
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# Generate skew signals and evaluate a simple strategy.
@app.post("/api/skew-strategy")
def get_skew_strategy(request: SkewStrategyRequest):

    try:
        data = pd.DataFrame(request.data)

        if request.return_column not in data.columns:
            raise ValueError(
                f"Return column '{request.return_column}' is missing."
            )

        signals = generate_skew_signals(
            data=data,
            metric_column=request.metric_column,
            lookback=request.lookback,
            entry_zscore=request.entry_zscore
        )

        backtest = backtest_skew_strategy(
            data=signals,
            return_column=request.return_column,
            transaction_cost_bps=request.transaction_cost_bps
        )

        performance = calculate_strategy_performance(backtest)

        return {
            "strategy": dataframe_to_records(backtest),
            "performance": performance
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# Classify market regimes and summarize their frequency.
@app.post("/api/regimes")
def get_market_regimes(request: RegimeRequest):

    try:
        data = pd.DataFrame(request.data)

        regimes = classify_market_regimes(
            data=data,
            volatility_column=request.volatility_column,
            skew_column=request.skew_column,
            volatility_quantile=request.volatility_quantile,
            skew_quantile=request.skew_quantile
        )

        summary = summarize_regimes(regimes)

        return {
            "regimes": dataframe_to_records(regimes),
            "summary": dataframe_to_records(summary)
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# -----------------------------
# Pricing demonstration
# -----------------------------

def run_pricing_demo():
    """
    Run a basic demonstration of the pricing models.
    """

    initial_price = 100
    strike = 100
    risk_free_rate = 0.05
    volatility = 0.20
    time_to_maturity = 1.0

    price_paths = simulate_gbm_paths(
        initial_price,
        risk_free_rate,
        volatility,
        time_to_maturity,
        252,
        10000,
        seed=42
    )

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

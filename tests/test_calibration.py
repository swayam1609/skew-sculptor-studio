
import numpy as np
import pytest

from backend.calibration import calibrate_volatility


def test_volatility_calibration():
    result = calibrate_volatility(
        market_price=5.8179,
        initial_price=100,
        strike=100,
        risk_free_rate=0.05,
        time_to_maturity=1,
        option_model="asian",
        option_type="call",
        n_steps=100,
        n_simulations=2000,
        lower_volatility=0.01,
        upper_volatility=2.0,
        seed=42
    )

    assert isinstance(result, dict)
    assert "Market Price" in result
    assert "Calibrated Volatility" in result
    assert "Model Price" in result

    assert np.isfinite(result["Calibrated Volatility"])
    assert 0.01 <= result["Calibrated Volatility"] <= 2.0

    assert np.isclose(
        result["Model Price"],
        result["Market Price"],
        atol=0.01
    )


@pytest.mark.parametrize("market_price", [0, -1])
def test_invalid_market_price(market_price):
    with pytest.raises(ValueError, match="Market price must be positive"):
        calibrate_volatility(
            market_price=market_price,
            initial_price=100,
            strike=100,
            risk_free_rate=0.05,
            time_to_maturity=1
        )


@pytest.mark.parametrize("lower_volatility", [0, -0.1])
def test_invalid_lower_volatility(lower_volatility):
    with pytest.raises(ValueError, match="Lower volatility must be positive"):
        calibrate_volatility(
            market_price=5,
            initial_price=100,
            strike=100,
            risk_free_rate=0.05,
            time_to_maturity=1,
            lower_volatility=lower_volatility
        )


@pytest.mark.parametrize(
    "lower_volatility, upper_volatility",
    [(0.01, 0.01), (0.02, 0.01)]
)
def test_invalid_volatility_bounds(lower_volatility, upper_volatility):
    with pytest.raises(ValueError, match="Upper volatility must exceed"):
        calibrate_volatility(
            market_price=5,
            initial_price=100,
            strike=100,
            risk_free_rate=0.05,
            time_to_maturity=1,
            lower_volatility=lower_volatility,
            upper_volatility=upper_volatility
        )


def test_market_price_outside_model_range():
    with pytest.raises(ValueError, match="Market price is outside the model price range"):
        calibrate_volatility(
            market_price=1000,
            initial_price=100,
            strike=100,
            risk_free_rate=0.05,
            time_to_maturity=1,
            n_steps=100,
            n_simulations=1000,
            seed=42
        )

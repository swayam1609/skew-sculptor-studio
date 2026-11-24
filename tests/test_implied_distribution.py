
import numpy as np
import pandas as pd
import pytest
from scipy.special import ndtr

from backend.implied_distribution import extract_implied_distribution


def sample_options_data():
    strikes = np.linspace(60, 140, 61)

    spot_price = 100
    risk_free_rate = 0.05
    volatility = 0.20
    maturity = 1.0

    d1 = (
        np.log(spot_price / strikes)
        + (risk_free_rate + 0.5 * volatility ** 2) * maturity
    ) / (volatility * np.sqrt(maturity))

    d2 = d1 - volatility * np.sqrt(maturity)

    call_prices = (
        spot_price * ndtr(d1)
        - strikes * np.exp(-risk_free_rate * maturity) * ndtr(d2)
    )

    return pd.DataFrame({
        "strike": strikes,
        "call_price": call_prices
    })


def test_distribution_extraction():
    result = extract_implied_distribution(
        sample_options_data(),
        risk_free_rate=0.05,
        time_to_maturity=1,
        n_points=100
    )

    assert isinstance(result, pd.DataFrame)
    assert result.shape == (100, 3)
    assert not result.empty
    assert "strike" in result.columns
    assert "call_price" in result.columns
    assert "probability_density" in result.columns
    assert np.isfinite(result.to_numpy()).all()


def test_implied_density_is_non_negative():
    result = extract_implied_distribution(
        sample_options_data(),
        risk_free_rate=0.05,
        time_to_maturity=1,
        n_points=100
    )

    assert (result["probability_density"] >= -1e-8).all()


def test_implied_density_has_reasonable_integral():
    result = extract_implied_distribution(
        sample_options_data(),
        risk_free_rate=0.05,
        time_to_maturity=1,
        n_points=100
    )

    total_probability = np.trapezoid(
        result["probability_density"],
        result["strike"]
    )

    assert 0.70 < total_probability <= 1.05


def test_invalid_input_type():
    with pytest.raises(ValueError, match="Options data must be a Pandas DataFrame"):
        extract_implied_distribution([], 0.05, 1)


def test_missing_required_columns():
    data = pd.DataFrame({
        "strike": [80, 90, 100, 110, 120]
    })

    with pytest.raises(ValueError, match="Data must contain"):
        extract_implied_distribution(data, 0.05, 1)


@pytest.mark.parametrize("maturity", [0, -1])
def test_invalid_maturity(maturity):
    with pytest.raises(ValueError, match="Time to maturity must be positive"):
        extract_implied_distribution(
            sample_options_data(), 0.05, maturity
        )


@pytest.mark.parametrize("n_points", [0, 1, 4])
def test_invalid_grid_size(n_points):
    with pytest.raises(ValueError, match="At least five grid points"):
        extract_implied_distribution(
            sample_options_data(),
            0.05,
            1,
            n_points=n_points
        )


def test_insufficient_valid_observations():
    data = pd.DataFrame({
        "strike": [80, 90, 100, 110, 120],
        "call_price": [10, 8, 6, -1, np.nan]
    })

    with pytest.raises(ValueError, match="At least five unique strike observations"):
        extract_implied_distribution(data, 0.05, 1)


def test_insufficient_unique_strikes():
    data = pd.DataFrame({
        "strike": [100, 100, 100, 100, 100],
        "call_price": [10, 11, 12, 13, 14]
    })

    with pytest.raises(ValueError, match="At least five unique strike observations"):
        extract_implied_distribution(data, 0.05, 1)


def test_invalid_observations_are_cleaned():
    data = sample_options_data()

    data["strike"] = data["strike"].astype(object)
    data.loc[0, "strike"] = "invalid"
    data.loc[1, "call_price"] = np.inf
    data.loc[2, "call_price"] = np.nan
    data.loc[3, "call_price"] = -5

    result = extract_implied_distribution(data, 0.05, 1)

    assert isinstance(result, pd.DataFrame)
    assert np.isfinite(result.to_numpy()).all()


def test_duplicate_strikes_are_combined():
    data = sample_options_data()

    duplicate = pd.DataFrame({
        "strike": [100],
        "call_price": [7.0]
    })

    data = pd.concat([data, duplicate], ignore_index=True)

    result = extract_implied_distribution(data, 0.05, 1)

    assert isinstance(result, pd.DataFrame)
    assert result.shape == (100, 3)
    assert np.isfinite(result.to_numpy()).all()

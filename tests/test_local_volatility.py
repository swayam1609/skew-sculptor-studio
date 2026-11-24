
import numpy as np
import pandas as pd
import pytest

from backend.local_volatility import calculate_local_volatility


def sample_volatility_surface():
    moneyness = np.linspace(0.8, 1.2, 25)
    maturities = np.linspace(0.2, 1.0, 10)

    return pd.DataFrame(
        0.20,
        index=moneyness,
        columns=maturities
    )


def sample_smile_surface():
    moneyness = np.linspace(0.8, 1.2, 25)
    maturities = np.linspace(0.2, 1.0, 10)

    values = np.zeros((25, 10))

    for i, level in enumerate(moneyness):
        values[i, :] = 0.20 + 0.15 * (level - 1.0) ** 2

    return pd.DataFrame(
        values,
        index=moneyness,
        columns=maturities
    )


def test_local_volatility_calculation():
    surface = sample_volatility_surface()

    result = calculate_local_volatility(
        surface, 100, 0.05, 0.0
    )

    assert isinstance(result, pd.DataFrame)
    assert result.shape == surface.shape
    assert result.index.name == "Moneyness"
    assert result.columns.name == "Maturity"
    assert result.notna().any().any()

    valid_values = result.to_numpy()
    valid_values = valid_values[np.isfinite(valid_values)]

    assert np.all(valid_values > 0)


def test_flat_surface_produces_approximately_constant_local_volatility():
    result = calculate_local_volatility(
        sample_volatility_surface(), 100, 0.05, 0.0
    )

    interior_values = result.to_numpy()[2:-2, 1:-1]

    assert np.isfinite(interior_values).all()
    assert np.allclose(interior_values, 0.20, atol=0.005)


def test_smile_surface_produces_finite_interior_values():
    result = calculate_local_volatility(
        sample_smile_surface(), 100, 0.05, 0.0
    )

    interior_values = result.to_numpy()[2:-2, 1:-1]
    finite_values = interior_values[np.isfinite(interior_values)]

    assert len(finite_values) > 0
    assert np.all(finite_values > 0)
    assert np.isfinite(finite_values).all()


def test_local_volatility_with_dividend_yield():
    result = calculate_local_volatility(
        sample_volatility_surface(), 100, 0.05, 0.02
    )

    assert isinstance(result, pd.DataFrame)
    assert result.shape == (25, 10)


def test_local_volatility_is_deterministic():
    surface = sample_volatility_surface()

    first = calculate_local_volatility(surface, 100, 0.05)
    second = calculate_local_volatility(surface, 100, 0.05)

    np.testing.assert_allclose(
        first.to_numpy(),
        second.to_numpy(),
        equal_nan=True
    )


def test_invalid_input_type():
    with pytest.raises(ValueError, match="Volatility surface must be a Pandas DataFrame"):
        calculate_local_volatility([], 100, 0.05)


def test_empty_volatility_surface():
    with pytest.raises(ValueError, match="Volatility surface cannot be empty"):
        calculate_local_volatility(pd.DataFrame(), 100, 0.05)


@pytest.mark.parametrize("spot_price", [0, -100])
def test_invalid_spot_price(spot_price):
    with pytest.raises(ValueError, match="Spot price must be positive"):
        calculate_local_volatility(
            sample_volatility_surface(), spot_price, 0.05
        )


def test_insufficient_moneyness_points():
    surface = pd.DataFrame(
        0.20,
        index=[0.9, 1.0],
        columns=[0.2, 0.4, 0.6]
    )

    with pytest.raises(ValueError, match="At least three moneyness and maturity points"):
        calculate_local_volatility(surface, 100, 0.05)


def test_insufficient_maturity_points():
    surface = pd.DataFrame(
        0.20,
        index=[0.8, 1.0, 1.2],
        columns=[0.5, 1.0]
    )

    with pytest.raises(ValueError, match="At least three moneyness and maturity points"):
        calculate_local_volatility(surface, 100, 0.05)


def test_non_positive_moneyness():
    surface = sample_volatility_surface()
    surface.index = np.linspace(0.0, 1.2, 25)

    with pytest.raises(ValueError, match="Moneyness and maturities must be positive and increasing"):
        calculate_local_volatility(surface, 100, 0.05)


def test_non_increasing_moneyness():
    surface = sample_volatility_surface()
    surface.index = np.linspace(1.2, 0.8, 25)

    with pytest.raises(ValueError, match="Moneyness and maturities must be positive and increasing"):
        calculate_local_volatility(surface, 100, 0.05)


def test_non_increasing_maturities():
    surface = sample_volatility_surface()
    surface.columns = np.linspace(1.0, 0.2, 10)

    with pytest.raises(ValueError, match="Moneyness and maturities must be positive and increasing"):
        calculate_local_volatility(surface, 100, 0.05)


def test_invalid_volatility_values():
    surface = sample_volatility_surface()
    surface.iloc[0, 0] = np.nan

    with pytest.raises(ValueError, match="The volatility surface must contain valid positive values"):
        calculate_local_volatility(surface, 100, 0.05)


@pytest.mark.parametrize("volatility", [0, -0.20, np.inf])
def test_non_positive_or_invalid_volatility(volatility):
    surface = sample_volatility_surface()
    surface.iloc[0, 0] = volatility

    with pytest.raises(ValueError, match="The volatility surface must contain valid positive values"):
        calculate_local_volatility(surface, 100, 0.05)


import numpy as np
import pytest

from backend.monte_carlo import simulate_gbm_paths
from backend.asian_option import price_asian_option


def test_asian_call_price_is_positive():
    paths = simulate_gbm_paths(100, 0.05, 0.2, 1, 252, 2000, seed=42)
    price = price_asian_option(paths, 100, 0.05, 1, "call")

    assert np.isfinite(price)
    assert price > 0


def test_asian_put_price_is_non_negative():
    paths = simulate_gbm_paths(100, 0.05, 0.2, 1, 252, 2000, seed=42)
    price = price_asian_option(paths, 100, 0.05, 1, "put")

    assert np.isfinite(price)
    assert price >= 0


def test_invalid_price_paths():
    with pytest.raises(ValueError, match="Invalid price paths"):
        price_asian_option(np.array([100, 105]), 100, 0.05, 1)


def test_price_paths_with_one_column():
    with pytest.raises(ValueError, match="Invalid price paths"):
        price_asian_option(np.array([[100], [105]]), 100, 0.05, 1)


@pytest.mark.parametrize("strike", [0, -100])
def test_invalid_strike(strike):
    paths = simulate_gbm_paths(100, 0.05, 0.2, 1, 252, 100, seed=42)

    with pytest.raises(ValueError, match="Strike must be positive"):
        price_asian_option(paths, strike, 0.05, 1)


def test_invalid_maturity():
    paths = simulate_gbm_paths(100, 0.05, 0.2, 1, 252, 100, seed=42)

    with pytest.raises(ValueError, match="Time to maturity must be positive"):
        price_asian_option(paths, 100, 0.05, 0)


def test_invalid_option_type():
    paths = simulate_gbm_paths(100, 0.05, 0.2, 1, 252, 100, seed=42)

    with pytest.raises(ValueError, match="Option type must be"):
        price_asian_option(paths, 100, 0.05, 1, "invalid")


import numpy as np
import pytest

from backend.monte_carlo import simulate_gbm_paths
from backend.barrier_option import price_barrier_option


def test_down_and_out_call_price():
    paths = simulate_gbm_paths(100, 0.05, 0.2, 1, 252, 2000, seed=42)

    price = price_barrier_option(
        paths, 100, 80, 0.05, 1,
        option_type="call",
        barrier_type="down-and-out"
    )

    assert np.isfinite(price)
    assert price >= 0


def test_up_and_out_put_price():
    paths = simulate_gbm_paths(100, 0.05, 0.2, 1, 252, 2000, seed=42)

    price = price_barrier_option(
        paths, 100, 120, 0.05, 1,
        option_type="put",
        barrier_type="up-and-out"
    )

    assert np.isfinite(price)
    assert price >= 0


def test_invalid_price_paths():
    with pytest.raises(ValueError, match="Invalid price paths"):
        price_barrier_option(np.array([100, 105]), 100, 80, 0.05, 1)


def test_price_paths_with_one_column():
    with pytest.raises(ValueError, match="Invalid price paths"):
        price_barrier_option(np.array([[100], [105]]), 100, 80, 0.05, 1)


@pytest.mark.parametrize(
    "strike, barrier",
    [(0, 80), (100, 0), (-100, 80), (100, -80)]
)
def test_invalid_strike_or_barrier(strike, barrier):
    paths = simulate_gbm_paths(100, 0.05, 0.2, 1, 252, 100, seed=42)

    with pytest.raises(ValueError, match="Strike and barrier must be positive"):
        price_barrier_option(paths, strike, barrier, 0.05, 1)


def test_invalid_maturity():
    paths = simulate_gbm_paths(100, 0.05, 0.2, 1, 252, 100, seed=42)

    with pytest.raises(ValueError, match="Time to maturity must be positive"):
        price_barrier_option(paths, 100, 80, 0.05, 0)


def test_invalid_option_type():
    paths = simulate_gbm_paths(100, 0.05, 0.2, 1, 252, 100, seed=42)

    with pytest.raises(ValueError, match="Option type must be"):
        price_barrier_option(paths, 100, 80, 0.05, 1, "invalid")


def test_invalid_barrier_type():
    paths = simulate_gbm_paths(100, 0.05, 0.2, 1, 252, 100, seed=42)

    with pytest.raises(ValueError, match="Barrier type must be"):
        price_barrier_option(
            paths, 100, 80, 0.05, 1,
            barrier_type="invalid"
        )

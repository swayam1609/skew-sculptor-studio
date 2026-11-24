
import numpy as np
import pytest

from backend.monte_carlo import simulate_gbm_paths


def test_simulation_shape():
    paths = simulate_gbm_paths(100, 0.05, 0.2, 1, 252, 1000, seed=42)
    assert paths.shape == (1000, 253)


def test_initial_price():
    paths = simulate_gbm_paths(100, 0.05, 0.2, 1, 252, 1000, seed=42)
    assert np.all(paths[:, 0] == 100)


def test_prices_are_positive():
    paths = simulate_gbm_paths(100, 0.05, 0.2, 1, 252, 1000, seed=42)
    assert np.all(paths > 0)


def test_simulation_is_reproducible():
    paths_1 = simulate_gbm_paths(100, 0.05, 0.2, 1, 252, 100, seed=42)
    paths_2 = simulate_gbm_paths(100, 0.05, 0.2, 1, 252, 100, seed=42)

    assert np.array_equal(paths_1, paths_2)


def test_zero_volatility():
    paths = simulate_gbm_paths(100, 0.05, 0, 1, 252, 100, seed=42)

    expected_price = 100 * np.exp(0.05)

    assert np.allclose(paths[:, -1], expected_price)


def test_average_final_price_is_reasonable():
    paths = simulate_gbm_paths(100, 0.05, 0.2, 1, 252, 20000, seed=42)

    expected_price = 100 * np.exp(0.05)
    average_price = np.mean(paths[:, -1])

    assert abs(average_price - expected_price) / expected_price < 0.02


@pytest.mark.parametrize("initial_price", [0, -100])
def test_invalid_initial_price(initial_price):
    with pytest.raises(ValueError, match="Initial price must be positive"):
        simulate_gbm_paths(initial_price, 0.05, 0.2, 1, 252, 100)


def test_negative_volatility():
    with pytest.raises(ValueError, match="Volatility cannot be negative"):
        simulate_gbm_paths(100, 0.05, -0.2, 1, 252, 100)


def test_invalid_maturity():
    with pytest.raises(ValueError, match="Time to maturity must be positive"):
        simulate_gbm_paths(100, 0.05, 0.2, 0, 252, 100)


@pytest.mark.parametrize(
    "n_steps, n_simulations",
    [(0, 100), (252, 0), (-1, 100), (252, -1)]
)
def test_invalid_simulation_dimensions(n_steps, n_simulations):
    with pytest.raises(ValueError, match="Steps and simulations must be positive"):
        simulate_gbm_paths(100, 0.05, 0.2, 1, n_steps, n_simulations)

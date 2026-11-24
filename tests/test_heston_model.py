
import numpy as np
import pytest

from backend.heston_model import (
    simulate_heston_paths,
    price_heston_option
)


def sample_heston_paths():
    return simulate_heston_paths(
        100, 0.04, 0.05, 2, 0.04, 0.3,
        -0.7, 1, 100, 1000, seed=42
    )


def test_heston_simulation_shapes():
    prices, variances = sample_heston_paths()

    assert prices.shape == (1000, 101)
    assert variances.shape == (1000, 101)


def test_heston_initial_values():
    prices, variances = sample_heston_paths()

    assert np.all(prices[:, 0] == 100)
    assert np.all(variances[:, 0] == 0.04)


def test_heston_reproducibility():
    first = sample_heston_paths()
    second = sample_heston_paths()

    assert np.array_equal(first[0], second[0])
    assert np.array_equal(first[1], second[1])


def test_heston_prices_are_positive():
    prices, _ = sample_heston_paths()

    assert np.all(prices > 0)


def test_heston_variance_is_finite():
    _, variances = sample_heston_paths()

    assert np.all(np.isfinite(variances))


def test_heston_call_price_is_positive():
    prices, _ = simulate_heston_paths(
        100, 0.04, 0.05, 2, 0.04, 0.3,
        -0.7, 1, 100, 10000, seed=42
    )

    result = price_heston_option(
        prices, 100, 0.05, 1, "call"
    )

    assert np.isfinite(result)
    assert result > 0


def test_heston_put_price_is_non_negative():
    prices, _ = simulate_heston_paths(
        100, 0.04, 0.05, 2, 0.04, 0.3,
        -0.7, 1, 100, 10000, seed=42
    )

    result = price_heston_option(
        prices, 100, 0.05, 1, "put"
    )

    assert np.isfinite(result)
    assert result >= 0


def test_invalid_initial_price():
    with pytest.raises(ValueError, match="Invalid initial price or variance"):
        simulate_heston_paths(
            0, 0.04, 0.05, 2, 0.04, 0.3,
            -0.7, 1, 100, 1000
        )


def test_invalid_initial_variance():
    with pytest.raises(ValueError, match="Invalid initial price or variance"):
        simulate_heston_paths(
            100, -0.04, 0.05, 2, 0.04, 0.3,
            -0.7, 1, 100, 1000
        )


def test_invalid_variance_parameters():
    with pytest.raises(ValueError, match="Invalid variance parameters"):
        simulate_heston_paths(
            100, 0.04, 0.05, -2, 0.04, 0.3,
            -0.7, 1, 100, 1000
        )


def test_invalid_volatility_of_variance():
    with pytest.raises(ValueError, match="Volatility of variance cannot be negative"):
        simulate_heston_paths(
            100, 0.04, 0.05, 2, 0.04, -0.3,
            -0.7, 1, 100, 1000
        )


@pytest.mark.parametrize("correlation", [-1.5, 1.5])
def test_invalid_correlation(correlation):
    with pytest.raises(ValueError, match="Correlation must be between"):
        simulate_heston_paths(
            100, 0.04, 0.05, 2, 0.04, 0.3,
            correlation, 1, 100, 1000
        )


@pytest.mark.parametrize("maturity", [0, -1])
def test_invalid_maturity(maturity):
    with pytest.raises(ValueError, match="Time to maturity must be positive"):
        simulate_heston_paths(
            100, 0.04, 0.05, 2, 0.04, 0.3,
            -0.7, maturity, 100, 1000
        )


@pytest.mark.parametrize("count", [0, -1])
def test_invalid_simulation_dimensions(count):
    with pytest.raises(ValueError, match="Steps and simulations must be positive"):
        simulate_heston_paths(
            100, 0.04, 0.05, 2, 0.04, 0.3,
            -0.7, 1, count, 1000
        )


def test_invalid_simulation_count():
    with pytest.raises(ValueError, match="Steps and simulations must be positive"):
        simulate_heston_paths(
            100, 0.04, 0.05, 2, 0.04, 0.3,
            -0.7, 1, 100, 0
        )


def test_invalid_price_path_dimension():
    with pytest.raises(ValueError, match="Invalid price paths"):
        price_heston_option(
            np.array([100, 105, 110]), 100, 0.05, 1
        )


def test_invalid_price_path_columns():
    with pytest.raises(ValueError, match="Invalid price paths"):
        price_heston_option(
            np.full((100, 1), 100.0), 100, 0.05, 1
        )


@pytest.mark.parametrize("strike", [0, -100])
def test_invalid_strike(strike):
    with pytest.raises(ValueError, match="Strike must be positive"):
        price_heston_option(
            np.full((100, 11), 100.0),
            strike, 0.05, 1
        )


@pytest.mark.parametrize("maturity", [0, -1])
def test_invalid_option_maturity(maturity):
    with pytest.raises(ValueError, match="Time to maturity must be positive"):
        price_heston_option(
            np.full((100, 11), 100.0),
            100, 0.05, maturity
        )


def test_invalid_option_type():
    with pytest.raises(ValueError, match="Option type must be 'call' or 'put'"):
        price_heston_option(
            np.full((100, 11), 100.0),
            100, 0.05, 1, "invalid"
        )

def test_heston_average_terminal_price():
    prices, _ = simulate_heston_paths(
        initial_price=100,
        initial_variance=0.04,
        risk_free_rate=0.05,
        mean_reversion=2,
        long_term_variance=0.04,
        volatility_of_variance=0.3,
        correlation=-0.7,
        time_to_maturity=1,
        n_steps=252,
        n_simulations=10000,
        seed=42
    )

    expected_price = 100 * np.exp(0.05)

    average_terminal_price = np.mean(prices[:, -1])

    assert np.isclose(
        average_terminal_price,
        expected_price,
        rtol=0.005
    )

def test_heston_average_terminal_variance():
    _, variances = simulate_heston_paths(
        initial_price=100,
        initial_variance=0.04,
        risk_free_rate=0.05,
        mean_reversion=2,
        long_term_variance=0.04,
        volatility_of_variance=0.3,
        correlation=-0.7,
        time_to_maturity=1,
        n_steps=252,
        n_simulations=10000,
        seed=42
    )

    expected_variance = 0.04
    average_terminal_variance = np.mean(variances[:, -1])

    assert np.isclose(
        average_terminal_variance,
        expected_variance,
        rtol=0.05
    )

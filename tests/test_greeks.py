
import numpy as np
import pytest

from backend.greeks import calculate_greeks, calculate_option_price


def test_asian_option_greeks():
    results = calculate_greeks(
        initial_price=100,
        strike=100,
        risk_free_rate=0.05,
        volatility=0.2,
        time_to_maturity=1,
        n_steps=100,
        n_simulations=2000,
        option_model="asian",
        option_type="call",
        seed=42
    )

    assert isinstance(results, dict)

    expected_keys = [
        "Option Price",
        "Delta",
        "Gamma",
        "Vega (1%)",
        "Theta (Daily)",
        "Rho (1%)"
    ]

    assert list(results.keys()) == expected_keys

    for value in results.values():
        assert np.isfinite(value)

    assert results["Option Price"] > 0


def test_invalid_initial_price():
    with pytest.raises(ValueError, match="Initial price"):
        calculate_greeks(0, 100, 0.05, 0.2, 1)


def test_invalid_volatility():
    with pytest.raises(ValueError, match="Volatility"):
        calculate_greeks(100, 100, 0.05, 0, 1)


def test_invalid_maturity():
    with pytest.raises(ValueError, match="Time to maturity"):
        calculate_greeks(100, 100, 0.05, 0.2, 1 / 365)


def test_invalid_option_type():
    with pytest.raises(ValueError, match="Option type"):
        calculate_greeks(
            100, 100, 0.05, 0.2, 1,
            option_type="invalid"
        )


def test_barrier_option_requires_barrier():
    with pytest.raises(ValueError, match="Barrier level"):
        calculate_greeks(
            100, 100, 0.05, 0.2, 1,
            option_model="barrier",
            barrier=None
        )


def test_unsupported_option_model():
    with pytest.raises(ValueError, match="Option model"):
        calculate_greeks(
            100, 100, 0.05, 0.2, 1,
            option_model="unsupported"
        )


def test_calculate_option_price_requires_barrier():
    with pytest.raises(ValueError, match="Barrier level"):
        calculate_option_price(
            100, 100, 0.05, 0.2, 1,
            100, 1000, "barrier"
        )


def test_calculate_option_price_rejects_unsupported_model():
    with pytest.raises(
        ValueError,
        match="Option model must be asian, lookback, or barrier"
    ):
        calculate_option_price(
            100, 100, 0.05, 0.2, 1,
            100, 1000, "unsupported"
        )

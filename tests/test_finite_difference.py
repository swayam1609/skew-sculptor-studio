
import numpy as np
import pytest

from backend.finite_difference import price_barrier_option_fd


def test_finite_difference_price():
    price = price_barrier_option_fd(
        initial_price=100,
        strike=100,
        barrier=80,
        risk_free_rate=0.05,
        volatility=0.2,
        time_to_maturity=1,
        option_type="call",
        barrier_type="down-and-out",
        n_price_steps=100,
        n_time_steps=100
    )

    assert np.isfinite(price)
    assert price >= 0


def test_up_and_out_call_price():
    price = price_barrier_option_fd(
        100, 100, 120, 0.05, 0.2, 1,
        option_type="call",
        barrier_type="up-and-out",
        n_price_steps=60,
        n_time_steps=60
    )

    assert np.isfinite(price)
    assert price >= 0


def test_up_and_out_put_price():
    price = price_barrier_option_fd(
        100, 100, 120, 0.05, 0.2, 1,
        option_type="put",
        barrier_type="up-and-out",
        n_price_steps=60,
        n_time_steps=60
    )

    assert np.isfinite(price)
    assert price >= 0


def test_down_and_out_put_price():
    price = price_barrier_option_fd(
        100, 100, 80, 0.05, 0.2, 1,
        option_type="put",
        barrier_type="down-and-out",
        n_price_steps=60,
        n_time_steps=60
    )

    assert np.isfinite(price)
    assert price >= 0


@pytest.mark.parametrize("initial_price", [0, -100])
def test_invalid_initial_price(initial_price):
    with pytest.raises(ValueError, match="Initial price"):
        price_barrier_option_fd(
            initial_price, 100, 80, 0.05, 0.2, 1
        )


@pytest.mark.parametrize(
    "strike, barrier",
    [(0, 80), (100, 0)]
)
def test_invalid_strike_or_barrier(strike, barrier):
    with pytest.raises(ValueError, match="Strike and barrier"):
        price_barrier_option_fd(
            100, strike, barrier, 0.05, 0.2, 1
        )


def test_invalid_volatility():
    with pytest.raises(ValueError, match="Volatility"):
        price_barrier_option_fd(
            100, 100, 80, 0.05, 0, 1
        )


def test_invalid_maturity():
    with pytest.raises(ValueError, match="Time to maturity"):
        price_barrier_option_fd(
            100, 100, 80, 0.05, 0.2, 0
        )


@pytest.mark.parametrize(
    "price_steps, time_steps",
    [(2, 100), (100, 0)]
)
def test_invalid_grid_steps(price_steps, time_steps):
    with pytest.raises(ValueError, match="Grid steps"):
        price_barrier_option_fd(
            100, 100, 80, 0.05, 0.2, 1,
            n_price_steps=price_steps,
            n_time_steps=time_steps
        )


def test_invalid_option_type():
    with pytest.raises(ValueError, match="Option type"):
        price_barrier_option_fd(
            100, 100, 80, 0.05, 0.2, 1,
            option_type="invalid"
        )


def test_invalid_barrier_type():
    with pytest.raises(ValueError, match="Barrier type"):
        price_barrier_option_fd(
            100, 100, 80, 0.05, 0.2, 1,
            barrier_type="invalid"
        )


def test_up_barrier_must_be_above_spot():
    with pytest.raises(ValueError, match="barrier must be above spot"):
        price_barrier_option_fd(
            100, 100, 90, 0.05, 0.2, 1,
            barrier_type="up-and-out"
        )


def test_down_barrier_must_be_below_spot():
    with pytest.raises(ValueError, match="barrier must be below spot"):
        price_barrier_option_fd(
            100, 100, 100, 0.05, 0.2, 1,
            barrier_type="down-and-out"
        )

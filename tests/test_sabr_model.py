
import numpy as np
import pytest

from backend.sabr_model import calculate_sabr_volatility


def test_sabr_at_the_money_volatility():
    volatility = calculate_sabr_volatility(
        forward=100,
        strike=100,
        time_to_maturity=1,
        alpha=0.2,
        beta=0.5,
        rho=-0.3,
        nu=0.4
    )

    assert np.isfinite(volatility)
    assert volatility > 0
    assert np.isclose(volatility, 0.020225, atol=0.0001)


def test_sabr_volatility_for_multiple_strikes():
    strikes = [80, 90, 100, 110, 120]

    volatilities = [
        calculate_sabr_volatility(
            forward=100,
            strike=strike,
            time_to_maturity=1,
            alpha=0.2,
            beta=0.5,
            rho=-0.3,
            nu=0.4
        )
        for strike in strikes
    ]

    assert len(volatilities) == 5
    assert all(np.isfinite(vol) and vol > 0 for vol in volatilities)


def test_sabr_atm_with_zero_volatility_of_volatility():
    volatility = calculate_sabr_volatility(
        forward=100,
        strike=100,
        time_to_maturity=1,
        alpha=0.2,
        beta=0.5,
        rho=0,
        nu=0
    )

    assert np.isfinite(volatility)
    assert volatility > 0


def test_sabr_with_beta_zero():
    volatility = calculate_sabr_volatility(
        100, 100, 1, 0.2, 0, -0.3, 0.4
    )

    assert np.isfinite(volatility)
    assert volatility > 0


def test_sabr_with_beta_one():
    volatility = calculate_sabr_volatility(
        100, 100, 1, 0.2, 1, -0.3, 0.4
    )

    assert np.isfinite(volatility)
    assert volatility > 0


def test_sabr_with_zero_rho():
    volatility = calculate_sabr_volatility(
        100, 110, 1, 0.2, 0.5, 0, 0.4
    )

    assert np.isfinite(volatility)
    assert volatility > 0


def test_invalid_forward():
    with pytest.raises(ValueError):
        calculate_sabr_volatility(
            0, 100, 1, 0.2, 0.5, -0.3, 0.4
        )


def test_invalid_strike():
    with pytest.raises(ValueError):
        calculate_sabr_volatility(
            100, 0, 1, 0.2, 0.5, -0.3, 0.4
        )


def test_invalid_maturity():
    with pytest.raises(ValueError):
        calculate_sabr_volatility(
            100, 100, 0, 0.2, 0.5, -0.3, 0.4
        )


def test_invalid_alpha():
    with pytest.raises(ValueError):
        calculate_sabr_volatility(
            100, 100, 1, 0, 0.5, -0.3, 0.4
        )


def test_negative_nu():
    with pytest.raises(ValueError):
        calculate_sabr_volatility(
            100, 100, 1, 0.2, 0.5, -0.3, -0.4
        )


def test_invalid_beta():
    with pytest.raises(ValueError):
        calculate_sabr_volatility(
            100, 100, 1, 0.2, 1.5, -0.3, 0.4
        )


def test_invalid_rho():
    with pytest.raises(ValueError):
        calculate_sabr_volatility(
            100, 100, 1, 0.2, 0.5, 1, 0.4
        )



def test_sabr_negative_rho_produces_downward_skew():
    low_strike_vol = calculate_sabr_volatility(
        100, 80, 1, 0.2, 0.5, -0.3, 0.4
    )

    high_strike_vol = calculate_sabr_volatility(
        100, 120, 1, 0.2, 0.5, -0.3, 0.4
    )

    assert low_strike_vol > high_strike_vol


def test_sabr_zero_nu_matches_cev_limit():
    forward = 100
    strike = 110
    maturity = 1
    alpha = 0.2
    beta = 0.5

    volatility = calculate_sabr_volatility(
        forward, strike, maturity, alpha, beta, 0, 0
    )

    one_minus_beta = 1 - beta
    log_fk = np.log(forward / strike)

    fk_power = (
        forward * strike
    ) ** (one_minus_beta / 2)

    log_correction = (
        one_minus_beta ** 2 * log_fk ** 2 / 24
        + one_minus_beta ** 4 * log_fk ** 4 / 1920
    )

    expected_volatility = (
        alpha / (fk_power * (1 + log_correction))
        * (
            1
            + one_minus_beta ** 2 * alpha ** 2
            / (24 * fk_power ** 2) * maturity
        )
    )

    assert np.isclose(volatility, expected_volatility, rtol=1e-10)


def test_sabr_volatility_is_positive_across_strikes():
    strikes = np.linspace(70, 130, 25)

    volatilities = [
        calculate_sabr_volatility(
            100, strike, 1, 0.2, 0.5, -0.3, 0.4
        )
        for strike in strikes
    ]

    assert np.all(np.isfinite(volatilities))
    assert np.all(np.array(volatilities) > 0)

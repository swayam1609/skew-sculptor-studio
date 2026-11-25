import numpy as np
import pandas as pd
import pytest

from backend.smile_dynamics import calculate_smile_dynamics


@pytest.fixture
def sample_options_data():
    return pd.DataFrame({
        "strike": [80, 90, 100, 110, 120],
        "maturity": [0.5] * 5,
        "implied_volatility": [0.30, 0.25, 0.20, 0.22, 0.26]
    })


def test_sticky_strike_preserves_volatility(sample_options_data):
    result = calculate_smile_dynamics(
        sample_options_data,
        old_spot=100,
        new_spot=105,
        method="sticky_strike"
    )

    assert np.allclose(
        result["original_iv"],
        result["adjusted_iv"]
    )


def test_sticky_delta_returns_valid_values(sample_options_data):
    result = calculate_smile_dynamics(
        sample_options_data,
        old_spot=100,
        new_spot=105,
        method="sticky_delta"
    )

    assert np.isfinite(result["adjusted_iv"]).all()
    assert (result["adjusted_iv"] > 0).all()


def test_sticky_delta_changes_smile(sample_options_data):
    result = calculate_smile_dynamics(
        sample_options_data,
        old_spot=100,
        new_spot=115,
        method="sticky_delta"
    )

    assert not np.allclose(
        result["original_iv"],
        result["adjusted_iv"]
    )


def test_output_columns(sample_options_data):
    result = calculate_smile_dynamics(
        sample_options_data,
        100,
        105
    )

    expected_columns = {
        "strike",
        "maturity",
        "old_spot",
        "new_spot",
        "old_moneyness",
        "new_moneyness",
        "old_delta",
        "new_delta",
        "original_iv",
        "adjusted_iv",
        "method"
    }

    assert expected_columns.issubset(result.columns)


def test_invalid_spot(sample_options_data):
    with pytest.raises(ValueError):
        calculate_smile_dynamics(
            sample_options_data,
            old_spot=0,
            new_spot=105
        )


def test_invalid_method(sample_options_data):
    with pytest.raises(ValueError):
        calculate_smile_dynamics(
            sample_options_data,
            100,
            105,
            method="invalid"
        )


def test_invalid_option_type(sample_options_data):
    with pytest.raises(ValueError):
        calculate_smile_dynamics(
            sample_options_data,
            100,
            105,
            option_type="invalid"
        )


def test_missing_columns():
    data = pd.DataFrame({
        "strike": [100],
        "implied_volatility": [0.20]
    })

    with pytest.raises(ValueError):
        calculate_smile_dynamics(data, 100, 105)


def test_empty_data():
    data = pd.DataFrame(
        columns=["strike", "maturity", "implied_volatility"]
    )

    with pytest.raises(ValueError):
        calculate_smile_dynamics(data, 100, 105)


def test_put_smile(sample_options_data):
    result = calculate_smile_dynamics(
        sample_options_data,
        100,
        105,
        option_type="put",
        method="sticky_delta"
    )

    assert np.isfinite(result["adjusted_iv"]).all()
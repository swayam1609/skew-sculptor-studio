import pandas as pd
import pytest

from backend.skew_metrics import calculate_skew_metrics


@pytest.fixture
def sample_options_data():
    return pd.DataFrame({
        "maturity": [0.25] * 5 + [0.50] * 5,
        "delta": [
            -0.50, -0.25, -0.10, 0.25, 0.50,
            -0.50, -0.25, -0.10, 0.25, 0.50
        ],
        "implied_volatility": [
            0.30, 0.28, 0.32, 0.24, 0.20,
            0.27, 0.25, 0.29, 0.22, 0.19
        ]
    })


def test_skew_metrics_output_columns(sample_options_data):
    result = calculate_skew_metrics(sample_options_data)

    expected_columns = {
        "maturity",
        "call_25d_iv",
        "put_25d_iv",
        "atm_iv",
        "risk_reversal",
        "butterfly",
        "skew_slope"
    }

    assert expected_columns.issubset(result.columns)


def test_skew_metrics_maturity_count(sample_options_data):
    result = calculate_skew_metrics(sample_options_data)

    assert len(result) == 2


def test_risk_reversal_calculation(sample_options_data):
    result = calculate_skew_metrics(sample_options_data)

    expected = 0.24 - 0.28

    assert result.iloc[0]["risk_reversal"] == pytest.approx(
        expected
    )


def test_butterfly_calculation(sample_options_data):
    result = calculate_skew_metrics(sample_options_data)

    expected = ((0.24 + 0.28) / 2) - 0.20

    assert result.iloc[0]["butterfly"] == pytest.approx(
        expected
    )


def test_skew_slope_calculation(sample_options_data):
    result = calculate_skew_metrics(sample_options_data)

    expected = (0.24 - 0.28) / 0.50

    assert result.iloc[0]["skew_slope"] == pytest.approx(
        expected
    )


def test_maturity_sorted(sample_options_data):
    result = calculate_skew_metrics(sample_options_data)

    assert result["maturity"].is_monotonic_increasing


def test_missing_columns():
    data = pd.DataFrame({
        "strike": [100],
        "implied_volatility": [0.20]
    })

    with pytest.raises(ValueError):
        calculate_skew_metrics(data)


def test_empty_data():
    data = pd.DataFrame(
        columns=[
            "maturity",
            "delta",
            "implied_volatility"
        ]
    )

    with pytest.raises(ValueError):
        calculate_skew_metrics(data)


def test_invalid_maturity():
    data = pd.DataFrame({
        "maturity": [0],
        "delta": [-0.25],
        "implied_volatility": [0.25]
    })

    with pytest.raises(ValueError):
        calculate_skew_metrics(data)


def test_invalid_delta():
    data = pd.DataFrame({
        "maturity": [0.25],
        "delta": [1.5],
        "implied_volatility": [0.25]
    })

    with pytest.raises(ValueError):
        calculate_skew_metrics(data)
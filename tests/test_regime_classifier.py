
import numpy as np
import pandas as pd
import pytest

from backend.regime_classifier import (
    classify_market_regimes,
    summarize_regimes,
)


@pytest.fixture
def sample_market_data():
    return pd.DataFrame({
        "realized_volatility": [
            0.10, 0.12, 0.11, 0.13,
            0.15, 0.18, 0.20, 0.25,
            0.30, 0.35, 0.40, 0.45,
        ],
        "skew_slope": [
            0.40, 0.10, 0.35, 0.15,
            0.30, 0.20, 0.25, 0.05,
            0.45, 0.12, 0.38, 0.08,
        ],
    })


# ==================================================
# REGIME CLASSIFICATION
# ==================================================

def test_classification_output_column(sample_market_data):
    result = classify_market_regimes(sample_market_data)

    assert "regime" in result.columns


def test_classification_preserves_row_count(sample_market_data):
    result = classify_market_regimes(sample_market_data)

    assert len(result) == len(sample_market_data)


def test_classification_has_valid_regimes(sample_market_data):
    result = classify_market_regimes(sample_market_data)

    valid_regimes = {
        "Calm",
        "High Volatility",
        "Steep Skew",
        "High Volatility + Steep Skew",
        "Unknown",
    }

    assert set(result["regime"].unique()).issubset(valid_regimes)


def test_high_volatility_classification(sample_market_data):
    result = classify_market_regimes(
        sample_market_data,
        volatility_quantile=0.50,
        skew_quantile=0.99,
    )

    assert "High Volatility" in result["regime"].values


def test_steep_skew_classification(sample_market_data):
    result = classify_market_regimes(
        sample_market_data,
        volatility_quantile=0.99,
        skew_quantile=0.50,
    )

    assert "Steep Skew" in result["regime"].values


def test_combined_regime_classification(sample_market_data):
    result = classify_market_regimes(
        sample_market_data,
        volatility_quantile=0.50,
        skew_quantile=0.50,
    )

    assert "High Volatility + Steep Skew" in result["regime"].values


def test_calm_regime_classification(sample_market_data):
    result = classify_market_regimes(
        sample_market_data,
        volatility_quantile=0.50,
        skew_quantile=0.50,
    )

    assert "Calm" in result["regime"].values


def test_thresholds_are_saved(sample_market_data):
    result = classify_market_regimes(sample_market_data)

    assert "volatility_threshold" in result.attrs
    assert "skew_threshold" in result.attrs


def test_thresholds_are_finite(sample_market_data):
    result = classify_market_regimes(sample_market_data)

    assert np.isfinite(result.attrs["volatility_threshold"])
    assert np.isfinite(result.attrs["skew_threshold"])


# ==================================================
# INPUT VALIDATION
# ==================================================

def test_missing_columns():
    data = pd.DataFrame({
        "realized_volatility": [0.1, 0.2]
    })

    with pytest.raises(ValueError):
        classify_market_regimes(data)


def test_empty_classification_data():
    data = pd.DataFrame(
        columns=["realized_volatility", "skew_slope"]
    )

    with pytest.raises(ValueError):
        classify_market_regimes(data)


def test_invalid_volatility_quantile(sample_market_data):
    with pytest.raises(ValueError):
        classify_market_regimes(
            sample_market_data,
            volatility_quantile=1.5,
        )


def test_invalid_skew_quantile(sample_market_data):
    with pytest.raises(ValueError):
        classify_market_regimes(
            sample_market_data,
            skew_quantile=-0.1,
        )


def test_zero_volatility_quantile(sample_market_data):
    with pytest.raises(ValueError):
        classify_market_regimes(
            sample_market_data,
            volatility_quantile=0,
        )


def test_zero_skew_quantile(sample_market_data):
    with pytest.raises(ValueError):
        classify_market_regimes(
            sample_market_data,
            skew_quantile=0,
        )


def test_missing_observations_become_unknown():
    data = pd.DataFrame({
        "realized_volatility": [0.10, np.nan, 0.30, 0.40],
        "skew_slope": [0.10, 0.20, np.nan, 0.40],
    })

    result = classify_market_regimes(data)

    assert result.loc[1, "regime"] == "Unknown"
    assert result.loc[2, "regime"] == "Unknown"


def test_classification_does_not_modify_input(sample_market_data):
    original = sample_market_data.copy(deep=True)

    classify_market_regimes(sample_market_data)

    pd.testing.assert_frame_equal(sample_market_data, original)


# ==================================================
# REGIME SUMMARY
# ==================================================

def test_summary_output_columns(sample_market_data):
    classified = classify_market_regimes(sample_market_data)
    result = summarize_regimes(classified)

    expected = {
        "regime",
        "observations",
        "percentage",
    }

    assert expected.issubset(result.columns)


def test_summary_counts_add_up(sample_market_data):
    classified = classify_market_regimes(sample_market_data)
    result = summarize_regimes(classified)

    assert result["observations"].sum() == len(classified)


def test_summary_percentages_add_up(sample_market_data):
    classified = classify_market_regimes(sample_market_data)
    result = summarize_regimes(classified)

    assert result["percentage"].sum() == pytest.approx(100.0)


def test_summary_percentages_are_valid(sample_market_data):
    classified = classify_market_regimes(sample_market_data)
    result = summarize_regimes(classified)

    assert (result["percentage"] >= 0).all()
    assert (result["percentage"] <= 100).all()


def test_summary_empty_data():
    data = pd.DataFrame({
        "regime": []
    })

    result = summarize_regimes(data)

    assert result.empty
    assert {
        "regime",
        "observations",
        "percentage",
    }.issubset(result.columns)


def test_summary_missing_regime_column():
    data = pd.DataFrame({
        "realized_volatility": [0.1, 0.2]
    })

    with pytest.raises(ValueError):
        summarize_regimes(data)


def test_summary_does_not_modify_input(sample_market_data):
    classified = classify_market_regimes(sample_market_data)
    original = classified.copy(deep=True)

    summarize_regimes(classified)

    pd.testing.assert_frame_equal(classified, original)

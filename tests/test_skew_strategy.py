
import numpy as np
import pandas as pd
import pytest

from backend.skew_strategy import (
    generate_skew_signals,
    backtest_skew_strategy,
    calculate_strategy_performance,
)


@pytest.fixture
def sample_skew_data():
    return pd.DataFrame({
        "risk_reversal": [
            0.02, 0.03, 0.01, -0.01, -0.02,
            -0.03, -0.04, 0.01, 0.04, 0.05,
            0.03, -0.02, -0.04, 0.02, 0.01,
        ]
    })


@pytest.fixture
def sample_backtest_data():
    return pd.DataFrame({
        "signal": [1, 1, -1, 0, 1],
        "forward_return": [0.01, 0.02, -0.01, 0.03, 0.005],
    })


# --------------------------------------------------
# Signal generation tests
# --------------------------------------------------

def test_generate_signals_output_columns(sample_skew_data):
    result = generate_skew_signals(sample_skew_data, lookback=5)

    expected = {
        "risk_reversal",
        "skew_mean",
        "skew_std",
        "skew_zscore",
        "signal",
    }

    assert expected.issubset(result.columns)


def test_generate_signals_valid_values(sample_skew_data):
    result = generate_skew_signals(sample_skew_data, lookback=5)

    assert set(result["signal"].unique()).issubset({-1, 0, 1})


def test_generate_signals_detects_low_skew():
    data = pd.DataFrame({
        "risk_reversal": [0.01] * 10 + [-0.10]
    })

    result = generate_skew_signals(
        data,
        lookback=5,
        entry_zscore=1.0,
    )

    assert result["signal"].iloc[-1] == 1


def test_generate_signals_detects_high_skew():
    data = pd.DataFrame({
        "risk_reversal": [-0.01] * 10 + [0.10]
    })

    result = generate_skew_signals(
        data,
        lookback=5,
        entry_zscore=1.0,
    )

    assert result["signal"].iloc[-1] == -1


def test_generate_signals_missing_column(sample_skew_data):
    with pytest.raises(ValueError):
        generate_skew_signals(
            sample_skew_data,
            metric_column="missing_column",
        )


def test_generate_signals_invalid_lookback(sample_skew_data):
    with pytest.raises(ValueError):
        generate_skew_signals(sample_skew_data, lookback=0)


def test_generate_signals_invalid_entry_zscore(sample_skew_data):
    with pytest.raises(ValueError):
        generate_skew_signals(
            sample_skew_data,
            entry_zscore=0,
        )


def test_generate_signals_does_not_modify_input(sample_skew_data):
    original = sample_skew_data.copy(deep=True)

    generate_skew_signals(sample_skew_data, lookback=5)

    pd.testing.assert_frame_equal(sample_skew_data, original)


# --------------------------------------------------
# Backtesting tests
# --------------------------------------------------

def test_backtest_output_columns(sample_backtest_data):
    result = backtest_skew_strategy(
        sample_backtest_data,
        return_column="forward_return",
    )

    expected = {
        "position",
        "transaction_cost",
        "strategy_return",
        "cumulative_return",
    }

    assert expected.issubset(result.columns)


def test_backtest_shifts_position(sample_backtest_data):
    result = backtest_skew_strategy(
        sample_backtest_data,
        return_column="forward_return",
        transaction_cost_bps=0,
    )

    assert result["position"].tolist() == [0, 1, 1, -1, 0]


def test_backtest_avoids_lookahead(sample_backtest_data):
    result = backtest_skew_strategy(
        sample_backtest_data,
        return_column="forward_return",
        transaction_cost_bps=0,
    )

    assert result["position"].iloc[0] == 0
    assert result["position"].iloc[1] == sample_backtest_data["signal"].iloc[0]


def test_backtest_transaction_costs(sample_backtest_data):
    result = backtest_skew_strategy(
        sample_backtest_data,
        return_column="forward_return",
        transaction_cost_bps=10,
    )

    assert (result["transaction_cost"] >= 0).all()
    assert result["transaction_cost"].sum() > 0


def test_zero_transaction_cost(sample_backtest_data):
    result = backtest_skew_strategy(
        sample_backtest_data,
        return_column="forward_return",
        transaction_cost_bps=0,
    )

    assert np.allclose(result["transaction_cost"], 0)


def test_backtest_invalid_signal():
    data = pd.DataFrame({
        "signal": [1, 2, 0],
        "forward_return": [0.01, 0.02, 0.03],
    })

    with pytest.raises(ValueError):
        backtest_skew_strategy(data, "forward_return")


def test_backtest_missing_return_column():
    data = pd.DataFrame({"signal": [1, 0]})

    with pytest.raises(ValueError):
        backtest_skew_strategy(data, "forward_return")


def test_backtest_missing_signal_column():
    data = pd.DataFrame({"forward_return": [0.01, 0.02]})

    with pytest.raises(ValueError):
        backtest_skew_strategy(data, "forward_return")


def test_backtest_invalid_transaction_cost(sample_backtest_data):
    with pytest.raises(ValueError):
        backtest_skew_strategy(
            sample_backtest_data,
            return_column="forward_return",
            transaction_cost_bps=-5,
        )


def test_backtest_does_not_modify_input(sample_backtest_data):
    original = sample_backtest_data.copy(deep=True)

    backtest_skew_strategy(
        sample_backtest_data,
        return_column="forward_return",
    )

    pd.testing.assert_frame_equal(sample_backtest_data, original)


# --------------------------------------------------
# Performance metric tests
# --------------------------------------------------

def test_performance_metrics():
    data = pd.DataFrame({
        "strategy_return": [0.01, -0.005, 0.02, 0.01, -0.002]
    })

    result = calculate_strategy_performance(data)

    expected = {
        "total_return",
        "annualized_volatility",
        "sharpe_ratio",
        "maximum_drawdown",
        "number_of_observations",
    }

    assert expected.issubset(result.keys())
    assert result["number_of_observations"] == 5


def test_performance_total_return():
    returns = [0.01, 0.02, -0.01]

    data = pd.DataFrame({
        "strategy_return": returns
    })

    result = calculate_strategy_performance(data)

    expected_return = np.prod(1 + np.array(returns)) - 1

    assert result["total_return"] == pytest.approx(expected_return)


def test_performance_volatility_is_nonnegative():
    data = pd.DataFrame({
        "strategy_return": [0.01, -0.02, 0.015, 0.005, -0.01]
    })

    result = calculate_strategy_performance(data)

    assert result["annualized_volatility"] >= 0


def test_performance_empty_data():
    data = pd.DataFrame({
        "strategy_return": []
    })

    with pytest.raises(ValueError):
        calculate_strategy_performance(data)


def test_performance_missing_column():
    data = pd.DataFrame({
        "returns": [0.01, 0.02, 0.03]
    })

    with pytest.raises(ValueError):
        calculate_strategy_performance(data)


def test_performance_does_not_modify_input():
    data = pd.DataFrame({
        "strategy_return": [0.01, -0.005, 0.02]
    })

    original = data.copy(deep=True)

    calculate_strategy_performance(data)

    pd.testing.assert_frame_equal(data, original)

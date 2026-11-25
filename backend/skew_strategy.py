import numpy as np
import pandas as pd


def generate_skew_signals(
    data,
    metric_column="risk_reversal",
    lookback=60,
    entry_zscore=1.0
):
    """
    Generate simple mean-reversion signals from a skew metric.

    Signal:
         1 = Long
        -1 = Short
         0 = No position

    A high positive z-score produces a short signal.
    A low negative z-score produces a long signal.

    This is a research signal, not a complete options strategy.
    """

    if metric_column not in data.columns:
        raise ValueError(
            f"Missing column: {metric_column}"
        )

    if lookback < 2:
        raise ValueError("Lookback must be at least 2.")

    if entry_zscore <= 0:
        raise ValueError("Entry z-score must be positive.")

    result = data.copy()

    metric = pd.to_numeric(
        result[metric_column],
        errors="coerce"
    )

    rolling_mean = metric.rolling(
        window=lookback,
        min_periods=lookback
    ).mean()

    rolling_std = metric.rolling(
        window=lookback,
        min_periods=lookback
    ).std()

    rolling_std = rolling_std.replace(0, np.nan)

    result["skew_mean"] = rolling_mean
    result["skew_std"] = rolling_std

    result["skew_zscore"] = (
        metric - rolling_mean
    ) / rolling_std

    result["signal"] = 0

    result.loc[
        result["skew_zscore"] > entry_zscore,
        "signal"
    ] = -1

    result.loc[
        result["skew_zscore"] < -entry_zscore,
        "signal"
    ] = 1

    return result


def backtest_skew_strategy(
    data,
    return_column,
    transaction_cost_bps=5
):
    """
    Calculate a simple signal-based strategy return series.

    Required columns:
        signal
        return_column

    The return column must contain the forward return
    corresponding to each signal observation.

    Signals are shifted by one period to avoid look-ahead bias.
    """

    required_columns = {
        "signal",
        return_column
    }

    if not required_columns.issubset(data.columns):
        raise ValueError(
            f"Required columns: {required_columns}"
        )

    if transaction_cost_bps < 0:
        raise ValueError(
            "Transaction costs cannot be negative."
        )

    result = data.copy()

    if not result["signal"].dropna().isin([-1, 0, 1]).all():
        raise ValueError(
            "Signals must contain only -1, 0 or 1."
        )

    forward_returns = pd.to_numeric(
        result[return_column],
        errors="coerce"
    )

    if not np.isfinite(
        forward_returns.dropna()
    ).all():
        raise ValueError("Returns must be finite.")

    result["position"] = (
        result["signal"].shift(1).fillna(0)
    )

    position_change = result["position"].diff().abs()

    position_change.iloc[0] = abs(
        result["position"].iloc[0]
    )

    result["transaction_cost"] = (
        position_change * transaction_cost_bps / 10000
    )

    result["strategy_return"] = (
        result["position"] * forward_returns
        - result["transaction_cost"]
    )

    result["strategy_return"] = (
        result["strategy_return"].fillna(0)
    )

    result["cumulative_return"] = (
        1 + result["strategy_return"]
    ).cumprod() - 1

    return result


def calculate_strategy_performance(strategy_data):
    """
    Calculate basic performance statistics.
    """

    if "strategy_return" not in strategy_data.columns:
        raise ValueError(
            "Missing strategy_return column."
        )

    returns = strategy_data[
        "strategy_return"
    ].dropna()

    if returns.empty:
        raise ValueError("No strategy returns available.")

    cumulative_return = (
        (1 + returns).prod() - 1
    )

    volatility = returns.std() * np.sqrt(252)

    if returns.std() > 0:
        sharpe_ratio = (
            returns.mean() / returns.std()
        ) * np.sqrt(252)
    else:
        sharpe_ratio = 0.0

    cumulative_values = (1 + returns).cumprod()

    running_maximum = cumulative_values.cummax()

    drawdown = (
        cumulative_values / running_maximum
    ) - 1

    maximum_drawdown = drawdown.min()

    return {
        "total_return": float(cumulative_return),
        "annualized_volatility": float(volatility),
        "sharpe_ratio": float(sharpe_ratio),
        "maximum_drawdown": float(maximum_drawdown),
        "number_of_observations": int(len(returns))
    }
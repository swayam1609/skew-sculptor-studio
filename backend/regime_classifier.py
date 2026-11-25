import pandas as pd


def classify_market_regimes(
    data,
    volatility_column="realized_volatility",
    skew_column="skew_slope",
    volatility_quantile=0.75,
    skew_quantile=0.75
):
    """
    Classify market observations using volatility and skew.

    Regimes:
        Calm
        High Volatility
        Steep Skew
        High Volatility + Steep Skew

    Thresholds are calculated from the supplied dataset
    using the selected quantiles.
    """

    required_columns = {
        volatility_column,
        skew_column
    }

    if not required_columns.issubset(data.columns):
        raise ValueError(
            f"Required columns: {required_columns}"
        )

    if not 0 < volatility_quantile < 1:
        raise ValueError(
            "Volatility quantile must be between 0 and 1."
        )

    if not 0 < skew_quantile < 1:
        raise ValueError(
            "Skew quantile must be between 0 and 1."
        )

    result = data.copy()

    result[volatility_column] = pd.to_numeric(
        result[volatility_column],
        errors="coerce"
    )

    result[skew_column] = pd.to_numeric(
        result[skew_column],
        errors="coerce"
    )

    valid_volatility = result[
        volatility_column
    ].dropna()

    valid_skew = result[
        skew_column
    ].dropna().abs()

    if valid_volatility.empty or valid_skew.empty:
        raise ValueError(
            "Insufficient valid data for regime classification."
        )

    volatility_threshold = valid_volatility.quantile(
        volatility_quantile
    )

    skew_threshold = valid_skew.quantile(
        skew_quantile
    )

    high_volatility = (
        result[volatility_column] > volatility_threshold
    )

    steep_skew = (
        result[skew_column].abs() > skew_threshold
    )

    result["regime"] = "Calm"

    result.loc[
        high_volatility & ~steep_skew,
        "regime"
    ] = "High Volatility"

    result.loc[
        ~high_volatility & steep_skew,
        "regime"
    ] = "Steep Skew"

    result.loc[
        high_volatility & steep_skew,
        "regime"
    ] = "High Volatility + Steep Skew"

    missing_data = (
        result[volatility_column].isna()
        | result[skew_column].isna()
    )

    result.loc[
        missing_data,
        "regime"
    ] = "Unknown"

    result.attrs["volatility_threshold"] = float(
        volatility_threshold
    )

    result.attrs["skew_threshold"] = float(
        skew_threshold
    )

    return result


def summarize_regimes(data):
    """
    Summarize the number and proportion of observations
    in each market regime.
    """

    if "regime" not in data.columns:
        raise ValueError(
            "Missing regime column. Classify regimes first."
        )

    summary = (
        data["regime"]
        .value_counts()
        .rename_axis("regime")
        .reset_index(name="observations")
    )

    total = summary["observations"].sum()

    summary["percentage"] = (
        summary["observations"] / total * 100
    )

    return summary
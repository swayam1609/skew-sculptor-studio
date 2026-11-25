import numpy as np
import pandas as pd


def _interpolate_volatility(data, target_delta):
    """
    Find implied volatility at a selected option delta.
    """

    data = data[["delta", "implied_volatility"]].dropna()
    data = data.groupby("delta", as_index=False)["implied_volatility"].mean()
    data = data.sort_values("delta")

    if data.empty:
        raise ValueError("No valid delta observations found.")

    if target_delta < data["delta"].min() or target_delta > data["delta"].max():
        raise ValueError(
            f"Delta {target_delta} is outside the available data range."
        )

    return float(
        np.interp(
            target_delta,
            data["delta"],
            data["implied_volatility"]
        )
    )


def calculate_skew_metrics(options_data):
    """
    Calculate 25-delta risk reversal, butterfly and skew slope.

    Required columns:
        maturity
        delta
        implied_volatility

    Delta convention:
        Calls: positive delta
        Puts: negative delta

    Risk Reversal = 25D Call IV - 25D Put IV

    Butterfly = (25D Call IV + 25D Put IV) / 2 - ATM IV
    """

    required_columns = {
        "maturity",
        "delta",
        "implied_volatility"
    }

    if not required_columns.issubset(options_data.columns):
        raise ValueError(
            f"Required columns: {required_columns}"
        )

    data = options_data.copy()

    data = data.dropna(
        subset=["maturity", "delta", "implied_volatility"]
    )

    if data.empty:
        raise ValueError("Options data is empty.")

    if (data["maturity"] <= 0).any():
        raise ValueError("Maturity must be positive.")

    if (data["implied_volatility"] <= 0).any():
        raise ValueError("Implied volatility must be positive.")

    if not data["delta"].between(-1, 1).all():
        raise ValueError("Delta values must be between -1 and 1.")

    results = []

    for maturity, group in data.groupby("maturity"):

        call_data = group[group["delta"] > 0]
        put_data = group[group["delta"] < 0]

        call_25_iv = _interpolate_volatility(
            call_data, 0.25
        )

        put_25_iv = _interpolate_volatility(
            put_data, -0.25
        )

        atm_iv = _interpolate_volatility(
            call_data, 0.50
        )

        risk_reversal = call_25_iv - put_25_iv

        butterfly = (
            (call_25_iv + put_25_iv) / 2
        ) - atm_iv

        skew_slope = (
            call_25_iv - put_25_iv
        ) / 0.50

        results.append({
            "maturity": maturity,
            "call_25d_iv": call_25_iv,
            "put_25d_iv": put_25_iv,
            "atm_iv": atm_iv,
            "risk_reversal": risk_reversal,
            "butterfly": butterfly,
            "skew_slope": skew_slope
        })

    return pd.DataFrame(results).sort_values(
        "maturity"
    ).reset_index(drop=True)
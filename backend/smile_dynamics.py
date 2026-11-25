import numpy as np
import pandas as pd
from scipy.stats import norm


def _calculate_delta(
    spot,
    strike,
    maturity,
    volatility,
    risk_free_rate,
    dividend_yield,
    option_type
):
    """
    Calculate Black-Scholes option delta.
    """

    if spot <= 0 or strike <= 0 or maturity <= 0:
        raise ValueError("Spot, strike and maturity must be positive.")

    if volatility <= 0:
        raise ValueError("Volatility must be positive.")

    d1 = (
        np.log(spot / strike)
        + (
            risk_free_rate
            - dividend_yield
            + 0.5 * volatility ** 2
        ) * maturity
    ) / (volatility * np.sqrt(maturity))

    if option_type == "call":
        return np.exp(-dividend_yield * maturity) * norm.cdf(d1)

    if option_type == "put":
        return np.exp(-dividend_yield * maturity) * (
            norm.cdf(d1) - 1
        )

    raise ValueError("option_type must be 'call' or 'put'.")


def calculate_smile_dynamics(
    options_data,
    old_spot,
    new_spot,
    risk_free_rate=0.0,
    dividend_yield=0.0,
    option_type="call",
    method="sticky_strike"
):
    """
    Compare sticky-strike and sticky-delta smile behaviour.

    Required columns:
        strike
        maturity
        implied_volatility

    Returns the original and adjusted implied volatility
    for each strike and maturity.

    Sticky strike:
        Implied volatility remains unchanged at each strike.

    Sticky delta:
        Implied volatility is interpolated using the original
        volatility smile as a function of option delta.
    """

    required_columns = {
        "strike",
        "maturity",
        "implied_volatility"
    }

    if not required_columns.issubset(options_data.columns):
        raise ValueError(
            f"Required columns: {required_columns}"
        )

    if old_spot <= 0 or new_spot <= 0:
        raise ValueError("Spot prices must be positive.")

    if method not in ("sticky_strike", "sticky_delta"):
        raise ValueError(
            "method must be 'sticky_strike' or 'sticky_delta'."
        )

    data = options_data.copy()

    data = data.dropna(
        subset=["strike", "maturity", "implied_volatility"]
    )

    if data.empty:
        raise ValueError("Options data is empty.")

    if (data["strike"] <= 0).any():
        raise ValueError("Strike prices must be positive.")

    if (data["maturity"] <= 0).any():
        raise ValueError("Maturity must be positive.")

    if (data["implied_volatility"] <= 0).any():
        raise ValueError("Implied volatility must be positive.")

    results = []

    for maturity, group in data.groupby("maturity"):

        group = group.sort_values("strike").copy()

        strikes = group["strike"].to_numpy()
        volatilities = group["implied_volatility"].to_numpy()

        old_deltas = np.array([
            _calculate_delta(
                old_spot,
                strike,
                maturity,
                volatility,
                risk_free_rate,
                dividend_yield,
                option_type
            )
            for strike, volatility in zip(strikes, volatilities)
        ])

        new_deltas = np.array([
            _calculate_delta(
                new_spot,
                strike,
                maturity,
                volatility,
                risk_free_rate,
                dividend_yield,
                option_type
            )
            for strike, volatility in zip(strikes, volatilities)
        ])

        if method == "sticky_strike":
            adjusted_volatility = volatilities.copy()

        else:
            order = np.argsort(old_deltas)

            adjusted_volatility = np.interp(
                new_deltas,
                old_deltas[order],
                volatilities[order]
            )

        results.append(pd.DataFrame({
            "strike": strikes,
            "maturity": maturity,
            "old_spot": old_spot,
            "new_spot": new_spot,
            "old_moneyness": strikes / old_spot,
            "new_moneyness": strikes / new_spot,
            "old_delta": old_deltas,
            "new_delta": new_deltas,
            "original_iv": volatilities,
            "adjusted_iv": adjusted_volatility,
            "method": method
        }))

    return pd.concat(
        results,
        ignore_index=True
    )

import numpy as np
import pandas as pd

from scipy.special import ndtr


def calculate_local_volatility(
    volatility_surface,
    spot_price,
    risk_free_rate,
    dividend_yield=0.0
):
    """
    Calculate local volatility using the Dupire formula.

    Parameters:
        volatility_surface:
            DataFrame with moneyness as rows,
            maturity as columns, and implied volatility as values.

        spot_price: Current underlying price
        risk_free_rate: Annual risk-free interest rate
        dividend_yield: Annual dividend yield

    Returns:
        DataFrame containing estimated local volatility.
    """

    if not isinstance(volatility_surface, pd.DataFrame):
        raise ValueError(
            "Volatility surface must be a Pandas DataFrame."
        )

    if volatility_surface.empty:
        raise ValueError("Volatility surface cannot be empty.")

    if spot_price <= 0:
        raise ValueError("Spot price must be positive.")

    moneyness = np.asarray(
        volatility_surface.index,
        dtype=float
    )

    maturities = np.asarray(
        volatility_surface.columns,
        dtype=float
    )

    if (
        len(moneyness) < 3
        or len(maturities) < 3
    ):
        raise ValueError(
            "At least three moneyness and maturity points are required."
        )

    if (
        np.any(moneyness <= 0)
        or np.any(maturities <= 0)
        or np.any(np.diff(moneyness) <= 0)
        or np.any(np.diff(maturities) <= 0)
    ):
        raise ValueError(
            "Moneyness and maturities must be positive and increasing."
        )

    implied_volatility = volatility_surface.to_numpy(
        dtype=float
    )

    if (
        not np.isfinite(implied_volatility).all()
        or np.any(implied_volatility <= 0)
    ):
        raise ValueError(
            "The volatility surface must contain valid positive values."
        )

    # Convert moneyness into strike prices.
    strikes = moneyness * spot_price

    strike_grid = strikes[:, np.newaxis]
    maturity_grid = maturities[np.newaxis, :]

    # Calculate Black-Scholes call prices.
    standard_deviation = (
        implied_volatility * np.sqrt(maturity_grid)
    )

    d1 = (
        np.log(spot_price / strike_grid)
        + (
            risk_free_rate
            - dividend_yield
            + 0.5 * implied_volatility ** 2
        ) * maturity_grid
    ) / standard_deviation

    d2 = d1 - standard_deviation

    call_prices = (
        spot_price
        * np.exp(-dividend_yield * maturity_grid)
        * ndtr(d1)
        - strike_grid
        * np.exp(-risk_free_rate * maturity_grid)
        * ndtr(d2)
    )

    # Calculate derivatives of call prices.
    dC_dT = np.gradient(
        call_prices,
        maturities,
        axis=1
    )

    dC_dK = np.gradient(
        call_prices,
        strikes,
        axis=0
    )

    d2C_dK2 = np.gradient(
        dC_dK,
        strikes,
        axis=0
    )

    # Apply the Dupire local volatility formula.
    numerator = (
        dC_dT
        + (risk_free_rate - dividend_yield)
        * strike_grid
        * dC_dK
        + dividend_yield * call_prices
    )

    denominator = (
        0.5
        * strike_grid ** 2
        * d2C_dK2
    )

    local_variance = np.full_like(
        call_prices,
        np.nan
    )

    valid = (
        (denominator > 0)
        & (numerator >= 0)
    )

    local_variance[valid] = (
        numerator[valid] / denominator[valid]
    )

    local_volatility = np.sqrt(local_variance)

    return pd.DataFrame(
        local_volatility,
        index=moneyness,
        columns=maturities
    ).rename_axis(
        index="Moneyness",
        columns="Maturity"
    )
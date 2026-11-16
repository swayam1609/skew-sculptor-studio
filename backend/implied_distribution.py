
import numpy as np
import pandas as pd


def extract_implied_distribution(
    options_data,
    risk_free_rate,
    time_to_maturity,
    n_points=100
):
    """
    Extract a risk-neutral implied distribution
    from market call-option prices.

    Required columns:
        strike
        call_price

    Returns:
        DataFrame containing strike, call price,
        and estimated probability density.
    """

    required_columns = [
        "strike",
        "call_price"
    ]

    if not isinstance(options_data, pd.DataFrame):
        raise ValueError(
            "Options data must be a Pandas DataFrame."
        )

    if not all(
        column in options_data.columns
        for column in required_columns
    ):
        raise ValueError(
            "Data must contain strike and call_price columns."
        )

    if time_to_maturity <= 0:
        raise ValueError(
            "Time to maturity must be positive."
        )

    if n_points < 5:
        raise ValueError(
            "At least five grid points are required."
        )

    # Keep the required columns.
    data = options_data[required_columns].copy()

    # Convert values to numeric data.
    for column in required_columns:
        data[column] = pd.to_numeric(
            data[column],
            errors="coerce"
        )

    # Remove missing and invalid observations.
    data = data.replace(
        [np.inf, -np.inf],
        np.nan
    ).dropna()

    data = data[
        (data["strike"] > 0)
        & (data["call_price"] >= 0)
    ]

    # Average observations with duplicate strikes.
    data = data.groupby(
        "strike",
        as_index=False
    )["call_price"].mean()

    data = data.sort_values("strike")

    if len(data) < 5:
        raise ValueError(
            "At least five unique strike observations are required."
        )

    strikes = data["strike"].to_numpy()
    call_prices = data["call_price"].to_numpy()

    # Create an evenly spaced strike grid.
    strike_grid = np.linspace(
        strikes.min(),
        strikes.max(),
        n_points
    )

    # Interpolate call prices onto the grid.
    interpolated_prices = np.interp(
        strike_grid,
        strikes,
        call_prices
    )

    # Calculate the second derivative of call prices.
    first_derivative = np.gradient(
        interpolated_prices,
        strike_grid
    )

    second_derivative = np.gradient(
        first_derivative,
        strike_grid
    )

    # Apply the Breeden-Litzenberger relationship.
    discount_factor = np.exp(
        risk_free_rate * time_to_maturity
    )

    probability_density = (
        discount_factor * second_derivative
    )

    # Return the estimated distribution.
    distribution = pd.DataFrame({
        "strike": strike_grid,
        "call_price": interpolated_prices,
        "probability_density": probability_density
    })

    return distribution
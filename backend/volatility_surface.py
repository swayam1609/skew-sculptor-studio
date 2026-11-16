
import numpy as np
import pandas as pd

from scipy.interpolate import griddata


def build_volatility_surface(
    options_data,
    spot_price,
    n_moneyness=25,
    n_maturities=10
):
    """
    Build an implied volatility surface using market option data.

    Required columns:
        strike
        maturity
        implied_volatility

    Returns:
        DataFrame with moneyness as rows,
        maturity as columns, and implied volatility as values.
    """

    required_columns = [
        "strike",
        "maturity",
        "implied_volatility"
    ]

    # Check the input data.
    if not isinstance(options_data, pd.DataFrame):
        raise ValueError("Options data must be a Pandas DataFrame.")

    if not all(
        column in options_data.columns
        for column in required_columns
    ):
        raise ValueError(
            "Data must contain strike, maturity, "
            "and implied_volatility columns."
        )

    if spot_price <= 0:
        raise ValueError("Spot price must be positive.")

    if n_moneyness < 2 or n_maturities < 2:
        raise ValueError("Grid dimensions must be at least 2.")

    # Keep only the columns needed for the surface.
    data = options_data[required_columns].copy()

    # Convert the market values into numeric data.
    for column in required_columns:
        data[column] = pd.to_numeric(
            data[column],
            errors="coerce"
        )

    # Remove missing or invalid observations.
    data = data.replace(
        [np.inf, -np.inf],
        np.nan
    ).dropna()

    data = data[
        (data["strike"] > 0)
        & (data["maturity"] > 0)
        & (data["implied_volatility"] > 0)
    ]

    if len(data) < 3:
        raise ValueError(
            "At least three valid option observations are required."
        )

    # Calculate moneyness: strike divided by spot price.
    data["moneyness"] = data["strike"] / spot_price

    # Combine duplicate moneyness and maturity observations.
    data = data.groupby(
        ["moneyness", "maturity"],
        as_index=False
    )["implied_volatility"].mean()

    if len(data) < 3:
        raise ValueError(
            "At least three unique market observations are required."
        )

    # Prepare the input points for interpolation.
    points = data[
        ["moneyness", "maturity"]
    ].to_numpy()

    volatility_values = data[
        "implied_volatility"
    ].to_numpy()

    # Create regular moneyness and maturity grids.
    moneyness_grid = np.linspace(
        data["moneyness"].min(),
        data["moneyness"].max(),
        n_moneyness
    )

    maturity_grid = np.linspace(
        data["maturity"].min(),
        data["maturity"].max(),
        n_maturities
    )

    grid_moneyness, grid_maturity = np.meshgrid(
        moneyness_grid,
        maturity_grid,
        indexing="ij"
    )

    # Interpolate implied volatility across the grid.
    surface_values = griddata(
        points,
        volatility_values,
        (grid_moneyness, grid_maturity),
        method="linear"
    )

    # Fill any remaining grid points using nearest neighbours.
    if np.isnan(surface_values).any():

        nearest_values = griddata(
            points,
            volatility_values,
            (grid_moneyness, grid_maturity),
            method="nearest"
        )

        surface_values = np.where(
            np.isnan(surface_values),
            nearest_values,
            surface_values
        )

    # Return the completed volatility surface.
    volatility_surface = pd.DataFrame(
        surface_values,
        index=moneyness_grid,
        columns=maturity_grid
    )

    volatility_surface.index.name = "Moneyness"
    volatility_surface.columns.name = "Maturity"

    return volatility_surface
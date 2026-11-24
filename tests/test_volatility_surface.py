
import numpy as np
import pandas as pd
import pytest

from backend.volatility_surface import build_volatility_surface


def sample_options_data():
    return pd.DataFrame({
        "strike": [80, 90, 100, 110, 120] * 3,
        "maturity": [0.25] * 5 + [0.5] * 5 + [1.0] * 5,
        "implied_volatility": [
            0.25, 0.22, 0.20, 0.21, 0.23,
            0.26, 0.23, 0.21, 0.22, 0.24,
            0.27, 0.24, 0.22, 0.23, 0.25
        ]
    })


def test_surface_creation():
    surface = build_volatility_surface(sample_options_data(), 100)

    assert isinstance(surface, pd.DataFrame)
    assert surface.shape == (25, 10)
    assert surface.notna().any().any()
    assert np.isfinite(surface.to_numpy()).all()


def test_surface_grid_dimensions():
    surface = build_volatility_surface(
        sample_options_data(),
        100,
        n_moneyness=15,
        n_maturities=8
    )

    assert surface.shape == (15, 8)


def test_surface_index_and_column_names():
    surface = build_volatility_surface(sample_options_data(), 100)

    assert surface.index.name == "Moneyness"
    assert surface.columns.name == "Maturity"


def test_invalid_input_type():
    with pytest.raises(ValueError, match="Options data must be a Pandas DataFrame"):
        build_volatility_surface([], 100)


def test_missing_required_columns():
    data = pd.DataFrame({
        "strike": [90, 100, 110],
        "maturity": [0.25, 0.5, 1.0]
    })

    with pytest.raises(ValueError, match="Data must contain"):
        build_volatility_surface(data, 100)


@pytest.mark.parametrize("spot_price", [0, -100])
def test_invalid_spot_price(spot_price):
    with pytest.raises(ValueError, match="Spot price must be positive"):
        build_volatility_surface(sample_options_data(), spot_price)


@pytest.mark.parametrize(
    "n_moneyness, n_maturities",
    [(1, 10), (10, 1), (1, 1)]
)
def test_invalid_grid_dimensions(n_moneyness, n_maturities):
    with pytest.raises(ValueError, match="Grid dimensions must be at least 2"):
        build_volatility_surface(
            sample_options_data(),
            100,
            n_moneyness=n_moneyness,
            n_maturities=n_maturities
        )


def test_insufficient_valid_observations():
    data = pd.DataFrame({
        "strike": [100, 0, 110],
        "maturity": [0.5, 0.5, -1],
        "implied_volatility": [0.2, 0.3, 0.25]
    })

    with pytest.raises(ValueError, match="At least three valid option observations"):
        build_volatility_surface(data, 100)


def test_insufficient_unique_observations():
    data = pd.DataFrame({
        "strike": [100, 100, 110],
        "maturity": [0.5, 0.5, 0.5],
        "implied_volatility": [0.2, 0.22, 0.25]
    })

    with pytest.raises(ValueError, match="At least three unique market observations"):
        build_volatility_surface(data, 100)



def test_invalid_observations_are_cleaned():
    data = sample_options_data()

    data["strike"] = data["strike"].astype(object)
    data.loc[0, "strike"] = "invalid"

    data.loc[1, "maturity"] = np.inf
    data.loc[2, "implied_volatility"] = np.nan
    data.loc[3, "implied_volatility"] = -0.1

    surface = build_volatility_surface(data, 100)

    assert isinstance(surface, pd.DataFrame)
    assert np.isfinite(surface.to_numpy()).all()



def test_nearest_neighbour_fills_missing_grid_values():
    data = pd.DataFrame({
        "strike": [80, 120, 80],
        "maturity": [0.25, 0.25, 1.0],
        "implied_volatility": [0.25, 0.23, 0.27]
    })

    surface = build_volatility_surface(
        data,
        100,
        n_moneyness=5,
        n_maturities=5
    )

    assert surface.shape == (5, 5)
    assert np.isfinite(surface.to_numpy()).all()

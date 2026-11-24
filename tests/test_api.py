
import numpy as np
import pytest

from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def make_surface_data():
    data = []

    for maturity in [0.25, 0.5, 0.75, 1.0]:
        for strike in [80, 90, 100, 110, 120]:
            data.append({
                "strike": strike,
                "maturity": maturity,
                "implied_volatility": 0.20
            })

    return data


def test_health_endpoint():
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_volatility_surface_endpoint():
    response = client.post(
        "/api/volatility-surface",
        json={
            "spot_price": 100,
            "options_data": make_surface_data()
        }
    )

    assert response.status_code == 200

    result = response.json()

    assert "moneyness" in result
    assert "maturities" in result
    assert "volatility" in result
    assert len(result["volatility"]) > 0


def test_volatility_surface_invalid_spot():
    response = client.post(
        "/api/volatility-surface",
        json={
            "spot_price": 0,
            "options_data": make_surface_data()
        }
    )

    assert response.status_code == 400


def test_calibration_endpoint(monkeypatch):

    def fake_calibration(**kwargs):
        return {
            "Market Price": 5.0,
            "Calibrated Volatility": 0.20,
            "Model Price": 5.0
        }

    monkeypatch.setattr(
        "backend.main.calibrate_volatility",
        fake_calibration
    )

    response = client.post(
        "/api/calibrate",
        json={
            "option_type": "asian",
            "spot_price": 100,
            "strike_price": 100,
            "market_price": 5.0,
            "maturity": 1.0,
            "interest_rate": 0.05
        }
    )

    assert response.status_code == 200

    result = response.json()

    assert result["market_price"] == 5.0
    assert result["calibrated_volatility"] == 0.20
    assert result["model_price"] == 5.0


def test_calibration_unsupported_model():
    response = client.post(
        "/api/calibrate",
        json={
            "option_type": "heston",
            "spot_price": 100,
            "strike_price": 100,
            "market_price": 5.0,
            "maturity": 1.0,
            "interest_rate": 0.05
        }
    )

    assert response.status_code == 400


def test_calibration_value_error(monkeypatch):

    def fake_calibration(**kwargs):
        raise ValueError("Calibration failed.")

    monkeypatch.setattr(
        "backend.main.calibrate_volatility",
        fake_calibration
    )

    response = client.post(
        "/api/calibrate",
        json={
            "option_type": "asian",
            "spot_price": 100,
            "strike_price": 100,
            "market_price": 5.0,
            "maturity": 1.0,
            "interest_rate": 0.05
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Calibration failed."


def test_implied_distribution_endpoint():
    options_data = [
        {"strike": 80, "call_price": 22},
        {"strike": 90, "call_price": 14},
        {"strike": 100, "call_price": 8},
        {"strike": 110, "call_price": 4},
        {"strike": 120, "call_price": 2}
    ]

    response = client.post(
        "/api/implied-distribution",
        json={
            "options_data": options_data,
            "risk_free_rate": 0.05,
            "maturity": 1.0,
            "n_points": 100
        }
    )

    assert response.status_code == 200

    result = response.json()

    assert "strike" in result
    assert "call_price" in result
    assert "probability_density" in result
    assert len(result["strike"]) == 100
    assert len(result["probability_density"]) == 100


def test_local_volatility_endpoint():
    response = client.post(
        "/api/local-volatility",
        json={
            "spot_price": 100,
            "risk_free_rate": 0.05,
            "dividend_yield": 0.0,
            "options_data": make_surface_data()
        }
    )

    assert response.status_code == 200

    result = response.json()

    assert "moneyness" in result
    assert "maturities" in result
    assert "local_volatility" in result
    assert len(result["local_volatility"]) > 0


def test_local_volatility_invalid_spot():
    response = client.post(
        "/api/local-volatility",
        json={
            "spot_price": 0,
            "risk_free_rate": 0.05,
            "dividend_yield": 0.0,
            "options_data": make_surface_data()
        }
    )

    assert response.status_code == 400

def test_volatility_surface_value_error(monkeypatch):

    def fake_surface(*args, **kwargs):
        raise ValueError("Invalid surface data.")

    monkeypatch.setattr(
        "backend.main.build_volatility_surface",
        fake_surface
    )

    response = client.post(
        "/api/volatility-surface",
        json={
            "spot_price": 100,
            "options_data": make_surface_data()
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid surface data."
def test_implied_distribution_value_error(monkeypatch):

    def fake_distribution(*args, **kwargs):
        raise ValueError("Invalid distribution data.")

    monkeypatch.setattr(
        "backend.main.extract_implied_distribution",
        fake_distribution
    )

    response = client.post(
        "/api/implied-distribution",
        json={
            "options_data": [
                {"strike": 100, "call_price": 8}
            ],
            "risk_free_rate": 0.05,
            "maturity": 1.0,
            "n_points": 100
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid distribution data."

def test_local_volatility_missing_columns():
    response = client.post(
        "/api/local-volatility",
        json={
            "spot_price": 100,
            "risk_free_rate": 0.05,
            "dividend_yield": 0.0,
            "options_data": [
                {"strike": 100, "implied_volatility": 0.20}
            ]
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Data must contain strike, maturity, and implied_volatility."
    )


def test_local_volatility_surface_value_error(monkeypatch):

    def fake_surface(*args, **kwargs):
        raise ValueError("Surface construction failed.")

    monkeypatch.setattr(
        "backend.main.build_volatility_surface",
        fake_surface
    )

    response = client.post(
        "/api/local-volatility",
        json={
            "spot_price": 100,
            "risk_free_rate": 0.05,
            "dividend_yield": 0.0,
            "options_data": make_surface_data()
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Surface construction failed."


def test_local_volatility_calculation_value_error(monkeypatch):

    def fake_local_volatility(*args, **kwargs):
        raise ValueError("Local volatility calculation failed.")

    monkeypatch.setattr(
        "backend.main.calculate_local_volatility",
        fake_local_volatility
    )

    response = client.post(
        "/api/local-volatility",
        json={
            "spot_price": 100,
            "risk_free_rate": 0.05,
            "dividend_yield": 0.0,
            "options_data": make_surface_data()
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Local volatility calculation failed."
    )


def test_run_pricing_demo(monkeypatch, capsys):
    import numpy as np
    from backend.main import run_pricing_demo

    def fake_gbm(*args, **kwargs):
        return np.ones((2, 3)) * 100

    def fake_asian(*args, **kwargs):
        return 5.0

    def fake_lookback(*args, **kwargs):
        return 7.0

    def fake_barrier(*args, **kwargs):
        return 3.0

    def fake_heston(*args, **kwargs):
        prices = np.ones((2, 3)) * 100
        variances = np.ones((2, 3)) * 0.04
        return prices, variances

    def fake_heston_price(*args, **kwargs):
        return 6.0

    monkeypatch.setattr(
        "backend.main.simulate_gbm_paths", fake_gbm
    )
    monkeypatch.setattr(
        "backend.main.price_asian_option", fake_asian
    )
    monkeypatch.setattr(
        "backend.main.price_lookback_option", fake_lookback
    )
    monkeypatch.setattr(
        "backend.main.price_barrier_option", fake_barrier
    )
    monkeypatch.setattr(
        "backend.main.simulate_heston_paths", fake_heston
    )
    monkeypatch.setattr(
        "backend.main.price_heston_option", fake_heston_price
    )

    run_pricing_demo()

    output = capsys.readouterr().out

    assert "SKEW SCULPTOR STUDIO" in output
    assert "Asian Call: 5.0" in output
    assert "Lookback Call: 7.0" in output
    assert "Down-and-Out Call: 3.0" in output
    assert "Heston Call: 6.0" in output

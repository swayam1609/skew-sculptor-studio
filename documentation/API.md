# API Documentation — Skew Sculptor Studio

## 1. Overview

Skew Sculptor Studio uses **FastAPI** to provide backend services for exotic option pricing, volatility modelling, calibration, and quantitative analysis.

The API receives requests from the React frontend, processes the supplied data using Python-based numerical and analytical modules, and returns JSON responses.

**Backend framework:** FastAPI
**Programming language:** Python 3.11
**API base URL:** `http://127.0.0.1:8000`
**Interactive API documentation:** `http://127.0.0.1:8000/docs`

---

## 2. Starting the Backend

Open PowerShell in the project root and activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Start the FastAPI application:

```powershell
python -m uvicorn backend.main:app --reload
```

The backend will be available at:

`http://127.0.0.1:8000`

To access the interactive Swagger interface, open:

`http://127.0.0.1:8000/docs`

---

## 3. API Endpoints

The application exposes the following endpoints:

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Checks backend availability |
| POST | `/api/volatility-surface` | Generates volatility surface data |
| POST | `/api/calibrate` | Estimates implied volatility through numerical calibration |
| POST | `/api/implied-distribution` | Estimates a risk-neutral implied distribution |
| POST | `/api/local-volatility` | Calculates local volatility estimates |
| POST | `/api/skew-metrics` | Calculates volatility skew measurements |
| POST | `/api/smile-dynamics` | Evaluates volatility smile adjustment methods |
| POST | `/api/skew-strategy` | Generates skew signals and evaluates strategy performance |
| POST | `/api/regimes` | Classifies market observations into volatility and skew regimes |

All POST endpoints accept JSON request bodies.

---

## 4. Endpoint Details

### 4.1 Health Check

**Method:** GET
**Endpoint:** `/api/health`

Checks whether the backend service is running.

A successful request returns a JSON response indicating the API status.

### 4.2 Volatility Surface

**Method:** POST
**Endpoint:** `/api/volatility-surface`

Generates volatility surface data from supplied strike and maturity observations.

The backend processes the input observations and interpolates volatility values onto a surface grid.

**Backend module:** `backend/volatility_surface.py`

**Purpose:**
- Examine implied volatility across strike prices.
- Analyse volatility behaviour across maturities.
- Provide surface data for frontend visualisation.

### 4.3 Volatility Calibration

**Method:** POST
**Endpoint:** `/api/calibrate`

Estimates the implied volatility that makes a selected pricing model's theoretical option price match a supplied target price.

The calibration calculation uses the **Brent root-finding method** from SciPy.

**Backend module:** `backend/calibration.py`

The project includes calibration support for the implemented:
- Asian option model.
- Lookback option model.
- Barrier option model.

### 4.4 Implied Distribution

**Method:** POST
**Endpoint:** `/api/implied-distribution`

Estimates a risk-neutral probability density from call option prices using numerical second derivatives.

The calculation is based on the **Breeden–Litzenberger relationship**.

**Backend module:** `backend/implied_distribution.py`

The output is a numerical estimate. It is not automatically guaranteed to be a valid probability distribution.

### 4.5 Local Volatility

**Method:** POST
**Endpoint:** `/api/local-volatility`

Calculates a local volatility estimate from an implied volatility surface using a numerical implementation of the Dupire approach.

**Backend module:** `backend/local_volatility.py`

The calculation depends on the quality and smoothness of the input surface and on numerical derivative approximations.

### 4.6 Volatility Skew Metrics

**Method:** POST
**Endpoint:** `/api/skew-metrics`

Calculates volatility skew measurements from option observations.

**Backend module:** `backend/skew_metrics.py`

**Request fields:**

| Field | Description |
|---|---|
| `options_data` | List of option observations containing maturity, delta, and implied volatility |

Each observation uses the following fields:

- `maturity`
- `delta`
- `implied_volatility`

**Example request:**

```json
{
  "options_data": [
    {
      "maturity": 0.5,
      "delta": -0.25,
      "implied_volatility": 0.24
    },
    {
      "maturity": 0.5,
      "delta": 0.25,
      "implied_volatility": 0.21
    },
    {
      "maturity": 0.5,
      "delta": 0.5,
      "implied_volatility": 0.20
    }
  ]
}
```

**Calculated measurements:**

- 25-delta call implied volatility.
- 25-delta put implied volatility.
- At-the-money implied volatility.
- Risk reversal (RR).
- Butterfly (BF).
- Skew slope.

The implementation uses linear interpolation of the supplied delta observations.

### 4.7 Volatility Smile Dynamics

**Method:** POST
**Endpoint:** `/api/smile-dynamics`

Evaluates how an implied volatility smile changes under different assumptions about the movement of volatility with respect to strike and delta.

**Backend module:** `backend/smile_dynamics.py`

**Request fields:**

| Field | Description |
|---|---|
| `options_data` | Option observations containing strike, maturity, and implied volatility |
| `old_spot` | Original underlying spot price |
| `new_spot` | Updated underlying spot price |
| `risk_free_rate` | Risk-free interest rate |
| `dividend_yield` | Underlying dividend yield |
| `option_type` | Option type used for delta calculation |
| `method` | Smile adjustment method |

Supported smile adjustment methods:

- `sticky_strike`
- `sticky_delta`

**Example request:**

```json
{
  "options_data": [
    {
      "strike": 100,
      "maturity": 0.5,
      "implied_volatility": 0.22
    }
  ],
  "old_spot": 100,
  "new_spot": 105,
  "risk_free_rate": 0.05,
  "dividend_yield": 0,
  "option_type": "call",
  "method": "sticky_delta"
}
```

The response contains the original and adjusted implied volatility observations, together with the corresponding delta and moneyness information.

### 4.8 Skew Trading Strategy

**Method:** POST
**Endpoint:** `/api/skew-strategy`

Generates trading signals from historical skew observations and evaluates a simple strategy using supplied forward returns.

**Backend module:** `backend/skew_strategy.py`

**Request fields:**

| Field | Description |
|---|---|
| `data` | Historical observations containing skew metrics and return data |
| `metric_column` | Column used for skew signal generation |
| `return_column` | Column containing forward returns |
| `lookback` | Rolling window used for signal calculation |
| `entry_zscore` | Entry threshold for the skew z-score |
| `transaction_cost_bps` | Transaction cost in basis points |

**Example request:**

```json
{
  "data": [
    {
      "risk_reversal": -0.02,
      "forward_return": 0.003
    },
    {
      "risk_reversal": -0.03,
      "forward_return": -0.001
    }
  ],
  "metric_column": "risk_reversal",
  "return_column": "forward_return",
  "lookback": 20,
  "entry_zscore": 1.0,
  "transaction_cost_bps": 5
}
```

The analysis includes:

- Rolling skew mean and standard deviation.
- Skew z-score.
- Long, short, and neutral signals.
- Position-adjusted strategy returns.
- Transaction-cost adjustment.
- Cumulative returns.
- Performance measurements, including total return, annualised volatility, Sharpe ratio, maximum drawdown, and observation count.

The backtest uses supplied return observations. It is not a full option-leg execution or market-impact simulation.

### 4.9 Market Regime Classification

**Method:** POST
**Endpoint:** `/api/regimes`

Classifies market observations using realised volatility and skew slope.

**Backend module:** `backend/regime_classifier.py`

**Request fields:**

| Field | Description |
|---|---|
| `data` | Historical observations |
| `volatility_column` | Column containing realised volatility |
| `skew_column` | Column containing skew slope |
| `volatility_quantile` | Quantile used to determine the volatility threshold |
| `skew_quantile` | Quantile used to determine the skew threshold |

**Example request:**

```json
{
  "data": [
    {
      "realized_volatility": 0.18,
      "skew_slope": -0.06
    },
    {
      "realized_volatility": 0.32,
      "skew_slope": -0.14
    }
  ],
  "volatility_column": "realized_volatility",
  "skew_column": "skew_slope",
  "volatility_quantile": 0.75,
  "skew_quantile": 0.75
}
```

The classifier uses sample-based quantile thresholds and produces the following regime categories:

- Calm
- High Volatility
- Steep Skew
- High Volatility + Steep Skew
- Unknown (where required input observations are missing)

The response includes classified observations and a regime summary containing observation counts and percentages.

This is a historical threshold-based classifier, not a predictive machine-learning model.

---

## 5. Testing the API

FastAPI provides interactive API testing through Swagger UI.

1. Start the backend server.
2. Open `http://127.0.0.1:8000/docs`.
3. Select the endpoint to test.
4. Click **Try it out**.
5. Enter the request body using the displayed schema.
6. Click **Execute**.
7. Review the HTTP response code and returned JSON.

Swagger UI displays the request fields and response schemas defined by the running backend application.

---

## 6. Frontend Integration

The React frontend communicates with the FastAPI backend through HTTP requests.

The dashboard integrates backend functionality for:

- Volatility surface generation.
- Implied volatility calibration.
- Implied distribution estimation.
- Local volatility calculation.
- Volatility skew measurement.
- Volatility smile dynamics.
- Skew signal generation and strategy backtesting.
- Market regime classification.

Returned data is processed by React components and presented through interactive charts, tables, and analytical summaries using Recharts.

---

## 7. Error Handling

The API uses HTTP status codes to communicate request outcomes.

| Status Code | Meaning |
|---|---|
| 200 | Request processed successfully |
| 422 | Request validation failed |
| 500 | Unexpected server-side error |

Invalid request fields and unsupported input values are handled through backend validation and error handling.

For debugging, inspect the response body in Swagger UI and the backend terminal output.

---

## 8. Important Notes and Limitations

- The API is configured for local development.
- Both frontend and backend services must be running for full dashboard functionality.
- Request and response formats are defined by the Pydantic models and route implementations in `backend/main.py`.
- Demonstration observations are not equivalent to live market data.
- Numerical outputs depend on the assumptions and limitations of the underlying models.
- Volatility interpolation and numerical differentiation may introduce approximation errors.
- Strategy backtesting does not represent guaranteed trading performance.
- Regime classification uses historical thresholds and does not forecast future market regimes.

For mathematical assumptions and implementation details, refer to `documentation/model_notes.md`.

# Skew Sculptor Studio

### Exotic Derivatives Pricing & Volatility Analysis Platform

Skew Sculptor Studio is a quantitative finance application for exploring exotic derivatives pricing, numerical methods, and implied volatility modelling.

The platform combines Python-based quantitative models and numerical techniques with a React dashboard to examine option pricing, volatility surfaces, volatility smiles, skew behaviour, and risk-neutral distributions.

It also includes analytical tools for volatility smile dynamics, skew measurement, strategy backtesting, and market regime classification.

---

## Key Features

### 1. Exotic Derivatives Pricing

- **Asian Options:** Monte Carlo pricing using arithmetic-average-based payoffs.
- **Lookback Options:** Floating-strike lookback option pricing.
- **Barrier Options:** Knock-out barrier option pricing with discrete path monitoring.
- **Finite Difference Pricing:** Crank–Nicolson numerical method for barrier option valuation.

### 2. Numerical Methods

- Geometric Brownian Motion (GBM) path simulation.
- Monte Carlo simulation for option valuation.
- Crank–Nicolson finite difference method.
- Numerical estimation of option Greeks.
- Brent root-finding method for volatility calibration.

### 3. Volatility Modelling

- Implied volatility surface interpolation.
- Volatility smile analysis.
- Breeden–Litzenberger risk-neutral implied distribution estimation.
- Dupire local volatility estimation.
- SABR implied volatility approximation.
- Heston stochastic volatility simulation.

### 4. Volatility Skew Analytics

- 25-delta call and put implied volatility measurements.
- Risk reversal (RR) calculation.
- Butterfly (BF) calculation.
- Skew slope measurement.
- Sticky Strike and Sticky Delta smile adjustment methods.
- Historical skew signal generation.
- Strategy backtesting with transaction-cost assumptions.
- Volatility and skew-based market regime classification.

### 5. Interactive Dashboard

The React-based dashboard provides eight analytical components:

| Component | Description |
|---|---|
| Volatility Surface Viewer | Displays implied and local volatility surface data |
| Volatility Smile Chart | Visualises implied volatility across strike prices |
| Calibration Panel | Estimates volatility parameters against a target option price |
| Implied Distribution Chart | Displays estimated risk-neutral distributions |
| Skew Metrics | Calculates risk reversal, butterfly, and skew slope |
| Smile Dynamics | Compares Sticky Strike and Sticky Delta assumptions |
| Skew Trading Strategy | Generates skew signals and evaluates historical strategy returns |
| Regime Analysis | Classifies observations using volatility and skew thresholds |

---

## Technology Stack

| Area | Technologies |
|---|---|
| Programming Languages | Python, JavaScript |
| Numerical Computing | NumPy, Pandas, SciPy |
| Quantitative Finance | QuantLib |
| Backend | FastAPI, Uvicorn |
| Frontend | React, Vite |
| Visualisation | Recharts, Matplotlib, Plotly |
| Testing | Pytest, Pytest-Cov |
| Research Environment | Jupyter Notebook, IPykernel |

---

## Project Structure

```text
skew-sculptor-studio/
│
├── backend/
│   ├── monte_carlo.py
│   ├── asian_option.py
│   ├── lookback_option.py
│   ├── barrier_option.py
│   ├── finite_difference.py
│   ├── greeks.py
│   ├── calibration.py
│   ├── volatility_surface.py
│   ├── implied_distribution.py
│   ├── local_volatility.py
│   ├── sabr_model.py
│   ├── heston_model.py
│   ├── skew_metrics.py
│   ├── smile_dynamics.py
│   ├── skew_strategy.py
│   ├── regime_classifier.py
│   └── main.py
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── SurfaceViewer.jsx
│   │   │   ├── SmileChart.jsx
│   │   │   ├── CalibrationPanel.jsx
│   │   │   ├── DistributionChart.jsx
│   │   │   ├── SkewMetrics.jsx
│   │   │   ├── SmileDynamics.jsx
│   │   │   ├── SkewStrategy.jsx
│   │   │   └── RegimeAnalysis.jsx
│   │   ├── App.jsx
│   │   └── styles.css
│   ├── package.json
│   └── index.html
│
├── documentation/
│   ├── model_notes.md
│   └── API.md
│
├── tests/
│
├── requirements.txt
├── README.md
└── .gitignore
```

---

## Installation

### Prerequisites

- Python 3.11
- Node.js and npm
- Git

### 1. Clone the repository

```bash
git clone https://github.com/swayam1609/skew-sculptor-studio.git
cd skew-sculptor-studio
```

### 2. Create and activate a Python virtual environment

On Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install backend dependencies

From the project root:

```bash
pip install -r requirements.txt
```

### 4. Install frontend dependencies

```powershell
cd frontend
npm install
cd ..
```

---

## Running the Application

The backend and frontend must run in separate terminals.

### Backend

From the project root:

```powershell
python -m uvicorn backend.main:app --reload
```

The FastAPI backend runs at:

`http://127.0.0.1:8000`

Interactive API documentation is available at:

`http://127.0.0.1:8000/docs`

### Frontend

Open a second terminal:

```powershell
cd frontend
npm run dev
```

Open the local development URL provided by Vite. By default:

`http://localhost:5173`

---

## API Endpoints

The application exposes the following REST API endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Backend health check |
| POST | `/api/volatility-surface` | Generate volatility surface data |
| POST | `/api/calibrate` | Calibrate option model volatility |
| POST | `/api/implied-distribution` | Estimate risk-neutral distribution |
| POST | `/api/local-volatility` | Calculate local volatility |
| POST | `/api/skew-metrics` | Calculate volatility skew metrics |
| POST | `/api/smile-dynamics` | Evaluate volatility smile adjustment methods |
| POST | `/api/skew-strategy` | Generate skew signals and backtest a strategy |
| POST | `/api/regimes` | Classify market regimes |

For request parameters, response formats, and usage details, refer to:

- Interactive Swagger documentation: `/docs`
- [API Documentation](documentation/API.md)

---

## Testing

The backend test suite uses Pytest.

Run all tests from the project root:

```powershell
python -m pytest tests/ -v
```

To generate a coverage report:

```powershell
python -m pytest tests/ --cov=backend --cov-report=term-missing
```

**Latest recorded full test run:**

- 252 tests passed.
- No test failures.
- One non-blocking deprecation warning.

The results represent the recorded development test run. Re-run the suite to verify the current repository state.

---

## Production Build

To generate an optimised frontend production build:

```powershell
cd frontend
npm run build
```

The generated files are placed in:

```text
frontend/dist/
```

---

## Model Assumptions and Limitations

The application uses numerical approximations and simplifying assumptions. Results should be interpreted within the limitations of the implemented models.

- **Geometric Brownian Motion:** Assumes constant drift and volatility.
- **Monte Carlo Simulation:** Estimates depend on the number of simulated paths and time steps.
- **Barrier Options:** Monte Carlo implementation uses discrete path monitoring.
- **Finite Difference Method:** Numerical accuracy depends on grid resolution and stability.
- **Greeks:** Finite-difference estimates are sensitive to numerical step sizes.
- **Volatility Surface:** Interpolation does not guarantee static arbitrage-free results.
- **Implied Distribution:** Numerical second differentiation can introduce estimation errors.
- **Local Volatility:** Dupire estimates are sensitive to the quality and smoothness of the input volatility surface.
- **SABR:** Uses an approximate implied volatility formulation.
- **Heston:** Simulation uses a numerical discretisation of stochastic variance dynamics.
- **Smile Dynamics:** Sticky Strike and Sticky Delta are simplified assumptions for analysing volatility smile adjustments.
- **Skew Strategy:** Backtesting uses supplied return observations and transaction-cost assumptions; it is not a complete option-leg execution or market-impact simulation.
- **Regime Classification:** Uses historical volatility and skew thresholds rather than a predictive machine-learning model.

The dashboard includes demonstration datasets. Its outputs should not be interpreted as guaranteed market prices, live trading signals, or investment recommendations.

---

## Documentation

Technical documentation is available in the `documentation/` directory:

- [Model Notes](documentation/model_notes.md) — Mathematical models, numerical methods, assumptions, and limitations.
- [API Documentation](documentation/API.md) — Backend endpoints and API usage.

---

## Project Status

Skew Sculptor Studio includes:

- Exotic option pricing models.
- Monte Carlo and finite difference numerical methods.
- Option Greeks and volatility calibration.
- Implied and local volatility modelling.
- SABR and Heston model implementations.
- Volatility skew and smile analytics.
- Strategy backtesting and regime classification.
- FastAPI backend with automated tests.
- React-based interactive analytical dashboard.

The project provides a modular foundation for quantitative derivatives modelling, volatility analysis, and further experimentation.

---

**Skew Sculptor Studio**  
*Exotic Derivatives Pricing & Volatility Analysis Platform*

# Skew Sculptor Studio

### Exotic Derivatives Pricing & Volatility Analysis Platform

Skew Sculptor Studio is a quantitative finance application for exploring exotic option pricing, numerical methods, and volatility modelling.

The platform combines Python-based pricing models and numerical techniques with a React dashboard for visualising volatility surfaces, volatility smiles, calibration results, and risk-neutral implied distributions.

## Key Features

### Exotic Derivatives Pricing

- **Asian Options:** Monte Carlo pricing using arithmetic average-based payoffs.
- **Lookback Options:** Floating-strike lookback option pricing.
- **Barrier Options:** Knock-out barrier option pricing with discrete path monitoring.

### Numerical Methods

- Geometric Brownian Motion (GBM) path simulation.
- Crank–Nicolson finite difference method.
- Numerical calculation of option Greeks.
- Brent root-finding method for volatility calibration.

### Volatility Modelling

- Implied volatility surface interpolation.
- Volatility smile analysis and visualisation.
- Risk-neutral implied distribution estimation using the Breeden–Litzenberger approach.
- Dupire local volatility estimation.
- SABR implied volatility approximation.
- Heston stochastic volatility simulation.

### Interactive Dashboard

The React dashboard provides four main analytical components:

| Component | Description |
|---|---|
| Volatility Surface Viewer | Visualises implied and local volatility surfaces |
| Volatility Smile Chart | Displays implied volatility across strike prices |
| Calibration Panel | Estimates model parameters against a target option price |
| Implied Distribution Chart | Visualises an estimated risk-neutral distribution |

## Technology Stack

| Area | Technologies |
|---|---|
| Programming | Python, JavaScript |
| Numerical Computing | NumPy, Pandas, SciPy |
| Backend | FastAPI, Uvicorn |
| Frontend | React, Vite, Recharts, CSS |
| Testing | Pytest, Pytest-Cov |
| Research | Jupyter Notebook, Matplotlib, Plotly |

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
│   └── main.py
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── SurfaceViewer.jsx
│   │   │   ├── SmileChart.jsx
│   │   │   ├── CalibrationPanel.jsx
│   │   │   └── DistributionChart.jsx
│   │   ├── App.jsx
│   │   └── styles.css
│   ├── package.json
│   └── index.html
│
├── data/
├── research/
├── documentation/
│   ├── model_notes.md
│   └── API.md
│
├── tests/
├── requirements.txt
├── README.md
└── .gitignore
```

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

### 2. Create and activate a virtual environment

On Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install backend dependencies

```bash
pip install -r requirements.txt
```

### 4. Install frontend dependencies

```bash
cd frontend
npm install
cd ..
```

## Running the Application

The backend and frontend should be started in separate terminals.

### Backend

From the project root:

```bash
python -m uvicorn backend.main:app --reload
```

The backend will be available at:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

### Frontend

Open a second terminal:

```bash
cd frontend
npm run dev
```

Open the local development URL provided by Vite. The default address is:

`http://localhost:5173`

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Backend health check |
| POST | `/api/volatility-surface` | Generate volatility surface data |
| POST | `/api/calibrate` | Calibrate option model volatility |
| POST | `/api/implied-distribution` | Estimate risk-neutral distribution |
| POST | `/api/local-volatility` | Calculate local volatility |

For request parameters and usage details, refer to the interactive Swagger documentation at `/docs` or `documentation/API.md`.

## Testing

The backend test suite uses Pytest.

Run all tests from the project root:

```bash
python -m pytest tests/ --cov=backend --cov-report=term-missing
```

**Latest recorded test results:**

- 176 tests passed.
- 99% overall backend test coverage.

These figures represent the recorded development test run.

## Production Build

To create a production build of the frontend:

```bash
cd frontend
npm run build
```

The generated production files are placed in:

```text
frontend/dist/
```

## Model Assumptions and Limitations

The models use numerical approximations and simplifying assumptions. Their outputs should be interpreted accordingly.

- GBM assumes constant drift and volatility.
- Monte Carlo estimates depend on the number of simulated paths and time steps.
- Barrier option Monte Carlo pricing uses discrete path monitoring.
- Finite difference results depend on grid resolution and numerical stability.
- Numerical differentiation can introduce approximation errors.
- Volatility surface interpolation does not guarantee static arbitrage-free results.
- Implied distribution and local volatility estimates require careful numerical validation.
- SABR and Heston implementations use model-specific assumptions and approximations.

The application is intended for educational, analytical, and derivatives-modelling purposes. Its outputs are not guaranteed market prices or investment recommendations.

## Documentation

Additional technical documentation is available in the `documentation/` directory:

- **[Model Notes](documentation/model_notes.md):** Mathematical models, numerical methods, assumptions, and limitations.
- **[API Documentation](documentation/API.md):** Backend endpoints and API usage.

## Project Status

The platform includes the core exotic option pricing models, numerical methods, volatility modelling modules, FastAPI backend, automated tests, and React-based analytical dashboard.

The implementation is designed as a modular foundation for further experimentation with derivatives pricing and volatility analysis.

---

**Skew Sculptor Studio**  
*Exotic Derivatives Pricing & Volatility Analysis Platform*
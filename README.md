# Skew Sculptor Studio

### Exotic Derivatives Pricing and Volatility Analysis Platform

Skew Sculptor Studio is a Python and React-based platform for exploring exotic option pricing, numerical methods, and volatility modelling.

The project combines Monte Carlo simulation, finite difference methods, option Greeks, volatility calibration, and volatility analysis in an interactive dashboard.

## Features

### 1. Exotic Option Pricing
- Asian option pricing using Monte Carlo simulation.
- Floating-strike lookback option pricing.
- Knock-out barrier option pricing.

### 2. Numerical Methods
- Geometric Brownian Motion path simulation.
- Crank–Nicolson finite difference method.
- Finite difference approximation for option Greeks.
- Brent root-finding method for volatility calibration.

### 3. Volatility Modelling
- Implied volatility surface interpolation.
- Volatility smile visualisation.
- Risk-neutral implied distribution estimation.
- Dupire local volatility estimation.
- SABR implied volatility approximation.
- Heston stochastic volatility simulation.

### 4. Interactive Dashboard
The React frontend provides four main visualisation sections:

- Volatility Surface Viewer
- Volatility Smile Chart
- Calibration Panel
- Implied Distribution Chart

## Technology Stack

**Backend**
- Python
- NumPy
- Pandas
- SciPy
- FastAPI

**Frontend**
- React
- Vite
- Recharts
- CSS

**Testing**
- Pytest
- Pytest Coverage

## Project Structure

```text
skew-sculptor-studio/
├── backend/
├── frontend/
├── data/
├── documentation/
├── research/
├── tests/
├── README.md
└── requirements.txt
```

## Installation

### Prerequisites

- Python 3.11
- Node.js and npm
- Git

### 1. Clone the repository

```bash
git clone <repository-url>
cd skew-sculptor-studio
```

### 2. Create a Python virtual environment

```bash
py -3.11 -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 4. Install frontend dependencies

```bash
cd frontend
npm install
```

## Running the Application

The backend and frontend run in separate terminals.

### Backend

From the project root:

```powershell
python -m uvicorn backend.main:app --reload
```

Backend address:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

### Frontend

Open another terminal:

```powershell
cd frontend
npm run dev
```

Open the local development URL displayed by Vite, normally:

`http://localhost:5173`

## Running Tests

From the project root, with the virtual environment activated:

```powershell
python -m pytest tests/ --cov=backend --cov-report=term-missing
```

The current backend test results are:

- 176 tests passed.
- Approximately 99% overall backend test coverage.

These results reflect the current development test run and may change as the project is updated.

## Production Build

To build the frontend:

```powershell
cd frontend
npm run build
```

The production files are generated in the `frontend/dist/` directory.

## Documentation

Additional technical documentation is available in the `documentation/` directory:

- `model_notes.md` — mathematical models, methods, assumptions, and limitations.
- `API.md` — backend API endpoints and usage instructions.

## Model Limitations

The project uses numerical approximations and model assumptions.

- Monte Carlo estimates depend on simulation paths and time steps.
- GBM assumes constant drift and volatility.
- Barrier monitoring in Monte Carlo is discrete.
- Finite difference calculations depend on grid resolution.
- Numerical differentiation can introduce errors.
- Volatility surface interpolation does not guarantee arbitrage-free results.
- Implied distributions and local volatility estimates require further validation.

The platform is intended for educational, analytical, and derivatives-modelling purposes. Its outputs are not guaranteed market prices or investment recommendations.

## Project Status

The core pricing models, numerical methods, backend API, automated tests, and interactive frontend have been implemented.

Documentation review, final integration checks, and project validation are part of the finalisation phase.
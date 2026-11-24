# API Documentation — Skew Sculptor Studio

## 1. Overview

Skew Sculptor Studio uses FastAPI to provide backend services for option pricing, volatility analysis, calibration, and numerical calculations.

The API receives requests from the React frontend, processes the input using the Python backend modules, and returns JSON responses.

**Backend framework:** FastAPI

**API base URL (local):**

`http://127.0.0.1:8000`

**Interactive API documentation:**

`http://127.0.0.1:8000/docs`

## 2. Starting the Backend

Open PowerShell in the project root and activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Start the backend:

```powershell
python -m uvicorn backend.main:app --reload
```

The API will be available at:

`http://127.0.0.1:8000`

## 3. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Checks backend availability |
| POST | `/api/volatility-surface` | Generates volatility surface data |
| POST | `/api/calibrate` | Estimates implied volatility by matching a target option price |
| POST | `/api/implied-distribution` | Estimates a risk-neutral implied distribution |
| POST | `/api/local-volatility` | Calculates local volatility estimates |

## 4. Endpoint Details

### 4.1 Health Check

**GET** `/api/health`

Checks whether the backend service is running.

A successful request returns a JSON response indicating the API status.

### 4.2 Volatility Surface

**POST** `/api/volatility-surface`

Generates volatility surface data from the supplied strike and maturity inputs.

The backend uses the volatility surface module to interpolate volatility observations onto a grid.

**Backend module:** `backend/volatility_surface.py`

### 4.3 Volatility Calibration

**POST** `/api/calibrate`

Estimates the implied volatility that makes the selected pricing model's theoretical price match the supplied target market option price.

The calibration calculation uses the SciPy Brent root-finding method.

**Backend module:** `backend/calibration.py`

Supported option models:

- Asian
- Lookback
- Barrier

### 4.4 Implied Distribution

**POST** `/api/implied-distribution`

Estimates the risk-neutral probability density from call option prices using numerical second derivatives.

The calculation is based on the Breeden–Litzenberger relationship.

**Backend module:** `backend/implied_distribution.py`

The output is a numerical estimate and is not automatically a validated probability distribution.

### 4.5 Local Volatility

**POST** `/api/local-volatility`

Calculates a local volatility estimate from an implied volatility surface using a numerical Dupire approach.

**Backend module:** `backend/local_volatility.py`

The calculation depends on the quality of the input surface and numerical derivative approximations.

## 5. Testing the API

FastAPI provides interactive documentation through Swagger UI.

1. Start the backend server.
2. Open `http://127.0.0.1:8000/docs` in a browser.
3. Select the endpoint to test.
4. Click **Try it out**.
5. Enter the request body using the schema displayed by the API.
6. Click **Execute**.
7. Review the response code and returned JSON.

The Swagger interface displays the actual request fields and response structures defined by the backend.

## 6. Frontend Integration

The React frontend communicates with the backend through HTTP requests.

The dashboard uses the API to retrieve:

- Volatility surface data.
- Implied volatility calibration results.
- Risk-neutral implied distribution estimates.
- Local volatility estimates.

The frontend displays the returned data using React components and Recharts visualisations.

## 7. Error Handling

The API uses HTTP response status codes to indicate whether a request was successful.

Common responses include:

| Status code | Meaning |
|---|---|
| 200 | Request processed successfully |
| 422 | Request validation failed |
| 500 | Unexpected server-side error |

Invalid inputs and unsupported model selections are handled by backend validation and error handling.

## 8. Important Notes

- The API is configured for local development.
- The frontend and backend must both be running for full dashboard functionality.
- The API currently uses the inputs and numerical calculations implemented in the project.
- API responses should be interpreted within the assumptions and limitations of the underlying models.
- The interactive Swagger documentation is the reference for exact request and response schemas.
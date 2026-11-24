# Model Notes — Skew Sculptor Studio

## 1. Project Overview

Skew Sculptor Studio is an exotic derivatives pricing and volatility analysis platform. It implements Monte Carlo simulation, finite difference pricing, option Greeks, volatility calibration, and volatility-related numerical models.

The backend is primarily written in Python using NumPy, Pandas, and SciPy.

The models and calculations described below are educational and numerical implementations. Their outputs depend on model assumptions, input parameters, simulation settings, and numerical approximations.

## 2. Monte Carlo Simulation

**File:** `backend/monte_carlo.py`

The Monte Carlo module simulates asset price paths using Geometric Brownian Motion (GBM).

The asset price follows:

\[
dS_t = \mu S_t\,dt + \sigma S_t\,dW_t
\]

The discrete simulation uses:

\[
S_{t+\Delta t}
=
S_t\exp\left[
\left(\mu-\frac{\sigma^2}{2}\right)\Delta t
+\sigma\sqrt{\Delta t}Z
\right]
\]

where:

- \(S_t\) is the current asset price.
- \(\mu\) is the drift.
- \(\sigma\) is volatility.
- \(\Delta t\) is the time step.
- \(Z\) is a standard normal random variable.

The generated paths are used by the exotic option pricing modules.

**Limitation:** GBM assumes constant drift and volatility and does not reproduce all characteristics of real market returns.

## 3. Exotic Option Pricing

### 3.1 Asian Options

**File:** `backend/asian_option.py`

Asian options depend on the average underlying asset price over a specified period rather than only the final asset price.

For an arithmetic-average option:

\[
A = \frac{1}{n}\sum_{i=1}^{n}S_{t_i}
\]

For a call option, the payoff is:

\[
\max(A-K,0)
\]

The implementation estimates the discounted expected payoff using Monte Carlo simulated paths.

### 3.2 Lookback Options

**File:** `backend/lookback_option.py`

Lookback options depend on the maximum or minimum underlying price observed during the option's lifetime.

The floating-strike lookback call payoff is:

\[
\max(S_T-S_{\min},0)
\]

where \(S_{\min}\) is the minimum observed underlying price.

The implementation uses simulated price paths to estimate the option value.

### 3.3 Barrier Options

**File:** `backend/barrier_option.py`

Barrier options become active or inactive depending on whether the underlying price reaches a specified barrier.

The implementation supports knock-out options, including up-and-out and down-and-out structures.

For a down-and-out call, the option payoff is zero if the monitored price path reaches the lower barrier. Otherwise, the payoff is:

\[
\max(S_T-K,0)
\]

**Limitation:** Monte Carlo barrier monitoring is performed at discrete simulation steps. A barrier crossing between monitoring steps may not be detected.

## 4. Finite Difference Pricing

**File:** `backend/finite_difference.py`

The finite difference module uses the Crank–Nicolson method to numerically solve the Black–Scholes partial differential equation.

The Black–Scholes equation is:

\[
\frac{\partial V}{\partial t}
+\frac{1}{2}\sigma^2S^2\frac{\partial^2V}{\partial S^2}
+rS\frac{\partial V}{\partial S}
-rV=0
\]

Crank–Nicolson combines explicit and implicit finite difference approximations.

The implementation is used for continuously monitored knock-out barrier option pricing.

**Limitation:** Numerical accuracy depends on the spatial and time grids, boundary conditions, and barrier treatment.

## 5. Option Greeks

**File:** `backend/greeks.py`

The Greeks module estimates the sensitivity of option prices to changes in model inputs.

The main sensitivities are:

- Delta: sensitivity to the underlying asset price.
- Gamma: sensitivity of Delta to the underlying price.
- Vega: sensitivity to volatility.
- Theta: sensitivity to time to maturity.
- Rho: sensitivity to the interest rate.

Central finite differences are used to approximate the derivatives.

For example, Delta is estimated as:

\[
\Delta \approx
\frac{V(S+h)-V(S-h)}{2h}
\]

**Limitation:** Finite difference estimates depend on the chosen perturbation size and the stability of the underlying pricing calculation.

## 6. Volatility Calibration

**File:** `backend/calibration.py`

The calibration module estimates implied volatility by finding the volatility value that makes the model price match a supplied market option price.

The objective is:

\[
V_{\text{model}}(\sigma)-V_{\text{market}}=0
\]

The implementation uses SciPy's Brent root-finding method.

Calibration is supported for the implemented Asian, lookback, and barrier pricing models.

**Limitation:** The result depends on the pricing model, input assumptions, and whether a valid root exists within the search interval.

## 7. Volatility Surface

**File:** `backend/volatility_surface.py`

The volatility surface module organises implied volatility observations across strike prices and maturities.

It uses numerical interpolation to estimate volatility values on a grid.

The resulting surface helps visualise how implied volatility changes with strike and maturity.

**Limitation:** Interpolation does not guarantee that the resulting surface is free from static arbitrage. It should not be treated as a calibrated, arbitrage-free market surface.

## 8. Risk-Neutral Implied Distribution

**File:** `backend/implied_distribution.py`

The module estimates a risk-neutral probability density from call option prices using the Breeden–Litzenberger relationship.

The theoretical relationship is:

\[
f(K)=e^{rT}\frac{\partial^2 C}{\partial K^2}
\]

where:

- \(C\) is the call option price.
- \(K\) is the strike price.
- \(r\) is the risk-free interest rate.
- \(T\) is time to maturity.

The implementation approximates the second derivative numerically using interpolated call prices.

**Limitation:** Numerical differentiation can amplify noise. The resulting density is an estimate and requires checks for non-negativity, normalisation, and other distribution properties before being interpreted as a validated risk-neutral distribution.

## 9. Local Volatility

**File:** `backend/local_volatility.py`

The local volatility module implements a numerical form of the Dupire approach.

Local volatility describes volatility as a function of the underlying asset price and time:

\[
\sigma_{\text{local}}=\sigma_{\text{local}}(S,t)
\]

The implementation estimates local volatility from an implied volatility surface using numerical derivatives.

**Limitation:** Numerical derivatives are sensitive to interpolation quality, grid spacing, and the quality of the input surface. The output should be treated as a numerical estimate.

## 10. SABR Model

**File:** `backend/sabr_model.py`

The SABR model is a stochastic volatility model commonly used to represent volatility smiles and skews.

Its dynamics are:

\[
dF_t=\alpha_t F_t^\beta dW_t
\]

\[
d\alpha_t=\nu\alpha_t dZ_t
\]

with:

\[
dW_t\,dZ_t=\rho\,dt
\]

The implementation uses the Hagan lognormal implied volatility approximation.

The main parameters are:

- \(\alpha\): initial volatility level.
- \(\beta\): elasticity parameter.
- \(\rho\): correlation between the Brownian motions.
- \(\nu\): volatility of volatility.

**Limitation:** The implementation provides an approximation rather than a full numerical solution of the SABR model.

## 11. Heston Model

**File:** `backend/heston_model.py`

The Heston model represents stochastic volatility by allowing the variance of the underlying asset to evolve over time.

The model is:

\[
dS_t=\mu S_t\,dt+\sqrt{v_t}S_t\,dW_t
\]

\[
dv_t=\kappa(\theta-v_t)\,dt+\xi\sqrt{v_t}\,dZ_t
\]

where:

- \(v_t\) is instantaneous variance.
- \(\kappa\) is the mean-reversion speed.
- \(\theta\) is long-run variance.
- \(\xi\) is volatility of variance.
- \(\rho\) controls correlation between the Brownian motions.

The implementation uses a full truncation Euler scheme to simulate variance and asset price paths. Option prices are estimated from discounted simulated payoffs.

**Limitation:** The Euler simulation is an approximation. Full truncation uses non-negative variance in the evolution calculations, although stored variance values may be negative. Results depend on the time step and number of simulation paths.

## 12. Testing and Validation

The project includes unit tests for the pricing models, numerical methods, calibration, volatility calculations, and API endpoints.

The tests check:

- Input validation and error handling.
- Output shapes and numerical properties.
- Expected behaviour for selected model cases.
- API responses and invalid requests.

Passing unit tests demonstrates that the tested implementation behaves as expected for the tested cases. It does not establish market accuracy, production readiness, or freedom from model risk.

## 13. Overall Limitations

The current implementation has several important limitations:

1. Monte Carlo results depend on simulation parameters and random sampling.
2. GBM assumes constant volatility and drift.
3. Discrete barrier monitoring can miss crossings between time steps.
4. Finite difference results depend on grid resolution and boundary conditions.
5. Numerical derivatives can introduce noise into Greeks, implied distributions, and local volatility estimates.
6. Interpolated volatility surfaces are not automatically arbitrage-free.
7. SABR and Heston implementations rely on numerical or approximate methods.
8. Model outputs should not be interpreted as guaranteed market prices or investment recommendations.

The platform is intended as a derivatives modelling, numerical methods, and volatility analysis project.
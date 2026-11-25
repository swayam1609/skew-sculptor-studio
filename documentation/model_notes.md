# Model Notes — Skew Sculptor Studio

## 1. Project Overview

Skew Sculptor Studio is an educational derivatives pricing and volatility analysis platform. It brings together exotic option pricing, numerical methods, volatility modelling, option sensitivity analysis, implied distribution estimation, and skew-related strategy research.

The backend is implemented in Python and uses NumPy, Pandas, and SciPy for numerical calculations and data processing. FastAPI exposes the implemented calculations through API endpoints, while the frontend provides interactive visualisations and analytical components.

The platform covers the following areas:

- Monte Carlo simulation using Geometric Brownian Motion.
- Asian, lookback, and barrier option pricing.
- Finite difference pricing using the Crank–Nicolson method.
- Option Greeks using numerical differentiation.
- Implied volatility calibration.
- Implied volatility surface interpolation.
- Risk-neutral implied distribution estimation.
- Local volatility estimation using the Dupire approach.
- SABR and Heston volatility models.
- Risk reversal, butterfly, and skew metrics.
- Sticky Strike and Sticky Delta smile dynamics.
- Skew-based trading signals and historical regime classification.

The implementations are primarily intended for numerical experimentation, financial engineering education, and model behaviour analysis.

**Important:** Model outputs depend on assumptions, input data, numerical methods, and parameter choices. Passing software tests does not establish market accuracy, arbitrage freedom, or production readiness.

---

## 2. Monte Carlo Simulation

**File:** `backend/monte_carlo.py`

The Monte Carlo module simulates underlying asset price paths using Geometric Brownian Motion (GBM).

Under the GBM assumption, the underlying asset price follows:

\[
dS_t = \mu S_t\,dt + \sigma S_t\,dW_t
\]

The corresponding discrete-time simulation is:

\[
S_{t+\Delta t}
=
S_t\exp\left[
\left(\mu-\frac{\sigma^2}{2}\right)\Delta t
+\sigma\sqrt{\Delta t}Z
\right]
\]

where:

- \(S_t\): Underlying asset price at time \(t\).
- \(\mu\): Drift parameter.
- \(\sigma\): Constant volatility.
- \(\Delta t\): Simulation time step.
- \(Z\): Standard normally distributed random variable.
- \(W_t\): Brownian motion.

The simulated paths are used by the exotic option pricing modules to estimate expected payoffs.

Under risk-neutral pricing, the drift is generally set consistently with the risk-free rate and any applicable dividend yield.

**Limitations:**

- GBM assumes constant drift and volatility.
- It does not reproduce all characteristics of observed market returns.
- Monte Carlo estimates are subject to sampling error.
- Results depend on the number of paths, time steps, and random seed.

---

## 3. Exotic Option Pricing

### 3.1 Asian Options

**File:** `backend/asian_option.py`

Asian options depend on the average underlying asset price observed over a specified period rather than only the terminal asset price.

For an arithmetic-average option:

\[
A=\frac{1}{n}\sum_{i=1}^{n}S_{t_i}
\]

where \(S_{t_i}\) represents the underlying price at observation time \(t_i\).

The arithmetic-average call payoff is:

\[
\max(A-K,0)
\]

The option value is estimated using the discounted expected payoff across simulated paths:

\[
V_0=e^{-rT}\mathbb{E}^{\mathbb{Q}}[\text{Payoff}]
\]

where:

- \(K\): Strike price.
- \(T\): Time to maturity.
- \(r\): Risk-free interest rate.
- \(\mathbb{Q}\): Risk-neutral probability measure.

The implementation uses Monte Carlo simulation to estimate the arithmetic-average payoff.

**Limitations:**

- The result depends on the simulated paths and observation schedule.
- Arithmetic-average options generally do not have the same simple closed-form pricing expression as standard European options.
- Monte Carlo sampling error affects the estimated value.

### 3.2 Lookback Options

**File:** `backend/lookback_option.py`

Lookback options depend on the maximum or minimum underlying asset price observed during the option's lifetime.

For a floating-strike lookback call, the payoff is:

\[
\max(S_T-S_{\min},0)
\]

where:

- \(S_T\): Underlying price at maturity.
- \(S_{\min}\): Minimum observed underlying price during the monitoring period.

The implementation uses simulated price paths to estimate the minimum observed price and calculate the corresponding payoff.

**Limitations:**

- The estimated minimum depends on the simulation monitoring frequency.
- Price extrema occurring between simulation steps may not be captured.
- The estimated option value is subject to Monte Carlo sampling error.

### 3.3 Barrier Options

**File:** `backend/barrier_option.py`

Barrier options depend on whether the underlying asset price reaches a predefined barrier during the option's lifetime.

The implementation supports knock-out structures, including:

- Up-and-out options.
- Down-and-out options.

For a down-and-out call, the payoff is zero if the monitored underlying price reaches or falls below the lower barrier. Otherwise, the terminal payoff is:

\[
\max(S_T-K,0)
\]

The implementation monitors simulated asset paths at discrete time steps and removes the payoff when the specified knock-out condition is triggered.

**Limitations:**

- Discrete monitoring can miss barrier crossings between simulation steps.
- The estimated value depends on the simulation frequency and path count.
- Barrier treatment and boundary conventions affect numerical results.

---

## 4. Finite Difference Pricing

**File:** `backend/finite_difference.py`

The finite difference module uses the Crank–Nicolson method to solve the Black–Scholes partial differential equation numerically.

The Black–Scholes equation is:

\[
\frac{\partial V}{\partial t}
+\frac{1}{2}\sigma^2S^2
\frac{\partial^2V}{\partial S^2}
+rS\frac{\partial V}{\partial S}
-rV=0
\]

where:

- \(V\): Option value.
- \(S\): Underlying asset price.
- \(t\): Time.
- \(\sigma\): Volatility.
- \(r\): Risk-free interest rate.

Crank–Nicolson combines explicit and implicit finite difference approximations. It uses information from adjacent time levels to construct a numerical solution.

The implementation applies this method to continuously monitored knock-out barrier option pricing.

**Limitations:**

- Numerical accuracy depends on the spatial and time grid resolutions.
- Boundary conditions influence the solution.
- Barrier boundary treatment affects the numerical result.
- The method solves the specified discretised model rather than reproducing every feature of actual market behaviour.

---

## 5. Option Greeks

**File:** `backend/greeks.py`

Option Greeks measure the sensitivity of an option's value to changes in underlying market and model parameters.

The main sensitivities are:

| Greek | Meaning |
|---|---|
| Delta | Sensitivity to the underlying asset price |
| Gamma | Sensitivity of Delta to the underlying asset price |
| Vega | Sensitivity to volatility |
| Theta | Sensitivity to time to maturity |
| Rho | Sensitivity to the risk-free interest rate |

The implementation estimates these sensitivities using finite difference approximations.

For example, Delta is estimated using a central difference:

\[
\Delta \approx
\frac{V(S+h)-V(S-h)}{2h}
\]

Gamma can be estimated as:

\[
\Gamma \approx
\frac{V(S+h)-2V(S)+V(S-h)}{h^2}
\]

where \(h\) is a small perturbation in the underlying price.

**Limitations:**

- Finite difference estimates depend on the perturbation size.
- Very small perturbations can amplify numerical noise.
- Very large perturbations can reduce approximation accuracy.
- Greek estimates inherit the assumptions and numerical errors of the underlying pricing model.

---

## 6. Volatility Calibration

**File:** `backend/calibration.py`

The calibration module estimates an implied volatility parameter by finding the value that makes a model price match a supplied market option price.

The calibration objective is:

\[
V_{\text{model}}(\sigma)-V_{\text{market}}=0
\]

where:

- \(V_{\text{model}}\): Model-generated option price.
- \(V_{\text{market}}\): Supplied market option price.
- \(\sigma\): Volatility parameter to be estimated.

The implementation uses SciPy's Brent root-finding method to locate a solution within a specified interval.

Calibration is supported for the implemented Asian, lookback, and barrier pricing models.

**Limitations:**

- A valid root must exist within the selected search interval.
- Calibration depends on the pricing model and its assumptions.
- Monte Carlo-based pricing can introduce numerical variation into the objective function.
- An estimated parameter is not necessarily a unique or economically meaningful solution.

---

## 7. Volatility Surface

**File:** `backend/volatility_surface.py`

An implied volatility surface represents implied volatility across different strike prices and maturities.

The module organises volatility observations and uses numerical interpolation to estimate values on a grid.

The resulting surface helps examine:

- Changes in implied volatility across strike prices.
- Changes in implied volatility across maturities.
- The shape of the volatility smile and skew.
- The relationship between strike and maturity.

A volatility surface is commonly represented as:

\[
\sigma_{\text{imp}}=\sigma_{\text{imp}}(K,T)
\]

where:

- \(K\): Strike price.
- \(T\): Time to maturity.
- \(\sigma_{\text{imp}}\): Implied volatility.

**Limitations:**

- Interpolation does not guarantee static arbitrage freedom.
- Sparse observations can produce unreliable estimates.
- Extrapolated values may be particularly unreliable outside the observed data range.
- The interpolated surface should not be treated as a calibrated, arbitrage-free market surface.

---

## 8. Risk-Neutral Implied Distribution

**File:** `backend/implied_distribution.py`

The implied distribution module estimates a risk-neutral probability density from call option prices using the Breeden–Litzenberger relationship.

The theoretical relationship is:

\[
f(K)=e^{rT}\frac{\partial^2C}{\partial K^2}
\]

where:

- \(f(K)\): Estimated risk-neutral density at strike \(K\).
- \(C\): Call option price.
- \(K\): Strike price.
- \(r\): Risk-free interest rate.
- \(T\): Time to maturity.

The implementation approximates the second derivative numerically using interpolated call prices.

The resulting density provides a way to examine the distribution implied by option prices under the risk-neutral measure.

**Limitations:**

- Numerical second derivatives can amplify noise.
- The result depends on the quality and spacing of option price observations.
- Interpolation affects the estimated density.
- Non-negativity, normalisation, and distribution properties should be checked before interpreting the result as a validated probability density.

---

## 9. Local Volatility

**File:** `backend/local_volatility.py`

The local volatility module implements a numerical form of the Dupire approach.

Local volatility describes volatility as a function of the underlying asset price and time:

\[
\sigma_{\text{local}}=\sigma_{\text{local}}(S,t)
\]

Unlike a constant-volatility model, local volatility allows the volatility input to vary across the asset price and time dimensions.

The implementation estimates local volatility from an implied volatility surface using numerical derivatives.

The Dupire framework connects the observed option price surface to a local volatility function under its modelling assumptions.

**Limitations:**

- Numerical derivatives are sensitive to interpolation quality.
- Grid spacing affects the estimated local volatility.
- Poor-quality or sparse surface observations can produce unstable values.
- The estimated output should be treated as a numerical approximation, not a guaranteed representation of future realised volatility.

---

## 10. SABR Model

**File:** `backend/sabr_model.py`

The SABR model is a stochastic volatility model commonly used to represent implied volatility smiles and skews.

Its dynamics are:

\[
dF_t=\alpha_t F_t^\beta dW_t
\]

\[
d\alpha_t=\nu\alpha_t dZ_t
\]

with correlated Brownian motions:

\[
dW_t\,dZ_t=\rho\,dt
\]

The main parameters are:

- \(\alpha\): Initial volatility level.
- \(\beta\): Elasticity parameter.
- \(\rho\): Correlation between the Brownian motions.
- \(\nu\): Volatility of volatility.

The implementation uses the Hagan lognormal implied volatility approximation to estimate implied volatility under the SABR framework.

**Limitations:**

- The implementation uses an analytical approximation rather than a full numerical solution of the stochastic volatility model.
- Approximation accuracy depends on model parameters and market conditions.
- Parameter selection and calibration affect the resulting volatility smile.

---

## 11. Heston Model

**File:** `backend/heston_model.py`

The Heston model represents stochastic volatility by allowing the variance of the underlying asset to evolve over time.

The model dynamics are:

\[
dS_t=\mu S_t\,dt+\sqrt{v_t}S_t\,dW_t
\]

\[
dv_t=\kappa(\theta-v_t)\,dt
+\xi\sqrt{v_t}\,dZ_t
\]

where:

- \(S_t\): Underlying asset price.
- \(v_t\): Instantaneous variance.
- \(\kappa\): Mean-reversion speed.
- \(\theta\): Long-run variance.
- \(\xi\): Volatility of variance.
- \(\rho\): Correlation between the Brownian motions.

The implementation uses a full truncation Euler scheme to simulate variance and asset price paths.

Option prices are estimated from discounted simulated payoffs.

**Limitations:**

- Euler discretisation is an approximation to the continuous-time model.
- Full truncation uses non-negative variance in the evolution calculations, although stored variance values may be negative.
- Results depend on the time step and number of simulation paths.
- Simulation error and parameter choices affect the estimated option price.

---

## 12. Skew Metrics

**File:** `backend/skew_metrics.py`

The skew metrics module calculates commonly used measures of the implied volatility smile at a selected maturity.

It uses option delta and implied volatility observations to estimate volatility at selected delta levels through linear interpolation.

The main measures are:

### At-the-Money Implied Volatility

ATM implied volatility represents the estimated volatility around the at-the-money region.

### 25-Delta Risk Reversal

The risk reversal measures the difference between call and put implied volatility at corresponding delta levels.

Using the convention implemented by the module:

\[
RR_{25}=\sigma_{25C}-\sigma_{25P}
\]

A positive or negative value indicates the relative implied volatility of the call and put sides of the smile under this convention.

### 25-Delta Butterfly

The butterfly measures the average implied volatility of the 25-delta call and put relative to ATM implied volatility:

\[
BF_{25}=
\frac{\sigma_{25C}+\sigma_{25P}}{2}
-\sigma_{ATM}
\]

### Skew Slope

Skew slope measures the change in implied volatility across option delta levels.

Together, these measures provide

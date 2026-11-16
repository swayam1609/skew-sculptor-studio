
import numpy as np


def simulate_heston_paths(
    initial_price,
    initial_variance,
    risk_free_rate,
    mean_reversion,
    long_term_variance,
    volatility_of_variance,
    correlation,
    time_to_maturity,
    n_steps,
    n_simulations,
    seed=None
):
    """
    Simulate asset prices and variance using the Heston model.

    Returns:
        price_paths: Simulated asset-price paths.
        variance_paths: Simulated variance paths.
    """

    if initial_price <= 0 or initial_variance < 0:
        raise ValueError("Invalid initial price or variance.")

    if mean_reversion < 0 or long_term_variance < 0:
        raise ValueError("Invalid variance parameters.")

    if volatility_of_variance < 0:
        raise ValueError("Volatility of variance cannot be negative.")

    if not -1 <= correlation <= 1:
        raise ValueError("Correlation must be between -1 and 1.")

    if time_to_maturity <= 0:
        raise ValueError("Time to maturity must be positive.")

    if n_steps < 1 or n_simulations < 1:
        raise ValueError("Steps and simulations must be positive.")

    dt = time_to_maturity / n_steps

    rng = np.random.default_rng(seed)

    price_paths = np.zeros(
        (n_simulations, n_steps + 1)
    )

    variance_paths = np.zeros(
        (n_simulations, n_steps + 1)
    )

    price_paths[:, 0] = initial_price
    variance_paths[:, 0] = initial_variance

    independent_random = rng.standard_normal(
        (n_simulations, n_steps, 2)
    )

    for step in range(n_steps):

        price_random = independent_random[:, step, 0]
        variance_random = independent_random[:, step, 1]

        correlated_variance_random = (
            correlation * price_random
            + np.sqrt(1 - correlation ** 2)
            * variance_random
        )

        current_variance = np.maximum(
            variance_paths[:, step],
            0
        )

        # Update the asset price.
        price_paths[:, step + 1] = (
            price_paths[:, step]
            * np.exp(
                (
                    risk_free_rate
                    - 0.5 * current_variance
                ) * dt
                + np.sqrt(current_variance * dt)
                * price_random
            )
        )

        # Update the variance using full truncation.
        next_variance = (
            variance_paths[:, step]
            + mean_reversion
            * (
                long_term_variance
                - current_variance
            ) * dt
            + volatility_of_variance
            * np.sqrt(current_variance * dt)
            * correlated_variance_random
        )

        variance_paths[:, step + 1] = next_variance

    return price_paths, variance_paths


def price_heston_option(
    price_paths,
    strike,
    risk_free_rate,
    time_to_maturity,
    option_type="call"
):
    """
    Price a European call or put using simulated Heston paths.
    """

    if price_paths.ndim != 2 or price_paths.shape[1] < 2:
        raise ValueError("Invalid price paths.")

    if strike <= 0:
        raise ValueError("Strike must be positive.")

    if time_to_maturity <= 0:
        raise ValueError("Time to maturity must be positive.")

    if option_type not in ("call", "put"):
        raise ValueError("Option type must be 'call' or 'put'.")

    final_prices = price_paths[:, -1]

    if option_type == "call":
        payoffs = np.maximum(
            final_prices - strike,
            0
        )
    else:
        payoffs = np.maximum(
            strike - final_prices,
            0
        )

    option_price = (
        np.exp(-risk_free_rate * time_to_maturity)
        * np.mean(payoffs)
    )

    return option_price
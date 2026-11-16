
import numpy as np


def simulate_gbm_paths(
    initial_price,
    risk_free_rate,
    volatility,
    time_to_maturity,
    n_steps,
    n_simulations,
    seed=None
):
    """
    Simulate asset price paths using Geometric Brownian Motion.

    Parameters:
        initial_price: Current underlying asset price
        risk_free_rate: Annual risk-free interest rate
        volatility: Annual volatility
        time_to_maturity: Time to expiry in years
        n_steps: Number of time steps
        n_simulations: Number of simulated paths
        seed: Optional random seed

    Returns:
        NumPy array containing simulated price paths.
    """

    if initial_price <= 0:
        raise ValueError("Initial price must be positive.")

    if volatility < 0:
        raise ValueError("Volatility cannot be negative.")

    if time_to_maturity <= 0:
        raise ValueError("Time to maturity must be positive.")

    if n_steps < 1 or n_simulations < 1:
        raise ValueError("Steps and simulations must be positive.")

    dt = time_to_maturity / n_steps

    rng = np.random.default_rng(seed)

    random_numbers = rng.standard_normal(
        (n_simulations, n_steps)
    )

    price_paths = np.zeros(
        (n_simulations, n_steps + 1)
    )

    price_paths[:, 0] = initial_price

    drift = (
        risk_free_rate - 0.5 * volatility ** 2
    ) * dt

    diffusion = volatility * np.sqrt(dt)

    for step in range(n_steps):
        price_paths[:, step + 1] = (
            price_paths[:, step]
            * np.exp(
                drift + diffusion * random_numbers[:, step]
            )
        )

    return price_paths

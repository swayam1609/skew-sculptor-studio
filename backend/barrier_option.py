
import numpy as np


def price_barrier_option(
    price_paths,
    strike,
    barrier,
    risk_free_rate,
    time_to_maturity,
    option_type="call",
    barrier_type="down-and-out"
):
    """
    Price a knock-out barrier option
    using Monte Carlo simulated price paths.
    """

    if price_paths.ndim != 2 or price_paths.shape[1] < 2:
        raise ValueError("Invalid price paths.")

    if strike <= 0 or barrier <= 0:
        raise ValueError("Strike and barrier must be positive.")

    if time_to_maturity <= 0:
        raise ValueError("Time to maturity must be positive.")

    if option_type not in ("call", "put"):
        raise ValueError("Option type must be 'call' or 'put'.")

    if barrier_type not in ("up-and-out", "down-and-out"):
        raise ValueError(
            "Barrier type must be 'up-and-out' or 'down-and-out'."
        )

    final_prices = price_paths[:, -1]

    # Check whether each path crosses the barrier.
    if barrier_type == "up-and-out":
        knocked_out = np.max(price_paths, axis=1) >= barrier
    else:
        knocked_out = np.min(price_paths, axis=1) <= barrier

    # Calculate the vanilla option payoff.
    if option_type == "call":
        payoffs = np.maximum(final_prices - strike, 0)
    else:
        payoffs = np.maximum(strike - final_prices, 0)

    # Knocked-out options have zero payoff.
    payoffs[knocked_out] = 0

    # Discount the expected payoff to present value.
    option_price = np.exp(
        -risk_free_rate * time_to_maturity
    ) * np.mean(payoffs)

    return option_price


import numpy as np


def price_lookback_option(
    price_paths,
    risk_free_rate,
    time_to_maturity,
    option_type="call"
):
    """
    Price a floating-strike lookback option
    using Monte Carlo simulated price paths.
    """

    if price_paths.ndim != 2 or price_paths.shape[1] < 2:
        raise ValueError("Invalid price paths.")

    if time_to_maturity <= 0:
        raise ValueError("Time to maturity must be positive.")

    if option_type not in ("call", "put"):
        raise ValueError("Option type must be 'call' or 'put'.")

    # Get the final price of each simulated path.
    final_prices = price_paths[:, -1]

    # Calculate the lookback payoff.
    if option_type == "call":
        minimum_prices = np.min(price_paths, axis=1)
        payoffs = np.maximum(final_prices - minimum_prices, 0)
    else:
        maximum_prices = np.max(price_paths, axis=1)
        payoffs = np.maximum(maximum_prices - final_prices, 0)

    # Discount the expected payoff to present value.
    option_price = np.exp(
        -risk_free_rate * time_to_maturity
    ) * np.mean(payoffs)

    return option_price


import numpy as np


def price_asian_option(
    price_paths,
    strike,
    risk_free_rate,
    time_to_maturity,
    option_type="call"
):
    """
    Price an arithmetic-average Asian option
    using Monte Carlo simulated price paths.
    """

    if price_paths.ndim != 2 or price_paths.shape[1] < 2:
        raise ValueError("Invalid price paths.")

    if strike <= 0:
        raise ValueError("Strike must be positive.")

    if time_to_maturity <= 0:
        raise ValueError("Time to maturity must be positive.")

    if option_type not in ("call", "put"):
        raise ValueError("Option type must be 'call' or 'put'.")

    # Calculate average price for each simulated path.
    average_prices = np.mean(price_paths[:, 1:], axis=1)

    # Calculate option payoff.
    if option_type == "call":
        payoffs = np.maximum(average_prices - strike, 0)
    else:
        payoffs = np.maximum(strike - average_prices, 0)

    # Discount the expected payoff to present value.
    option_price = np.exp(
        -risk_free_rate * time_to_maturity
    ) * np.mean(payoffs)

    return option_price

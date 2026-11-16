
import numpy as np

from backend.monte_carlo import simulate_gbm_paths
from backend.asian_option import price_asian_option
from backend.lookback_option import price_lookback_option
from backend.barrier_option import price_barrier_option


def calculate_option_price(
    initial_price,
    strike,
    risk_free_rate,
    volatility,
    time_to_maturity,
    n_steps,
    n_simulations,
    option_model,
    option_type="call",
    barrier=None,
    barrier_type="down-and-out",
    seed=42
):
    """
    Calculate the price of an exotic option
    using Monte Carlo simulation.
    """

    price_paths = simulate_gbm_paths(
        initial_price,
        risk_free_rate,
        volatility,
        time_to_maturity,
        n_steps,
        n_simulations,
        seed
    )

    if option_model == "asian":

        return price_asian_option(
            price_paths,
            strike,
            risk_free_rate,
            time_to_maturity,
            option_type
        )

    elif option_model == "lookback":

        return price_lookback_option(
            price_paths,
            risk_free_rate,
            time_to_maturity,
            option_type
        )

    elif option_model == "barrier":

        if barrier is None:
            raise ValueError("Barrier level must be provided.")

        return price_barrier_option(
            price_paths,
            strike,
            barrier,
            risk_free_rate,
            time_to_maturity,
            option_type,
            barrier_type
        )

    else:
        raise ValueError(
            "Option model must be asian, lookback, or barrier."
        )


def calculate_greeks(
    initial_price,
    strike,
    risk_free_rate,
    volatility,
    time_to_maturity,
    n_steps=252,
    n_simulations=10000,
    option_model="asian",
    option_type="call",
    barrier=None,
    barrier_type="down-and-out",
    seed=42
):
    """
    Calculate Delta, Gamma, Vega, Theta and Rho
    using the central finite difference method.

    Vega and Rho are reported for a 1% change.
    Theta is reported per calendar day.
    """

    if initial_price <= 0:
        raise ValueError("Initial price must be positive.")

    if volatility <= 0:
        raise ValueError("Volatility must be positive.")

    if time_to_maturity <= 1 / 365:
        raise ValueError("Time to maturity must exceed one day.")

    if option_type not in ("call", "put"):
        raise ValueError("Option type must be call or put.")

    # Small changes used for numerical calculations.
    price_change = initial_price * 0.01
    volatility_change = 0.01
    rate_change = 0.01
    time_change = 1 / 365

    # Calculate the original option price.
    base_price = calculate_option_price(
        initial_price,
        strike,
        risk_free_rate,
        volatility,
        time_to_maturity,
        n_steps,
        n_simulations,
        option_model,
        option_type,
        barrier,
        barrier_type,
        seed
    )

    # Calculate prices after increasing and decreasing
    # the underlying asset price.
    price_up = calculate_option_price(
        initial_price + price_change,
        strike,
        risk_free_rate,
        volatility,
        time_to_maturity,
        n_steps,
        n_simulations,
        option_model,
        option_type,
        barrier,
        barrier_type,
        seed
    )

    price_down = calculate_option_price(
        initial_price - price_change,
        strike,
        risk_free_rate,
        volatility,
        time_to_maturity,
        n_steps,
        n_simulations,
        option_model,
        option_type,
        barrier,
        barrier_type,
        seed
    )

    # Delta: sensitivity to underlying price.
    delta = (
        price_up - price_down
    ) / (2 * price_change)

    # Gamma: sensitivity of Delta to underlying price.
    gamma = (
        price_up - 2 * base_price + price_down
    ) / (price_change ** 2)

    # Calculate prices after changing volatility.
    volatility_up = calculate_option_price(
        initial_price,
        strike,
        risk_free_rate,
        volatility + volatility_change,
        time_to_maturity,
        n_steps,
        n_simulations,
        option_model,
        option_type,
        barrier,
        barrier_type,
        seed
    )

    volatility_down = calculate_option_price(
        initial_price,
        strike,
        risk_free_rate,
        volatility - volatility_change,
        time_to_maturity,
        n_steps,
        n_simulations,
        option_model,
        option_type,
        barrier,
        barrier_type,
        seed
    )

    # Vega: price change for a 1% volatility change.
    vega = (
        (volatility_up - volatility_down) / 2
    )

    # Calculate prices after changing the interest rate.
    rate_up = calculate_option_price(
        initial_price,
        strike,
        risk_free_rate + rate_change,
        volatility,
        time_to_maturity,
        n_steps,
        n_simulations,
        option_model,
        option_type,
        barrier,
        barrier_type,
        seed
    )

    rate_down = calculate_option_price(
        initial_price,
        strike,
        risk_free_rate - rate_change,
        volatility,
        time_to_maturity,
        n_steps,
        n_simulations,
        option_model,
        option_type,
        barrier,
        barrier_type,
        seed
    )

    # Rho: price change for a 1% rate change.
    rho = (
        (rate_up - rate_down) / 2
    )

    # Calculate price one day closer to expiry.
    shorter_maturity_price = calculate_option_price(
        initial_price,
        strike,
        risk_free_rate,
        volatility,
        time_to_maturity - time_change,
        n_steps,
        n_simulations,
        option_model,
        option_type,
        barrier,
        barrier_type,
        seed
    )

    # Theta: price change per calendar day.
    theta = shorter_maturity_price - base_price

    return {
        "Option Price": base_price,
        "Delta": delta,
        "Gamma": gamma,
        "Vega (1%)": vega,
        "Theta (Daily)": theta,
        "Rho (1%)": rho
    }
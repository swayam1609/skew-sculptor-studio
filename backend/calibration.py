
from scipy.optimize import brentq

from backend.greeks import calculate_option_price


def calibrate_volatility(
    market_price,
    initial_price,
    strike,
    risk_free_rate,
    time_to_maturity,
    option_model="asian",
    option_type="call",
    barrier=None,
    barrier_type="down-and-out",
    n_steps=252,
    n_simulations=10000,
    lower_volatility=0.01,
    upper_volatility=2.0,
    seed=42
):
    """
    Find the volatility that makes the model price
    match the observed market option price.
    """

    if market_price <= 0:
        raise ValueError("Market price must be positive.")

    if lower_volatility <= 0:
        raise ValueError("Lower volatility must be positive.")

    if upper_volatility <= lower_volatility:
        raise ValueError(
            "Upper volatility must exceed lower volatility."
        )

    # Calculate the difference between model price
    # and market price for a given volatility.
    def price_difference(volatility):

        model_price = calculate_option_price(
            initial_price=initial_price,
            strike=strike,
            risk_free_rate=risk_free_rate,
            volatility=volatility,
            time_to_maturity=time_to_maturity,
            n_steps=n_steps,
            n_simulations=n_simulations,
            option_model=option_model,
            option_type=option_type,
            barrier=barrier,
            barrier_type=barrier_type,
            seed=seed
        )

        return model_price - market_price

    # Check whether the solution lies inside
    # the selected volatility range.
    lower_difference = price_difference(lower_volatility)
    upper_difference = price_difference(upper_volatility)

    if lower_difference * upper_difference > 0:
        raise ValueError(
            "Market price is outside the model price range. "
            "Try different volatility bounds."
        )

    # Find the volatility that matches the market price.
    calibrated_volatility = brentq(
        price_difference,
        lower_volatility,
        upper_volatility
    )

    return {
        "Market Price": market_price,
        "Calibrated Volatility": calibrated_volatility,
        "Model Price": market_price + price_difference(
            calibrated_volatility
        )
    }
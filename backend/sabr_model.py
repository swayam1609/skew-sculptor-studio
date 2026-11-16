
import numpy as np


def calculate_sabr_volatility(
    forward,
    strike,
    time_to_maturity,
    alpha,
    beta,
    rho,
    nu
):
    """
    Calculate implied volatility using the
    Hagan SABR approximation.
    """

    if forward <= 0 or strike <= 0:
        raise ValueError("Forward and strike must be positive.")

    if time_to_maturity <= 0:
        raise ValueError("Time to maturity must be positive.")

    if alpha <= 0 or nu < 0:
        raise ValueError("Alpha must be positive and nu cannot be negative.")

    if not 0 <= beta <= 1:
        raise ValueError("Beta must be between 0 and 1.")

    if not -1 < rho < 1:
        raise ValueError("Rho must be between -1 and 1.")

    log_fk = np.log(forward / strike)

    one_minus_beta = 1 - beta

    fk_power = (
        forward * strike
    ) ** (one_minus_beta / 2)

    log_correction = (
        one_minus_beta ** 2 * log_fk ** 2 / 24
        + one_minus_beta ** 4 * log_fk ** 4 / 1920
    )

    denominator = fk_power * (1 + log_correction)

    z = (
        nu / alpha
        * fk_power
        * log_fk
    )

    if abs(z) < 1e-8:
        z_over_xz = 1.0
    else:
        x_z = np.log(
            (
                np.sqrt(1 - 2 * rho * z + z ** 2)
                + z - rho
            ) / (1 - rho)
        )
        z_over_xz = z / x_z

    time_correction = (
        one_minus_beta ** 2 * alpha ** 2
        / (24 * fk_power ** 2)
        + rho * beta * nu * alpha
        / (4 * fk_power)
        + (2 - 3 * rho ** 2) * nu ** 2 / 24
    )

    volatility = (
        alpha / denominator
        * z_over_xz
        * (1 + time_correction * time_to_maturity)
    )

    return volatility

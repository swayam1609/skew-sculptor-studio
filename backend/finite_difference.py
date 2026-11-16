import numpy as np
from scipy.linalg import solve_banded


def price_barrier_option_fd(
    initial_price,
    strike,
    barrier,
    risk_free_rate,
    volatility,
    time_to_maturity,
    option_type="call",
    barrier_type="down-and-out",
    n_price_steps=200,
    n_time_steps=200
):
    """
    Price a continuously monitored knock-out barrier option
    using the Crank-Nicolson finite difference method.
    """

    # Check input values.
    if initial_price <= 0:
        raise ValueError("Initial price must be positive.")

    if strike <= 0 or barrier <= 0:
        raise ValueError("Strike and barrier must be positive.")

    if volatility <= 0:
        raise ValueError("Volatility must be positive.")

    if time_to_maturity <= 0:
        raise ValueError("Time to maturity must be positive.")

    if n_price_steps < 3 or n_time_steps < 1:
        raise ValueError("Grid steps must be positive.")

    if option_type not in ("call", "put"):
        raise ValueError("Option type must be 'call' or 'put'.")

    if barrier_type not in ("up-and-out", "down-and-out"):
        raise ValueError(
            "Barrier type must be 'up-and-out' or 'down-and-out'."
        )

    # Set the stock price grid.
    if barrier_type == "up-and-out":

        if barrier <= initial_price:
            raise ValueError(
                "For an up-and-out option, barrier must be above spot."
            )

        lower_price = 0.0
        upper_price = barrier

    else:

        if barrier >= initial_price:
            raise ValueError(
                "For a down-and-out option, barrier must be below spot."
            )

        lower_price = barrier
        upper_price = max(
            2 * initial_price,
            2 * strike,
            1.5 * barrier
        )

    price_grid = np.linspace(
        lower_price,
        upper_price,
        n_price_steps + 1
    )

    price_step = price_grid[1] - price_grid[0]
    time_step = time_to_maturity / n_time_steps

    # Calculate the option payoff at maturity.
    if option_type == "call":
        option_values = np.maximum(price_grid - strike, 0)
    else:
        option_values = np.maximum(strike - price_grid, 0)

    # Apply the barrier boundary conditions.
    def set_boundary_values(values, current_time):

        discount_factor = np.exp(
            -risk_free_rate * current_time
        )

        if barrier_type == "up-and-out":

            values[-1] = 0.0

            if option_type == "call":
                values[0] = 0.0
            else:
                values[0] = strike * discount_factor

        else:

            values[0] = 0.0

            if option_type == "call":
                values[-1] = max(
                    upper_price - strike * discount_factor,
                    0.0
                )
            else:
                values[-1] = 0.0

    set_boundary_values(option_values, 0.0)

    # Calculate the coefficients of the Black-Scholes PDE.
    interior_prices = price_grid[1:-1]

    lower_coefficient = (
        0.5 * volatility ** 2 * interior_prices ** 2
        / price_step ** 2
        - risk_free_rate * interior_prices
        / (2 * price_step)
    )

    diagonal_coefficient = (
        -volatility ** 2 * interior_prices ** 2
        / price_step ** 2
        - risk_free_rate
    )

    upper_coefficient = (
        0.5 * volatility ** 2 * interior_prices ** 2
        / price_step ** 2
        + risk_free_rate * interior_prices
        / (2 * price_step)
    )

    # Build the left-hand side matrix.
    lower_left = -0.5 * time_step * lower_coefficient
    diagonal_left = 1 - 0.5 * time_step * diagonal_coefficient
    upper_left = -0.5 * time_step * upper_coefficient

    number_of_interior_points = n_price_steps - 1

    matrix = np.zeros(
        (3, number_of_interior_points)
    )

    matrix[0, 1:] = upper_left[:-1]
    matrix[1, :] = diagonal_left
    matrix[2, :-1] = lower_left[1:]

    # Build the right-hand side coefficients.
    lower_right = 0.5 * time_step * lower_coefficient
    diagonal_right = 1 + 0.5 * time_step * diagonal_coefficient
    upper_right = 0.5 * time_step * upper_coefficient

    # Move backward from maturity to the current time.
    for step in range(n_time_steps):

        current_time = (step + 1) * time_step

        right_side = (
            lower_right * option_values[:-2]
            + diagonal_right * option_values[1:-1]
            + upper_right * option_values[2:]
        )

        # Apply the new boundary values.
        new_left_boundary = 0.0
        new_right_boundary = 0.0

        boundary_values = np.zeros(n_price_steps + 1)

        set_boundary_values(
            boundary_values,
            current_time
        )

        new_left_boundary = boundary_values[0]
        new_right_boundary = boundary_values[-1]

        right_side[0] -= (
            lower_left[0] * new_left_boundary
        )

        right_side[-1] -= (
            upper_left[-1] * new_right_boundary
        )

        # Solve the tridiagonal system.
        new_interior_values = solve_banded(
            (1, 1),
            matrix,
            right_side
        )

        option_values[1:-1] = new_interior_values

        option_values[0] = new_left_boundary
        option_values[-1] = new_right_boundary

    # Find the option value at the initial stock price.
    option_price = np.interp(
        initial_price,
        price_grid,
        option_values
    )

    return float(option_price)
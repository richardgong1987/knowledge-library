"""Lab for 03-bootstrapping-from-bond-prices: checks every number the chapter quotes.

Rates are continuous decimals (5% is 0.05); times are in years from today.
The curve is flat-forward: `grid` holds its points t_1 < t_2 < ..., and `forwards`
holds the constant forward rate on each segment (t_{g-1}, t_g], with t_0 = 0.
Run: python3 -I 03-bootstrapping-from-bond-prices.py
"""
from math import exp, isclose, log


def discount_factor(t, grid, forwards):
    """e^(-r_t t) on a flat-forward curve: add forward x time, segment by segment."""
    starts = [0.0] + grid[:-1]
    exponent = sum(f * (min(end, t) - start)
                   for start, end, f in zip(starts, grid, forwards) if start < t)
    return exp(-exponent)


def dirty_price(cashflows, times, grid, forwards):
    """Shrink every coin to today with the curve and add the pieces."""
    return sum(cf * discount_factor(t, grid, forwards)
               for cf, t in zip(cashflows, times))


def leftover(price, cashflows, times, grid, forwards):
    """Price minus the coins the curve already explains, carried forward to t_k."""
    t_k = grid[-1] if grid else 0.0
    known = sum(cf * discount_factor(t, grid, forwards)
                for cf, t in zip(cashflows, times) if t <= t_k)
    return (price - known) / discount_factor(t_k, grid, forwards)


def forward_from_one_coin(left, cashflow, tau):
    """One unknown coin: left = cashflow * e^(-f tau), solved for f."""
    return -log(left / cashflow) / tau


def linear_guess(left, cashflows, taus):
    """Several unknown coins, with e^(-x) replaced by the straight line 1 - x."""
    weighted = sum(cf * tau for cf, tau in zip(cashflows, taus))
    return (sum(cashflows) - left) / weighted


def exact_forward(left, cashflows, taus, low=-1.0, high=1.0):
    """Several unknown coins: halve the bracket until the coins are worth `left`."""
    for _ in range(60):
        middle = (low + high) / 2
        value = sum(cf * exp(-middle * tau) for cf, tau in zip(cashflows, taus))
        if value > left:      # coins still worth too much: the rate must be higher
            low = middle
        else:
            high = middle
    return (low + high) / 2


def main():
    # A "true" Town Hall curve makes the market prices; then the lab forgets it.
    r1, r2, r3 = log(1.04), log(1.05), log(1.055)
    true_grid, true_forwards = [1.0, 2.0, 3.0], [r1, 2 * r2 - r1, 3 * r3 - 2 * r2]
    bill = ([100.0], [1.0])
    two_year = ([5.0, 105.0], [1.0, 2.0])
    three_year = ([3.0] * 5 + [103.0], [0.5, 1.0, 1.5, 2.0, 2.5, 3.0])
    prices = [dirty_price(*bond, true_grid, true_forwards)
              for bond in (bill, two_year, three_year)]
    for price, screen in zip(prices, [96.1538, 100.0458, 101.7020]):
        assert isclose(price, screen, abs_tol=5e-5)

    # Rung 1: the bill has one coin, so the price gives r_1 directly (t_k = 0).
    grid, forwards = [], []
    f01 = forward_from_one_coin(leftover(prices[0], *bill, grid, forwards), 100.0, 1.0)
    assert isclose(f01, 0.039221, abs_tol=5e-7)
    assert isclose(exp(f01) - 1, 0.04)                                # the 4% quote
    grid, forwards = [1.0], [f01]

    # Rung 2: the 2-year bond; the coin 5 at year 1 is known, the coin 105 is not.
    known_2 = 5 * discount_factor(1.0, grid, forwards)
    assert isclose(known_2, 4.807692, abs_tol=5e-7)
    assert isclose(prices[1] - known_2, 95.2381, abs_tol=5e-5)
    left_2 = leftover(prices[1], *two_year, grid, forwards)
    assert isclose(left_2, 99.047619, abs_tol=5e-7)
    assert isclose(left_2 / 105, 0.943311, abs_tol=5e-7)
    f12 = forward_from_one_coin(left_2, 105.0, 2.0 - 1.0)
    assert isclose(f12, 0.058360, abs_tol=5e-7)
    assert isclose(exact_forward(left_2, [105.0], [1.0]), f12)        # same answer
    assert isclose((f01 * 1 + f12 * 1) / 2, 0.048790, abs_tol=5e-7)   # r_2
    grid, forwards = [1.0, 2.0], [f01, f12]

    # Rung 3: the 3-year bond pays 3 every half year; 2.5 and 3 are both unknown.
    known_dfs = [discount_factor(t, grid, forwards) for t in (0.5, 1.0, 1.5, 2.0)]
    for df, expected in zip(known_dfs, [0.980581, 0.961538, 0.933886, 0.907029]):
        assert isclose(df, expected, abs_tol=5e-7)
    blocks = [3 * df for df in known_dfs]
    for block, expected in zip(blocks, [2.9417, 2.8846, 2.8017, 2.7211]):
        assert isclose(block, expected, abs_tol=5e-5)
    assert isclose(sum(blocks), 11.3491, abs_tol=5e-5)
    assert isclose(prices[2] - sum(blocks), 90.3529, abs_tol=5e-5)
    left_3 = leftover(prices[2], *three_year, grid, forwards)
    assert isclose(left_3, 99.6140, abs_tol=5e-5)

    unknown_coins, taus = [3.0, 103.0], [0.5, 1.0]
    assert isclose(sum(unknown_coins) - left_3, 6.3860, abs_tol=5e-5)
    assert isclose(sum(cf * tau for cf, tau in zip(unknown_coins, taus)), 104.5)
    guess = linear_guess(left_3, unknown_coins, taus)
    assert isclose(guess, 0.061110, abs_tol=5e-7)
    value_at_guess = sum(cf * exp(-guess * tau) for cf, tau in zip(unknown_coins, taus))
    assert isclose(value_at_guess, 99.8039, abs_tol=5e-5)    # more than 99.6140
    f23 = exact_forward(left_3, unknown_coins, taus)
    assert isclose(f23, 0.063042, abs_tol=5e-7)
    assert isclose(f23, true_forwards[2], abs_tol=1e-12)   # the curve comes back
    assert isclose(f23 - guess, 0.0019, abs_tol=5e-5)
    assert isclose((f01 + f12 + f23) / 3, 0.053541, abs_tol=5e-7)   # r_3
    assert isclose((f01 + f12 + f23) / 3, log(1.055))

    # The guess is always too low: priced at the guess the bond is 0.17 too dear.
    too_dear = dirty_price(*three_year, grid + [3.0], forwards + [guess])
    assert isclose(too_dear, 101.8742, abs_tol=5e-5)
    assert isclose(too_dear - prices[2], 0.17, abs_tol=5e-3)

    # Scene 2: the curve e^(-x) and its tangent line 1 - x at x = f23 * 0.5 and f23 * 1.
    assert isclose(f23 * 0.5, 0.0315, abs_tol=5e-5)
    assert isclose(exp(-f23), 0.938904, abs_tol=5e-7)
    assert isclose(1 - f23, 0.936958, abs_tol=5e-7)
    assert isclose(exp(-f23) - (1 - f23), 0.001946, abs_tol=5e-7)
    assert isclose(f23 ** 2 / 2, 0.0020, abs_tol=5e-5)    # the size of the gap

    # One Newton step from the guess already lands within 0.000002 of the answer.
    slope = -sum(cf * tau * exp(-guess * tau) for cf, tau in zip(unknown_coins, taus))
    newton = guess - (value_at_guess - left_3) / slope
    assert abs(newton - f23) < 2e-6
    print("OK")


if __name__ == "__main__":
    main()

"""Lab for 04-two-curves-and-one-spread: checks every number the chapter quotes.

Rates are decimals (5% is 0.05). Times are in years from the pricing date.
All curves and prices are illustrative. Run: python3 -I 04-two-curves-and-one-spread.py
"""
from math import exp, isclose, log


def flat_forward_rate(curve, t):
    """Continuous zero rate for waiting time t on a curve with knots at 1 and 2 years.

    The forward rate is constant between knots, so r(t) = r1 for every t <= 1."""
    r1, r2 = curve
    if t <= 1:
        return r1
    forward = 2 * r2 - r1
    return (r1 + forward * (t - 1)) / t


def spread_price(cashflows, times, curve, spread, pool_factor=1.0):
    """Discount every cash flow at its curve rate plus one constant spread."""
    total = sum(cf * exp(-(flat_forward_rate(curve, t) + spread) * t)
                for cf, t in zip(cashflows, times))
    return total / pool_factor


def flat_yield_price(cashflows, times, y):
    """Discount every cash flow at one flat continuous rate y."""
    return sum(cf * exp(-y * t) for cf, t in zip(cashflows, times))


def solve_by_bisection(price_at, target, low, high, steps=60):
    """Find x with price_at(x) == target; price_at must fall as x rises."""
    for _ in range(steps):
        middle = (low + high) / 2
        if price_at(middle) > target:
            low = middle      # price still too high: the answer is above middle
        else:
            high = middle
    return (low + high) / 2


def rolled_price(cashflows, times, curve, spread, days):
    """Dirty price `days` later if the curve and the spread stay as they are."""
    step = days / 365
    price = 0.0
    for cf, t in zip(cashflows, times):
        if t <= step:
            price += cf       # paid inside the window: counted at face
        else:
            wait = t - step   # the coin is now `step` years closer
            price += cf * exp(-(flat_forward_rate(curve, wait) + spread) * wait)
    return price


def main():
    town_hall = (log(1.04), log(1.05))
    bank = (log(1.043), log(1.053))
    assert isclose(bank[0], 0.042101, abs_tol=5e-7)
    assert isclose(bank[1], 0.051643, abs_tol=5e-7)

    # Sunny Bakery: 6% annual coupon, 2 years left, market dirty price 100.50.
    cashflows, times, market = [6, 106], [1, 2], 100.50
    assert isclose(spread_price(cashflows, times, town_hall, 0), 101.9144, abs_tol=5e-5)
    assert isclose(spread_price(cashflows, times, bank, 0), 101.3507, abs_tol=5e-5)

    # Scene 2: Mia's dial. The first guesses of a bisection between 0% and 3%.
    guesses = {0.0: 101.9144, 0.03: 96.1448, 0.015: 98.9869, 0.0075: 100.4398,
               0.00375: 101.1744, 0.005625: 100.8064, 0.0065625: 100.6230,
               0.00703125: 100.5314, 0.007265625: 100.4856}
    for spread, price in guesses.items():
        assert isclose(spread_price(cashflows, times, town_hall, spread), price,
                       abs_tol=5e-5)

    def price_over_town_hall(s):
        return spread_price(cashflows, times, town_hall, s)

    def price_over_bank(s):
        return spread_price(cashflows, times, bank, s)

    s_town = solve_by_bisection(price_over_town_hall, market, 0.0, 0.03)
    s_bank = solve_by_bisection(price_over_bank, market, 0.0, 0.03)
    assert isclose(s_town, 0.007192, abs_tol=5e-7)
    assert isclose(s_bank, 0.004338, abs_tol=5e-7)
    assert isclose(price_over_town_hall(s_town), market, abs_tol=1e-9)
    assert isclose(0.03 / 2 ** 20, 2.9e-8, abs_tol=5e-10)
    assert 2 ** 6 < 100 <= 2 ** 7      # 7 halvings find any number from 1 to 100

    # Pool factor: if a quarter of the face were repaid (F = 0.75), the cash flows per
    # 100 of original face shrink to 3/4, and dividing by F gives the same 100.50.
    assert isclose(spread_price([4.5, 79.5], times, town_hall, s_town, pool_factor=0.75),
                   market, abs_tol=1e-9)

    # The two spreads differ by the duration-weighted gap between the curves.
    gaps = [flat_forward_rate(bank, t) - flat_forward_rate(town_hall, t) for t in times]
    assert isclose(gaps[0], 0.002880, abs_tol=5e-7)
    assert isclose(gaps[1], 0.002853, abs_tol=5e-7)
    pieces = [cf * exp(-(flat_forward_rate(town_hall, t) + s_town) * t)
              for cf, t in zip(cashflows, times)]
    assert isclose(pieces[0], 5.728, abs_tol=5e-4)
    assert isclose(pieces[1], 94.772, abs_tol=5e-4)
    weights = [t * piece for t, piece in zip(times, pieces)]
    weighted_gap = sum(w * g for w, g in zip(weights, gaps)) / sum(weights)
    assert isclose(s_town - s_bank, 0.002854, abs_tol=5e-7)
    assert isclose(weighted_gap, 0.002854, abs_tol=5e-7)

    # Continuous yield to maturity: one flat rate for the whole bond.
    y = solve_by_bisection(lambda r: flat_yield_price(cashflows, times, r),
                           market, 0.0, 0.2)
    assert isclose(y, 0.055703, abs_tol=5e-7)
    assert isclose(town_hall[0] + s_town, 0.046413, abs_tol=5e-7)
    assert isclose(town_hall[1] + s_town, 0.055982, abs_tol=5e-7)

    # The lifted curve prices the bond at exactly 100.50, so duration divides by 100.50.
    duration = sum(weights) / market
    assert isclose(duration, 1.9430, abs_tol=5e-5)

    # Scene 3: thirty days later, nothing moved. Each coin rode 30 days down the curve.
    step = 30 / 365
    assert isclose(step, 0.082192, abs_tol=5e-7)
    assert isclose(2 * town_hall[1] - town_hall[0], 0.058360, abs_tol=5e-7)
    assert isclose(flat_forward_rate(town_hall, 1 - step), 0.039221, abs_tol=5e-7)
    assert isclose(flat_forward_rate(town_hall, 2 - step), 0.048380, abs_tol=5e-7)
    assert isclose(flat_forward_rate(town_hall, 2 - step) + s_town, 0.055572, abs_tol=5e-7)
    later = rolled_price(cashflows, times, town_hall, s_town, 30)
    assert isclose(later, 101.0339, abs_tol=5e-5)
    rolling_yield = (later - market) / market * 100
    assert isclose(rolling_yield, 0.5312, abs_tol=5e-5)
    assert isclose(rolling_yield * 365 / 30, 6.46, abs_tol=5e-3)
    assert isclose(rolled_price(cashflows, times, bank, s_bank, 30), 101.0337, abs_tol=5e-5)

    # Split: carry at the bond's own yield, plus the extra from rolling down the curve.
    carry = (exp(y * step) - 1) * 100
    assert isclose(carry, 0.4589, abs_tol=5e-5)
    assert isclose(rolling_yield - carry, 0.0723, abs_tol=5e-5)
    accrued = 6 * 30 / 365
    assert isclose(accrued, 0.4932, abs_tol=5e-5)
    assert isclose(later - accrued, 100.5407, abs_tol=5e-5)
    print("OK")


if __name__ == "__main__":
    main()

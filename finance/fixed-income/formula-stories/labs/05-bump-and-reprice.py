"""Lab for 05-bump-and-reprice: checks every number the chapter quotes.

Rates are decimals (5% is 0.05, 10bp is 0.001). Times are in years.
All curves, spreads and prices are illustrative. Run: python3 -I 05-bump-and-reprice.py
"""
from math import exp, isclose, log


def price(cashflows, times, rates):
    """Sum of cash flows, each discounted at its own continuous zero rate."""
    return sum(cf * exp(-r * t) for cf, r, t in zip(cashflows, rates, times))


def effective_duration(price_after, h):
    """Central difference: poke the rates down and up by h, compare the prices."""
    p0 = price_after(0.0)
    return (price_after(-h) - price_after(h)) / (2 * h * p0)


def effective_convexity(price_after, h):
    """How unequal the two pokes are: the bend of the price curve."""
    p0 = price_after(0.0)
    return (price_after(h) + price_after(-h) - 2 * p0) / (h * h * p0)


def bpv_percent(price_after, shift):
    """Percent price change after a parallel shift of the rates."""
    p0 = price_after(0.0)
    return (price_after(shift) - p0) / p0 * 100


def analytic_duration(cashflows, times, rates):
    """Average waiting time, weighted by present value."""
    pvs = [cf * exp(-r * t) for cf, r, t in zip(cashflows, rates, times)]
    return sum(t * pv for t, pv in zip(times, pvs)) / sum(pvs)


def analytic_convexity(cashflows, times, rates):
    """Average squared waiting time, weighted by present value."""
    pvs = [cf * exp(-r * t) for cf, r, t in zip(cashflows, rates, times)]
    return sum(t * t * pv for t, pv in zip(times, pvs)) / sum(pvs)


def floater_price(bank_rates, spread, fixed_coupon, margin):
    """2-year annual floater: coupon 1 is fixed, coupon 2 = bank forward + margin.

    Coupons are projected from the bank curve; cash flows are discounted on
    the bank curve plus the spread."""
    r1, r2 = bank_rates
    forward = exp(2 * r2 - r1) - 1      # simple 1-year rate from year 1 to year 2
    cashflows = [fixed_coupon, 100 * (forward + margin) + 100]
    return price(cashflows, [1, 2], [r1 + spread, r2 + spread])


def main():
    h = 0.001

    # The Town Hall bond on the Town Hall curve.
    cashflows, times = [5, 105], [1, 2]
    rates = [log(1.04), log(1.05)]

    def town_hall_bond(shift):
        return price(cashflows, times, [r + shift for r in rates])

    p0, up, down = town_hall_bond(0.0), town_hall_bond(h), town_hall_bond(-h)
    assert isclose(p0, 100.04578755, abs_tol=5e-9)
    assert isclose(up, 99.85069642, abs_tol=5e-9)
    assert isclose(down, 100.24126444, abs_tol=5e-9)
    assert isclose(down - p0, 0.1955, abs_tol=5e-5)   # Leo: the gain going down
    assert isclose(up - p0, -0.1951, abs_tol=5e-5)    # is bigger than the loss going up
    assert isclose(down - up, 0.390568, abs_tol=5e-7)
    assert isclose(up + down - 2 * p0, 0.00038576, abs_tol=5e-9)

    # Scene 1: two pokes give duration and convexity.
    duration = effective_duration(town_hall_bond, h)
    convexity = effective_convexity(town_hall_bond, h)
    assert isclose(duration, 1.951946, abs_tol=5e-7)
    assert isclose(convexity, 3.8558, abs_tol=5e-5)

    # The same numbers from the waiting times: the bumps agree to 5 decimals.
    assert isclose(analytic_duration(cashflows, times, rates), 1.951945, abs_tol=5e-7)
    assert isclose(analytic_convexity(cashflows, times, rates), 3.8558, abs_tol=5e-5)
    assert abs(duration - analytic_duration(cashflows, times, rates)) < 5e-6
    assert isclose(5 * exp(-rates[0]), 4.807692, abs_tol=5e-7)
    assert isclose(105 * exp(-2 * rates[1]), 95.238095, abs_tol=5e-7)
    assert isclose(1 * 4.807692 + 2 * 95.238095, 195.2839, abs_tol=5e-5)
    assert isclose(1 * 4.807692 + 4 * 95.238095, 385.7601, abs_tol=5e-5)
    assert isclose(convexity / 100, 0.0386, abs_tol=5e-5)

    # Scene 2: the BPV ladder. Scaled to 1%, each rung is close to the duration.
    ladder = {0.0001: (-0.019518, 1.9518), 0.001: (-0.195002, 1.9500),
              0.01: (-1.932793, 1.9328)}
    for shift, (bpv, scaled) in ladder.items():
        assert isclose(bpv_percent(town_hall_bond, shift), bpv, abs_tol=5e-7)
        assert isclose(-bpv_percent(town_hall_bond, shift) / (shift * 100), scaled,
                       abs_tol=5e-5)
    assert isclose(-10 * bpv_percent(town_hall_bond, h), 1.9500, abs_tol=5e-5)
    assert isclose(town_hall_bond(0.0001), 100.0263, abs_tol=5e-5)
    assert isclose(town_hall_bond(0.01), 98.1121, abs_tol=5e-5)

    # Second-order rule against the exact 100bp repricing.
    first_order = -duration * 0.01 * 100
    second_order = (-duration * 0.01 + convexity / 2 * 0.01 ** 2) * 100
    assert isclose(first_order, -1.951946, abs_tol=5e-7)
    assert isclose(second_order, -1.932666, abs_tol=5e-6)
    assert isclose(convexity / 2 * 0.01 ** 2 * 100, 0.0193, abs_tol=5e-5)
    assert isclose(-duration * 0.01, -0.019519, abs_tol=5e-7)
    assert isclose(convexity / 2 * 0.01 ** 2, 0.000193, abs_tol=5e-7)
    assert isclose(second_order / 100, -0.019327, abs_tol=5e-7)

    # Why two pokes: a one-sided poke keeps the bend, an error of about C/2 * h.
    one_sided = (p0 - up) / (h * p0)
    assert isclose(one_sided, 1.9500, abs_tol=5e-5)
    assert isclose(convexity / 2 * h, 0.0019, abs_tol=5e-5)

    # Scene 3: a 2-year Sunny Bakery floater. Coupon 1 fixed at 4.0% + 0.5% = 4.5;
    # coupon 2 = bank forward + 0.5%. Discounted at the bank curve + 0.50% spread.
    bank = [log(1.043), log(1.053)]
    spread, margin, fixed_coupon = 0.005, 0.005, 4.5
    assert isclose(exp(2 * bank[1] - bank[0]) - 1, 0.063096, abs_tol=5e-7)
    assert isclose(1.053 ** 2 / 1.043 - 1, 0.063096, abs_tol=5e-7)

    def floater_both_curves(shift):
        return floater_price([r + shift for r in bank], spread, fixed_coupon, margin)

    def floater_spread_only(shift):
        return floater_price(bank, spread + shift, fixed_coupon, margin)

    assert isclose(floater_both_curves(0.0), 99.6627, abs_tol=5e-5)
    assert isclose(floater_both_curves(h), 99.5626, abs_tol=5e-5)
    assert isclose(floater_spread_only(h), 99.4678, abs_tol=5e-5)
    assert isclose(100 * (exp(2 * bank[1] - bank[0]) - 1 + margin) + 100, 106.81, abs_tol=5e-3)
    bumped_forward = exp(2 * (bank[1] + h) - (bank[0] + h)) - 1
    assert isclose(bumped_forward, 0.064160, abs_tol=5e-7)
    assert isclose(100 * (bumped_forward + margin) + 100, 106.92, abs_tol=5e-3)
    assert isclose(effective_duration(floater_both_curves, h), 1.0045, abs_tol=5e-5)
    assert isclose(effective_duration(floater_spread_only, h), 1.9569, abs_tol=5e-5)
    assert isclose(bpv_percent(floater_both_curves, h), -0.1004, abs_tol=5e-5)
    assert isclose(bpv_percent(floater_spread_only, h), -0.1955, abs_tol=5e-5)

    # A fixed coupon bond: rate duration = spread duration (chapter 04's Bakery bond).
    bakery_spread = 0.007192

    def bakery_rates(shift):
        return price([6, 106], [1, 2], [r + bakery_spread + shift for r in rates])

    def bakery_spread_only(shift):
        return price([6, 106], [1, 2], [r + (bakery_spread + shift) for r in rates])

    assert isclose(bakery_rates(0.0), 100.50, abs_tol=5e-4)
    assert isclose(effective_duration(bakery_rates, h), 1.9430, abs_tol=5e-5)
    assert isclose(effective_duration(bakery_spread_only, h), 1.9430, abs_tol=5e-5)
    print("OK")


if __name__ == "__main__":
    main()

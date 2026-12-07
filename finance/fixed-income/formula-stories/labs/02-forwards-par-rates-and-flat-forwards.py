"""Lab for 02-forwards-par-rates-and-flat-forwards: checks every number the chapter quotes.

Rates are continuous decimals (5% is 0.05); times are in years from today (t_0 = 0).
Run: python3 -I 02-forwards-par-rates-and-flat-forwards.py
"""
from math import exp, isclose, log


def forwards_from_spots(times, spots):
    """Forward on each segment: the extra distance r*t divided by the extra time."""
    forwards, start, distance = [], 0.0, 0.0
    for t, r in zip(times, spots):
        forwards.append((r * t - distance) / (t - start))
        start, distance = t, r * t
    return forwards


def flat_forward_spot(x, times, forwards):
    """Spot rate at x (0 < x <= last time) when each forward stays flat on its segment."""
    starts = [0.0] + times[:-1]
    distance = sum(f * (min(end, x) - start)
                   for start, end, f in zip(starts, times, forwards) if start < x)
    return distance / x


def par_rate(discount_factors, payments_per_year):
    """Coupon a year, per 100 face, that makes the bond worth exactly 100."""
    n = payments_per_year
    return n * 100 * (1 - discount_factors[-1]) / sum(discount_factors)


def bond_price(coupon, discount_factors, payments_per_year):
    """Coupons of coupon/n on every date, plus 100 face on the last date."""
    n = payments_per_year
    return coupon / n * sum(discount_factors) + 100 * discount_factors[-1]


def main():
    # The Town Hall curve: 1-year 4%, 2-year 5%, 3-year 5.5% (annual quotes).
    times = [1.0, 2.0, 3.0]
    spots = [log(1.04), log(1.05), log(1.055)]
    r1, r2, r3 = spots
    assert isclose(r3, 0.053541, abs_tol=5e-7)

    # Step 1 and Scene 1: the speed limit on each leg of the trip.
    f01, f12, f23 = forwards_from_spots(times, spots)
    assert isclose(f01, 0.039221, abs_tol=5e-7)
    assert isclose(f12, 0.058360, abs_tol=5e-7)
    assert isclose(f23, 0.063042, abs_tol=5e-7)
    assert isclose(2 * r2, 0.097580, abs_tol=5e-7)   # distance after 2 years
    assert isclose(3 * r3, 0.160622, abs_tol=5e-7)   # distance after 3 years

    # Step 2: a spot rate is the time-weighted average of the forwards before it.
    forwards = [f01, f12, f23]
    for t, r in zip(times, spots):
        assert isclose(flat_forward_spot(t, times, forwards), r)

    # Step 3 and Scene 2: the 1.5-year rate, flat forward versus linear spot.
    r_15 = flat_forward_spot(1.5, times, forwards)
    assert isclose(r1 * 1 + f12 * 0.5, 0.068401, abs_tol=5e-7)
    assert isclose(r_15, 0.045600, abs_tol=5e-7)
    linear_15 = r1 + (r2 - r1) * (1.5 - 1) / (2 - 1)
    assert isclose(linear_15, 0.044005, abs_tol=5e-7)
    assert isclose((r_15 - linear_15) * 10_000, 16, abs_tol=0.1)   # basis points
    assert isclose(exp(-r_15 * 1.5), 0.933886, abs_tol=5e-7)
    assert isclose(exp(-linear_15 * 1.5), 0.936123, abs_tol=5e-7)
    assert isclose(flat_forward_spot(0.5, times, forwards), r1)    # before t_1

    # Linear spot makes the forward a sawtooth inside (1, 2]: f(t) = r(t) + t r'(t).
    slope = r2 - r1                                          # r'(t) on (1, 2]
    assert isclose(r1 + 1 * slope, 0.048790, abs_tol=5e-7)   # just after year 1
    assert isclose(r2 + 2 * slope, 0.067929, abs_tol=5e-7)   # just before year 2

    # Step 4 and Scene 3: the 2-year par rate with one coupon a year.
    d1, d2 = exp(-r1 * 1), exp(-r2 * 2)
    assert isclose(d1, 0.961538, abs_tol=5e-7)
    assert isclose(d2, 0.907029, abs_tol=5e-7)
    assert isclose(1 - d2, 0.092971, abs_tol=5e-7)
    assert isclose(d1 + d2, 1.868568, abs_tol=5e-7)
    annual_par = par_rate([d1, d2], 1)
    assert isclose(annual_par, 4.9755, abs_tol=5e-5)
    assert isclose(annual_par * d1, 4.7841, abs_tol=5e-5)
    assert isclose((100 + annual_par) * d2, 95.2159, abs_tol=5e-5)
    assert isclose(bond_price(annual_par, [d1, d2], 1), 100.0)

    # The 2-year par rate with two coupons a year, on flat-forward discount factors.
    half_years = [0.5, 1.0, 1.5, 2.0]
    dfs = [exp(-flat_forward_spot(t, times, forwards) * t) for t in half_years]
    for df, expected in zip(dfs, [0.980581, 0.961538, 0.933886, 0.907029]):
        assert isclose(df, expected, abs_tol=5e-7)
    assert isclose(sum(dfs), 3.783035, abs_tol=5e-7)
    semi_par = par_rate(dfs, 2)
    assert isclose(semi_par, 4.9151, abs_tol=5e-5)
    assert isclose(semi_par / 2, 2.4576, abs_tol=5e-5)
    assert isclose(bond_price(semi_par, dfs, 2), 100.0)
    assert isclose(((1 + semi_par / 200) ** 2 - 1) * 100, 4.9755, abs_tol=5e-5)

    # Why: the par rate is a discount-factor-weighted average of the yearly forwards.
    big_f1, big_f2 = 1 / d1 - 1, d1 / d2 - 1
    assert isclose(big_f1, 0.04, abs_tol=5e-7)
    assert isclose(big_f2, 0.060096, abs_tol=5e-7)
    w1, w2 = d1 / (d1 + d2), d2 / (d1 + d2)
    assert isclose(w1, 0.5146, abs_tol=5e-5)
    assert isclose(w2, 0.4854, abs_tol=5e-5)
    assert isclose(100 * (w1 * big_f1 + w2 * big_f2), annual_par)
    assert isclose(1.04 * (1 + big_f2), 1.05 ** 2)
    print("OK")


if __name__ == "__main__":
    main()

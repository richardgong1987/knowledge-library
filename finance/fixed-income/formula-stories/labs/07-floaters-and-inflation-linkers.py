"""Lab for 07-floaters-and-inflation-linkers: checks every number the chapter quotes.

Rates are decimals (0.5% is 0.005). Run: python3 -I 07-floaters-and-inflation-linkers.py
"""
from math import exp, isclose, prod

BANK_QUOTES = {1: 0.043, 2: 0.053}           # River Bank curve, annual quotes


def bank_df(t):
    """River Bank discount factor for a whole number of years t."""
    return (1 + BANK_QUOTES[t]) ** -t


def coupon_cash_flow(rate, payments_per_year, outstanding):
    """CF_i = c_i / n x V_(i-1), with the coupon rate c_i as a decimal."""
    return rate / payments_per_year * outstanding


def floored_rate(reference, spread, floor=0.0):
    """Coupon rate of a floater: reference plus spread, never below the floor."""
    return max(reference + spread, floor)


def forward_rate(df_start, df_end, accrual):
    """Simple forward rate for one period: (DF(start)/DF(end) - 1) / accrual."""
    return (df_start / df_end - 1) / accrual


def reference_index(cpi_lag3, cpi_lag2, day, days_in_month):
    """Reference CPI for a day: 3-month lag, linear between two monthly values."""
    return cpi_lag3 + (day - 1) / days_in_month * (cpi_lag2 - cpi_lag3)


def market_value(nominal, index_ratio, real_price, real_accrued):
    """Nominal/100 x IndexRatio x (Price + AC) for an inflation-linked bond."""
    return nominal / 100 * index_ratio * (real_price + real_accrued)


def on_current_base(raw_value, later_link_coefficients):
    """Restate an old CPI print on today's base: multiply by every later link."""
    return raw_value * prod(later_link_coefficients)


def main():
    # Sunny Bakery floater: face 100, one coupon a year, spread +0.5%.
    spread = 0.005
    rate1 = floored_rate(0.040, spread)               # reference already fixed
    assert isclose(rate1, 0.045)
    assert isclose(coupon_cash_flow(rate1, 1, 100), 4.50)
    assert isclose(coupon_cash_flow(rate1, 2, 100), 2.25)   # if paid twice a year

    # The second reference is projected from River Bank's forward rate.
    df1, df2 = bank_df(1), bank_df(2)
    assert isclose(df1, 0.958773, abs_tol=5e-7)
    assert isclose(df2, 0.901869, abs_tol=5e-7)
    fwd = forward_rate(df1, df2, 1)
    assert isclose(fwd, 0.063096, abs_tol=5e-7)
    rate2 = floored_rate(fwd, spread)
    assert isclose(coupon_cash_flow(rate2, 1, 100), 6.8096, abs_tol=5e-5)

    # Bump the bank curve's continuous zero rates by 1bp: only coupon 2 moves.
    h = 0.0001
    bumped = forward_rate(df1 * exp(-h), df2 * exp(-2 * h), 1)
    assert isclose(bumped - fwd, (1 + fwd) * (exp(h) - 1))
    assert isclose(bumped - fwd, 0.00010631, abs_tol=5e-9)
    assert isclose((bumped - fwd) * 100, 0.010631, abs_tol=5e-7)

    # Negative-rate example: -0.8% + 0.5% = -0.3%, so the zero floor bites.
    assert isclose(-0.008 + spread, -0.003)
    assert floored_rate(-0.008, spread) == 0.0
    assert coupon_cash_flow(floored_rate(-0.008, spread), 1, 100) == 0.0
    # Slip: flooring the reference instead of the coupon rate pays 0.50.
    assert isclose(coupon_cash_flow(max(-0.008, 0) + spread, 1, 100), 0.50)

    # Why the forward is fair: the coupon at year 2 is worth 100 x (DF1 - DF2).
    assert isclose(100 * fwd * df2, 100 * (df1 - df2))
    assert isclose(100 * (df1 - df2), 5.690419, abs_tol=5e-7)
    # A zero-spread floater on the same curve: par if fixed at today's 4.3%.
    assert isclose(100 * 0.043 * df1 + 100 * (1 + fwd) * df2, 100.0)
    assert isclose(100 * 0.040 * df1 + 100 * (1 + fwd) * df2, 99.7124, abs_tol=5e-5)

    # Inflation-linked bond: day 16 of a 30-day month, 3-month lag.
    index = reference_index(260.0, 261.3, 16, 30)
    assert isclose(index, 260.65)
    ratio = index / 250.0
    assert isclose(ratio, 1.0426)
    assert isclose(coupon_cash_flow(0.01, 1, 100 * ratio), 1.0426)
    assert isclose(100 * ratio, 104.26)
    assert isclose(market_value(10_000, ratio, 98.50, 0.70), 10_342.592)

    # The ice-cream view: 100 buys 40 cones at 2.50; 104.26 buys 40 at 2.6065.
    assert isclose(2.50 * ratio, 2.6065)
    assert isclose(100 / 2.50, 40) and isclose(104.26 / (2.50 * ratio), 40)

    # Rebasing (made-up links 0.8 and 0.625): restate before comparing.
    old = on_current_base(120.0, [0.8, 0.625])        # printed before both
    middle = on_current_base(150.0, [0.625])          # printed between them
    assert isclose(old, 60.0) and isclose(middle, 93.75)
    assert isclose(middle / old, 1.5625)
    assert isclose(150.0 / 120.0, 1.25)                # mixing bases: wrong
    print("OK")


if __name__ == "__main__":
    main()

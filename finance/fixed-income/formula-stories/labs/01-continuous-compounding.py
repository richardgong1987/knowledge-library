"""Lab for 01-continuous-compounding: checks every number the chapter quotes.

Rates are decimals (5% is 0.05). Run: python3 -I 01-continuous-compounding.py
"""
from math import exp, isclose, log


def grow_one_year(deposit, quoted_rate, payments_per_year):
    """Money after one year when the bank pays quoted_rate/n, n times a year."""
    n = payments_per_year
    return deposit * (1 + quoted_rate / n) ** n


def continuous_rate(quoted_rate, payments_per_year):
    """The continuous rate that grows money exactly as the quoted rate does."""
    n = payments_per_year
    return n * log(1 + quoted_rate / n)


def discount_factor(rate, years):
    """Today's price of 1 coin paid after `years`, at continuous rate `rate`."""
    return exp(-rate * years)


def bond_price(cashflows, rates, times):
    """Shrink every future cash flow to today and add the pieces."""
    return sum(cf * discount_factor(r, t)
               for cf, r, t in zip(cashflows, rates, times))


def main():
    # Scene 1: Leo's 100 coins at a 5% bank rate, paid more and more often.
    jars = {n: grow_one_year(100, 0.05, n) for n in (1, 2, 12, 365)}
    assert isclose(jars[1], 105.0)
    assert isclose(jars[2], 105.0625)
    assert isclose(jars[12], 105.11619, abs_tol=5e-6)
    assert isclose(jars[365], 105.12675, abs_tol=5e-6)
    assert isclose(100 * exp(0.05), 105.12711, abs_tol=5e-6)

    # Translating quoted rates into continuous rates.
    r1 = continuous_rate(0.04, 1)
    r2 = continuous_rate(0.05, 1)
    assert isclose(r1, 0.0392207, abs_tol=5e-8)
    assert isclose(r2, 0.0487902, abs_tol=5e-8)
    assert isclose(continuous_rate(0.05, 2), 0.0493852, abs_tol=5e-8)

    # Scene 2: the Town Hall bond pays 5 in year 1 and 105 in year 2.
    d1, d2 = discount_factor(r1, 1), discount_factor(r2, 2)
    assert isclose(d1, 0.9615385, abs_tol=5e-8)
    assert isclose(d2, 0.9070295, abs_tol=5e-8)
    assert isclose(5 * d1, 4.807692, abs_tol=5e-7)
    assert isclose(105 * d2, 95.238095, abs_tol=5e-7)
    price = bond_price([5, 105], [r1, r2], [1, 2])
    assert isclose(price, 100.0457875, abs_tol=5e-8)

    # One flat continuous rate ln(1.05) gives back the textbook price of 100.
    assert isclose(bond_price([5, 105], [r2, r2], [1, 2]), 100.0)

    # Exponents add: shrinking 1 year, then 1 more year, equals shrinking 2 years.
    forward = 2 * r2 - r1
    assert isclose(d1 * discount_factor(forward, 1), d2)
    assert isclose(forward, 0.0583596, abs_tol=5e-8)
    print("OK")


if __name__ == "__main__":
    main()

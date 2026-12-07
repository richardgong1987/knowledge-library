"""Lab for 12-factor-exposures-and-returns: checks every number the chapter quotes.

One month for the Acorn Bond Fund: the Town Hall curve rises, the market
spread widens and the euro gets stronger. Every exposure, factor return,
spread beta and price below is a made-up illustrative value.

Rates are decimals (5% is 0.05). Run: python3 -I 12-factor-exposures-and-returns.py
"""
from math import isclose, log


def rate_exposure(key_rate_duration, years):
    """How many zero-coupon bonds of maturity `years` the bond behaves like."""
    return key_rate_duration / years


def zero_return(rate_before, rate_after, years):
    """Return of a zero-coupon bond when its yearly rate moves."""
    return (1 + rate_after) ** -years / (1 + rate_before) ** -years - 1


def spread_exposure(spread_duration, beta):
    """Spread duration times how far the issuer's spread moves per market move."""
    return spread_duration * beta


def spread_factor_return(spread_before, spread_after, years=10):
    """The market spread's 10-year zero return, per year of spread duration."""
    return zero_return(spread_before, spread_after, years) / years


def currency_return(fx_before, fx_after):
    """Return of one unit of foreign money, counted in home dollars."""
    return fx_after / fx_before - 1


def explained_return(exposures, factor_returns):
    """The part of a return the factors explain: sum of exposure x factor return."""
    return sum(e * r for e, r in zip(exposures, factor_returns))


def main():
    # Step 1: the Sunny Bakery bond's key-rate durations become zero-bond pieces.
    e_2y, e_5y = rate_exposure(1.5, 2), rate_exposure(3.0, 5)
    assert isclose(e_2y, 0.75) and isclose(e_5y, 0.60)
    assert isclose(e_2y + e_5y, 1.35)  # pieces copy price reactions, not cash

    # Step 2: the Town Hall curve, 2-year 5.00% -> 5.20%, 5-year 6.00% -> 6.10%.
    r_2y, r_5y = zero_return(0.05, 0.052, 2), zero_return(0.06, 0.061, 5)
    assert isclose(r_2y, -0.003799, abs_tol=5e-7)
    assert isclose(r_5y, -0.004704, abs_tol=5e-7)
    # Shortcut -m * dr: too big with yearly quotes, close with continuous rates.
    assert isclose(-2 * 0.002, -0.0040)
    dr_2y, dr_5y = log(1.052 / 1.05), log(1.061 / 1.06)
    assert isclose(dr_2y, 0.001903, abs_tol=5e-7)
    assert isclose(dr_5y, 0.000943, abs_tol=5e-7)
    assert isclose(-2 * dr_2y, -0.003806, abs_tol=5e-7)
    assert isclose(-5 * dr_5y, -0.004715, abs_tol=5e-7)

    rates_part = explained_return([e_2y, e_5y], [r_2y, r_5y])
    assert isclose(e_2y * r_2y, -0.002849, abs_tol=5e-7)
    assert isclose(e_5y * r_5y, -0.002822, abs_tol=5e-7)
    assert isclose(rates_part, -0.005671, abs_tol=5e-7)
    # The same answer straight from the key-rate durations: -sum KRD * dr.
    assert isclose(-(1.5 * dr_2y + 3.0 * dr_5y), -0.005683, abs_tol=5e-7)

    # Step 3: spread. Market spread (bank minus Town Hall at 10 years) 0.30% -> 0.40%.
    assert isclose(0.068 - 0.065, 0.0030)
    assert isclose(1.5 + 3.0, 4.5)  # fixed coupon: spread duration = sum of KRDs
    e_spread = spread_exposure(4.5, 1.5)
    assert isclose(e_spread, 6.75)
    assert isclose(1.5 * 0.0010, 0.0015)  # the Bakery's own spread moves 0.15%
    r_spread = spread_factor_return(0.003, 0.004)
    assert isclose(r_spread, -0.000992, abs_tol=5e-7)
    spread_part = e_spread * r_spread
    assert isclose(spread_part, -0.006693, abs_tol=5e-7)
    assert isclose(-4.5 * 0.0015, -0.00675)  # shortcut -SD * ds_bond

    # Step 4: the euro bill. EUR/USD 1.10 -> 1.12, exposure 1.
    r_eur = currency_return(1.10, 1.12)
    assert isclose(r_eur, 0.018182, abs_tol=5e-7)

    # Step 5: what the factors leave unexplained is specific (issuer) risk.
    bakery_actual = 98.45 / 100.00 - 1
    bakery_factors = explained_return([e_2y, e_5y, e_spread, 0],
                                      [r_2y, r_5y, r_spread, r_eur])
    assert isclose(bakery_actual, -0.0155)
    assert isclose(bakery_factors, -0.012364, abs_tol=5e-7)
    bakery_specific = bakery_actual - bakery_factors
    assert isclose(bakery_specific, -0.003136, abs_tol=5e-7)

    # The fund: 80% Bakery bond, 20% euro bill, worth $10,000,000.
    fund_return = 0.8 * bakery_actual + 0.2 * r_eur
    assert isclose(fund_return, -0.008764, abs_tol=5e-7)
    parts = {"rates": 0.8 * rates_part, "spread": 0.8 * spread_part,
             "currency": 0.2 * r_eur, "specific": 0.8 * bakery_specific}
    shares = {"rates": -0.004537, "spread": -0.005354,
              "currency": 0.003636, "specific": -0.002509}
    assert all(isclose(parts[k], shares[k], abs_tol=5e-7) for k in parts)
    dollars = {k: round(10_000_000 * v) for k, v in parts.items()}
    assert dollars == {"rates": -45370, "spread": -53544,
                       "currency": 36364, "specific": -25086}
    assert sum(dollars.values()) == round(10_000_000 * fund_return) == -87636

    # Why factors: 500 bonds have 124,750 pairs; 4 factors need 10 numbers.
    assert 500 * 499 // 2 == 124_750 and 4 * 5 // 2 == 10
    print("OK")


if __name__ == "__main__":
    main()

"""Lab for 11-fund-exposure-and-look-through: checks every number the chapter quotes.

Prices are per 100 of face. Amounts are home dollars (USD) unless a name says
EUR. Rates are decimals (4% is 0.04). Run: python3 -I 11-fund-exposure-and-look-through.py
"""
from math import exp, isclose, log


def bond_market_value(face, clean_price, accrued, index_ratio=1.0):
    """Money a bond holding is worth: face/100 x index ratio x dirty price."""
    return face / 100 * index_ratio * (clean_price + accrued)


def futures_values(contracts, contract_face, price_now, price_traded):
    """A daily-margined bond future: (net value, gross exposure)."""
    size = contracts * contract_face / 100
    return size * (price_now - price_traded), size * price_now


def swap_values(notional, clean_mtm, fixed_accrued):
    """Receive-fixed swap = fixed-rate bond minus a floater worth 100: (net, gross)."""
    net = notional / 100 * (clean_mtm + fixed_accrued)
    return net, net + notional


def fx_forward_value(amount, strike, forward_now, discount_home):
    """Value today of buying `amount` foreign units at `strike` (amount < 0: selling)."""
    return amount * (forward_now - strike) * discount_home


def weights(values, fund_net_value):
    """Every weight divides by the fund's NET value, so gross weights can pass 100%."""
    return {name: value / fund_net_value for name, value in values.items()}


def hedge_amount(hedge_ratio, holdings):
    """Foreign currency to sell forward: the bonds' dirty value plus one month of growth."""
    return hedge_ratio * sum((price + accrued) * face / 100 * (1 + yld / 12)
                             for price, accrued, face, yld in holdings)


def look_through(mother_holdings, mother_units, units_held):
    """What a baby fund 'sees' inside the mother fund it owns units of."""
    share = units_held / mother_units
    return {name: share * value for name, value in mother_holdings.items()}


def accrued_interest(coupon, days_since_coupon, period_days, ex_day):
    """Accrued per 100. From the ex-dividend day on, the buyer misses the coupon: negative."""
    if days_since_coupon < ex_day:
        return coupon * days_since_coupon / period_days
    return -coupon * (period_days - days_since_coupon) / period_days


def main():
    fx_eur = 1.10  # USD per EUR, the currency booth's spot rate

    # Step 1: two bonds. The Town Hall bond has just paid its coupon (accrued 0).
    r1, r2 = log(1.04), log(1.05)
    town_hall_price = 5 * exp(-r1) + 105 * exp(-2 * r2)
    assert isclose(town_hall_price, 100.0458, abs_tol=5e-5)
    town_hall = bond_market_value(4_000_000, town_hall_price, 0)
    assert isclose(town_hall, 4_001_832, abs_tol=0.5)
    euro_bond_eur = bond_market_value(3_000_000, 98.40, 1.20)
    assert isclose(euro_bond_eur, 2_988_000)
    euro_bond = euro_bond_eur * fx_eur
    assert isclose(euro_bond, 3_286_800)
    # An inflation-linked bond counts its index ratio too.
    assert isclose(bond_market_value(1_000_000, 99.00, 0.50, index_ratio=1.08), 1_074_600)
    cash = 2_500_000

    # Step 2: three derivatives, each with a small net value and a big exposure.
    futures_net, futures_gross = futures_values(10, 100_000, 101.50, 101.00)
    assert isclose(futures_net, 5_000) and isclose(futures_gross, 1_015_000)
    loan = 10 * 100_000 / 100 * 101.00  # a future = bonds bought with borrowed money
    assert isclose(futures_gross - loan, futures_net) and isclose(loan, 1_010_000)
    swap_net, swap_gross = swap_values(2_000_000, 0.60, 1.25)
    assert isclose(swap_net, 37_000) and isclose(swap_gross, 2_037_000)
    assert isclose(5 * 0.25, 1.25) and isclose(0.60 + 1.25 + 100, 101.85)
    df_usd, df_eur = exp(-0.04 * 0.5), exp(-0.025 * 0.5)
    assert isclose(df_usd, 0.980199, abs_tol=5e-7) and isclose(df_eur, 0.987578, abs_tol=5e-7)
    forward_now = 1.10 * df_eur / df_usd
    assert isclose(forward_now, 1.108281, abs_tol=5e-7)
    forward_net = fx_forward_value(-2_000_000, 1.12, forward_now, df_usd)
    assert isclose(forward_net, 22_974, abs_tol=0.5)
    # Its two currency legs, each worth its amount shrunk to today.
    usd_leg = 2_000_000 * 1.12 * df_usd
    eur_leg_eur = -2_000_000 * df_eur
    eur_leg = eur_leg_eur * fx_eur
    assert isclose(usd_leg, 2_195_645, abs_tol=0.5)
    assert isclose(eur_leg_eur, -1_975_156, abs_tol=0.5)
    assert isclose(eur_leg, -2_172_671, abs_tol=0.5)
    assert isclose(usd_leg + eur_leg, forward_net)

    # Step 3: net, gross and currency weights, all over the fund's net value.
    net = {"town hall": town_hall, "euro bond": euro_bond, "cash": cash,
           "futures": futures_net, "swap": swap_net, "fx forward": forward_net}
    gross = dict(net, futures=futures_gross, swap=swap_gross)
    fund_net_value = sum(net.values())
    assert isclose(fund_net_value, 9_853_605, abs_tol=0.5)
    assert isclose(sum(gross.values()), 12_863_605, abs_tol=0.5)
    net_w, gross_w = weights(net, fund_net_value), weights(gross, fund_net_value)
    assert isclose(sum(net_w.values()), 1.0)
    assert isclose(sum(gross_w.values()), 1.3055, abs_tol=5e-5)
    assert isclose(sum(gross_w.values()) - 1, 0.3055, abs_tol=5e-5)  # leverage
    expected_net = {"town hall": 0.4061, "euro bond": 0.3336, "cash": 0.2537,
                    "futures": 0.0005, "swap": 0.0038, "fx forward": 0.0023}
    for name, weight in expected_net.items():
        assert isclose(net_w[name], weight, abs_tol=5e-5)
    assert isclose(gross_w["futures"], 0.1030, abs_tol=5e-5)
    assert isclose(gross_w["swap"], 0.2067, abs_tol=5e-5)
    currency = {"USD": town_hall + cash + futures_net + swap_net + usd_leg,
                "EUR": euro_bond + eur_leg}
    assert isclose(currency["USD"], 8_739_477, abs_tol=0.5)
    assert isclose(currency["EUR"], 1_114_129, abs_tol=0.5)
    assert isclose(currency["EUR"] / fx_eur, 1_012_844, abs_tol=0.5)
    fx_w = weights(currency, fund_net_value)
    assert isclose(fx_w["USD"], 0.8869, abs_tol=5e-5)
    assert isclose(fx_w["EUR"], 0.1131, abs_tol=5e-5)
    assert isclose(sum(fx_w.values()), 1.0)

    # Step 4: next month's hedge, three quarters of the euro bond, which yields 3%.
    unhedged_plus_growth = hedge_amount(1.0, [(98.40, 1.20, 3_000_000, 0.03)])
    assert isclose(unhedged_plus_growth, 2_995_470)
    assert isclose(hedge_amount(0.75, [(98.40, 1.20, 3_000_000, 0.03)]), 2_246_602.5)
    assert isclose(2_000_000 / euro_bond_eur, 0.669, abs_tol=5e-4)  # hedged today
    assert isclose(3_000_000 / 100 * 1.20, 36_000)  # accrued missed at the clean price

    # Step 5: look-through. Acorn Junior holds 250 of the Maple Pool's 1,000 units.
    pool = {"town hall": 6_000_000, "sunny bakery": 3_000_000, "cash": 1_000_000}
    unit_price = sum(pool.values()) / 1_000
    assert isclose(unit_price, 10_000)
    seen = look_through(pool, 1_000, 250)
    assert seen == {"town hall": 1_500_000, "sunny bakery": 750_000, "cash": 250_000}
    durations = {"town hall": 1.95, "sunny bakery": 4.00, "cash": 0.0}
    town_hall_duration = (1 * 5 * exp(-r1) + 2 * 105 * exp(-2 * r2)) / town_hall_price
    assert isclose(town_hall_duration, 1.95, abs_tol=5e-3)
    pool_duration = sum(durations[k] * v for k, v in pool.items()) / sum(pool.values())
    assert isclose(pool_duration, 2.37)
    junior_value = 250 * unit_price + 500_000
    assert isclose(junior_value, 3_000_000)
    assert isclose(250 * unit_price / junior_value, 0.8333, abs_tol=5e-5)
    by_units = pool_duration * 250 * unit_price / junior_value
    by_bonds = sum(durations[k] * v for k, v in seen.items()) / junior_value
    assert isclose(by_units, 1.975) and isclose(by_bonds, by_units)

    # Step 6: a gilt-style bond: 2.50 every 182 days, ex-dividend 9 days before payment.
    coupon, period, ex_day = 2.50, 182, 173
    assert isclose(accrued_interest(coupon, 172, period, ex_day), 2.3626, abs_tol=5e-5)
    assert isclose(accrued_interest(coupon, 173, period, ex_day), -0.1236, abs_tol=5e-5)
    on_day_176 = accrued_interest(coupon, 176, period, ex_day)
    assert isclose(on_day_176, -0.0824, abs_tol=5e-5)
    assert isclose(101.00 + on_day_176, 100.9176, abs_tol=5e-5)
    # Fair to both sides: the seller keeps the coupon but owned the bond only 176 days.
    assert isclose(coupon * 176 / period, 2.4176, abs_tol=5e-5)
    assert isclose(coupon - coupon * 176 / period, -on_day_176)
    # A benchmark of 10,000,000 holding 4,000,000 face keeps the coupon as cash to month-end.
    assert isclose(4_000_000 * coupon / 100 / 10_000_000, 0.01)
    print("OK")


if __name__ == "__main__":
    main()

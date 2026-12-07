"""Lab for 10-options-on-bonds-and-currencies: checks every number the chapter quotes.

Rates and volatilities are decimals (4% is 0.04). Prices are per 100 of face.
Run: python3 -I 10-options-on-bonds-and-currencies.py
"""
from math import exp, isclose, log, sqrt
from statistics import NormalDist

N = NormalDist().cdf


def forward_dirty_price(dirty_price, coupons_before_expiry, expiry_rate, expiry):
    """Carry today's dirty price to expiry: take off earlier coupons, then grow."""
    income = sum(cf * exp(-r * t) for cf, r, t in coupons_before_expiry)
    return (dirty_price - income) / exp(-expiry_rate * expiry)


def black_d1_d2(forward, strike, vol, expiry):
    """The two cut-offs on the bell curve used by Black's formula."""
    spread = vol * sqrt(expiry)
    d1 = (log(forward / strike) + vol ** 2 * expiry / 2) / spread
    return d1, d1 - spread


def black_call(forward, strike, vol, expiry, discount):
    """Today's value of the right to buy at `strike`; `forward` is the forward price."""
    d1, d2 = black_d1_d2(forward, strike, vol, expiry)
    return discount * (forward * N(d1) - strike * N(d2))


def black_put(forward, strike, vol, expiry, discount):
    """Today's value of the right to sell at `strike`."""
    d1, d2 = black_d1_d2(forward, strike, vol, expiry)
    return discount * (strike * N(-d2) - forward * N(-d1))


def payoff_at_expiry(clean_price, strike):
    """What a call and a put pay on the last day: (call, put)."""
    return max(clean_price - strike, 0), max(strike - clean_price, 0)


def interpolate_vol(t, t_lo, vol_lo, t_hi, vol_hi):
    """A straight line between two volatility grid points."""
    return vol_lo + (vol_hi - vol_lo) * (t - t_lo) / (t_hi - t_lo)


def fx_forward(spot, rate_home, rate_foreign, years):
    """Covered interest parity: F = S x DF_foreign / DF_home."""
    return spot * exp(-rate_foreign * years) / exp(-rate_home * years)


def main():
    # The Town Hall bond today: coupon day just passed, so dirty = clean = 100.0458.
    r1, r2 = log(1.04), log(1.05)
    assert isclose(r1, 0.039221, abs_tol=5e-7)
    dirty = 5 * exp(-r1) + 105 * exp(-2 * r2)
    assert isclose(dirty, 100.0458, abs_tol=5e-5)

    # Step 1: the six-month forward price. Flat forward before year 1: r(0.5) = r1.
    expiry, strike = 0.5, 100
    discount = exp(-r1 * expiry)
    assert isclose(discount, 0.980581, abs_tol=5e-7)
    forward_dirty = forward_dirty_price(dirty, [], r1, expiry)
    assert isclose(forward_dirty, 102.0271, abs_tol=5e-5)
    assert isclose(forward_dirty - dirty, 1.9813, abs_tol=5e-5)  # cost of holding
    assert isclose(5 * exp(-r1), 4.807692, abs_tol=5e-7)
    assert isclose(105 * exp(-2 * r2), 95.238095, abs_tol=5e-7)
    # Same answer coin by coin: each later coin's discount factor divided by DF(0.5).
    by_coins = (5 * exp(-r1) + 105 * exp(-2 * r2)) / discount
    assert isclose(by_coins, forward_dirty)
    accrued_at_expiry = 5 * 0.5
    forward_clean = forward_dirty - accrued_at_expiry
    assert isclose(forward_clean, 99.5271, abs_tol=5e-5)

    # Step 5 first (it supplies sigma): 2.5% at 3 months, 4.0% at 1 year -> 3.0% at 6 months.
    vol = interpolate_vol(0.5, 0.25, 0.025, 1.0, 0.040)
    assert isclose(vol, 0.03)
    # Interpolating total variance sigma^2 t instead gives a different answer.
    variance = interpolate_vol(0.5, 0.25, 0.025 ** 2 * 0.25, 1.0, 0.040 ** 2 * 1.0)
    assert isclose(sqrt(variance / 0.5), 0.0357, abs_tol=5e-5)

    # Step 2: Black (1976) on the forward clean price.
    d1, d2 = black_d1_d2(forward_clean, strike, vol, expiry)
    assert isclose(vol * sqrt(expiry), 0.021213, abs_tol=5e-7)
    assert isclose(vol ** 2 * expiry / 2, 0.000225)
    assert isclose(log(forward_clean / strike), -0.004740, abs_tol=5e-7)
    assert isclose(d1, -0.2129, abs_tol=5e-5) and isclose(d2, -0.2341, abs_tol=5e-5)
    assert isclose(N(d1), 0.415719, abs_tol=5e-7) and isclose(N(d2), 0.407465, abs_tol=5e-7)
    assert isclose(N(-d1), 0.584281, abs_tol=5e-7) and isclose(N(-d2), 0.592535, abs_tol=5e-7)
    assert isclose(N(d1), 0.4157, abs_tol=5e-5)  # the call's delta, rounded
    call = black_call(forward_clean, strike, vol, expiry, discount)
    put = black_put(forward_clean, strike, vol, expiry, discount)
    assert isclose(call, 0.6166, abs_tol=5e-5)
    assert isclose(put, 1.0803, abs_tol=5e-5)
    # Put-call parity: call - put = DF x (forward clean - strike).
    assert isclose(call - put, discount * (forward_clean - strike))
    assert isclose(call - put, -0.4637, abs_tol=5e-5)
    # More uncertainty, dearer ticket: sigma 6% instead of 3%.
    assert isclose(black_call(forward_clean, strike, 0.06, expiry, discount),
                   1.4341, abs_tol=5e-5)
    # Slip: putting the dirty forward against a clean strike.
    assert isclose(black_call(forward_dirty, strike, vol, expiry, discount),
                   2.1815, abs_tol=5e-5)
    # The other convention: dirty forward against the dirty strike 100 + 2.50.
    assert isclose(black_call(forward_dirty, strike + accrued_at_expiry, vol, expiry,
                              discount), 0.6368, abs_tol=5e-5)

    # Step 3: on the last day only the clean price against the strike matters.
    call_high, put_high = payoff_at_expiry(101.20, strike)
    assert isclose(call_high, 1.20) and put_high == 0
    call_low, put_low = payoff_at_expiry(98.50, strike)
    assert call_low == 0 and isclose(put_low, 1.50)

    # Step 4: delta. Bump today's dirty price and watch the call move.
    def call_for(price):
        f = forward_dirty_price(price, [], r1, expiry) - accrued_at_expiry
        return black_call(f, strike, vol, expiry, discount)
    slope = (call_for(dirty + 0.01) - call_for(dirty - 0.01)) / 0.02
    assert isclose(slope, N(d1), abs_tol=1e-6)
    assert isclose(N(d1) - 1, -0.5843, abs_tol=5e-5)

    # Scene 3: the fan of forward clean prices, +-1 and +-2 standard deviations.
    fan = {k: forward_clean * exp(k * vol * sqrt(expiry) - vol ** 2 * expiry / 2)
           for k in (-2, -1, 1, 2)}
    assert isclose(fan[-1], 97.42, abs_tol=5e-3) and isclose(fan[1], 101.64, abs_tol=5e-3)
    assert isclose(fan[-2], 95.37, abs_tol=5e-3) and isclose(fan[2], 103.82, abs_tol=5e-3)

    # Why section: two equally likely prices around the forward, 1 or 2 apart.
    for gap, average in ((1, 0.2635), (2, 0.7635)):
        outcomes = (forward_clean - gap, forward_clean + gap)
        mean_payoff = sum(payoff_at_expiry(x, strike)[0] for x in outcomes) / 2
        assert isclose(mean_payoff, average, abs_tol=5e-5)

    # Step 6: Garman-Kohlhagen, a 6-month EUR call / USD put struck at 1.10.
    spot, r_usd, r_eur, years, fx_strike, fx_vol = 1.10, 0.04, 0.025, 0.5, 1.10, 0.08
    fx_fwd = fx_forward(spot, r_usd, r_eur, years)
    assert isclose(fx_fwd, 1.10 * exp(0.0075))
    assert isclose(fx_fwd, 1.108281, abs_tol=5e-7)
    df_usd = exp(-r_usd * years)
    assert isclose(df_usd, 0.980199, abs_tol=5e-7)
    assert isclose(exp(-r_eur * years), 0.987578, abs_tol=5e-7)
    assert isclose(fx_vol * sqrt(years), 0.056569, abs_tol=5e-7)
    assert isclose(log(fx_fwd / fx_strike), 0.0075)
    assert isclose(fx_vol ** 2 * years / 2, 0.0016)
    fd1, fd2 = black_d1_d2(fx_fwd, fx_strike, fx_vol, years)
    assert isclose(fd1, 0.1609, abs_tol=5e-5) and isclose(fd2, 0.1043, abs_tol=5e-5)
    assert isclose(N(fd1), 0.563901, abs_tol=5e-7) and isclose(N(fd2), 0.541534, abs_tol=5e-7)
    fx_call = black_call(fx_fwd, fx_strike, fx_vol, years, df_usd)
    fx_put = black_put(fx_fwd, fx_strike, fx_vol, years, df_usd)
    assert isclose(fx_call, 0.028694, abs_tol=5e-7)
    assert isclose(fx_put, 0.020577, abs_tol=5e-7)
    assert isclose(1_000_000 * fx_call, 28_694, abs_tol=0.5)
    assert isclose(1_000_000 * fx_put, 20_577, abs_tol=0.5)
    assert isclose(fx_call - fx_put, df_usd * (fx_fwd - fx_strike))
    print("OK")


if __name__ == "__main__":
    main()

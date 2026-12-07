"""Lab for 13-ewma-volatility-and-currency-triangles: checks every number the chapter quotes.

Monthly factor returns, oldest first. Months 1-5 are made up; month 6 is the
month of chapter 12. The decay factor, volatilities and correlations are
illustrative values, not calibrated ones.

Returns are decimals (1% is 0.01). Run: python3 -I 13-ewma-volatility-and-currency-triangles.py
"""
from math import acos, degrees, isclose, log, sqrt


def ewma_weights(n, decay):
    """Weights for n months, oldest first: the newest month gets the most."""
    raw = [decay ** (n - i) for i in range(1, n + 1)]
    return [r / sum(raw) for r in raw]


def half_life(decay):
    """Months until a month's weight has shrunk to half."""
    return log(0.5) / log(decay)


def ewma_mean_and_volatility(returns, weights):
    """Weighted mean, and the square root of (weighted mean square - mean^2)."""
    mean = sum(w * r for w, r in zip(weights, returns))
    variance = sum(w * r * r for w, r in zip(weights, returns)) - mean ** 2
    return mean, sqrt(variance)


def ewma_correlation(x, y, weights):
    """Weighted covariance of x and y, divided by both volatilities."""
    mean_x, vol_x = ewma_mean_and_volatility(x, weights)
    mean_y, vol_y = ewma_mean_and_volatility(y, weights)
    cross = sum(w * a * b for w, a, b in zip(weights, x, y))
    return (cross - mean_x * mean_y) / (vol_x * vol_y)


def difference_volatility(vol_a, vol_b, rho_ab):
    """Volatility of A - B: the law of cosines."""
    return sqrt(vol_a ** 2 + vol_b ** 2 - 2 * rho_ab * vol_a * vol_b)


def difference_correlation(rho_az, vol_a, rho_bz, vol_b, vol_diff):
    """Correlation of A - B with a third factor z."""
    return (rho_az * vol_a - rho_bz * vol_b) / vol_diff


def triangle_correlation(side_1, side_2, opposite):
    """Correlation of two triangle sides that meet at a corner (law of cosines)."""
    return (side_1 ** 2 + side_2 ** 2 - opposite ** 2) / (2 * side_1 * side_2)


def main():
    # Step 1: fading weights with decay 0.9 over six months.
    weights = ewma_weights(6, 0.9)
    expected = [0.1260, 0.1400, 0.1556, 0.1729, 0.1921, 0.2134]
    assert all(isclose(w, e, abs_tol=5e-5) for w, e in zip(weights, expected))
    assert isclose(sum(0.9 ** k for k in range(6)), 4.68559)
    assert isclose(sum(weights), 1.0) and isclose(1 / 6, 0.1667, abs_tol=5e-5)
    assert isclose(log(0.5), -0.6931, abs_tol=5e-5)
    assert isclose(log(0.9), -0.1054, abs_tol=5e-5)
    assert isclose(half_life(0.9), 6.58, abs_tol=5e-3)
    assert isclose(0.9 ** half_life(0.9), 0.5)
    assert isclose(half_life(0.94), 11.2, abs_tol=5e-2)  # RiskMetrics daily, in days
    assert isclose(0.9 ** 6, 0.53, abs_tol=5e-3)  # a 7th month back would still count
    assert isclose(0.9 ** 60, 0.0018, abs_tol=5e-5)  # what 60 months would leave out

    # Step 2: the 2-year and 5-year zero-bond factors. Month 6 is chapter 12's month.
    month_6_2y = (1.05 / 1.052) ** 2 - 1
    month_6_5y = (1.06 / 1.061) ** 5 - 1
    assert isclose(month_6_2y, -0.0038, abs_tol=5e-5)
    assert isclose(month_6_5y, -0.0047, abs_tol=5e-5)
    r_2y = [0.0060, -0.0040, 0.0050, -0.0060, 0.0070, month_6_2y]
    r_5y = [0.0150, 0.0020, 0.0080, -0.0170, 0.0060, month_6_5y]
    mean_2y, vol_2y = ewma_mean_and_volatility(r_2y, weights)
    mean_5y, vol_5y = ewma_mean_and_volatility(r_5y, weights)
    assert isclose(mean_2y, 0.000471, abs_tol=5e-7)
    assert isclose(mean_5y, 0.000625, abs_tol=5e-7)
    assert isclose(vol_2y, 0.005400, abs_tol=5e-7)
    assert isclose(vol_5y, 0.010004, abs_tol=5e-7)
    # In %^2 (1 %^2 = 0.01 * 0.01 = 1e-4 in decimals): 0.2938 - 0.0022 = 0.2916.
    mean_square_2y = sum(w * r * r for w, r in zip(weights, r_2y))
    assert isclose(mean_square_2y * 1e4, 0.2938, abs_tol=5e-5)
    assert isclose(mean_2y ** 2 * 1e4, 0.0022, abs_tol=5e-5)
    assert isclose(vol_2y ** 2 * 1e4, 0.2916, abs_tol=5e-5)
    assert mean_2y ** 2 / mean_square_2y < 0.01  # the mean barely matters

    # Step 3: correlation and covariance, in %^2: 0.45959 - 0.00294 = 0.45665.
    rho = ewma_correlation(r_2y, r_5y, weights)
    assert isclose(rho, 0.8453, abs_tol=5e-5)
    cross = sum(w * a * b for w, a, b in zip(weights, r_2y, r_5y))
    assert isclose(cross * 1e4, 0.45959, abs_tol=5e-6)
    assert isclose(mean_2y * mean_5y * 1e4, 0.00294, abs_tol=5e-6)
    assert isclose(rho * vol_2y * vol_5y * 1e4, 0.45665, abs_tol=5e-6)

    # Step 4: the market spread = bank 10-year zero minus Town Hall 10-year zero.
    vol_bank, vol_town, rho_bank_town = 0.026, 0.025, 0.98
    assert isclose(2 * 0.98 * 2.6 * 2.5, 12.74)
    vol_gap = difference_volatility(vol_bank, vol_town, rho_bank_town)
    assert isclose(vol_gap ** 2 * 1e4, 0.27)
    assert isclose(vol_gap, 0.005196, abs_tol=5e-7)
    assert isclose(vol_gap / 10, 0.000520, abs_tol=5e-7)  # per year of spread duration
    rho_gap_5y = difference_correlation(0.90, vol_bank, 0.95, vol_town, vol_gap)
    assert isclose(rho_gap_5y, -0.0674, abs_tol=5e-5)
    # A slightly wrong correlation, 0.97 instead of 0.98, moves the answer a lot.
    wrong_gap = difference_volatility(vol_bank, vol_town, 0.97)
    assert isclose(wrong_gap, 0.006325, abs_tol=5e-7)
    assert isclose(wrong_gap / vol_gap - 1, 0.22, abs_tol=5e-3)

    # Step 5: the currency triangle, moving the base from dollars to yen.
    vol_eur_usd, vol_jpy_usd, rho_at_dollar = 0.024, 0.028, 0.5
    vol_eur_jpy = difference_volatility(vol_eur_usd, vol_jpy_usd, rho_at_dollar)
    assert isclose(vol_eur_jpy ** 2 * 1e4, 6.88)
    assert isclose(vol_eur_jpy, 0.026230, abs_tol=5e-7)
    # Seen from yen, dollars are USD/JPY, the triangle's third side (2.8%).
    rho_at_yen = triangle_correlation(vol_eur_jpy, vol_jpy_usd, vol_eur_usd)
    rho_at_euro = triangle_correlation(vol_eur_usd, vol_eur_jpy, vol_jpy_usd)
    assert isclose(6.88 + 7.84 - 5.76, 8.96)
    assert isclose(2 * vol_eur_jpy * vol_jpy_usd * 1e4, 14.69, abs_tol=5e-3)
    assert isclose(rho_at_yen, 0.6100, abs_tol=5e-5)
    assert isclose(rho_at_euro, 0.3812, abs_tol=5e-5)
    angles = [degrees(acos(c)) for c in (rho_at_dollar, rho_at_yen, rho_at_euro)]
    assert [round(a, 1) for a in angles] == [60.0, 52.4, 67.6]
    assert isclose(sum(angles), 180.0)
    # A non-currency factor z: the 5-year zero.
    rho_eur_jpy_5y = difference_correlation(0.15, vol_eur_usd, 0.30, vol_jpy_usd,
                                            vol_eur_jpy)
    assert isclose(rho_eur_jpy_5y, -0.1830, abs_tol=5e-5)

    # Step 6: turn EUR/USD upside down: same size, correlations flip sign.
    assert isclose(1 / 1.10, 0.9091, abs_tol=5e-5) and isclose(1 / 1.12, 0.8929, abs_tol=5e-5)
    month_6_eur_usd = log(1.12 / 1.10)
    assert isclose(month_6_eur_usd, 0.0180, abs_tol=5e-5)
    assert isclose(log((1 / 1.12) / (1 / 1.10)), -month_6_eur_usd)
    # Simple returns do not mirror exactly: +1.82% one way, -1.79% the other.
    assert isclose(1.12 / 1.10 - 1, 0.0182, abs_tol=5e-5)
    assert isclose(1.10 / 1.12 - 1, -0.0179, abs_tol=5e-5)

    # Why: the monthly update keeps 90% of the old variance and adds 10% of the new.
    updated = 0.9 * 0.2916 + 0.1 * 1.0 ** 2  # in %^2, next month's return 1%
    assert isclose(updated, 0.3624, abs_tol=5e-5) and isclose(sqrt(updated), 0.602, abs_tol=5e-4)
    print("OK")


if __name__ == "__main__":
    main()

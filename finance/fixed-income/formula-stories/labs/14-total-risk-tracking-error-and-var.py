"""Lab for 14-total-risk-tracking-error-and-var: checks every number the chapter quotes.

Factors, in this order: 2-year zero, 5-year zero, market spread, EUR/USD.
Volatilities and correlations are rounded from chapter 13 or made up; the
specific risks are made up. All of them are illustrative, not calibrated.

Returns are decimals (1% is 0.01). Run: python3 -I 14-total-risk-tracking-error-and-var.py
"""
from math import isclose, sqrt
from statistics import NormalDist


def split_exposure(exposure, years, lower, upper):
    """Share an exposure between the two covariance grid points around it."""
    to_lower = exposure * (upper - years) / (upper - lower)
    to_upper = exposure * (years - lower) / (upper - lower)
    return to_lower, to_upper


def covariance(vols, correlations):
    """C[j][k] = correlation[j][k] * vol[j] * vol[k]."""
    return [[rho * vj * vk for rho, vk in zip(row, vols)]
            for row, vj in zip(correlations, vols)]


def fund_exposures(weights, exposures):
    """x = w E: each factor's exposure, added up over the holdings."""
    return [sum(w * row[k] for w, row in zip(weights, exposures))
            for k in range(len(exposures[0]))]


def quadratic_form(x, matrix):
    """x M x^T: a vector times a matrix times the same vector."""
    return sum(x[j] * matrix[j][k] * x[k]
               for j in range(len(x)) for k in range(len(x)))


def total_risk(weights, exposures, monthly_cov, annual_specific):
    """sqrt(12 * w E C E^T w^T + w S w^T): one year's volatility."""
    factor_variance = 12 * quadratic_form(fund_exposures(weights, exposures), monthly_cov)
    return sqrt(factor_variance + quadratic_form(weights, annual_specific))


def value_at_risk(annual_risk, confidence, fund_value):
    """One-month loss not exceeded with probability `confidence` (normal returns)."""
    z = NormalDist().inv_cdf(confidence)
    return z * annual_risk / sqrt(12) * fund_value


def main():
    pct2 = 1e4  # decimal variance -> "percent squared" (%^2), as the chapter quotes it

    # Step 1: a Town Hall 3-year zero is one 3-year zero; the grid has only 2Y and 5Y.
    to_2y, to_5y = split_exposure(1.0, 3, 2, 5)
    assert isclose(to_2y, 2 / 3) and isclose(to_5y, 1 / 3)
    assert isclose(to_2y + to_5y, 1.0) and isclose(2 * to_2y + 5 * to_5y, 3.0)

    # Holdings: Sunny Bakery bond, Town Hall 3-year zero, euro bill.
    exposures = [[0.75, 0.60, 6.75, 0.0],
                 [to_2y, to_5y, 0.0, 0.0],
                 [0.0, 0.0, 0.0, 1.0]]
    fund = [0.8, 0.0, 0.2]
    benchmark = [0.3, 0.7, 0.0]
    active = [f - b for f, b in zip(fund, benchmark)]
    assert all(isclose(a, b) for a, b in zip(active, [0.5, -0.7, 0.2]))

    # Step 2: fund exposures x = w E.
    x = fund_exposures(fund, exposures)
    assert all(isclose(a, b) for a, b in zip(x, [0.60, 0.48, 5.40, 0.20]))
    x_bench = fund_exposures(benchmark, exposures)
    assert all(isclose(a, b, abs_tol=5e-5)
               for a, b in zip(x_bench, [0.6917, 0.4133, 2.025, 0.0]))
    assert isclose(2 * x[0] + 5 * x[1], 3.60)  # rate duration of the fund
    assert isclose(2 * x_bench[0] + 5 * x_bench[1], 3.45)  # and of the benchmark

    # Step 3: monthly factor covariance, built from vols and correlations.
    vols = [0.0054, 0.0100, 0.00052, 0.024]
    correlations = [[1.00, 0.85, -0.05, 0.10],
                    [0.85, 1.00, -0.07, 0.15],
                    [-0.05, -0.07, 1.00, -0.10],
                    [0.10, 0.15, -0.10, 1.00]]
    monthly_cov = covariance(vols, correlations)
    first_row = [c * pct2 for c in monthly_cov[0]]
    assert all(isclose(c, e, abs_tol=5e-5)
               for c, e in zip(first_row, [0.2916, 0.459, -0.0014, 0.1296]))
    x_c = [sum(x[j] * monthly_cov[j][k] for j in range(4)) for k in range(4)]
    assert all(isclose(v * pct2, e, abs_tol=5e-5)
               for v, e in zip(x_c, [0.4136, 0.8077, 0.0095, 1.3352]))
    pieces = [xk * ck * pct2 for xk, ck in zip(x, x_c)]
    assert all(isclose(p, e, abs_tol=5e-5)
               for p, e in zip(pieces, [0.2482, 0.3877, 0.0514, 0.2670]))
    monthly_var = quadratic_form(x, monthly_cov)
    assert isclose(monthly_var * pct2, sum(pieces))
    assert isclose(monthly_var * pct2, 0.9543, abs_tol=5e-5)
    shares = [round(100 * p / (monthly_var * pct2)) for p in pieces]
    assert shares == [26, 41, 5, 28]
    assert isclose(sqrt(monthly_var), 0.00977, abs_tol=5e-6)
    assert isclose(12 * monthly_var * pct2, 11.452, abs_tol=5e-4)
    assert isclose(sqrt(12 * monthly_var), 0.03384, abs_tol=5e-6)

    # Step 4: add specific risk (annual vols: Bakery 2.5%, Town Hall zero 0.4%).
    specific = [[0.025 ** 2, 0, 0], [0, 0.004 ** 2, 0], [0, 0, 0]]
    assert isclose(quadratic_form(fund, specific) * pct2, 4.00)
    fund_risk = total_risk(fund, exposures, monthly_cov, specific)
    assert isclose(fund_risk ** 2 * pct2, 15.452, abs_tol=5e-4)
    assert isclose(fund_risk, 0.03931, abs_tol=5e-6)
    assert isclose(NormalDist().cdf(-1), 0.1587, abs_tol=5e-5)  # about 1 year in 6
    # The slip: scaling the yearly specific risk by 12 as well.
    assert isclose(sqrt(12 * monthly_var * pct2 + 12 * 4.00), 7.71, abs_tol=5e-3)

    # Step 5: tracking error uses the active weights a = fund - benchmark.
    x_active = fund_exposures(active, exposures)
    expected = [-0.0917, 0.0667, 3.375, 0.20]
    assert all(isclose(a, b, abs_tol=5e-5) for a, b in zip(x_active, expected))
    assert isclose(quadratic_form(x_active, monthly_cov) * pct2, 0.2497, abs_tol=5e-5)
    assert isclose(12 * quadratic_form(x_active, monthly_cov) * pct2, 2.9966, abs_tol=5e-5)
    assert isclose(0.5 ** 2 * 2.5 ** 2, 1.5625) and isclose(0.7 ** 2 * 0.4 ** 2, 0.0784)
    assert isclose(quadratic_form(active, specific) * pct2, 1.6409)
    tracking_error = total_risk(active, exposures, monthly_cov, specific)
    assert isclose(tracking_error ** 2 * pct2, 4.6375, abs_tol=5e-5)
    assert isclose(tracking_error, 0.02153, abs_tol=5e-6)
    benchmark_risk = total_risk(benchmark, exposures, monthly_cov, specific)
    assert isclose(benchmark_risk, 0.02744, abs_tol=5e-6)
    assert isclose(fund_risk - benchmark_risk, 0.0119, abs_tol=5e-5)  # not the TE

    # Step 6: one-month VaR for a $10,000,000 fund.
    assert isclose(fund_risk / sqrt(12), 0.011347, abs_tol=5e-7)
    assert round(fund_risk / sqrt(12) * 10_000_000) == 113474
    assert isclose(NormalDist().inv_cdf(0.95), 1.6449, abs_tol=5e-5)
    assert isclose(NormalDist().inv_cdf(0.99), 2.3263, abs_tol=5e-5)
    assert isclose(value_at_risk(fund_risk, 0.95, 1), 0.018665, abs_tol=5e-7)
    assert isclose(value_at_risk(fund_risk, 0.99, 1), 0.026398, abs_tol=5e-7)
    assert round(value_at_risk(fund_risk, 0.95, 10_000_000)) == 186649
    assert round(value_at_risk(fund_risk, 0.99, 10_000_000)) == 263981
    assert isclose(0.008764 / (fund_risk / sqrt(12)), 0.77, abs_tol=5e-3)  # chapter 12

    # Why: two pieces of 0.324% and 0.48% a month combine by their correlation.
    assert isclose(0.60 * 0.54, 0.324) and isclose(0.48 * 1.00, 0.48)
    def combined(rho):
        return sqrt(0.324 ** 2 + 0.48 ** 2 + 2 * rho * 0.324 * 0.48)
    assert isclose(combined(1.0), 0.804)
    assert isclose(combined(0.85), 0.774, abs_tol=5e-4)
    assert isclose(combined(0.0), 0.579, abs_tol=5e-4)
    print("OK")


if __name__ == "__main__":
    main()

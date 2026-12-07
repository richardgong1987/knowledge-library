"""Lab for 06-key-rate-tents: checks every number the chapter quotes.

Rates are decimals (1bp is 0.0001). Run: python3 -I 06-key-rate-tents.py
"""
from math import exp, isclose, log

GRID = [1, 2, 3, 5, 10]                      # key-rate grid points, in years
QUOTES = [0.04, 0.05, 0.055, 0.06, 0.065]    # Town Hall curve, annual quotes
ZEROS = [log(1 + q) for q in QUOTES]         # continuous zero rates


def tent(grid, k, t):
    """Height of tent k at time t: 1 at grid[k], 0 at its neighbours."""
    g = grid[k]
    if t <= g:
        if k == 0:
            return 1.0                       # first tent stays up to the left
        left = grid[k - 1]
        return max(0.0, (t - left) / (g - left))
    if k == len(grid) - 1:
        return 1.0                           # last tent stays up to the right
    right = grid[k + 1]
    return max(0.0, (right - t) / (right - g))


def zero_rate(t):
    """Town Hall zero rate at time t: linear between grid points, flat outside."""
    return sum(z * tent(GRID, k, t) for k, z in enumerate(ZEROS))


def price(cashflows, times, bump=lambda t: 0.0):
    """Sum of cash flows discounted at the (bumped) continuous zero curve."""
    return sum(cf * exp(-(zero_rate(t) + bump(t)) * t)
               for cf, t in zip(cashflows, times))


def bump_duration(cashflows, times, shape, h=0.0001):
    """(P(curve - h*shape) - P(curve + h*shape)) / (2 h P0)."""
    down = price(cashflows, times, lambda t: -h * shape(t))
    up = price(cashflows, times, lambda t: h * shape(t))
    return (down - up) / (2 * h * price(cashflows, times))


def key_rate_durations(cashflows, times):
    """One duration per grid point, each from lifting only that tent."""
    return [bump_duration(cashflows, times, lambda t, k=k: tent(GRID, k, t))
            for k in range(len(GRID))]


def regrid(fine_grid, krds, coarse_grid):
    """Give each fine point's KRD to its coarse neighbours by closeness."""
    coarse = [0.0] * len(coarse_grid)
    for g, krd in zip(fine_grid, krds):
        for j in range(len(coarse_grid)):
            coarse[j] += krd * tent(coarse_grid, j, g)
    return coarse


def bucket(grid, krds, first, last):
    """Sum of the KRDs whose grid point lies between first and last years."""
    return sum(krd for g, krd in zip(grid, krds) if first <= g <= last)


def close_all(values, expected, tol=5e-7):
    return all(isclose(v, e, abs_tol=tol) for v, e in zip(values, expected))


def main():
    # The curve: grid points are exact; year 4 sits halfway between 3Y and 5Y.
    assert close_all(ZEROS, [0.039221, 0.048790, 0.053541, 0.058269, 0.062975])
    assert isclose(zero_rate(4), 0.055905, abs_tol=5e-7)
    assert zero_rate(0.5) == ZEROS[0] and zero_rate(20) == ZEROS[-1]

    # Tent heights (Scene 1): the 5Y tent at years 3, 4, 5, 7.5 and 10.
    assert [tent(GRID, 3, t) for t in (3, 4, 5, 7.5, 10)] == [0, 0.5, 1, 0.5, 0]
    assert tent(GRID, 0, 0.25) == 1 and tent(GRID, 4, 30) == 1

    # The tents add up to a flat roof (Scene 2).
    for t in (0.25, 1, 1.5, 2.7, 4, 6.2, 10, 30):
        assert isclose(sum(tent(GRID, k, t) for k in range(5)), 1.0)

    # The 2-year Town Hall bond: risk only at the 1Y and 2Y poles.
    two_cf, two_t = [5, 105], [1, 2]
    assert isclose(price(two_cf, two_t), 100.0458, abs_tol=5e-5)
    krd2 = key_rate_durations(two_cf, two_t)
    assert close_all(krd2, [0.048055, 1.903890, 0, 0, 0])
    assert isclose(sum(krd2), 1.951945, abs_tol=5e-7)

    # The 5-year 5% Town Hall bond: price and each cash flow's t x PV / P.
    five_cf, five_t = [5, 5, 5, 5, 105], [1, 2, 3, 4, 5]
    p5 = price(five_cf, five_t)
    assert isclose(p5, 96.0611, abs_tol=5e-5)
    dfs = [exp(-zero_rate(t) * t) for t in five_t]
    assert close_all(dfs, [0.961538, 0.907029, 0.851614, 0.799619, 0.747258])
    pvs = [cf * df for cf, df in zip(five_cf, dfs)]
    assert close_all(pvs, [4.807692, 4.535147, 4.258068, 3.998097, 78.462108])
    pieces = [t * pv / p5 for t, pv in zip(five_t, pvs)]
    assert close_all(pieces, [0.050048, 0.094422, 0.132980, 0.166481, 4.083968])
    assert isclose(pieces[3] / 2, 0.083241, abs_tol=5e-7)

    # Key-rate durations; the year-4 piece is split half and half (3Y and 5Y).
    krd5 = key_rate_durations(five_cf, five_t)
    assert close_all(krd5, [0.050048, 0.094422, 0.216221, 4.167209, 0.0])
    assert isclose(krd5[2], pieces[2] + pieces[3] / 2, abs_tol=1e-8)

    # Sum of the tents' durations equals the parallel-shift duration.
    duration = bump_duration(five_cf, five_t, lambda t: 1.0)
    assert isclose(sum(krd5), 4.527900, abs_tol=5e-7)
    assert isclose(duration, 4.527900, abs_tol=5e-7)
    assert abs(sum(krd5) - duration) < 1e-8

    # Price lost per 100 face if one pole rises 1bp: KRD x P x 0.0001.
    loss = [k * p5 * 0.0001 for k in krd5]
    assert close_all(loss, [0.000481, 0.000907, 0.002077, 0.040031, 0.0])
    assert isclose(sum(loss), 0.043496, abs_tol=5e-7)

    # Re-gridding onto 1Y, 5Y, 10Y: 2Y gives 3/4 and 1/4; 3Y gives 2/4 and 2/4.
    coarse_grid = [1, 5, 10]
    assert [tent(coarse_grid, j, 2) for j in range(3)] == [0.75, 0.25, 0]
    assert [tent(coarse_grid, j, 3) for j in range(3)] == [0.5, 0.5, 0]
    assert [tent(coarse_grid, j, 20) for j in range(3)] == [0, 0, 1]
    coarse = regrid(GRID, krd5, coarse_grid)
    moved = [0.75 * krd5[1], 0.25 * krd5[1], 0.5 * krd5[2]]
    assert close_all(moved, [0.070817, 0.023606, 0.108110])
    assert close_all(coarse, [0.228975, 4.298925, 0.0])
    assert isclose(sum(coarse), sum(krd5))

    # Same answer as lifting the coarse tents directly.
    direct = [bump_duration(five_cf, five_t, lambda t, j=j: tent(coarse_grid, j, t))
              for j in range(3)]
    assert close_all(direct, coarse, tol=1e-8)

    # Buckets: short 1Y-2Y, medium 3Y-5Y, long 10Y and beyond.
    buckets = [bucket(GRID, krd5, 1, 2), bucket(GRID, krd5, 3, 5),
               bucket(GRID, krd5, 10, 50)]
    assert close_all(buckets, [0.144470, 4.383430, 0.0])
    print("OK")


if __name__ == "__main__":
    main()

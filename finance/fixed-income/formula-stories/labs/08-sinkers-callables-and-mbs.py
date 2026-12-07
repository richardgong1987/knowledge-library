"""Lab for 08-sinkers-callables-and-mbs: checks every number the chapter quotes.

Rates are decimals (6% is 0.06). Every example pays once a year, so times are
1, 2, 3, ... years from today. A schedule is the list of face still owed today
and after each payment date: [V_0, V_1, ..., V_m].
Run: python3 -I 08-sinkers-callables-and-mbs.py
"""
from math import isclose


def redemptions(owed):
    """Face repaid on each date: what was owed before it minus what is owed after."""
    return [before - after for before, after in zip(owed, owed[1:])]


def coupons(owed, coupon_rate):
    """Each coupon is paid on the face owed just before that date."""
    return [coupon_rate * before for before in owed[:-1]]


def cash_flows(owed, coupon_rate):
    """CF_i = coupon_i + redemption_i."""
    return [c + r for c, r in zip(coupons(owed, coupon_rate), redemptions(owed))]


def bullet(face, years):
    """Nothing is repaid until the last date, which repays everything."""
    return [face] * years + [0.0]


def sinking_fund(face, years, sinks):
    """The last `sinks` dates each repay face/sinks; the factor steps down to 0."""
    return [face * min(1.0, (years - i) / sinks) for i in range(years + 1)]


def mortgage_pool(original_face, known_factor, cpr, years_left):
    """Start from the last reported factor, shrink by (1 - CPR) a year,
    and repay whatever is left on the final date."""
    owed_now = original_face * known_factor
    return [owed_now * (1 - cpr) ** k for k in range(years_left)] + [0.0]


def with_clean_up_call(owed, original_face, threshold=0.10):
    """Once the pool factor would fall to the threshold or below, repay the rest at once."""
    for i, face in enumerate(owed):
        if face <= threshold * original_face:
            return owed[:i] + [0.0] * (len(owed) - i)
    return owed


def callable_to_first_call(face, coupon_rate, call_year, call_price):
    """Cash flows if the issuer calls on the first call date: coupons, then the call price."""
    flows = [coupon_rate * face] * call_year
    flows[-1] += call_price
    return flows


def weighted_average_life(owed):
    """Years each coin of face waits to come back, averaged by size (times 1, 2, ...)."""
    repaid = redemptions(owed)
    return sum(r * t for t, r in enumerate(repaid, start=1)) / owed[0]


def present_value(flows, annual_rates):
    """Discount the flow at year t with the t-year annually compounded rate."""
    return sum(cf / (1 + rate) ** t
               for t, (cf, rate) in enumerate(zip(flows, annual_rates), start=1))


def bisect(gap, low, high, steps=60):
    """Halve [low, high] while keeping the sign change of `gap` inside it."""
    for _ in range(steps):
        middle = (low + high) / 2
        if (gap(low) > 0) == (gap(middle) > 0):
            low = middle
        else:
            high = middle
    return (low + high) / 2


def cpr_for_wal(target_wal, years):
    """The CPR whose pool has the quoted WAL. WAL falls as CPR rises, so bisect."""
    def gap(cpr):
        return weighted_average_life(mortgage_pool(100, 1.0, cpr, years)) - target_wal
    return bisect(gap, 0.0, 1.0)


def close_list(got, want, tol):
    """True when two lists agree number by number."""
    return len(got) == len(want) and all(isclose(g, w, abs_tol=tol) for g, w in zip(got, want))


def main():
    rate = 0.06

    # Scene 1: four 5-year shapes, each paying 6% on the face still owed.
    plain = bullet(100, 5)
    assert close_list(cash_flows(plain, rate), [6, 6, 6, 6, 106], 1e-12)
    assert weighted_average_life(plain) == 5.0

    sinker = sinking_fund(100, 5, 2)
    assert close_list(sinker, [100, 100, 100, 100, 50, 0], 1e-12)
    assert close_list(redemptions(sinker), [0, 0, 0, 50, 50], 1e-12)
    assert close_list(coupons(sinker, rate), [6, 6, 6, 6, 3], 1e-12)
    assert close_list(cash_flows(sinker, rate), [6, 6, 6, 56, 53], 1e-12)
    assert isclose(weighted_average_life(sinker), 4.5)

    called = callable_to_first_call(100, rate, 3, 101)
    assert close_list(called, [6, 6, 107], 1e-12)
    assert weighted_average_life(bullet(100, 3)) == 3.0

    pool = mortgage_pool(100, 1.0, 0.20, 5)
    assert close_list(pool, [100, 80, 64, 51.2, 40.96, 0], 1e-9)
    assert close_list(redemptions(pool), [20, 16, 12.8, 10.24, 40.96], 1e-9)
    assert close_list(coupons(pool, rate), [6, 4.8, 3.84, 3.072, 2.4576], 1e-9)
    assert close_list(cash_flows(pool, rate), [26, 20.8, 16.64, 13.312, 43.4176], 1e-9)

    # Scene 2: the pool's WAL is the balance point of its repayments.
    assert isclose(weighted_average_life(pool), 3.3616, abs_tol=1e-12)
    assert isclose(1 + 0.8 + 0.8**2 + 0.8**3 + 0.8**4, 3.3616)   # area under the staircase

    # A year later the report says factor 0.78, not the 0.80 the model guessed:
    # restart from the real factor.
    restarted = mortgage_pool(100, 0.78, 0.20, 4)
    assert close_list(restarted[:2], [78, 62.4], 1e-9)

    # Callable: price to first call on the Town Hall curve (1y 4%, 2y 5%, 3y 5.5%).
    assert isclose(6 / 1.04, 5.7692, abs_tol=5e-5)
    assert isclose(6 / 1.05**2, 5.4422, abs_tol=5e-5)
    assert isclose(107 / 1.055**3, 91.1227, abs_tol=5e-5)
    assert isclose(present_value(called, [0.04, 0.05, 0.055]), 102.3341, abs_tol=5e-5)

    # Does calling pay in year 3? Compare the 2 remaining years with the call price 101.
    rest = [6, 106]
    assert isclose(106 / 1.04**2, 98.0030, abs_tol=5e-5)
    assert isclose(present_value(rest, [0.04, 0.04]), 103.7722, abs_tol=5e-5)   # call
    assert isclose(present_value(rest, [0.04, 0.04]) - 101, 2.77, abs_tol=5e-3)
    assert isclose(6 / 1.08, 5.5556, abs_tol=5e-5)
    assert isclose(106 / 1.08**2, 90.8779, abs_tol=5e-5)
    assert isclose(present_value(rest, [0.08, 0.08]), 96.4335, abs_tol=5e-5)    # keep
    break_even = bisect(lambda y: present_value(rest, [y, y]) - 101, 0.0, 0.20)
    assert isclose(break_even, 0.05459, abs_tol=5e-6)

    # CPR is a yearly rate; the monthly rate (SMM) that matches it is not CPR / 12.
    assert isclose(1 - 0.8 ** (1 / 12), 0.01842, abs_tol=5e-6)
    assert isclose(0.20 / 12, 0.01667, abs_tol=5e-6)

    # Scene 3: bisection for the CPR that gives WAL = 3.0.
    tries = {0.50: 1.9375, 0.25: 3.0508, 0.375: 2.4124, 0.3125: 2.7085,
             0.28125: 2.8735, 0.265625: 2.9606}
    for cpr, wal in tries.items():
        assert isclose(weighted_average_life(mortgage_pool(100, 1.0, cpr, 5)), wal, abs_tol=5e-5)
    assert weighted_average_life(mortgage_pool(100, 1.0, 0.0, 5)) == 5.0
    assert weighted_average_life(mortgage_pool(100, 1.0, 1.0, 5)) == 1.0
    cpr = cpr_for_wal(3.0, 5)
    assert isclose(cpr, 0.2587, abs_tol=5e-5)
    assert 2.0 ** -60 < 1e-18                     # 60 halvings of a range of width 1
    assert isclose(weighted_average_life(mortgage_pool(100, 1.0, cpr, 5)), 3.0)

    # Clean-up call with a fast CPR of 50%: the factor would hit 6.25% in year 4.
    fast = mortgage_pool(100, 1.0, 0.50, 5)
    assert close_list(fast, [100, 50, 25, 12.5, 6.25, 0], 1e-12)
    cleaned = with_clean_up_call(fast, 100)
    assert close_list(cleaned, [100, 50, 25, 12.5, 0, 0], 1e-12)
    assert close_list(redemptions(cleaned), [50, 25, 12.5, 12.5, 0], 1e-12)
    assert isclose(weighted_average_life(fast), 1.9375)
    assert isclose(weighted_average_life(cleaned), 1.875)
    print("OK")


if __name__ == "__main__":
    main()

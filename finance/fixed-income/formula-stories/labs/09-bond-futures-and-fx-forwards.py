"""Lab for 09-bond-futures-and-fx-forwards: checks every number the chapter quotes.

Rates are decimals (4% is 0.04). Bank and currency rates are continuous.
Bond prices are per 100 face; FX rates are dollars (USD) per 1 euro (EUR).
Run: python3 -I 09-bond-futures-and-fx-forwards.py
"""
from math import exp, isclose, log


def price_at_yield(flows, times, annual_yield):
    """Dirty price: every flow discounted at one annually compounded yield."""
    return sum(cf / (1 + annual_yield) ** t for cf, t in zip(flows, times))


def carry(dirty_price, coupon, bank_rate, years):
    """Coupon earned while holding the bond minus interest on the money borrowed to buy it."""
    income = coupon * years
    financing = dirty_price * (exp(bank_rate * years) - 1)
    return income - financing


def futures_price(dirty_price, accrued_now, carry_to_delivery, conversion_factor):
    """Cash-and-carry price of a future with one deliverable bond and no delivery options."""
    return (dirty_price - accrued_now - carry_to_delivery) / conversion_factor


def invoice(futures, conversion_factor, accrued_at_delivery):
    """What the futures buyer pays on delivery day for the bond."""
    return futures * conversion_factor + accrued_at_delivery


def fx_forward(spot, usd_rate, eur_rate, years):
    """Covered interest parity: dollars per euro agreed today for delivery after `years`."""
    return spot * exp((usd_rate - eur_rate) * years)


def locked_result(euros, strike, close_rate):
    """Dollars made, paid on delivery day, when a forward on `euros` is closed at close_rate.

    `euros` is positive for a forward that buys euros, negative for one that sells them.
    """
    return euros * (close_rate - strike)


def forward_value(euros, strike, forward_now, usd_rate, years_left):
    """Today's dollar value of an open forward: its result at today's forward, discounted."""
    return locked_result(euros, strike, forward_now) * exp(-usd_rate * years_left)


def close_in_order(open_sales, euros_to_buy, close_rate):
    """Buy back euros, closing earlier sales in the order given (oldest first = FIFO).

    Each sale is (euros sold, rate). Returns the locked result and the sales still open.
    """
    locked, still_open = 0.0, []
    for euros, rate in open_sales:
        closed = min(euros_to_buy, euros)
        locked += locked_result(-closed, rate, close_rate)
        euros_to_buy -= closed
        if euros > closed:
            still_open.append((euros - closed, rate))
    return locked, still_open


def main():
    # Scene 1: a 3-month future on a Town Hall 5% bond with 6.6 years left.
    # Last coupon 0.4 years ago; coupons at 0.6, 1.6, ..., 6.6 years.
    times = [0.6 + k for k in range(7)]
    flows = [5] * 6 + [105]
    dirty = price_at_yield(flows, times, 0.06)
    accrued_now = 5 * 0.4
    assert isclose(dirty, 96.6441, abs_tol=5e-5)
    assert isclose(dirty - accrued_now, 94.6441, abs_tol=5e-5)

    bank_rate = log(1.043)              # River Bank 1-year 4.3%, held flat below a year
    to_delivery = 0.25
    assert isclose(bank_rate, 0.042101, abs_tol=5e-7)
    assert isclose(5 * to_delivery, 1.25)
    assert isclose(bank_rate * to_delivery, 0.010525, abs_tol=5e-7)
    assert isclose(exp(bank_rate * to_delivery) - 1, 0.010581, abs_tol=5e-7)
    assert isclose(dirty * (exp(bank_rate * to_delivery) - 1), 1.0226, abs_tol=5e-5)
    assert isclose(5 / dirty, 0.0517, abs_tol=5e-5)          # coupon income per coin paid
    assert isclose((dirty - accrued_now) * (exp(bank_rate * to_delivery) - 1),
                   1.0014, abs_tol=5e-5)                     # wrongly financing the clean price
    carried = carry(dirty, 5, bank_rate, to_delivery)
    assert isclose(carried, 0.2274, abs_tol=5e-5)

    conversion_factor = 0.95
    futures = futures_price(dirty, accrued_now, carried, conversion_factor)
    assert isclose(futures * conversion_factor, 94.4167, abs_tol=5e-5)
    assert isclose(futures, 99.3860, abs_tol=5e-5)

    # On delivery day the buyer's invoice repays exactly the loan plus its interest.
    accrued_then = accrued_now + 5 * to_delivery
    paid = invoice(futures, conversion_factor, accrued_then)
    assert isclose(accrued_then, 3.25)
    assert isclose(paid, 97.6667, abs_tol=5e-5)
    assert isclose(paid, dirty * exp(bank_rate * to_delivery))

    # Yield of the futures position: the bond's yield minus Town Hall's rate to delivery.
    assert isclose(0.06 - 0.04, 0.02)

    # Scene 2: the currency booth. S = 1.10 USD per EUR, 6 months.
    forward = fx_forward(1.10, 0.04, 0.025, 0.5)
    assert isclose(forward, 1.108281, abs_tol=5e-7)
    assert isclose(1.10 * exp(-0.025 * 0.5) / exp(-0.04 * 0.5), forward)
    assert isclose(exp(-0.025 * 0.5), 0.987578, abs_tol=5e-7)
    assert isclose(exp(-0.04 * 0.5), 0.980199, abs_tol=5e-7)
    assert isclose(fx_forward(1.10, 0.025, 0.04, 0.5), 1.091781, abs_tol=5e-7)  # rates swapped
    usd_road = 10_000 * 1.10 * exp(0.04 * 0.5)
    eur_road = 10_000 * exp(0.025 * 0.5)
    assert isclose(eur_road, 10_125.78, abs_tol=5e-3)
    assert isclose(usd_road, 11_222.21, abs_tol=5e-3)
    assert isclose(eur_road * forward, usd_road)
    assert isclose(forward / 1.10 - 1, 0.0075, abs_tol=5e-5)   # a later euro costs ~0.75% more

    # Mia sold 10,000 euros at that forward. Three months on, the forward is 1.12.
    assert isclose(1.12 - forward, 0.011719, abs_tol=5e-7)
    assert isclose(exp(-0.04 * 0.25), 0.990050, abs_tol=5e-7)
    assert isclose(locked_result(-10_000, forward, 1.12), -117.19, abs_tol=5e-3)
    assert isclose(forward_value(-10_000, forward, 1.12, 0.04, 0.25), -116.02, abs_tol=5e-3)

    # Scene 3: two open sales for the same date; Mia buys back 10,000 euros at 1.12.
    sales = [(10_000, forward), (10_000, 1.115)]
    fifo, fifo_left = close_in_order(sales, 10_000, 1.12)
    lifo, lifo_left = close_in_order(sales[::-1], 10_000, 1.12)
    fifo_open = sum(locked_result(-euros, rate, 1.12) for euros, rate in fifo_left)
    lifo_open = sum(locked_result(-euros, rate, 1.12) for euros, rate in lifo_left)
    assert isclose(fifo, -117.19, abs_tol=5e-3) and isclose(fifo_open, -50.00, abs_tol=5e-3)
    assert isclose(lifo, -50.00, abs_tol=5e-3) and isclose(lifo_open, -117.19, abs_tol=5e-3)
    assert isclose(fifo + fifo_open, lifo + lifo_open)
    assert isclose(fifo + fifo_open, -167.19, abs_tol=5e-3)

    # The delivery-day cash is the same under either rule.
    assert isclose(10_000 * forward, 11_082.81, abs_tol=5e-3)
    dollars_in = 10_000 * forward + 10_000 * 1.115 - 10_000 * 1.12
    assert isclose(dollars_in, 11_032.81, abs_tol=5e-3)
    print("OK")


if __name__ == "__main__":
    main()

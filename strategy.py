"""Pure sizing rules for the steady-harbor equities book.

No network, no clock, no secrets: every function takes plain numbers
and returns plain numbers, so the offline tests can pin the behaviour
that the live runner later executes against predicted.gg paper fills.
"""

TARGET_WEIGHTS = {"SPY": 0.16, "AAPL": 0.07, "NVDA": 0.07}
GROSS_CAP = 0.30
MIN_ORDER_USD = 250.0
TRIM_DROP = 0.025
WEEK_STOP = -0.02


def staged_fraction(session_index, week_return):
    """How much of the target book may be on by this session.

    Session 0 builds half, session 1 completes the book, later
    sessions only maintain it. A week already down past the stop
    freezes new buying entirely: adding beta into a falling week
    is how a gamma-10 score gets buried.
    """
    if week_return <= WEEK_STOP:
        return 0.0
    if session_index <= 0:
        return 0.5
    return 1.0


def desired_notional(symbol, equity, session_index, week_return):
    weight = TARGET_WEIGHTS.get(symbol, 0.0)
    return equity * weight * staged_fraction(session_index, week_return)


def plan_orders(equity, positions, prices, session_index, week_return,
                final_session=False):
    """Return a list of (symbol, side, notional_usd) intentions.

    positions maps symbol -> (qty, avg_entry_price). prices maps
    symbol -> reference price; a missing price skips that symbol
    rather than guessing. In the final session every position is
    sold down to cash in one intention per name; the runner slices
    large exits itself.
    """
    orders = []
    if equity <= 0:
        return orders
    gross = sum(qty * prices[s] for s, (qty, _) in positions.items()
                if s in prices and qty > 0)
    for symbol in sorted(TARGET_WEIGHTS):
        qty, avg_entry = positions.get(symbol, (0.0, 0.0))
        price = prices.get(symbol)
        if price is None or price <= 0:
            continue
        held = qty * price
        if final_session:
            if held >= MIN_ORDER_USD:
                orders.append((symbol, "sell", held))
            continue
        if qty > 0 and avg_entry > 0 and price <= avg_entry * (1 - TRIM_DROP):
            orders.append((symbol, "sell", held / 2))
            continue
        want = desired_notional(symbol, equity, session_index, week_return)
        gap = want - held
        if gap >= MIN_ORDER_USD:
            room = equity * GROSS_CAP - gross
            size = min(gap, room)
            if size >= MIN_ORDER_USD:
                orders.append((symbol, "buy", size))
                gross += size
        elif gap <= -MIN_ORDER_USD and held > 0:
            orders.append((symbol, "sell", min(-gap, held)))
    return orders


def slice_notional(total, slices):
    """Split a notional into near-equal slices that sum back exactly."""
    if slices < 1:
        raise ValueError("slices must be at least 1")
    base = round(total / slices, 2)
    parts = [base] * (slices - 1)
    parts.append(round(total - base * (slices - 1), 2))
    return parts

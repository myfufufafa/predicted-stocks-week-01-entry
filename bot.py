"""Live paper runner for predicted.gg US equities.

Runs on the entrant's own machine, never in the grading sandbox.
The API key arrives only through the CT_API_KEY environment variable
and is never printed. Without --live the runner prints the orders it
would place and touches nothing.

Reference prices come from PRICE_FEED_URL (a JSON document, with an
optional {symbol} placeholder) or REFERENCE_PRICES=SPY:600,AAPL:250.
predicted.gg serves no quotes, so one of those must be supplied for
sizing; orders themselves are notional-based market orders.
"""

import argparse
import json
import os
import sys
import urllib.request

from strategy import TARGET_WEIGHTS, plan_orders, slice_notional

API_BASE = os.environ.get("PREDICTED_API_URL", "https://api.predicted.gg")
START_EQUITY = 100000.0


def api(path, key, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(
        API_BASE.rstrip("/") + path,
        data=data,
        method="POST" if payload is not None else "GET",
        headers={
            "Authorization": "Bearer " + key,
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "steady-harbor-equities/1.0",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode())


def reference_prices():
    prices = {}
    raw = os.environ.get("REFERENCE_PRICES", "")
    for chunk in raw.split(","):
        if ":" in chunk:
            sym, val = chunk.split(":", 1)
            prices[sym.strip().upper()] = float(val)
    feed = os.environ.get("PRICE_FEED_URL", "")
    if feed:
        for sym in TARGET_WEIGHTS:
            url = feed.replace("{symbol}", sym)
            req = urllib.request.Request(url, headers={"Accept": "application/json",
                                                        "User-Agent": "steady-harbor-equities/1.0"})
            with urllib.request.urlopen(req, timeout=20) as resp:
                doc = json.loads(resp.read().decode())
            for field in (sym, "price", "last", "mid", "close"):
                if isinstance(doc, dict) and doc.get(field):
                    prices[sym] = float(doc[field])
                    break
    return prices


def load_state(path):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    return {"counter": 0, "orders": []}


def save_state(path, state):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(state, fh, indent=2)
    os.replace(tmp, path)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="place paper orders")
    parser.add_argument("--session", type=int, default=0, help="NYSE session index 0..4")
    parser.add_argument("--final", action="store_true", help="flatten to cash")
    parser.add_argument("--slices", type=int, default=2, help="slices per intention")
    parser.add_argument("--state", default=os.environ.get("BOT_STATE", "bot-state.json"))
    args = parser.parse_args(argv)

    commit8 = os.environ.get("COMMIT8", "")
    if len(commit8) != 8:
        print("COMMIT8 env (first 8 hex of submitted commit) is required", file=sys.stderr)
        return 2
    key = os.environ.get("CT_API_KEY", "")
    if args.live and not key:
        print("CT_API_KEY env is required for --live", file=sys.stderr)
        return 2

    prices = reference_prices()
    missing = [s for s in TARGET_WEIGHTS if s not in prices]
    if missing:
        print(f"no reference price for {missing}; set REFERENCE_PRICES or PRICE_FEED_URL",
              file=sys.stderr)
        return 2

    equity = START_EQUITY
    positions = {}
    if key:
        account = api("/v1/account", key)
        equity = float(account.get("equity") or account.get("cash") or START_EQUITY)
        book = api("/v1/positions", key)
        rows = book.get("positions", book) if isinstance(book, dict) else book
        for row in rows or []:
            sym = str(row.get("symbol", "")).upper()
            if sym in TARGET_WEIGHTS:
                positions[sym] = (float(row.get("qty") or 0),
                                  float(row.get("avg_entry_price") or row.get("average_entry_price") or 0))
    week_return = equity / START_EQUITY - 1.0
    intentions = plan_orders(equity, positions, prices, args.session,
                             week_return, final_session=args.final)
    print(f"equity={equity:.2f} week_return={week_return:+.4%} "
          f"session={args.session} final={args.final} intentions={len(intentions)}")

    state = load_state(args.state)
    for symbol, side, notional in intentions:
        for part in slice_notional(notional, args.slices):
            if part < 50:
                continue
            state["counter"] += 1
            tag = f"mf1.{commit8}.{state['counter']}"
            order = {
                "symbol": symbol,
                "asset_class": "stock",
                "side": side,
                "type": "market",
                "time_in_force": "day",
                "notional": f"{part:.2f}",
                "client_order_id": tag,
            }
            if not args.live:
                print("DRY", json.dumps(order))
                continue
            result = api("/v1/orders", key, order)
            record = {"tag": tag, "symbol": symbol, "side": side,
                      "notional": part, "status": result.get("status"),
                      "order_id": result.get("id")}
            state["orders"].append(record)
            save_state(args.state, state)
            print("LIVE", json.dumps(record))
    if args.live:
        save_state(args.state, state)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

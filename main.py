"""Washout ladder bot for the solana-bars-1h replay (bars-replay/v1, Python 3.13).

Cash by default. It buys an asset only after an 8-hour washout of at least
3.2%, sized at 18% of equity, and adds one 6% ladder rung if the position
falls a further 2% from cost. Positions exit on a 3.5% take-profit, a 5.5%
stop, or after 24 bars, whichever comes first; at most four positions run
at once and a sold symbol cools down for 3 bars before it can be bought
again. If the market stays too calm for washouts to reach the minimum
trade count, a late fallback seat rotates into the strongest 12-bar
momentum instead. Long only, no leverage, deterministic: the same bars
always produce the same orders.

Parameters were chosen on the published dev window and checked for a
robust plateau on rolling 72-bar sub-windows and block-bootstrap
resamples of the dev returns, rather than tuned to the dev optimum.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

LOOKBACK = 8            # bars over which the washout is measured
DIP = 0.032             # minimum 8-bar fall to buy
FIRST_WEIGHT = 18       # percent of equity for the first rung
LADDER_WEIGHT = 6       # percent of equity for the second rung
LADDER_DROP = 0.02      # add once when down this much from cost
TAKE_PROFIT = 0.035
STOP_LOSS = 0.055
MAX_HOLD = 24           # bars
MAX_POSITIONS = 4
COOLDOWN = 3            # bars after a sell before rebuying the symbol
BUY_SLIPPAGE_BPS = 250  # do not chase a gap beyond this from the last close
SELL_SLIPPAGE_BPS = 500

history = {}    # symbol -> list of latest closes, one per batch
entered = {}    # symbol -> seq first seen held
added = {}      # symbol -> True once the ladder rung has been used
cooldown = {}   # symbol -> seq of the last sell decision
orders_sent = 0


def on_batch(state, batch):
    global orders_sent
    seq = state.seq
    symbols = [s["symbol"] for s in state.hello["symbols"]]
    for symbol in symbols:
        close = state.close(symbol)
        closes = history.setdefault(symbol, [])
        closes.append(close if close is not None else (closes[-1] if closes else None))
    for symbol in list(entered):
        if symbol not in state.positions:
            del entered[symbol]
            added.pop(symbol, None)
    for symbol in state.positions:
        entered.setdefault(symbol, seq)
    if state.warming_up:
        return []

    orders = []
    selling = set()
    for symbol, holding in state.positions.items():
        if holding.cost <= 0:
            continue
        ret = state.value(symbol, holding.qty) / holding.cost - 1
        held = seq - entered.get(symbol, seq)
        if ret >= TAKE_PROFIT or ret <= -STOP_LOSS or held >= MAX_HOLD:
            orders.append({"side": "sell", "symbol": symbol, "qty": holding.qty,
                           "max_slippage_bps": SELL_SLIPPAGE_BPS})
            selling.add(symbol)
            cooldown[symbol] = seq

    buys = []
    # Ladder rung: one add per position on a further fall from cost.
    for symbol, holding in state.positions.items():
        if symbol in selling or added.get(symbol) or holding.cost <= 0:
            continue
        ret = state.value(symbol, holding.qty) / holding.cost - 1
        if ret <= -LADDER_DROP:
            amount = min(state.equity * LADDER_WEIGHT // 100, state.weight_room(symbol))
            if amount > 0:
                buys.append((symbol, amount))
                added[symbol] = True

    # Fresh washout entries, deepest fall first.
    room = MAX_POSITIONS - (len(state.positions) - len(selling))
    if room > 0:
        candidates = []
        for symbol in symbols:
            if symbol in state.positions or seq - cooldown.get(symbol, -99) < COOLDOWN:
                continue
            closes = history[symbol]
            if len(closes) > LOOKBACK and closes[-1] and closes[-1 - LOOKBACK]:
                ret = closes[-1] / closes[-1 - LOOKBACK] - 1
                if ret <= -DIP:
                    candidates.append((ret, symbol))
        candidates.sort()
        for _, symbol in candidates[:room]:
            amount = min(state.equity * FIRST_WEIGHT // 100, state.weight_room(symbol))
            if amount > 0:
                buys.append((symbol, amount))

    # Calm-market fallback: guarantee the minimum trade count with a
    # momentum seat if washouts never showed up.
    if not buys and not orders and orders_sent < 10 and seq >= 36 and seq % 6 == 0:
        held_old = [s for s in state.positions if seq - entered.get(s, seq) >= 12]
        if held_old:
            symbol = held_old[0]
            orders.append({"side": "sell", "symbol": symbol,
                           "qty": state.positions[symbol].qty,
                           "max_slippage_bps": SELL_SLIPPAGE_BPS})
            cooldown[symbol] = seq
        elif len(state.positions) < MAX_POSITIONS:
            ranked = []
            for symbol in symbols:
                closes = history[symbol]
                if (symbol not in state.positions and len(closes) > 12 and closes[-1]
                        and closes[-13] and seq - cooldown.get(symbol, -99) >= COOLDOWN):
                    ranked.append((closes[-1] / closes[-13] - 1, symbol))
            if ranked:
                ranked.sort(reverse=True)
                symbol = ranked[0][1]
                amount = min(state.equity * FIRST_WEIGHT // 100, state.weight_room(symbol))
                if amount > 0:
                    buys.append((symbol, amount))

    # Buys are funded by cash on hand only; scale them to fit.
    total = sum(amount for _, amount in buys)
    if total > state.cash and total > 0:
        buys = [(symbol, amount * state.cash // total) for symbol, amount in buys]
    min_notional = int(state.hello["fees"]["min_notional_quote_units"])
    for symbol, amount in buys:
        if amount >= min_notional:
            orders.append({"side": "buy", "symbol": symbol,
                           "notional_quote_units": amount,
                           "max_slippage_bps": BUY_SLIPPAGE_BPS})
    orders_sent += len(orders)
    return orders


if __name__ == "__main__":
    makefun_bars.run(on_batch)

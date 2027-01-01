"""Live paper engine. Event driven: quotes and trades in, simulated orders out. No broker connection exists in this module.

Orders are never filled at the signal. An order waits for the simulated delay and then takes the real quote of that later moment;
with no fresh quote it is reported as missed. Stops and targets go through the same delay before they count as confirmed."""
from __future__ import annotations

from collections import deque

import numpy as np

from .account import Account
from .engine import CFG, STEP, signals

KEEP = 2160                                                        # 3 hours of 5-second candles


class Market:
    def __init__(self, tick):
        self.tick, self.done, self.cur, self.bid, self.ask, self.qt, self.last_id = tick, deque(maxlen=KEEP), None, None, None, 0, None

    def trade(self, t, p):
        k = t // STEP * STEP
        if self.cur is None:
            self.cur = [k, p, p, p, p, 1]
        elif k < self.cur[0]:
            return False                                           # belongs to a candle that is already closed; never rewritten
        else:
            self.close_until(k)
            c = self.cur
            if c[5] == 0:
                c[1:] = [p, p, p, p, 1]
            else:
                c[2], c[3], c[4], c[5] = max(c[2], p), min(c[3], p), p, c[5] + 1
        return True

    def close_until(self, k):
        """Closes every candle that ended at or before k. Returns how many were closed. Empty ones are flat with n = 0."""
        n = 0
        while self.cur is not None and self.cur[0] + STEP <= k:
            self.done.append(tuple(self.cur))
            c = self.cur[4]
            self.cur = [self.cur[0] + STEP, c, c, c, c, 0]
            n += 1
        return n

    def candles(self):
        a = np.array(self.done, float).T
        return dict(t=a[0].astype("int64"), o=a[1], h=a[2], l=a[3], c=a[4], n=a[5])


class Engine:
    """clock: callable giving ms. In a replay it is the event time, live it is the wall clock."""

    def __init__(self, markets, fees, exit_name, delay, emit, clock, account=None, cfg=CFG):
        self.cfg, self.fees, self.exit, self.delay, self.emit, self.clock = cfg, fees, exit_name, delay, emit, clock
        self.m = {s: Market(cfg["markets"][s]["tick"]) for s in markets}
        self.acc = account or Account()
        self.pos = self.order = None                               # order: waiting entry; pos: open position, maybe with a waiting exit
        self.seen = {}
        self.block_entries = False
        self.polled = False                                        # polled quotes: fill only at a quote taken after the order arrived

    # ------------------------------------------------------------ events
    def on_quote(self, s, t, bid, ask):
        m = self.m[s]
        if t < m.qt or not 0 < bid <= ask:
            return
        self.step(t, s)                                            # orders due before this quote use the older one
        m.bid, m.ask, m.qt = bid, ask, t
        self.step(t, s)

    def on_trade(self, s, t, p):
        return self.m[s].trade(t, p)

    def candle_close(self, boundary, received=None):
        """Call when trades up to `boundary` are known. Evaluates each market once per candle."""
        for s, m in self.m.items():
            if m.close_until(boundary) and len(m.done) >= 3:
                for g in signals(m.candles(), self.cfg, only_last=True):
                    self.signal(s, g, received or self.clock())

    # ------------------------------------------------------------ entry
    def signal(self, s, g, received):
        now, m = self.clock(), self.m[s]
        base = dict(symbol=s, time=g.time, side=g.side, structure=g.structure, signal_latency_ms=now - g.time, feed_latency_ms=received - g.time)
        if self.seen.get(s) == g.time:
            return self.emit("duplicate", **base)
        self.seen[s] = g.time
        why, p = self.plan(s, m, g, now)
        if why is None and self.block_entries:
            why = "stopping: no new entries"
        if why is None and (self.pos or self.order):
            why = "position already open"
        if why is None:
            r = self.acc.approve(now, p["unit"], self.cfg["max_entries_per_15min"])
            if isinstance(r, str):
                why = r
        self.emit("signal", **base, accepted=why is None, reason=why, **({k: p[k] for k in ("cost_r", "spread", "px", "stop")} if p else {}))
        if why is None:
            self.order = dict(p, symbol=s, side=g.side, signal_t=g.time, sent=now, due=now + self.delay, notional=r[0], risk=r[1])
            self.acc.opened(now)

    def plan(self, s, m, g, now):
        if m.bid is None or now - m.qt > self.cfg["max_quote_age_ms"]:
            return "no fresh bid and ask", None
        spread = max(m.ask - m.bid, m.tick)
        px = m.ask if g.side > 0 else m.bid
        stop = g.swing - g.side * (self.cfg["stop_buffer_ticks"] * m.tick + self.cfg["stop_buffer_spreads"] * spread)
        dist = g.side * (px - stop)
        fee = 2 * self.fees[s][0] / 1e4 * px
        if dist < 2 * m.tick:
            return "invalid stop distance", None
        slip = 2 * max(spread / 2, m.tick)
        p = dict(px=px, spread=spread, stop=stop, dist=dist, cost_r=(spread + fee + slip) / (dist + fee + slip), unit=(dist + fee) / px)
        return (None if p["cost_r"] <= self.cfg["max_cost_r"] else "expected cost too high"), p

    # ------------------------------------------------------------ orders and exits
    def step(self, now, s=None):
        """Advances waiting orders and exit checks for market s (or whichever has one) to time `now`."""
        o = self.order
        if o and (s is None or s == o["symbol"]) and now >= o["due"]:
            self._enter(o, now)
        p = self.pos
        if p and (s is None or s == p["symbol"]):
            self._manage(p, now)

    def _enter(self, o, now):
        m, side = self.m[o["symbol"]], o["side"]
        t = o["due"]
        if t - m.qt > self.cfg["max_quote_age_ms"] or self.polled and m.qt < t:
            if now - t <= self.cfg["max_fill_wait_ms"]:
                return
            self.order = None
            return self.emit("missed", symbol=o["symbol"], time=o["signal_t"], reason="no quote when the order arrived")
        self.order = None
        px = m.ask if side > 0 else m.bid
        dist = side * (px - o["stop"])
        if dist <= 0:
            return self.emit("missed", symbol=o["symbol"], time=o["signal_t"], reason="price already through the stop")
        rr = self.cfg["exits"][self.exit]
        t = max(t, m.qt)
        self.pos = dict(o, entry=px, t_in=t, dist=dist, target=px + side * rr * dist if rr else None, spread_in=m.ask - m.bid,
                        until=t + 1000 * (self.cfg["time_exit_s"] if rr is None else self.cfg["safety_exit_s"]), exit=None)
        self.emit("entry", symbol=o["symbol"], time=o["signal_t"], side=side, price=px, stop=o["stop"], target=self.pos["target"], notional=o["notional"], risk=o["risk"],
                  submit_ms=o["due"] - o["sent"], fill_delay_ms=t - o["signal_t"], slippage_bps=side * (px - o["px"]) / px * 1e4)

    def _manage(self, p, now):
        m, side = self.m[p["symbol"]], p["side"]
        out = m.bid if side > 0 else m.ask
        if p["exit"] is None:
            why = "stop" if side * (out - p["stop"]) <= 0 else "target" if p["target"] is not None and side * (out - p["target"]) >= 0 else "time" if now >= p["until"] else None
            if why:
                level = p["stop"] if why == "stop" else p["target"] if why == "target" else out
                t = p["until"] if why == "time" else max(m.qt, p["t_in"])
                p["exit"] = dict(why=why, t=t, due=t + self.delay, level=level)
        x = p["exit"]
        if x and now >= x["due"] and not (self.polled and m.qt < x["due"]):
            self._close(p, x, out, now)

    def _close(self, p, x, px, now):
        side, s = p["side"], p["symbol"]
        fee_bps, fund_bps = self.fees[s]
        m = self.m[s]
        t = max(x["due"], m.qt) if self.polled else x["due"]
        q = p["notional"] / p["px"]
        fee = fee_bps / 1e4 * (p["entry"] + px)
        fund = fund_bps / 1e4 * p["entry"] * (t - p["t_in"]) / 28_800_000
        pnl = q * (side * (px - p["entry"]) - fee - fund)
        unit = p["dist"] + 2 * fee_bps / 1e4 * p["entry"]
        self.pos = None
        self.acc.closed(t, pnl)
        self.emit("exit", symbol=s, time=p["signal_t"], side=side, reason=x["why"], entry=p["entry"], price=px, t_in=p["t_in"], t_out=t, pnl=pnl, net_r=pnl / (q * unit),
                  gross_r=(side * (px - p["entry"]) + (p["spread_in"] + m.ask - m.bid) / 2) / unit, fees=q * fee, confirm_ms=t - x["t"], observed_ms=now - x["t"],
                  slippage_bps=side * (x["level"] - px) / px * 1e4, stale_quote=t - m.qt > self.cfg["max_quote_age_ms"], equity=self.acc.s["equity"])
        for k in ("paused", "stopped"):
            if self.acc.s[k]:
                self.emit("halt", reason=self.acc.s["paused"] or "emergency stop: safety floor")
                break

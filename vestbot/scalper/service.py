"""`bot scalp start`: the paper service. Real public market data in, simulated fills only. There is no order connection.

Sources: Binance USDT futures public data. "ws" (websocket stream) is the normal one; "rest" polls and is slower, for networks without
websockets. "coinbase" polls Coinbase Exchange (about 7 s behind, far too slow for real scalping; it tests the system): real bid and ask of the SPOT markets (five crypto pairs), for places Binance does not serve.
Its recordings go to their own folder and are not the confirmation data of the test plan. If the source cannot be reached the service says so and trades nothing. Every quote and trade is stored, because the recorded
quotes are the only data that can confirm the system. "replay" plays a stored day through the same engine to test the whole path."""
from __future__ import annotations

import json
import os
import signal
import sqlite3
import threading
import time
import urllib.request
from pathlib import Path

import numpy as np

from ..config import ROOT, ConfigError
from . import data, plan
from .account import Account
from .backtest import FEES
from .engine import CFG, STEP
from .live import Engine

HOME = ROOT / "var" / "scalp"
REST = "https://fapi.binance.com"
COINBASE = "https://api.exchange.coinbase.com"
CB_GRACE = 6500           # ms. Measured 2027-01-01: a trade appears in Coinbase's REST list up to 5.4 s late, so candles are complete only after that
PAIRS = {"BTCUSDT": "BTC-USD", "ETHUSDT": "ETH-USD", "SOLUSDT": "SOL-USD", "HYPEUSDT": "HYPE-USD", "ZECUSDT": "ZEC-USD"}
WS = "wss://fstream.binance.com/stream?streams="


class DB:
    def __init__(self, home=HOME, name="scalp.db"):
        home.mkdir(parents=True, exist_ok=True)
        self.lock = threading.RLock()
        self.c = sqlite3.connect(home / name, check_same_thread=False, timeout=10)
        self.c.execute("PRAGMA journal_mode=WAL")
        self.c.executescript("CREATE TABLE IF NOT EXISTS ev(id INTEGER PRIMARY KEY, at INTEGER, run TEXT, kind TEXT, data TEXT); CREATE TABLE IF NOT EXISTS kv(k TEXT PRIMARY KEY, v TEXT);")

    def add(self, at, run, kind, d):
        with self.lock, self.c:
            self.c.execute("INSERT INTO ev(at,run,kind,data) VALUES(?,?,?,?)", (at, run, kind, json.dumps(d, default=float)))

    def set(self, k, v):
        with self.lock, self.c:
            self.c.execute("INSERT INTO kv VALUES(?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v", (k, json.dumps(v, default=float)))

    def get(self, k, default=None):
        with self.lock:
            r = self.c.execute("SELECT v FROM kv WHERE k=?", (k,)).fetchone()
        return json.loads(r[0]) if r else default

    def events(self, kind=None, run=None, limit=100_000):
        with self.lock:
            q = self.c.execute("SELECT at,run,kind,data FROM ev WHERE (?1 IS NULL OR kind=?1) AND (?2 IS NULL OR run=?2) ORDER BY id DESC LIMIT ?3", (kind, run, limit)).fetchall()
        return [dict(json.loads(d), at=a, run=r, kind=k) for a, r, k, d in reversed(q)]


class Recorder:
    """Appends quotes and trades to one compressed chunk per market every five minutes; `days()` merges them into tick-day files."""

    def __init__(self, folder=data.DIR / "live"):
        self.dir, self.buf, self.last = Path(folder), {}, time.time()

    def add(self, s, kind, *v):
        self.buf.setdefault((s, kind), []).append(v)

    def flush(self, force=False):
        if not force and time.time() - self.last < 300:
            return
        self.last = time.time()
        self.dir.mkdir(parents=True, exist_ok=True)
        for (s, k), v in self.buf.items():
            np.savez_compressed(self.dir / f"{s}-{k}-{int(v[0][0])}.npz", a=np.array(v, float))
        self.buf = {}


def merge(sym, date, folder=data.DIR / "live"):
    """Recorded chunks of one market and UTC day as a quote-mode Day, or None. Gaps stay gaps."""
    import pandas as pd
    a = int(pd.Timestamp(date, tz="UTC").timestamp() * 1000)
    out = {}
    for k in "qt":
        L = [np.load(f)["a"] for f in sorted(Path(folder).glob(f"{sym}-{k}-*.npz"))]
        x = np.concatenate(L) if L else np.empty((0, 4 if k == "t" else 3))
        x = x[(x[:, 0] >= a) & (x[:, 0] < a + 86_400_000)]
        out[k] = x[np.argsort(x[:, 0], kind="stable")]
    q, t = out["q"], out["t"]
    if not len(q) or not len(t):
        return None
    b, k = data._changes(q[:, 0].astype("int64"), q[:, 1]), data._changes(q[:, 0].astype("int64"), q[:, 2])
    return data.Day(sym, date, "quote", *b, *k, data.candles(t[:, 0].astype("int64"), t[:, 1]))


class Service:
    def __init__(self, markets, exit_name, delay, home=HOME, replay=False, recorder=None):
        plan.require_frozen()
        bad = [m for m in markets if m not in CFG["markets"]]
        if bad:
            raise ConfigError(f"unknown market {bad}; choose from {', '.join(CFG['markets'])}")
        self.db = DB(home, "replay.db" if replay else "scalp.db")
        self.run_id, self.replay = f"{exit_name}@{delay}ms", replay
        self.t = 0
        self.clock = (lambda: self.t) if replay else (lambda: int(time.time() * 1000 + self.offset))
        self.offset = 0.0                                          # exchange clock minus ours
        fees = {s: (FEES[CFG["markets"][s]["vest"]]["taker_bps"], FEES[CFG["markets"][s]["vest"]]["funding_base_bps_per_8h"]) for s in markets}
        self.e = Engine(markets, fees, exit_name, delay, self.emit, self.clock, Account(state=None if replay else self.db.get("account")))
        self.rec, self.running, self.lock, self.bound = recorder, True, threading.RLock(), None
        self.n = dict(quotes=0, trades=0, late_trades=0, errors=0, gaps=0)
        self.err, self.last_data = None, None

    def emit(self, kind, **d):
        self.db.add(self.clock(), self.run_id, kind, d)
        if not self.replay:
            self.db.set("account", self.e.acc.s)
            self.db.set("position", self.e.pos)

    # ------------------------------------------------------------ inputs
    def quote(self, s, t, b, a):
        with self.lock:
            self.n["quotes"] += 1
            self.last_data = self.clock()
            self.e.on_quote(s, t, b, a)
        if self.rec:
            self.rec.add(s, "q", t, b, a)

    def trade(self, s, t, p, sell):
        with self.lock:
            self.n["trades"] += 1
            self.last_data = self.clock()
            self.n["late_trades"] += not self.e.on_trade(s, t, p)
        if self.rec:
            self.rec.add(s, "t", t, p, float(sell), 0)

    def reset_history(self):
        """After a data gap the candles would be wrong, so they are dropped and the warm-up starts again."""
        with self.lock:
            self.n["gaps"] += 1
            for m in self.e.m.values():
                m.done.clear()
                m.cur = m.bid = m.last_id = None

    def boundary(self, k, received=None):
        with self.lock:
            self.e.step(self.clock())
            self.e.candle_close(k, received)

    def heartbeat(self, status="running"):
        self.db.set("heartbeat", dict(status=status, pid=os.getpid(), at=int(time.time() * 1000), run=self.run_id, markets=list(self.e.m), counts=self.n, error=self.err, last_data=self.last_data,
                                      warm={s: len(m.done) for s, m in self.e.m.items()}, spreads={s: (m.ask - m.bid) / m.bid * 1e4 for s, m in self.e.m.items() if m.bid}))

    # ------------------------------------------------------------ live loops
    def start(self, source="ws", seconds=None):
        old = self.db.get("position")
        if old:
            self.db.set("position", None)
            self.db.add(self.clock(), self.run_id, "lost", dict(symbol=old["symbol"], reason="service stopped with a simulated position open; its result is unknown and not counted"))
        for s in (signal.SIGTERM, signal.SIGINT):
            signal.signal(s, lambda *_: setattr(self, "running", False))
        self.e.polled = source != "ws"
        worker = threading.Thread(target={"ws": self._ws, "rest": self._rest, "coinbase": self._coinbase}[source], daemon=True)
        worker.start()
        t0, hb = time.time(), 0
        while self.running and worker.is_alive() and (seconds is None or time.time() - t0 < seconds):
            if source == "ws":                                     # REST closes candles itself, after it has fetched their trades
                k = (self.clock() - 200) // STEP * STEP            # 200 ms grace for trades still on their way
                if k != self.bound:
                    self.bound = k
                    if self.last_data and self.clock() - self.last_data < 5000:
                        self.boundary(k)
            with self.lock:
                self.e.step(self.clock())
                if self.db.get("resume"):
                    self.db.set("resume", None)
                    self.e.acc.s.update(paused=None, streak=0)
                    self.emit("resumed", reason="reviewed by the owner")
            if time.time() - hb > 2:
                hb = time.time()
                self.heartbeat()
                if self.rec:
                    self.rec.flush()
            time.sleep(0.05)
        self.shutdown()

    def shutdown(self):
        self.e.block_entries = True
        end = time.time() + 5
        with self.lock:
            p = self.e.pos
            if p and p["exit"] is None:                            # close at the real quote, after the same delay
                n = self.clock()
                p["exit"] = dict(why="shutdown", t=n, due=n + self.e.delay, level=self.e.m[p["symbol"]].bid if p["side"] > 0 else self.e.m[p["symbol"]].ask)
        while self.e.pos and time.time() < end:
            time.sleep(0.05)
            with self.lock:
                self.e.step(self.clock())
        if self.rec:
            self.rec.flush(force=True)
        self.running = False
        self.heartbeat("stopped")

    def _ws(self):
        import asyncio

        import websockets

        async def loop():
            names = [f"{s.lower()}@{k}" for s in self.e.m for k in ("bookTicker", "aggTrade")]
            wait = 1
            while self.running:
                try:
                    async with websockets.connect(WS + "/".join(names), ping_interval=20, max_queue=None) as w:
                        self.err, wait = None, 1
                        self.reset_history()
                        while self.running:
                            d = json.loads(await asyncio.wait_for(w.recv(), 10))["data"]
                            lag = d["E"] - time.time() * 1000
                            self.offset = max(self.offset, lag) if self.n["quotes"] else lag      # smallest delay seen = best clock estimate
                            if d["e"] == "bookTicker":
                                self.quote(d["s"], d["T"], float(d["b"]), float(d["a"]))
                            else:
                                self.trade(d["s"], d["T"], float(d["p"]), d["m"])
                except Exception as x:
                    self.err = f"{type(x).__name__}: {str(x)[:160]}"
                    self.n["errors"] += 1
                    await asyncio.sleep(wait)
                    wait = min(30, wait * 2)
        asyncio.run(loop())

    @staticmethod
    def _get(path):
        with urllib.request.urlopen(REST + path, timeout=5) as r:
            return json.load(r)

    def _rest(self):
        """Quotes about twice a second and the finished candle's trades every five seconds. Stays under Binance's published request limits for up to five markets."""
        if len(self.e.m) > 5:
            self.err = "the REST source supports at most five markets"
            return
        k, wait = None, 1
        while self.running:
            t0 = time.time()
            try:
                if k is None:
                    a = time.time() * 1000
                    self.offset = self._get("/fapi/v1/time")["serverTime"] - (a + time.time() * 1000) / 2
                    self.reset_history()
                    k = self.clock() // STEP * STEP
                for r in self._get("/fapi/v1/ticker/bookTicker"):
                    if r["symbol"] in self.e.m:
                        self.quote(r["symbol"], int(r["time"]) if int(r["time"]) > self.e.m[r["symbol"]].qt else self.clock(), float(r["bidPrice"]), float(r["askPrice"]))
                b = self.clock() // STEP * STEP
                if b > k:
                    for s, m in self.e.m.items():
                        while True:
                            q = f"&fromId={m.last_id + 1}" if m.last_id else f"&startTime={k}&endTime={b - 1}"
                            x = self._get(f"/fapi/v1/aggTrades?symbol={s}&limit=1000{q}")
                            for r in x:
                                self.trade(s, r["T"], float(r["p"]), r["m"])
                                m.last_id = r["a"]
                            if len(x) < 1000:
                                break
                    self.boundary(b, self.clock())
                    k = b
                self.err, wait = None, 1
            except Exception as x:
                self.err = f"{type(x).__name__}: {str(x)[:160]}"
                self.n["errors"] += 1
                k = None if self.clock() - (k or 0) > 15_000 else k
                time.sleep(wait)
                wait = min(30, wait * 2)
            time.sleep(max(0.0, 0.5 - (time.time() - t0)))

    # ------------------------------------------------------------ Coinbase
    @staticmethod
    def _cb(path):
        q = urllib.request.Request(COINBASE + path, headers={"User-Agent": "paper-research"})
        with urllib.request.urlopen(q, timeout=5) as r:
            return json.load(r)

    def _cb_trades(self, s, after=None):
        """One page of trades, newest first, as (id, ms, price, taker sold)."""
        x = self._cb(f"/products/{PAIRS[s]}/trades?limit=1000" + (f"&after={after}" if after else ""))
        ms = lambda z: int(np.datetime64(z.rstrip("Z")[:23], "ms").astype("int64"))
        return [(r["trade_id"], ms(r["time"]), float(r["price"]), r["side"] == "buy") for r in x]          # Coinbase reports the maker's side

    def _cb_since(self, s, last=None, start=None, pages=40):
        """Every trade after trade id `last`, or since `start` ms, oldest first. None when the history has a hole."""
        out, after = [], None
        for _ in range(pages):
            x = self._cb_trades(s, after)
            if not x:
                break
            out += x
            if (last and x[-1][0] <= last) or (start and x[-1][1] < start):
                break
            after = x[-1][0]
            time.sleep(0.15)
        else:
            return None
        out = [r for r in out[::-1] if (last is None or r[0] > last) and (start is None or r[1] >= start)]
        return out

    def _coinbase(self, history_ms=35 * 60_000):
        from concurrent.futures import ThreadPoolExecutor
        if bad := [s for s in self.e.m if s not in PAIRS]:
            self.err = f"not on Coinbase: {bad}"
            return
        k, wait = None, 1
        iso = lambda z: int(np.datetime64(z.rstrip("Z")[:23], "ms").astype("int64"))
        with ThreadPoolExecutor(5) as pool:
            while self.running:
                t0 = time.time()
                try:
                    if k is None:
                        a = time.time() * 1000
                        self.offset = self._cb("/time")["epoch"] * 1000 - (a + time.time() * 1000) / 2
                        self.reset_history()
                        past = {s: self._cb_since(s, start=self.clock() - history_ms) for s in self.e.m}
                        k = (self.clock() - CB_GRACE) // STEP * STEP
                        with self.lock:
                            for s, x in past.items():              # real past trades fill the candles; nothing is traded on them
                                for i, t, p, _ in x or []:
                                    if t < k:
                                        self.e.on_trade(s, t, p)
                                        self.e.m[s].last_id = i
                    books = dict(zip(self.e.m, pool.map(lambda s: self._cb(f"/products/{PAIRS[s]}/book?level=1"), self.e.m)))
                    for s, d in books.items():
                        if d["bids"] and d["asks"]:
                            self.quote(s, max(iso(d["time"]), self.e.m[s].qt), float(d["bids"][0][0]), float(d["asks"][0][0]))
                    b = (self.clock() - CB_GRACE) // STEP * STEP
                    if b > k:
                        new = dict(zip(self.e.m, pool.map(lambda s: self._cb_since(s, last=self.e.m[s].last_id, start=None if self.e.m[s].last_id else k, pages=3), self.e.m)))
                        got = self.clock()
                        if any(v is None for v in new.values()):
                            k = None
                            continue
                        for s, x in new.items():
                            for i, t, p, sell in x:
                                if t < b:                          # later trades are fetched again with their own candle
                                    self.trade(s, t, p, sell)
                                    self.e.m[s].last_id = i
                        self.boundary(b, got)
                        k = b
                    self.err, wait = None, 1
                except Exception as x:
                    self.err = f"{type(x).__name__}: {str(x)[:160]}"
                    self.n["errors"] += 1
                    k = None if self.clock() - (k or 0) > 15_000 else k
                    time.sleep(wait)
                    wait = min(30, wait * 2)
                time.sleep(max(0.0, 0.7 - (time.time() - t0)))

    # ------------------------------------------------------------ replay
    def play(self, days: list[data.Day]):
        """All markets of one day merged in time order. The clock is the event time."""
        ids = list(self.e.m)
        parts = []
        for d in days:
            i = ids.index(d.symbol)
            parts += [np.column_stack([d.bt, np.full(len(d.bt), i), np.zeros(len(d.bt)), d.bp]), np.column_stack([d.at, np.full(len(d.at), i), np.ones(len(d.at)), d.ap])]
        x = np.concatenate(parts)
        x = x[np.argsort(x[:, 0], kind="stable")]
        C = {d.symbol: d.c for d in days}
        k = int(min(c["t"][0] for c in C.values()))
        side = {s: [None, None] for s in ids}
        for t, i, a, p in x:
            while t >= k + STEP:
                for s, c in C.items():                             # stored candles are the trades of that interval
                    j = (k - int(c["t"][0])) // STEP
                    if 0 <= j < len(c["t"]) and c["n"][j]:
                        for v in (c["o"][j], c["h"][j], c["l"][j], c["c"][j]):
                            self.e.on_trade(s, k, float(v))
                k += STEP
                self.t = k
                self.boundary(k)
            self.t = int(t)
            s = ids[int(i)]
            side[s][int(a)] = p
            if None not in side[s] and side[s][0] <= side[s][1]:
                self.e.on_quote(s, int(t), *side[s])
        self.heartbeat("replay finished")

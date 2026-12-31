"""SQLite persistence: trades, order-state events, signals, key/value state."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import pandas as pd

SCHEMA = """
CREATE TABLE IF NOT EXISTS kv (k TEXT PRIMARY KEY, v TEXT);
CREATE TABLE IF NOT EXISTS trades (
  trade_id TEXT PRIMARY KEY, mode TEXT, setup TEXT, instrument TEXT, timeframe TEXT, direction TEXT,
  qty REAL, entry REAL, stop REAL, target REAL, risk_money REAL, state TEXT, protected INTEGER DEFAULT 0,
  opened_at TEXT, closed_at TEXT, exit_price REAL, exit_reason TEXT, pnl REAL, r REAL, signal_time TEXT, detail TEXT);
CREATE TABLE IF NOT EXISTS order_events (id INTEGER PRIMARY KEY, trade_id TEXT, ts TEXT, state TEXT, detail TEXT);
CREATE TABLE IF NOT EXISTS signals (id INTEGER PRIMARY KEY, ts TEXT, setup TEXT, instrument TEXT, timeframe TEXT,
  direction TEXT, entry REAL, stop REAL, target REAL, signal_time TEXT, outcome TEXT, detail TEXT,
  UNIQUE(setup, instrument, timeframe, direction, signal_time));
CREATE TABLE IF NOT EXISTS paper_positions (instrument TEXT PRIMARY KEY, trade_id TEXT, direction TEXT, qty REAL,
  entry REAL, stop REAL, target REAL);
CREATE TABLE IF NOT EXISTS backtest_results (setup TEXT, instrument TEXT, timeframe TEXT, rr REAL, ts TEXT,
  data_source TEXT, metrics TEXT, PRIMARY KEY (setup, instrument, timeframe));
"""
OPEN_STATES = ("ORDER_SUBMITTED", "ENTRY_VERIFIED", "STOP_LOSS_VERIFIED", "TAKE_PROFIT_VERIFIED",
               "POSITION_MONITORING", "EMERGENCY_RECOVERY", "CRITICAL_UNPROTECTED")


def now_utc() -> pd.Timestamp:
    return pd.Timestamp.now(tz="UTC")


class Store:
    def __init__(self, path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(str(path), timeout=30, isolation_level=None)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.executescript(SCHEMA)

    # key/value state shared between daemon and CLI
    def get(self, k, default=None):
        r = self.db.execute("SELECT v FROM kv WHERE k=?", (k,)).fetchone()
        return json.loads(r["v"]) if r else default

    def set(self, k, v):
        self.db.execute("INSERT INTO kv VALUES (?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v", (k, json.dumps(v, default=str)))

    def q(self, sql, args=()):
        return [dict(r) for r in self.db.execute(sql, args).fetchall()]

    # trades
    def insert_trade(self, **t) -> bool:
        """False if the trade_id already exists (duplicate-entry guard)."""
        cols = ",".join(t)
        try:
            self.db.execute(f"INSERT INTO trades ({cols}) VALUES ({','.join('?' * len(t))})", tuple(t.values()))
            return True
        except sqlite3.IntegrityError:
            return False

    def update_trade(self, trade_id, **f):
        self.db.execute(f"UPDATE trades SET {','.join(k + '=?' for k in f)} WHERE trade_id=?", (*f.values(), trade_id))

    def trade(self, trade_id):
        r = self.q("SELECT * FROM trades WHERE trade_id=?", (trade_id,))
        return r[0] if r else None

    def open_trades(self):
        return self.q(f"SELECT * FROM trades WHERE state IN ({','.join('?' * len(OPEN_STATES))}) ORDER BY opened_at", OPEN_STATES)

    def closed_trades(self, since: str | None = None):
        return self.q("SELECT * FROM trades WHERE closed_at IS NOT NULL AND pnl IS NOT NULL AND closed_at >= ? ORDER BY closed_at",
                      (since or "",))

    def add_event(self, trade_id, state, detail="", ts=None):
        self.db.execute("INSERT INTO order_events (trade_id, ts, state, detail) VALUES (?,?,?,?)",
                        (trade_id, str(ts or now_utc()), state, detail))

    def events(self, trade_id):
        return self.q("SELECT * FROM order_events WHERE trade_id=? ORDER BY id", (trade_id,))

    def add_signal(self, sig: dict, outcome: str, detail: str = "", ts=None) -> bool:
        cur = self.db.execute(
            "INSERT OR IGNORE INTO signals (ts,setup,instrument,timeframe,direction,entry,stop,target,signal_time,outcome,detail) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (str(ts or now_utc()), sig["setup"], sig["instrument"], sig["timeframe"], sig["direction"], sig["entry"], sig["stop"],
             sig["target"], sig["time"], outcome, detail))
        return cur.rowcount > 0

    def save_backtest(self, setup, instrument, tf, rr, source, metrics: dict):
        self.db.execute("INSERT OR REPLACE INTO backtest_results VALUES (?,?,?,?,?,?,?)",
                        (setup, instrument, tf, rr, str(now_utc()), source, json.dumps(metrics, default=str)))

    def backtest(self, setup, instrument, tf):
        r = self.q("SELECT * FROM backtest_results WHERE setup=? AND instrument=? AND timeframe=?", (setup, instrument, tf))
        return {**r[0], "metrics": json.loads(r[0]["metrics"])} if r else None

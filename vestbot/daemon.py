"""24/7 service loop. Runs without Claude: `bot run` (foreground, used by launchd)."""
from __future__ import annotations

import logging
import os
import signal as _signal
import time

import numpy as np
import pandas as pd

from . import confluence
from .config import ROOT, Config, ConfigError, setup_logging
from .data import CSVFeed, Feed, SyntheticFeed, htf_bias, regimes, validate
from .execution import ExecutionEngine, PaperBroker, S
from .notify import Notifier
from .risk import RiskManager
from .storage import Store, now_utc
from .strategies import REGISTRY, detect, resolve

log = logging.getLogger("vestbot.daemon")


def default_enabled() -> list[str]:
    return [k for k, s in REGISTRY.items() if s.fn and not s.experimental]


def enabled_setups(store: Store, cfg: Config) -> list[str]:
    cur = store.get("enabled")
    if cur is None:
        cur = default_enabled() if cfg.enabled is None else sorted({k for spec in cfg.enabled for k in resolve(spec)})
        store.set("enabled", cur)
    return [k for k in cur if k in REGISTRY and REGISTRY[k].fn]


def make_feed(cfg: Config) -> Feed:
    f = cfg.feed
    if f.get("type") == "synthetic":
        return SyntheticFeed(seed=f.get("seed", 7))
    if f.get("type") == "csv":
        d = f.get("dir", "data")
        return CSVFeed(d if os.path.isabs(d) else ROOT / d)
    raise ValueError(f"unknown feed type {f.get('type')!r}")


class Bot:
    def __init__(self, cfg: Config, store: Store | None = None, feed: Feed | None = None, broker=None,
                 notifier: Notifier | None = None, clock=now_utc):
        if cfg.costs_by_symbol or cfg.proxy_for:
            raise ConfigError("costs_by_symbol / proxy_for are research settings; the service must run on the real instrument's own feed")
        self.cfg, self.clock = cfg, clock
        self.store = store or Store(cfg.path("bot.sqlite"))
        self.feed = feed or make_feed(cfg)
        self.instruments = cfg.instruments()
        self.costs = cfg.cost_model
        self.notifier = notifier or Notifier(cfg.notifications, cfg.path("notifications.jsonl"))
        if cfg.profile == "live" and broker is None:
            from .vest_ui import VestUIAdapter, live_lock_status
            reasons = live_lock_status(cfg)
            if reasons:
                raise SystemExit("LIVE MODE LOCKED:\n- " + "\n- ".join(reasons))
            broker = VestUIAdapter(cfg)
        self.broker = broker or PaperBroker(self.store, cfg.paper_start_balance, self.costs, self.instruments)
        self.risk = RiskManager(cfg.risk_config, self.store)
        self.engine = ExecutionEngine(self.broker, self.store, self.risk, self.notifier, self.instruments, self.costs)
        self.running = True
        self._flags: set = set()

    # ------------------------------------------------------------ helpers
    def _once(self, key, event, msg, level="warning"):
        if key not in self._flags:
            self._flags.add(key)
            self.notifier.send(event, msg, level)

    def _clear(self, key):
        self._flags.discard(key)

    def heartbeat(self, status="running"):
        self.store.set("heartbeat", {"ts": str(self.clock()), "pid": os.getpid(), "status": status,
                                     "mode": self.cfg.profile, "feed_simulated": self.feed.simulated})

    # ------------------------------------------------------ reconciliation
    def reconcile(self) -> list[str]:
        """Compare broker positions with recorded trades. New entries stay
        disabled until both views agree and every position has a confirmed stop."""
        problems = []
        try:
            bpos = {p.instrument: p for p in self.broker.positions()}
        except Exception as e:
            problems.append(f"cannot read broker positions: {e}")
            bpos = {}
        dbo = {t["instrument"]: t for t in self.store.open_trades()}
        for inst, t in dbo.items():
            p = bpos.get(inst)
            if p is None:
                problems.append(f"{inst}: trade {t['trade_id']} is {t['state']} in the database but the broker shows no position")
            elif p.stop is None:
                problems.append(f"{inst}: open position has NO confirmed stop-loss")
            elif t["state"] != S.POSITION_MONITORING.value:
                problems.append(f"{inst}: trade {t['trade_id']} stuck in state {t['state']}")
        for inst in bpos.keys() - dbo.keys():
            problems.append(f"{inst}: broker position not known to the bot")
        self.store.set("reconcile_problems", problems)
        self.store.set("entries_enabled", not problems)
        if problems:
            self._once("reconcile", "reconciliation", "entries disabled: " + " | ".join(problems), "critical")
        else:
            self._clear("reconcile")
        log.info("reconciliation: %s", problems or "clean")
        return problems

    def startup(self):
        self.store.set("entries_enabled", False)
        self.heartbeat("starting")
        self.broker.connect()
        self.reconcile()
        feed_note = " ON SIMULATED DATA (results are meaningless)" if self.feed.simulated else ""
        self.notifier.send("startup", f"bot started in {self.cfg.profile} mode{feed_note}; symbols={self.cfg.symbols}")

    # ----------------------------------------------------------------- tick
    def tick(self):
        now = self.clock()
        self.heartbeat()
        if not self.broker.is_connected():
            self.store.set("entries_enabled", False)
            self._once("conn", "connection", "broker connection lost: new entries paused", "critical")
            try:
                self.broker.connect()
            except Exception as e:
                log.error("reconnect failed: %s", e)
            return
        if "conn" in self._flags or not self.store.get("entries_enabled", False):
            self._clear("conn")
            self.reconcile()
        eq = self.safe_equity()
        if eq is not None:
            self.risk.day_start_equity(eq, now)      # fix the day's baseline before anything moves
        for sym in self.cfg.symbols:
            try:
                self.process_symbol(sym, now)
                self._clear(("err", sym))
            except Exception as e:
                log.exception("error processing %s", sym)
                self._once(("err", sym), "error", f"{sym}: {type(e).__name__}: {e}")
        self.daily_housekeeping(now)

    def process_symbol(self, sym, now):
        cfg, tf = self.cfg, self.cfg.timeframe
        df = self.feed.candles(sym, tf, now, cfg.history_bars)
        q = validate(df, tf, now, cfg.max_stale_bars)
        self.store.set(f"quality:{sym}", {"summary": q.summary(), "ok": q.ok, "ts": str(now)})
        if df.empty:
            return
        last = self.store.get(f"last_bar:{sym}")
        new = df[df.index > pd.Timestamp(last)] if last else df.iloc[-1:]
        if hasattr(self.broker, "on_bar"):
            for t, row in new.iterrows():
                for pos, px, reason, pnl in self.broker.on_bar(sym, row.open, row.high, row.low, row.close):
                    self.engine.on_closed(pos.trade_id, px, reason, pnl)
        else:
            self.sync_broker_closes(sym)
        if q.stale:
            self._once(("stale", sym), "stale_data", f"{sym}: market data is stale ({q.age_bars:.1f} bars old) - no new entries")
        else:
            self._clear(("stale", sym))
        if new.empty:
            return
        self.protect_account(now)
        self.store.set(f"last_bar:{sym}", str(df.index[-1]))
        if self.risk.killed:
            return
        keys = enabled_setups(self.store, cfg)
        last_i = len(df) - 1
        with np.errstate(all="ignore"):
            sigs = [s for k in keys for s in detect(k, df, sym, tf) if s.bar == last_i]
        if not sigs:
            return
        try:
            bias = int(htf_bias(df, tf, cfg.htf)[-1])
        except Exception:
            bias = 0
        for o in confluence.evaluate(sigs, bias, str(regimes(df)[-1]), q.summary(), self.costs, cfg.rr, self.store):
            ok, why = confluence.decide(o, cfg.min_confluence, cfg.require_htf_alignment)
            sig = o.primary
            if ok:
                dec = self.risk.check(sig, self.instruments.get(sym), self.safe_equity(), self.costs, now,
                                      data_ok=q.ok, live=self.broker.live, rr=o.rr)
                ok, why = dec.approved, "; ".join(dec.reasons + dec.notes) or "ok"
            fresh = self.store.add_signal(sig.to_dict() | {"target": o.target}, "taken" if ok else "skipped", why, now)
            if not fresh:
                continue
            self.notifier.send("signal", f"{sym} {sig.direction.value} {sig.setup} entry {sig.entry:g} SL {sig.stop:g} "
                                         f"TP {o.target:g} | confirmations={o.independent_confirmations} | "
                                         f"{'TAKEN' if ok else 'skipped: ' + why}")
            if ok:
                self.engine.execute(sig, dec, o.rr)

    def sync_broker_closes(self, sym):
        """Live brokers: a monitored trade whose position vanished was closed at the broker."""
        if self.broker.position(sym) is None:
            for t in self.store.open_trades():
                if t["instrument"] == sym and t["state"] == S.POSITION_MONITORING.value:
                    self.store.update_trade(t["trade_id"], state=S.CLOSED.value, closed_at=str(self.clock()),
                                            exit_reason="closed_at_broker")
                    self.store.add_event(t["trade_id"], S.CLOSED.value, "position no longer shown by broker; P&L must be read from Vest")
                    self.notifier.send("trade_closed", f"{sym}: position closed at broker (stop or target)")

    def safe_equity(self):
        try:
            return self.broker.equity()
        except Exception as e:
            log.error("equity could not be read: %s", e)
            return None

    def protect_account(self, now):
        """Account-level stops on realized + unrealized equity; flattens at the emergency floor."""
        eq = self.safe_equity()
        paused = self.store.get("paused")
        act = self.risk.monitor(eq, now)
        if act["emergency"]:
            self._once("emergency", "emergency_stop", f"EMERGENCY DRAWDOWN STOP: equity {eq:.2f}, safety floor {self.risk.cfg.floor:.2f}. "
                                                      "Kill switch on, closing open positions.", "critical")
            self.engine.flatten_all("emergency drawdown stop")
        if act["daily_stop"]:
            self._once(("daily", str(now.date())), "daily_loss_limit", f"daily loss limit reached (equity {eq if eq is None else round(eq, 2)}): "
                                                                       "no new entries until 00:00 UTC", "critical")
        if self.store.get("paused") and not paused:
            self.notifier.send("paused", self.store.get("paused"), "warning")

    def daily_housekeeping(self, now):
        self.protect_account(now)
        eq = self.safe_equity()
        if eq is None:
            return
        loss, lim = self.risk.daily_loss(eq, now), self.risk.daily_limit(eq, now)
        if loss >= 0.5 * lim:
            self._once(("dd", str(now.date())), "drawdown_warning", f"today's loss {loss:.2f} is past half of the daily limit ({lim:.2f})")
        day = str(now.date())
        prev = self.store.get("summary_date")
        if prev != day:
            if prev:
                y = self.store.closed_trades(prev)
                y = [t for t in y if t["closed_at"] < day]
                self.notifier.send("daily_pnl", f"{prev}: {len(y)} closed trades, P&L {sum(t['pnl'] for t in y):+.2f}, equity {eq:.2f}")
            self.store.set("summary_date", day)

    # ------------------------------------------------------------------ run
    def stop(self, *_):
        self.running = False

    def run(self, max_ticks: int | None = None):
        _signal.signal(_signal.SIGTERM, self.stop)
        _signal.signal(_signal.SIGINT, self.stop)
        self.startup()
        n = 0
        while self.running and (max_ticks is None or n < max_ticks):
            try:
                self.tick()
            except Exception:
                log.exception("tick failed")
            n += 1
            end = time.time() + self.cfg.poll_seconds
            while self.running and time.time() < end and max_ticks is None:
                time.sleep(min(0.5, self.cfg.poll_seconds))
        self.heartbeat("stopped")
        self.notifier.send("shutdown", "bot stopped; open positions are reconciled and missed candles replayed on the next start")


def main(cfg: Config | None = None):
    cfg = cfg or Config.load()
    setup_logging(cfg, console=True)
    Bot(cfg).run()

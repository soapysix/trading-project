"""Freeze of the twelve engines and the decision rule. Independent of the other freezes."""
from __future__ import annotations

import hashlib
import json
import math

import pandas as pd

from ..config import ROOT, ConfigError
from ..storage import now_utc
from . import kit, sim

FILE = ROOT / "config" / "engines_freeze.json"
NAMES = [f"vestbot/scalpers/{n}" for n in ("__init__.py", "config.json", "flow.py", "kit.py", "sim.py", "backtest.py", "plan.py")] + [
    f"vestbot/scalpers/systems/{n}/{f}" for n in kit.ORDER for f in ("config.json", "strategy.py")] + [
    f"vestbot/scalper/{n}" for n in ("config.json", "engine.py", "sim.py", "account.py", "data.py", "backtest.py")] + ["docs/ENGINES_TEST_PLAN.md", "config/fees.json"]


def fingerprint():
    return {n: hashlib.sha256((ROOT / n).read_bytes()).hexdigest() for n in NAMES}


def write():
    if FILE.exists():
        raise ConfigError("the engines are already frozen: a changed rule needs a new version and newer data")
    FILE.write_text(json.dumps({"system": "twelve scalping engines", "version": 1, "frozen_at": str(now_utc()), "files": fingerprint()}, indent=1) + "\n")


def changed():
    if not FILE.exists():
        return None
    a, b = json.loads(FILE.read_text())["files"], fingerprint()
    return sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))


def require_frozen():
    c = changed()
    if c is None:
        raise ConfigError("the engines' test plan is not frozen: data after 2026-11-30 may not be opened yet")
    if c:
        raise ConfigError(f"frozen engine files changed: {c}")


def judge(trades: pd.DataFrame, now) -> dict:
    """{system: dict(verdict, trades, days, net_r, control_r, slow_r, t, p)} from new data only, primary target, once, at the look date."""
    from .backtest import PRIMARY, stats
    c, out = sim.CFG, {}
    for n in kit.ORDER:
        pr = kit.load(n).config["primary"]
        x = trades[(trades.system == n) & (trades["sample"] == "filtered") & (trades.target == pr) & (trades.date >= c["confirm_from"]) & (trades.date < c["look"])] if len(trades) else trades
        sel = lambda kind, d: x[(x.kind == kind) & (x.delay == d)] if len(x) else x
        s, k, slow = stats(sel("signal", PRIMARY)), stats(sel("control", PRIMARY)), stats(sel("signal", 1000))
        t = s.get("t")
        out[n] = dict(trades=s["trades"], days=s.get("days", 0), net_r=s.get("net_r"), control_r=k.get("net_r"), slow_r=slow.get("net_r"), t=t, p=0.5 * math.erfc(t / math.sqrt(2)) if t is not None else 1.0)
    if pd.Timestamp(now) < pd.Timestamp(c["look"], tz="UTC"):
        for v in out.values():
            v["verdict"] = "WAIT: no decision yet"
        return out
    alive = True
    for i, n in enumerate(sorted(out, key=lambda n: out[n]["p"])):       # Holm over all twelve, whatever their sample size
        v = out[n]
        alive = alive and v["p"] <= c["alpha"] / (len(out) - i)
        if v["trades"] < c["min_trades"] or v["days"] < c["min_days"]:
            v["verdict"] = "INSUFFICIENT DATA"
        elif v["net_r"] <= 0:
            v["verdict"] = "REJECTED: loses after costs"
        elif alive and v["net_r"] > (v["control_r"] or 0) and (v["slow_r"] or -1) > 0:
            v["verdict"] = "PASSED ON TRADE PRICES: still needs real quotes and Vest's permission"
        else:
            v["verdict"] = "NOT CONFIRMED"
    return out

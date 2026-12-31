"""Freeze of the scalper's rules, costs and test plan. Independent of the ten-system freeze."""
import hashlib
import json

from ..config import ROOT, ConfigError
from ..storage import now_utc

FILE = ROOT / "config" / "scalp_freeze.json"
NAMES = ["vestbot/scalper/config.json", "vestbot/scalper/engine.py", "vestbot/scalper/sim.py", "vestbot/scalper/account.py", "vestbot/scalper/data.py",
         "vestbot/scalper/backtest.py", "docs/SCALPER_TEST_PLAN.md", "config/fees.json"]


def fingerprint():
    return {n: hashlib.sha256((ROOT / n).read_bytes()).hexdigest() for n in NAMES}


def write():
    if FILE.exists():
        raise ConfigError("the scalper is already frozen: a changed rule needs a new version and newer data")
    FILE.write_text(json.dumps({"system": "SCALPER_5S_15S", "version": 1, "frozen_at": str(now_utc()), "files": fingerprint()}, indent=1) + "\n")


def changed():
    if not FILE.exists():
        return None
    a, b = json.loads(FILE.read_text())["files"], fingerprint()
    return sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))


def require_frozen():
    c = changed()
    if c is None:
        raise ConfigError("the scalper's test plan is not frozen: data after 2026-11-30 may not be opened yet")
    if c:
        raise ConfigError(f"frozen scalper files changed: {c}")

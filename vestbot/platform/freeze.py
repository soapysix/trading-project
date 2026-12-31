"""The freeze: a fingerprint of every rule, parameter, cost and hypothesis, taken before any unseen candle is opened."""
from __future__ import annotations

import hashlib
import json

from ..config import ROOT, ConfigError
from ..storage import now_utc

FILE = ROOT / "config" / "platform_freeze.json"
GLOBS = ["vestbot/systems/**/*.py", "vestbot/systems/**/config.json", "vestbot/strategies/*.py", "vestbot/platform/base.py", "vestbot/platform/flow.py",
         "vestbot/platform/runner.py", "vestbot/platform/portfolio.py", "vestbot/platform/evaluate.py", "vestbot/core.py", "vestbot/backtest.py", "vestbot/data.py",
         "config/hypotheses.json", "config/fees.json", "config/instruments.json", "config/data_registry.json", "config/research.json"]


def fingerprint() -> dict:
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for g in GLOBS for p in sorted(ROOT.glob(g))}


def write():
    if FILE.exists():
        raise ConfigError("already frozen. A changed rule needs a new hypothesis version and only data after that new freeze can test it")
    FILE.write_text(json.dumps({"frozen_at": str(now_utc()), "unseen_from": "2026-12-01", "files": fingerprint()}, indent=1) + "\n")


def changed() -> list[str] | None:
    """None when never frozen, else the files that differ from the freeze."""
    if not FILE.exists():
        return None
    old, new = json.loads(FILE.read_text())["files"], fingerprint()
    return sorted(k for k in old.keys() | new.keys() if old.get(k) != new.get(k))


def require_frozen():
    c = changed()
    if c is None:
        raise ConfigError("rules are not frozen: data after 2026-11-30 may not be opened yet")
    if c:
        raise ConfigError(f"frozen files changed, so prospective results would no longer be valid: {c}")

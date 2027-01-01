"""RETEST_SILVER: the gold system's frozen rules and code, run as a separate system on silver. Paper only.

`run` is a second, independent copy of vestbot/retest/run.py with silver's own market, costs, freeze and decision rule, so the
gold system's files and state are never touched."""
from __future__ import annotations

import copy
import importlib.util
import json
import sys
from dataclasses import replace
from pathlib import Path

import pandas as pd

from .. import retest as _gold
from ..config import ROOT
from ..platform.runner import Markets as _Markets

CFG = json.loads((Path(__file__).parent / "config.json").read_text())


class Markets(_Markets):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.costs = {**self.costs, CFG["market"]: replace(self.costs[CFG["market"]], spread_bps=CFG["spread_bps"])}


def _instance():
    name = "vestbot.retest._silver_run"
    spec = importlib.util.spec_from_file_location(name, Path(_gold.__file__).parent / "run.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    s = copy.copy(m.SYSTEM)
    s.name, s.title, s.config = CFG["name"], CFG["title"], copy.deepcopy(s.config)
    s.config["filters"]["markets"] = [CFG["market"]]
    m.SYSTEM, m.MARKET, m.Markets = s, CFG["market"], Markets
    m.FILE = ROOT / "config" / "retest_silver_freeze.json"
    m.NAMES = m.NAMES + ["vestbot/retest_silver/__init__.py", "vestbot/retest_silver/config.json", "docs/RETEST_SILVER_TEST_PLAN.md"]
    m.CONFIRM_FROM, m.LOOK = (pd.Timestamp(CFG[k], tz="UTC") for k in ("confirm_from", "look"))
    m.ALPHA, m.MIN_TRADES = CFG["alpha"], CFG["min_trades"]
    return m


run = _instance()

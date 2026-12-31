"""Split adjustment of stored candles, and a detector for splits nobody has registered yet."""
from __future__ import annotations

import json

import pandas as pd

from .config import ROOT

PRICES = ["open", "high", "low", "close"]


def splits(path=None) -> list[dict]:
    return json.loads((path or ROOT / "config" / "corporate_actions.json").read_text())["splits"]


def adjust(df: pd.DataFrame, symbol: str, actions=None) -> tuple[pd.DataFrame, int]:
    """Safe to repeat: a split is applied only while the jump of its size is still present in the prices."""
    n = 0
    for s in splits() if actions is None else actions:
        t = pd.Timestamp(s["time"])
        old = df.index < t
        if s["data_symbol"] != symbol or not old.any() or old.all():
            continue
        jump = df.close[old].iloc[-1] / df.open[~old].iloc[0]
        if abs(jump / s["ratio"] - 1) < 0.2:
            df = df.copy()
            df.loc[old, PRICES] /= s["ratio"]
            df.loc[old, "volume"] *= s["ratio"]
            n += 1
    return df, n


def adjust_new(df: pd.DataFrame, symbol: str, cutoff: pd.Timestamp, actions=None) -> pd.DataFrame:
    """Splits after the freeze are undone the other way: later prices are scaled UP, so that history and recorded trades stay untouched."""
    for s in splits() if actions is None else actions:
        t = pd.Timestamp(s["time"])
        if s["data_symbol"] == symbol and t >= cutoff:
            new = df.index >= t
            df = df.copy()
            df.loc[new, PRICES] *= s["ratio"]
            df.loc[new, "volume"] /= s["ratio"]
    return df


def suspected(df: pd.DataFrame) -> list[str]:
    """Price jumps between two candles of at least 1.45x that begin at the open: typical of a split, not of trading."""
    q = df.close.shift() / df.open
    return [f"{t}: {df.close.shift()[t]:g} -> {df.open[t]:g}" for t in df.index[(q > 1.45) | (q < 1 / 1.45)]]


def adjust_file(path, symbol) -> tuple[int, list[str]]:
    from .data import load_csv
    df, n = adjust(load_csv(path), symbol)
    if n:
        df.to_csv(path, date_format="%Y-%m-%dT%H:%M:%SZ")
    return n, suspected(df)

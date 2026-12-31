"""Turns research.run() output (CSV files) into the eight written reports."""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

from .strategies import REGISTRY

FDR = 0.10


def canonical() -> dict[str, str]:
    """setup -> first setup with the same detector and parameters (aliases are one test, not two)."""
    seen, out = {}, {}
    for k, s in REGISTRY.items():
        if s.fn:
            out[k] = seen.setdefault((s.fn, repr(sorted(s.params.items()))), k)
    return out


def benjamini_hochberg(p: pd.Series, q: float = FDR) -> pd.Series:
    """True where the null is rejected at false-discovery rate q."""
    s = p.dropna().sort_values()
    n = len(s)
    passed = s.to_numpy() <= q * np.arange(1, n + 1) / max(n, 1)
    k = int(np.flatnonzero(passed).max()) + 1 if passed.any() else 0
    return p.index.to_series().isin(s.index[:k])


def md(df: pd.DataFrame, cols: dict[str, str]) -> str:
    def f(v):
        if v is None or (isinstance(v, float) and math.isnan(v)):
            return "-"
        return f"{v:.3f}" if isinstance(v, float) else str(v)
    if df.empty:
        return "_none_\n"
    rows = ["| " + " | ".join(cols.values()) + " |", "|" + "---|" * len(cols)]
    rows += ["| " + " | ".join(f(r[c]) for c in cols) + " |" for r in df.to_dict("records")]
    return "\n".join(rows) + "\n"


def prepare(results: pd.DataFrame) -> pd.DataFrame:
    """Drop alias duplicates and add the multiple-testing verdict."""
    can = canonical()
    r = results[[can.get(k, k) == k for k in results["setup"]]].copy().reset_index(drop=True)
    t = pd.to_numeric(r.get("oos_tstat"), errors="coerce")
    enough = (r["verdict"] != "INSUFFICIENT DATA")
    r["p"] = [0.5 * math.erfc(x / math.sqrt(2)) if e and np.isfinite(x) else np.nan for x, e in zip(t, enough)]
    r["survives_fdr"] = benjamini_hochberg(r["p"]).to_numpy()
    r["final"] = np.where((r["verdict"] == "CANDIDATE") & ~r["survives_fdr"], "CANDIDATE (fails multiple-testing check)", r["verdict"])
    return r


RANK = {"rank": "#", "symbol": "Instrument", "tf": "TF", "setup": "Setup", "chosen_rr": "R:R (train)", "oos_n": "OOS trades", "oos_exp_r": "OOS exp R",
        "oos_gross_exp_r": "before costs", "oos_win_rate": "Win rate", "oos_profit_factor": "PF", "oos_max_dd_r": "Max DD R",
        "oos_sharpe": "Sharpe", "oos_sortino": "Sortino", "oos_tstat": "t", "wf_exp_r": "WF exp R", "final": "Verdict"}


def build(out_dir) -> Path:
    d = Path(out_dir)
    rd = lambda n: pd.read_csv(d / f"{n}.csv") if (d / f"{n}.csv").stat().st_size > 2 else pd.DataFrame()
    raw, sweep, brk, data, corr = (rd(n) for n in ("results", "rr_sweep", "breakdown", "datasets", "correlation"))
    run = json.loads((d / "run.json").read_text())
    r = prepare(raw)
    for c in ("chosen_rr", "oos_n", "oos_best_rr"):
        r[c] = pd.to_numeric(r[c], errors="coerce")
    r["oos_n"] = r["oos_n"].astype("Int64").astype(object).where(r["oos_n"].notna(), None)
    ev = r[r["verdict"] != "INSUFFICIENT DATA"].copy()
    # rank = average of three ranks: net expectancy, profit factor, drawdown per trade taken (1 = best)
    ev["score"] = (ev["oos_exp_r"].rank(ascending=False) + ev["oos_profit_factor"].rank(ascending=False)
                   + (ev["oos_max_dd_r"] / np.sqrt(ev["oos_n"].astype(float))).rank()) / 3
    ev = ev.sort_values("score")
    ev["rank"] = range(1, len(ev) + 1)
    can = canonical()
    cls = run["classification"]
    what = {"EXACT_VEST": "Data are Vest Markets' own exported candles.",
            "COMPARABLE_EXTERNAL": "**These are NOT Vest prices.** Same underlyings, traded as perpetuals on another venue (see config/data_registry.json); tracking error against Vest is unmeasured.",
            "PROXY_ONLY": "**These are NOT Vest prices and not the same instrument**, only related markets."}.get(cls, "**Data source not registered.**")
    note = (f"\n> Data class: **{cls}**. {what} Taker fees and base funding are Vest's published figures; spread (1 bp) and slippage (1 bp per side) "
            "are assumptions (config/fees.json, run.json). R is net of costs unless stated.\n")
    counts = r["final"].value_counts()
    surv = ev[ev["final"] == "CANDIDATE"]
    w = lambda name, title, body: (d / name).write_text(f"# {title}\n{note}\n{body}")

    # 1 master
    fam = ev.groupby("family").agg(tests=("setup", "size"), positive=("oos_exp_r", lambda x: int((x > 0).sum())),
                                   mean_exp=("oos_exp_r", "mean"), mean_gross=("oos_gross_exp_r", "mean")).reset_index().sort_values("mean_exp", ascending=False)
    body = (f"{len(r)} distinct setup/instrument/timeframe tests ({len(raw) - len(r)} alias rows removed); {len(ev)} had enough trades.\n\n"
            + md(counts.rename_axis("v").reset_index(name="n"), {"v": "Verdict", "n": "Tests"})
            + f"\nExpected false positives: with {len(ev)} tests, about {0.0228 * len(ev):.0f} would show t >= 2 by luck alone. "
              f"Survivors must also pass a Benjamini-Hochberg check at {FDR:.0%} false-discovery rate.\n\n"
              f"**Setups that pass everything: {len(surv)}.**\n\n" + md(surv, RANK)
            + f"\nAcross all sufficiently sampled tests: mean OOS expectancy {ev['oos_exp_r'].mean():+.3f}R net, "
              f"{ev['oos_gross_exp_r'].mean():+.3f}R before costs; {(ev['oos_exp_r'] > 0).mean():.0%} of tests positive net.\n\n"
            + "## Ranking (top 40)\n\nOrdered by the average of three out-of-sample ranks: net expectancy, profit factor, and drawdown (scaled by the square root of trade count so busy setups are not penalised). Win rate is shown but not used. The order is not proof of profitability: read the verdict column.\n\n" + md(ev.head(40), RANK)
            + "\n## Bottom 10\n\n" + md(ev.tail(10), RANK)
            + "\n## By family\n\n" + md(fam, {"family": "Family", "tests": "Tests", "positive": "Positive OOS", "mean_exp": "Mean OOS exp R", "mean_gross": "Before costs"}))
    for by in ("session", "regime"):
        x = brk[(brk["by"] == by) & np.array([can.get(k, k) == k for k in brk["setup"]])]
        g = x.groupby("value").apply(lambda q: pd.Series({"trades": int(q["trades"].sum()), "exp": q["net_r"].sum() / q["trades"].sum()}), include_groups=False).reset_index()
        g["trades"] = g["trades"].astype(int)
        body += f"\n## By {by} (validation + OOS, all setups pooled)\n\n" + md(g, {"value": by, "trades": "Trades", "exp": "Exp R"})
    w("01_master_performance.md", "Master strategy performance report", body)

    # 2, 3
    for name, col, title in (("02_best_per_instrument.md", "symbol", "Best strategy per instrument"), ("03_best_per_timeframe.md", "tf", "Best strategy per timeframe")):
        body = "Top five by the combined rank (net expectancy, profit factor, drawdown), among sufficiently sampled tests. 'Best' means least bad unless the verdict is CANDIDATE.\n"
        for v in r[col].unique():
            g = ev[ev[col] == v]
            body += f"\n## {v}\n\n{len(g)} tests with enough trades, {int((g['final'] == 'CANDIDATE').sum())} pass every check.\n\n" + md(g.head(5), RANK)
        w(name, title, body)

    # 4 R:R per setup
    o = sweep[(sweep["segment"] == "oos") & (sweep["trades"] >= run["seg_min"]) & np.array([can.get(k, k) == k for k in sweep["setup"]])].copy()
    o["net"] = o["trades"] * o["expectancy_r"]
    pooled = o.groupby(["setup", "rr"])[["trades", "net"]].sum().reset_index()
    pooled["exp"] = pooled["net"] / pooled["trades"]
    best = pooled.loc[pooled.groupby("setup")["exp"].idxmax()].rename(columns={"rr": "best_rr", "exp": "best_exp"}) if len(pooled) else pd.DataFrame()
    if len(best):
        med = ev.groupby("setup")["chosen_rr"].median().rename("train_rr").reset_index()
        hon = ev.assign(net=ev["oos_n"].astype(float) * ev["oos_exp_r"]).groupby("setup").apply(
            lambda q: q["net"].sum() / q["oos_n"].astype(float).sum(), include_groups=False).rename("honest").reset_index()
        best = best.merge(med, how="left").merge(hon, how="left").sort_values("best_exp", ascending=False)
    grid = pooled.groupby("rr")[["trades", "net"]].sum().reset_index() if len(pooled) else pd.DataFrame()
    if len(grid):
        grid["exp"] = grid["net"] / grid["trades"]
    w("04_best_rr_per_setup.md", "Best risk/reward per setup",
      "`Best R:R (OOS)` is the target with the highest pooled out-of-sample expectancy. It is chosen with hindsight, so its expectancy is biased upward. "
      "`Honest OOS exp` uses the target chosen on training data only and is the number to trust. A negative value means no target worked.\n\n"
      + md(best, {"setup": "Setup", "best_rr": "Best R:R (OOS)", "best_exp": "its exp R (biased)", "trades": "Trades", "train_rr": "Median R:R from training", "honest": "Honest OOS exp R"})
      + "\n## All setups pooled, by target\n\n" + md(grid, {"rr": "R:R", "trades": "OOS trades", "exp": "Exp R"}))

    # 5 drawdown
    dd = ev.sort_values("oos_max_dd_r")
    cols = {"symbol": "Instrument", "tf": "TF", "setup": "Setup", "oos_n": "OOS trades", "oos_max_dd_r": "Max DD R", "dd_pct": "approx. at 0.25% risk",
            "oos_max_consec_losses": "Max losing streak", "oos_exp_r": "OOS exp R", "final": "Verdict"}
    dd = dd.assign(dd_pct=[f"{x * 0.25:.1f}%" for x in dd["oos_max_dd_r"]])
    over = (dd["oos_max_dd_r"] >= 6).mean() if len(dd) else 0
    w("05_drawdown.md", "Drawdown comparison", f"{over:.0%} of tests drew down 6R or more out of sample. At 0.25% risk per trade 6R is the bot's $7.50 emergency stop on a $500 account.\n\n## Smallest 25\n\n"
      + md(dd.head(25), cols) + "\n## Largest 25\n\n" + md(dd.tail(25).iloc[::-1], cols))

    # 6 correlation
    if len(corr):
        c = corr[[can[a] == a and can[b] == b for a, b in zip(corr["a"], corr["b"])]]
        g = c.groupby(["a", "b", "same_group"])["corr"].agg(["mean", "count"]).reset_index()
        g = g[g["count"] >= 3].sort_values("mean", ascending=False)
        gc = {"a": "Setup A", "b": "Setup B", "mean": "Mean daily correlation", "count": "Datasets", "same_group": "Same group"}
        cross = g[(~g["same_group"]) & (g["mean"] > 0.5)]
        body = (f"Correlation of daily OOS R between setups on the same dataset. Mean: same confluence group {c[c['same_group']]['corr'].mean():.2f}, "
                f"different groups {c[~c['same_group']]['corr'].mean():.2f}.\n\n## Highest pairs\n\n" + md(g.head(25), gc)
                + "\n## Different groups but correlated above 0.5\n\nThe confluence engine currently counts these as independent; treat that with caution.\n\n" + md(cross, gc))
    else:
        body = "Not enough overlapping trades to compute correlations.\n"
    alias = pd.DataFrame([{"a": k, "b": v} for k, v in can.items() if k != v])
    w("06_correlation.md", "Strategy correlation analysis", body + "\n## Aliases (identical rules, counted once)\n\n" + md(alias, {"a": "Setup", "b": "Same as"}))

    # 7 data quality
    qf = d / "import_reports.json"
    body = "## Datasets tested\n\n" + md(data, {"symbol": "Instrument", "tf": "TF", "bars": "Bars", "first": "First", "last": "Last", "derived_from": "Built from"})
    if qf.exists():
        q = pd.DataFrame([{"file": k, **v} for k, v in json.loads(qf.read_text()).items()])
        body += "\n## Source file checks\n\n" + md(q, {"file": "File", "rows_kept": "Rows", "timestamp_format": "Timestamps", "coverage_pct": "Coverage %", "missing_candles": "Missing",
                 "duplicates_identical": "Dup (same)", "duplicates_conflicting": "Dup (conflict)", "ohlc_violations": "OHLC errors", "volume_status": "Volume",
                 "zero_volume_candles": "Zero-volume", "flat_candles": "Flat", "spike_candles": "Range > 20x median"})
    w("07_data_quality.md", "Data quality report", body)

    # 8 unsupported
    un = pd.DataFrame([{"k": k, "s": s.status, "d": s.desc} for k, s in sorted(REGISTRY.items()) if not s.fn])
    ins = r[r["verdict"] == "INSUFFICIENT DATA"].groupby("setup").agg(datasets=("tf", "size"), tfs=("tf", lambda x: ", ".join(sorted(set(x))))).reset_index()
    w("08_unsupported_and_incomplete.md", "Unsupported or incomplete setups", f"## Not testable ({len(un)})\n\n" + md(un, {"k": "Setup", "s": "Status", "d": "Reason"})
      + "\n## Implemented, but too few trades on some datasets\n\n" + md(ins, {"setup": "Setup", "datasets": "Datasets", "tfs": "Timeframes"}))
    r.drop(columns=["p"]).merge(ev[["symbol", "tf", "setup", "rank"]], how="left").sort_values("rank").to_csv(d / "ranking.csv", index=False)
    return d

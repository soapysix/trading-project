"""Performance records, ranking, one report per engine and the dashboard. Decides nothing and changes no rule."""
from __future__ import annotations

import json
import re
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

from ..config import ROOT
from ..scalper import data
from ..storage import now_utc
from . import backtest as bt, flow, kit, plan, sim

HOME = ROOT / "var" / "engines"
DAYS = HOME / "days"                                                # the paper record: one file per market-day, written once
SETS = {"quotes": ("Real quotes 2023-24", "BTC, ETH and SOL, 90 market-days, real bid and ask. Retired data, proves nothing."),
        "november": ("November 2026", "Ten markets, executed prices, indicative only. Retired data, proves nothing."),
        "december": ("December 2026", "Ten markets, executed prices, indicative only. First look with frozen rules, not confirmation."),
        "new": ("New data since 2 January 2027", "Ten markets, executed prices, indicative only. The only data that counts for the decision.")}
KEEP = ["t", "t_out", "side", "net_r", "gross_r", "cost_r", "fee_r", "spread_slip_r", "hold_s", "reason", "regime", "symbol", "date", "view", "system", "sample", "target", "delay", "kind"]


def _day(a):
    """Downloads and evaluates one finished day. A stored day is never recomputed."""
    sym, date = a
    f = DAYS / f"{sym}_{date}.pkl.gz"
    if f.exists():
        return "kept"
    if data.build(sym, date, "trade") is None or flow.build(sym, date) is None:
        return "not in the archive yet"
    T, info, plans, reg = bt.run_day((sym, date, "trade"))
    T = T[KEEP].astype({c: "float32" for c in T.columns[T.dtypes == float] if c in KEEP}) if len(T) else T
    tmp = f.with_suffix(".tmp")
    pd.to_pickle((T, info, plans, reg, plan.fingerprint()), tmp, compression="gzip")
    tmp.rename(f)
    return "added"


def update(markets, first="2026-12-01", offline=False, workers=3):
    plan.require_frozen()
    DAYS.mkdir(parents=True, exist_ok=True)
    last = now_utc().normalize() - pd.Timedelta(days=1)
    todo = [(m, str(d.date())) for d in pd.date_range(first, last.tz_localize(None)) for m in markets]
    todo = [a for a in todo if not (DAYS / f"{a[0]}_{a[1]}.pkl.gz").exists() and (not offline or (data.DIR / "flow" / f"{a[0]}_{a[1]}.npz").exists())]
    with ProcessPoolExecutor(workers) as ex:
        return list(zip(todo, ex.map(_day, todo)))


def stored(lo, hi):
    """Everything in the paper record with lo <= date < hi, in the form bt.run returns."""
    R = [pd.read_pickle(f, compression="gzip") for f in sorted(DAYS.glob("*.pkl.gz")) if lo <= f.name.split("_")[1][:10] < hi]
    T = [r[0] for r in R if len(r[0])]
    return pd.concat(T, ignore_index=True) if T else pd.DataFrame(columns=KEEP), [x for r in R for x in r[1]], [x for r in R for x in r[2]], pd.DataFrame([r[3] for r in R])


# ------------------------------------------------------------ results
def _acct(plans):
    o, skip, s = bt.account(plans)
    return dict(end=s["equity"], pnl=s["equity"] - 500, dd=s["max_dd"], trades=len(o), offered=len(plans), stopped=bool(s["stopped"]), skipped=skip,
                curve=[[str(d), float(v)] for d, v in o.groupby(pd.to_datetime(o.t_out, unit="ms").dt.date).equity.last().items()] if len(o) else [])


def results(R, workers=4) -> dict:
    """All performance records of one data set."""
    T, info, plans, reg = R
    S, out = kit.load_all(), {}
    f5 = T[(T["sample"] == "filtered")]
    P = bt.PRIMARY
    for n, s in S.items():
        x = f5[f5.system == n]
        pr = s.config["primary"]
        sig, ctl = x[(x.kind == "signal")], x[(x.kind == "control")]
        main = sig[(sig.delay == P) & (sig.target == pr)].sort_values("t_out")
        al = T[(T["sample"] == "all") & (T.system == n) & (T.kind == "signal") & (T.target == pr)]
        rej = {}
        for i in info:
            if i["system"] == n:
                for k, v in i["rejected"].items():
                    rej[k] = rej.get(k, 0) + v
        day = main.groupby("date").net_r.sum().cumsum()
        out[n] = dict(main=bt.stats(main), control=bt.stats(ctl[(ctl.target == pr)]), all=bt.stats(al),
                      targets={k: bt.stats(sig[(sig.delay == P) & (sig.target == k)]) for k in sim.CFG["targets"]}, target_controls={k: bt.stats(ctl[ctl.target == k]) for k in sim.CFG["targets"]},
                      delays={str(d): bt.stats(sig[(sig.delay == d) & (sig.target == pr)]) for d in sim.CFG["delays_ms"]},
                      regimes={k: bt.stats(v) for k, v in main.groupby("regime")}, markets={k: bt.stats(v) for k, v in main.groupby("symbol")},
                      sessions={k: bt.stats(v) for k, v in main.groupby(main.t.map(bt.session))} if len(main) else {}, exits=main.reason.value_counts().to_dict(),
                      signals=sum(i["signals"] for i in info if i["system"] == n), rejected=rej, curve=[[d, float(v)] for d, v in day.items()])
    with ProcessPoolExecutor(workers) as ex:
        A = list(ex.map(_acct, [[p for p in plans if p["system"] == n] for n in S] + [plans]))
    for n, a in zip(S, A):
        out[n]["account"] = a
    return dict(engines=out, shared=A[-1], regime_share={k: float(reg[k].mean()) for k in kit.REGIMES} if len(reg) else {}, market_days=len(reg),
                first=reg.date.min() if len(reg) else None, last=reg.date.max() if len(reg) else None)


def save(name, r):
    HOME.mkdir(parents=True, exist_ok=True)
    (HOME / f"{name}.json").write_text(json.dumps(r, default=float))


def read():
    return {k: json.loads((HOME / f"{k}.json").read_text()) for k in SETS if (HOME / f"{k}.json").exists()}


def status(n, D, verdict):
    """What the numbers allow to be said today. 'Promoted' does not exist before the decision date."""
    if not verdict.startswith("WAIT"):
        return verdict
    v = [d["engines"][n]["main"].get("net_r") for d in D.values()]
    v = [x for x in v if x is not None]
    return "Not promoted: loses after costs in every data set" if v and max(v) < 0 else "Not promoted: unproven"


def ranking(r, verdicts=None, D=None) -> pd.DataFrame:
    S, rows = kit.load_all(), []
    for n, e in r["engines"].items():
        m = e["main"]
        rows.append(dict(engine=S[n].config["title"], target=S[n].config["primary"], **{k: m.get(k) for k in ("trades", "net_r", "win_rate", "profit_factor", "max_dd_r", "hold_s", "fee_r", "cost_r", "gross_r", "t")},
                         random_net_r=e["control"].get("net_r"), name=n, **({"status": status(n, D, verdicts[n]["verdict"])} if verdicts else {})))
    return pd.DataFrame(rows).sort_values("net_r", ascending=False, na_position="last").reset_index(drop=True)


# ------------------------------------------------------------ written output
f3 = lambda x, d=3: "-" if x is None or x != x else f"{x:+.{d}f}"
pc = lambda x: "-" if x is None or x != x else f"{x:.0%}"
n2 = lambda x, d=2: "-" if x is None or x != x else f"{x:.{d}f}"


def _table(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]) + "\n"


def _line(label, s, c=None):
    return [label, s["trades"], pc(s.get("win_rate")), f3(s.get("gross_r")), f3(s.get("net_r")), n2(s.get("fee_r"), 3), n2(s.get("cost_r"), 3), n2(s.get("profit_factor")), n2(s.get("max_dd_r"), 1), n2(s.get("hold_s"), 0), n2(s.get("t"), 1)] + ([f3(c.get("net_r"))] if c is not None else [])


HEAD = ["", "Trades", "Win rate", "Before costs, R", "After costs, R", "Fees, R", "All costs, R", "Profit factor", "Max drawdown, R", "Seconds held", "t"]


def rules(n):
    m = re.match(r'"""(.*?)"""', (kit.DIR / n / "strategy.py").read_text(), re.S)
    return " ".join(m[1].split())


def write_reports(D, verdicts, out: Path):
    out.mkdir(parents=True, exist_ok=True)
    for n, s in kit.load_all().items():
        g, v = s.config, verdicts[n]
        t = [f"# {g['title']}\n", f"**{status(n, D, v['verdict'])}.** Decision on {sim.CFG['look']}; {v['trades']} trades counted so far. Paper only, Binance prices, not Vest. All costs include the price move while the order waits, which can also be favourable.\n", f"{g['idea']}\n\n{rules(n)}\n",
             f"Regimes (for longs; mirrored for shorts): {', '.join(x.replace('_', ' ') for x in g['regimes'])}. 15-second bias: {({1: 'must agree', 0: 'must not oppose', None: 'not used'})[g['bias']]}. "
             f"Primary target: {g['primary']}. Longest hold: {g['max_hold_s']} s. Parameters: `{json.dumps(g['params'])}`\n"]
        for k, d in D.items():
            e = d["engines"][n]
            a = e["account"]
            t += [f"## {SETS[k][0]}\n", f"{SETS[k][1]} {d['market_days']} market-days, {d['first']} to {d['last']}.\n"]
            if not e["main"]["trades"]:
                t.append("No trades.\n")
                continue
            t += [_table(HEAD + ["Random entries, R"], [_line(x + (" (primary)" if x == g["primary"] else ""), e["targets"][x], e["target_controls"][x]) for x in e["targets"]]),
                  _table(HEAD, [_line(f"delay {x} ms", y) for x, y in e["delays"].items()] + [_line(x.replace("_", " "), y) for x, y in e["regimes"].items()] + [_line(x, y) for x, y in e["sessions"].items()] + [_line(x, y) for x, y in e["markets"].items()]),
                  f"Ends of trades: {', '.join(f'{x} {y}' for x, y in e['exits'].items())}. Signals {e['signals']}; refused: {', '.join(f'{x} {y}' for x, y in sorted(e['rejected'].items(), key=lambda z: -z[1]))}.\n",
                  f"Without the cost limit (cannot be traded): {f3(e['all'].get('gross_r'))}R before costs over {e['all']['trades']} trades.\n",
                  f"Own $500 account: {a['pnl']:+.2f} dollars, {a['trades']} trades of {a['offered']} offered, largest fall ${a['dd']:.2f}{', stopped at the safety floor' if a['stopped'] else ''}.\n"]
        (out / f"{n}.md").write_text("\n".join(t))


def write_ranking(D, verdicts, out: Path):
    for k, d in D.items():
        ranking(d, verdicts, D).drop(columns="name").to_csv(out / f"ranking_{k}.csv", index=False, float_format="%.5g")


def dashboard(D, verdicts, out: Path):
    S = kit.load_all()
    style = re.search(r"<style>.*?</style>", (ROOT / "vestbot/platform/dashboard.html").read_text(), re.S)[0]
    d = dict(sets=D, names={k: v for k, v in SETS.items()}, order=kit.ORDER, look=sim.CFG["look"], min_trades=sim.CFG["min_trades"], updated=str(now_utc())[:16], verdicts=verdicts,
             engines={n: dict(title=s.config["title"], idea=s.config["idea"], rules=rules(n), primary=s.config["primary"], regimes=s.config["regimes"], status=status(n, D, verdicts[n]["verdict"])) for n, s in S.items()})
    txt = (Path(__file__).parent / "dashboard.html").read_text().replace("/*STYLE*/", style).replace("/*DATA*/null", json.dumps(d, default=float, separators=(",", ":")).replace("NaN", "null").replace("</", "<\\/"))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(txt)

"""Terminal command centre: `bot <command>`."""
from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import click
import numpy as np
import pandas as pd

from . import backtest as bt
from .config import ROOT, Config, ConfigError
from .data import CSVFeed, DataError, SyntheticFeed, htf_bias, load_csv, validate as check_data
from .storage import Store, now_utc
from .strategies import REGISTRY, detect, resolve

SIM_WARNING = "SIMULATED RANDOM-WALK DATA: these numbers test the software only and say nothing about any market."


def table(rows: list[dict], cols: list[str] | None = None, colors: dict | None = None):
    if not rows:
        click.echo("  (none)")
        return
    cols = cols or list(rows[0])
    fmt = lambda v: "" if v is None else (f"{v:.4g}" if isinstance(v, float) else str(v))
    cells = [[fmt(r.get(c)) for c in cols] for r in rows]
    w = [max(len(c), *(len(x[i]) for x in cells)) for i, c in enumerate(cols)]
    click.secho("  " + "  ".join(c.upper().ljust(w[i]) for i, c in enumerate(cols)), bold=True)
    for r, line in zip(rows, cells):
        txt = "  " + "  ".join(x.ljust(w[i]) for i, x in enumerate(line))
        click.secho(txt, fg=(colors or {}).get(next((str(r.get(k)) for k in ("status", "state", "outcome") if k in r), ""), None))


def ctx_objs():
    cfg = Config.load()
    return cfg, Store(cfg.path("bot.sqlite"))


def pid_alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except (OSError, TypeError):
        return False


def get_data(cfg, symbol, tf, data, synthetic, bars):
    """Returns (df, source). Never fabricates: without a file or --synthetic it fails."""
    if synthetic:
        click.secho(SIM_WARNING, fg="yellow")
        return SyntheticFeed().candles(symbol, tf, pd.Timestamp("2026-12-01", tz="UTC"), bars), "synthetic"
    if data:
        return load_csv(data).iloc[-bars:], f"file:{Path(data).name}"
    d = cfg.feed.get("dir", "data")
    try:
        return CSVFeed(d if os.path.isabs(d) else ROOT / d).candles(symbol, tf, now_utc(), bars), "csv-feed"
    except DataError as e:
        raise click.ClickException(f"{e}. Import real candles with `bot data import`, pass --data FILE, "
                                   f"or use --synthetic to exercise the software only.")


def htf_filter(df, tf, htf, sigs):
    bias = htf_bias(df, tf, htf)
    return [s for s in sigs if bias[s.bar] != -s.direction.sign]


@click.group()
def main():
    """vestbot - autonomous multi-strategy trading bot (paper mode by default; live locked)."""


# ------------------------------------------------------------------ service
@main.command()
@click.option("--foreground", is_flag=True, help="Run in this terminal instead of the background.")
def start(foreground):
    """Start the 24/7 service."""
    cfg, store = ctx_objs()
    hb = store.get("heartbeat") or {}
    if hb.get("status") == "running" and pid_alive(hb.get("pid")):
        raise click.ClickException(f"already running (pid {hb['pid']})")
    if foreground:
        from .daemon import main as run
        return run(cfg)
    out = open(cfg.path("daemon.out"), "a")
    p = subprocess.Popen([sys.executable, "-m", "vestbot.cli", "run"], stdout=out, stderr=out, start_new_session=True, cwd=ROOT)
    time.sleep(1.5)
    if p.poll() is not None:
        raise click.ClickException(f"service exited immediately - see {cfg.path('daemon.out')}")
    click.secho(f"started (pid {p.pid}) in {cfg.profile} mode. `bot status` to inspect, `bot stop` to stop.", fg="green")


@main.command()
def run():
    """Run the service in the foreground (what launchd executes)."""
    from .daemon import main as run_
    run_()


@main.command()
def stop():
    """Stop the service gracefully."""
    cfg, store = ctx_objs()
    hb = store.get("heartbeat") or {}
    if not pid_alive(hb.get("pid")) or hb.get("status") == "stopped":
        return click.echo("not running")
    os.kill(hb["pid"], signal.SIGTERM)
    click.echo(f"sent stop to pid {hb['pid']} (under launchd use `launchctl bootout` or it will be restarted)")


@main.command()
@click.argument("reason", default="manual kill")
def kill(reason):
    """EMERGENCY: block all new entries immediately (persists across restarts)."""
    cfg, store = ctx_objs()
    store.set("kill_switch", True)
    store.set("kill_reason", reason)
    click.secho("KILL SWITCH ON - no new entries. Open positions keep their stops. `bot unkill` to clear.", fg="red", bold=True)


@main.command()
@click.confirmation_option(prompt="Clear the kill switch and allow new entries?")
def unkill():
    """Clear the kill switch."""
    ctx_objs()[1].set("kill_switch", False)
    click.echo("kill switch cleared")


@main.command()
def pause():
    """Stop opening new trades (positions stay managed)."""
    ctx_objs()[1].set("paused", "paused by user")
    click.echo("new entries paused")


@main.command()
@click.option("--reviewed", is_flag=True, help="confirm you reviewed the losing trades (required after a losing streak)")
def resume(reviewed):
    """Resume entries after a pause. A losing-streak pause needs --reviewed."""
    from .risk import RiskManager
    cfg, store = ctx_objs()
    rm = RiskManager(cfg.risk_config, store)
    if rm.loss_streak() >= rm.cfg.max_consecutive_losses and not reviewed:
        table([{k: t[k] for k in ("closed_at", "instrument", "direction", "setup", "entry", "stop", "exit_price", "pnl", "r")}
               for t in store.closed_trades()[-rm.loss_streak():]])
        raise click.ClickException("paused after consecutive losses: review the trades above, then run `bot resume --reviewed`")
    rm.resume()
    click.echo("entries resumed; loss streak counter reset")


def paper_equity(cfg, store):
    from .execution import PaperBroker
    return PaperBroker(store, cfg.paper_start_balance, cfg.cost_model, cfg.instruments()).equity() if cfg.paper_start_balance else None


def health_report(cfg, store):
    hb = store.get("heartbeat") or {}
    age = (now_utc() - pd.Timestamp(hb["ts"])).total_seconds() if hb.get("ts") else None
    alive = hb.get("status") == "running" and pid_alive(hb.get("pid")) and age is not None and age < cfg.heartbeat_stale_seconds
    checks = [("service", alive, f"pid {hb.get('pid')} heartbeat {age:.0f}s ago" if age is not None else "never started"),
              ("kill switch", not store.get("kill_switch", False), store.get("kill_reason") or "off"),
              ("entries enabled", bool(store.get("entries_enabled", False)), "; ".join(store.get("reconcile_problems") or []) or ("reconciled" if store.get("entries_enabled") else "not reconciled yet (service not started)")),
              ("not paused", not store.get("paused"), store.get("paused") or "")]
    for sym in cfg.symbols:
        q = store.get(f"quality:{sym}") or {}
        checks.append((f"data {sym}", bool(q.get("ok")), q.get("summary", "no data seen yet")))
    return checks


@main.command()
def health():
    """Health checks. Exit code 1 if anything is failing."""
    cfg, store = ctx_objs()
    checks = health_report(cfg, store)
    for name, ok, detail in checks:
        click.secho(f"  {'OK  ' if ok else 'FAIL'} {name:<18} {detail}", fg="green" if ok else "red")
    sys.exit(0 if all(ok for _, ok, _ in checks) else 1)


@main.command()
def status():
    """Mode, service state, equity, switches."""
    cfg, store = ctx_objs()
    hb = store.get("heartbeat") or {}
    click.secho(f"vestbot  profile={cfg.profile}  timeframe={cfg.timeframe}  htf={cfg.htf}  symbols={cfg.symbols}", bold=True)
    from .vest_ui import live_lock_status
    click.secho(f"live execution: LOCKED ({len(live_lock_status(cfg))} unmet requirements - see `bot live-check`)", fg="yellow")
    if hb.get("feed_simulated"):
        click.secho("feed: " + SIM_WARNING, fg="yellow")
    for name, ok, detail in health_report(cfg, store):
        click.secho(f"  {'OK  ' if ok else 'FAIL'} {name:<18} {detail}", fg="green" if ok else "red")
    if cfg.paper_start_balance:
        eq = paper_equity(cfg, store)
        click.echo(f"  paper equity: {'cannot be priced' if eq is None else f'{eq:.2f}'} (start {cfg.paper_start_balance:.2f})")
    else:
        click.echo("  paper equity: not configured (set paper_start_balance; the balance is never guessed)")
    click.echo(f"  open trades: {len(store.open_trades())}   enabled setups: {len(store.get('enabled') or [])}")


@main.command("live-check")
def live_check():
    """Show what still blocks live execution."""
    from .vest_ui import live_lock_status
    reasons = live_lock_status(Config.load())
    for r in reasons:
        click.secho("  LOCKED: " + r, fg="red")
    if not reasons:
        click.secho("all recorded requirements met", fg="green")


# --------------------------------------------------------------- strategies
@main.command()
@click.option("--all", "show_all", is_flag=True, help="Include setups that are not implemented.")
def strategies(show_all):
    """List strategy setups and whether they are enabled."""
    cfg, store = ctx_objs()
    from .daemon import enabled_setups
    on = set(enabled_setups(store, cfg))
    rows = [{"setup": k, "status": "ENABLED" if k in on else ("disabled" if s.fn else s.status),
             "class": "experimental" if s.experimental and s.fn else "", "group": s.group if s.fn else "", "definition": s.desc[:78]}
            for k, s in sorted(REGISTRY.items()) if show_all or s.fn]
    table(rows, colors={"ENABLED": "green", "not_implemented": "red", "unsupported_data": "red", "filter": "cyan"})
    n = sum(1 for s in REGISTRY.values() if s.fn)
    click.echo(f"\n{n} implemented, {len(REGISTRY) - n} not implemented / unsupported / filter-only (use --all).")


@main.group()
def strategy():
    """Enable or disable a setup or a whole family."""


def _toggle(spec, on):
    cfg, store = ctx_objs()
    from .daemon import enabled_setups
    try:
        keys = resolve(spec)
    except KeyError as e:
        raise click.ClickException(str(e))
    if any(REGISTRY[k].fn is None for k in keys):
        raise click.ClickException(f"{spec} is {REGISTRY[keys[0]].status}: {REGISTRY[keys[0]].desc}")
    cur = set(enabled_setups(store, cfg))
    cur = cur | set(keys) if on else cur - set(keys)
    store.set("enabled", sorted(cur))
    click.echo(f"{'enabled' if on else 'disabled'} {len(keys)} setup(s): {', '.join(keys)}")


@strategy.command()
@click.argument("spec")
def enable(spec):
    _toggle(spec, True)


@strategy.command()
@click.argument("spec")
def disable(spec):
    _toggle(spec, False)


# ---------------------------------------------------------------- live views
@main.command()
@click.option("-n", default=20)
def signals(n):
    """Recent signals and what happened to them."""
    rows = ctx_objs()[1].q("SELECT ts, instrument, direction, setup, entry, stop, target, outcome, detail FROM signals ORDER BY id DESC LIMIT ?", (n,))
    for r in rows:
        r["ts"] = r["ts"][:19]
    table(rows, colors={"taken": "green"})


@main.command()
def positions():
    """Open positions with their verified protection state."""
    rows = ctx_objs()[1].open_trades()
    table([{k: r[k] for k in ("trade_id", "mode", "instrument", "direction", "qty", "entry", "stop", "target", "risk_money", "state")}
           | {"protected": "yes" if r["protected"] else "NO"} for r in rows], colors={"CRITICAL_UNPROTECTED": "red"})


@main.command()
def risk():
    """Risk limits, drawdown floors and current exposure."""
    cfg, store = ctx_objs()
    from .risk import RiskManager
    c = cfg.risk_config
    rm, now, eq = RiskManager(c, store), now_utc(), paper_equity(cfg, store)
    open_ = store.open_trades()
    orisk = sum(t["risk_money"] or 0 for t in open_)
    m = lambda x: f"${x:.2f}" if x is not None else "unknown"
    of = lambda f: m(eq * f) if eq else "equity unknown"
    if cfg.account:
        click.secho(f"account: {cfg.account.get('type', '?')}, baseline {m(c.account_start)}", bold=True)
    start = store.get(f"day_start_equity:{now.date()}")
    lims = [x for x in (c.max_daily_loss_money, c.max_daily_loss * (start or eq) if c.max_daily_loss is not None and (start or eq) else None) if x is not None]
    label = "confirmed" if c.drawdown_confirmed else "UNVERIFIED (fixed or trailing not confirmed)"
    table([{"limit": "current equity", "setting": "", "now": m(eq)},
           {"limit": "default risk per trade", "setting": f"{c.risk_per_trade:.2%}", "now": of(c.risk_per_trade)},
           {"limit": "risk ceiling per trade", "setting": f"{c.max_risk_per_trade:.2%}", "now": of(c.max_risk_per_trade)},
           {"limit": "combined open risk", "setting": f"{c.max_open_risk:.2%} = {of(c.max_open_risk)}", "now": f"${orisk:.2f} open"},
           {"limit": "open positions", "setting": str(c.max_positions), "now": str(len(open_))},
           {"limit": "daily loss (UTC day)", "setting": m(min(lims)) if lims else "none", "now": f"${start - eq:.2f} lost today" if start and eq else "no day started"},
           {"limit": "consecutive losses", "setting": str(c.max_consecutive_losses), "now": str(rm.loss_streak())},
           {"limit": "leverage", "setting": f"{c.max_leverage:g}x", "now": ""},
           {"limit": "internal safety floor", "setting": m(c.internal_floor), "now": "provisional assumption, not a Vest rule"},
           {"limit": "platform floor", "setting": m(c.platform_floor), "now": f"{label}; {c.drawdown_method} assumed" if not c.drawdown_confirmed else label},
           {"limit": "kill switch", "setting": "", "now": "ON: " + str(store.get("kill_reason")) if rm.killed else "off"}])
    click.echo("\nThe bot's limits are independent safeguards, stricter than Vest's published rules.")


@main.command()
@click.option("--mode", default=None, help="paper or live")
def report(mode):
    """Performance of recorded (paper) trades."""
    cfg, store = ctx_objs()
    rows = [t for t in store.closed_trades() if t["r"] is not None and (not mode or t["mode"] == mode)]
    if not rows:
        return click.echo("no closed trades recorded yet")
    tr = [SimpleNamespace(r=t["r"], bars=0, setup=t["setup"], instrument=t["instrument"],
                          entry_time=pd.Timestamp(t["opened_at"]), exit_time=pd.Timestamp(t["closed_at"])) for t in rows]
    m = bt.metrics(tr, cfg.min_sample)
    m["net_pnl"] = sum(t["pnl"] for t in rows)
    if (store.get("heartbeat") or {}).get("feed_simulated"):
        click.secho(SIM_WARNING, fg="yellow")
    table([{"metric": k, "value": v} for k, v in m.items() if k != "avg_holding_bars"])
    click.secho("\nby setup", bold=True)
    table([{"setup": k, **v} for k, v in bt.breakdown(tr, "setup").items()])


# ------------------------------------------------------------------ research
def research_opts(f):
    for o in reversed([click.option("--strategy", "-s", "spec", required=True, help="family (ict) or setup (ict.fvg)"),
                       click.option("--symbol", default=None), click.option("--tf", default=None),
                       click.option("--data", type=click.Path(exists=True), help="CSV of real candles"),
                       click.option("--synthetic", is_flag=True, help="software test on random-walk data"),
                       click.option("--bars", default=20000), click.option("--htf-filter", is_flag=True,
                                                                           help="only trade with the higher-timeframe bias")]):
        f = o(f)
    return f


def _prep(cfg, spec, symbol, tf, data, synthetic, bars):
    symbol, tf = symbol or (cfg.symbols[0] if cfg.symbols else "SIM-PERP"), tf or cfg.timeframe
    df, source = get_data(cfg, symbol, tf, data, synthetic, bars)
    q = check_data(df, tf)
    click.echo(f"data: {symbol} {tf} {source}: {q.summary()}  [{df.index[0]} .. {df.index[-1]}]")
    if q.bad_rows:
        raise click.ClickException("data has invalid OHLC rows - fix it before backtesting")
    costs = cfg.costs_for(symbol)
    if source != "synthetic":
        from .registry import FeeBook, load_data_registry
        e = load_data_registry().get(symbol)
        if e:
            costs = FeeBook().costs(e["vest_symbol"])
            click.secho(f"data class: {e['classification']} ({e['provider_symbol']} standing in for {e['vest_symbol']}); fees from config/fees.json", fg="yellow")
        else:
            click.secho("data class: UNREGISTERED - not in config/data_registry.json", fg="red")
    if costs.is_zero:
        click.secho("WARNING: all trading costs are zero in the config - results are overstated.", fg="yellow")
    elif not cfg.costs_verified:
        click.secho("note: trading costs are assumptions, not verified Vest fees.", fg="yellow")
    try:
        keys = resolve(spec)
    except KeyError as e:
        raise click.ClickException(str(e))
    return symbol, tf, df, source, costs, [k for k in keys if REGISTRY[k].fn]


def _signals(key, df, symbol, tf, cfg, use_htf):
    with np.errstate(all="ignore"):
        s = detect(key, df, symbol, tf)
    return htf_filter(df, tf, cfg.htf, s) if use_htf else s


def _save(cfg, name, df_out):
    p = cfg.path("..", "reports").resolve()
    p.mkdir(exist_ok=True)
    f = p / f"{name}_{now_utc():%Y%m%d_%H%M%S}.csv"
    df_out.to_csv(f, index=False)
    click.echo(f"saved {f}")


BT_COLS = ["setup", "trades", "win_rate", "avg_win_r", "avg_loss_r", "expectancy_r", "net_r", "profit_factor", "max_drawdown_r",
           "sharpe", "sortino", "recovery_factor", "max_consecutive_losses", "avg_holding_bars", "trades_per_day", "status"]
STATUS_COLORS = {"INSUFFICIENT DATA": "yellow", "NEGATIVE EXPECTANCY": "red", "POSITIVE EXPECTANCY (in-sample only)": "green"}


@main.command()
@research_opts
@click.option("--rr", type=float, default=None, help="fixed reward:risk (default: each setup's own)")
@click.option("--breakdown", "show_bd", is_flag=True, help="per session / regime tables")
@click.option("--breakeven", type=float, default=None)
@click.option("--trail-atr", type=float, default=None)
@click.option("--partial", type=float, default=None, help="take half off at this many R")
def backtest(spec, symbol, tf, data, synthetic, bars, htf_filter, rr, show_bd, breakeven, trail_atr, partial):
    """Backtest each setup independently."""
    cfg, store = ctx_objs()
    symbol, tf, df, source, costs, keys = _prep(cfg, spec, symbol, tf, data, synthetic, bars)
    exits = bt.ExitRules(breakeven, trail_atr, partial)
    reg, rows = bt.regimes(df), []
    for k in keys:
        tr = bt.simulate(df, _signals(k, df, symbol, tf, cfg, htf_filter), rr, costs, tf, exits, regime=reg)
        m = bt.metrics(tr, cfg.min_sample, cfg.paper_start_balance, cfg.risk_config.risk_per_trade)
        rows.append({"setup": k, **m})
        if source != "synthetic":
            store.save_backtest(k, symbol, tf, rr or REGISTRY[k].default_rr, source, m)
        if show_bd and tr:
            for attr in ("session", "regime", "direction"):
                click.secho(f"\n{k} by {attr}", bold=True)
                table([{attr: a, **v} for a, v in bt.breakdown(tr, attr).items()])
    click.echo()
    table(rows, BT_COLS, STATUS_COLORS)
    click.echo(f"\nR is net of costs. Minimum sample {cfg.min_sample} trades; in-sample results are not evidence of an edge - run `bot optimize`.")
    _save(cfg, f"backtest_{spec}_{symbol}_{tf}", pd.DataFrame(rows))


@main.command()
@research_opts
@click.option("--train-bars", default=4000)
@click.option("--test-bars", default=1000)
def optimize(spec, symbol, tf, data, synthetic, bars, htf_filter, train_bars, test_bars):
    """R:R sweep 0.5R-5R with train / validation / out-of-sample split and walk-forward."""
    cfg, _ = ctx_objs()
    symbol, tf, df, source, costs, keys = _prep(cfg, spec, symbol, tf, data, synthetic, bars)
    summary, sweeps = [], []
    for k in keys:
        sig = _signals(k, df, symbol, tf, cfg, htf_filter)
        res = bt.optimize(df, sig, costs, tf, min_sample=cfg.min_sample)
        t = res["train_table"]
        t.insert(0, "setup", k)
        sweeps.append(t)
        wf = bt.walk_forward(df, sig, costs, tf, train_bars, test_bars)
        wm = bt.metrics(wf["trades"], cfg.min_sample)
        seg = res["segments"]
        summary.append({"setup": k, "chosen_rr": res["chosen_rr"],
                        "train_exp_r": seg.get("train", {}).get("expectancy_r"), "train_n": seg.get("train", {}).get("trades"),
                        "val_exp_r": seg.get("validation", {}).get("expectancy_r"), "val_n": seg.get("validation", {}).get("trades"),
                        "oos_exp_r": seg.get("out_of_sample", {}).get("expectancy_r"), "oos_n": seg.get("out_of_sample", {}).get("trades"),
                        "wf_exp_r": wm.get("expectancy_r"), "wf_n": wm["trades"], "status": res["verdict"]})
    if len(keys) == 1:
        click.secho("\nR:R sweep on the TRAINING slice only", bold=True)
        table(sweeps[0].to_dict("records"), colors=STATUS_COLORS)
    click.secho("\nselection on train; validation / out-of-sample / walk-forward never used for selection", bold=True)
    table(summary)
    _save(cfg, f"optimize_{spec}_{symbol}_{tf}", pd.DataFrame(summary))
    _save(cfg, f"rr_sweep_{spec}_{symbol}_{tf}", pd.concat(sweeps))


@main.command()
@click.argument("specs", nargs=-1, required=True)
@click.option("--symbol", default=None)
@click.option("--tf", default=None)
@click.option("--data", type=click.Path(exists=True))
@click.option("--synthetic", is_flag=True)
@click.option("--bars", default=20000)
@click.option("--rr", "rrs", multiple=True, type=float, help="repeatable, e.g. --rr 2 --rr 3")
def compare(specs, symbol, tf, data, synthetic, bars, rrs):
    """Compare families/setups side by side (optionally at several R:R)."""
    cfg, _ = ctx_objs()
    rows = []
    for spec in specs:
        symbol_, tf_, df, source, costs, keys = _prep(cfg, spec, symbol, tf, data, synthetic, bars)
        reg = bt.regimes(df)
        for rr in (rrs or (None,)):
            per = [bt.metrics(bt.simulate(df, _signals(k, df, symbol_, tf_, cfg, False), rr, costs, tf_, regime=reg), cfg.min_sample) for k in keys]
            ok = [m for m in per if m["trades"]]
            n = sum(m["trades"] for m in ok)
            rows.append({"strategy": spec, "rr": rr or "default", "setups": len(keys), "trades": n,
                         "expectancy_r": sum(m["expectancy_r"] * m["trades"] for m in ok) / n if n else None,
                         "net_r": sum(m["net_r"] for m in ok),
                         "positive_setups": sum(1 for m in ok if m["expectancy_r"] > 0 and "INSUFFICIENT" not in m["status"]),
                         "worst_drawdown_r": max((m["max_drawdown_r"] for m in ok), default=None),
                         "status": "INSUFFICIENT DATA" if n < cfg.min_sample else "OK"})
    click.echo()
    table(rows, colors=STATUS_COLORS)
    click.echo("\nEach setup is simulated independently; rows pool those independent results. A larger R:R is not automatically better.")
    _save(cfg, "compare_" + "_".join(specs), pd.DataFrame(rows))


# ---------------------------------------------------------------------- data
@main.group()
def data():
    """Import and validate historical candles."""


def _show_report(rep):
    d = rep.to_dict()
    table([{"check": k, "result": v} for k, v in d.items() if k not in ("errors", "warnings", "gap_list", "ok", "source")])
    for t, n in rep.gap_list[:10]:
        click.echo(f"  gap: {n} candle(s) missing after {t}")
    for w in rep.warnings:
        click.secho(f"  WARNING: {w}", fg="yellow")
    for e in rep.errors:
        click.secho(f"  ERROR: {e}", fg="red")


def _import(path, symbol, tf, tz):
    from .importer import import_csv
    try:
        return import_csv(path, tf, tz, symbol)
    except DataError as e:
        raise click.ClickException(f"{path}: {e}")


@data.command("import")
@click.argument("paths", type=click.Path(exists=True), nargs=-1, required=True)
@click.option("--symbol", default=None, help="default: from the file name SYMBOL_tf.csv")
@click.option("--tf", default=None, type=click.Choice(list(bt.TF_MINUTES)))
@click.option("--tz", default=None, help="time zone of the file if it has none, e.g. Europe/London")
def data_import(paths, symbol, tf, tz):
    """Validate candle CSVs and store them in the feed directory (see docs/DATA.md)."""
    from .importer import save
    cfg, failed = Config.load(), 0
    d = cfg.feed.get("dir", "data")
    out = Path(d if os.path.isabs(d) else ROOT / d)
    for path in paths:
        click.secho(f"\n{path}", bold=True)
        df, rep = _import(path, symbol, tf, tz)
        if not rep.symbol:
            rep.errors.append("no symbol: name the file SYMBOL_tf.csv or pass --symbol")
        _show_report(rep)
        if not rep.ok:
            failed += 1
            click.secho("  NOT imported", fg="red")
            continue
        click.secho(f"  wrote {save(df, out, rep.symbol, rep.timeframe)}", fg="green")
    if failed:
        sys.exit(1)


@data.command("validate")
@click.argument("path", type=click.Path(exists=True))
@click.option("--tf", default=None, type=click.Choice(list(bt.TF_MINUTES)))
@click.option("--tz", default=None)
def data_validate(path, tf, tz):
    """Check a candle CSV without importing it."""
    rep = _import(path, None, tf, tz)[1]
    _show_report(rep)
    sys.exit(0 if rep.ok else 1)


@data.command("fetch")
@click.argument("symbols", nargs=-1, required=True)
@click.option("--tf", default="5m", type=click.Choice(list(bt.TF_MINUTES)))
@click.option("--start", required=True, help="YYYY-MM")
@click.option("--end", required=True, help="YYYY-MM")
def data_fetch(symbols, tf, start, end):
    """Download Binance USDT-M futures candles (a PROXY, not Vest prices), e.g. BTCUSDT."""
    from .corporate import adjust_file
    from .importer import save
    from .sources import binance_um
    d = Config.load().feed.get("dir", "data")
    out = Path(d if os.path.isabs(d) else ROOT / d)
    for s in symbols:
        df, rep, missing = binance_um(s, tf, start, end, out / "cache")
        rep.symbol = f"BINANCE-{s}"
        _show_report(rep)
        if missing:
            click.secho(f"  months not available: {missing}", fg="yellow")
        if rep.ok:
            path = save(df, out, rep.symbol, tf)
            n, odd = adjust_file(path, rep.symbol)
            click.echo(f"  wrote {path}" + (f" ({n} split adjusted)" if n else ""))
            if odd:
                click.secho(f"  POSSIBLE UNREGISTERED SPLIT (config/corporate_actions.json): {odd}", fg="red")
            f = out / "import_reports.json"
            all_ = json.loads(f.read_text()) if f.exists() else {}
            all_[f"{rep.symbol}_{tf}"] = rep.to_dict() | {"missing_months": missing}
            f.write_text(json.dumps(all_, indent=1))


@main.command()
@click.option("--tfs", default="5m,15m,30m,1h,4h,1d", help="comma separated")
@click.option("--out", default=None, help="output directory (default reports/validation_<time>)")
@click.option("--workers", default=4)
def validate(tfs, out, workers):
    """Full real-data validation of every implemented setup, then all reports.

    Uses the symbols and costs of the active config (e.g. VESTBOT_CONFIG=config/research.json)."""
    from . import report as rp, research
    cfg = Config.load()
    d = cfg.feed.get("dir")
    if cfg.feed.get("type") != "csv":
        raise click.ClickException("validation needs a csv feed of real candles; the active config uses " + str(cfg.feed.get("type")))
    d = Path(d if os.path.isabs(d) else ROOT / d)
    ds = []
    for sym in cfg.symbols:
        for tf in tfs.split(","):
            have = [t for t in bt.TF_MINUTES if bt.TF_MINUTES[t] <= bt.TF_MINUTES[tf] and (d / f"{sym}_{t}.csv").exists()]
            if not have:
                click.secho(f"no data for {sym} {tf} - skipped", fg="yellow")
                continue
            # longest history wins among files that can produce this timeframe
            base = max(have, key=lambda t: (d / f"{sym}_{t}.csv").stat().st_size * bt.TF_MINUTES[t])
            ds.append((sym, tf, d / f"{sym}_{base}.csv", base))
    if not ds:
        raise click.ClickException("no real data files found - see docs/DATA.md")
    out = Path(out) if out else ROOT / "reports" / f"validation_{now_utc():%Y%m%d_%H%M%S}"
    inst = cfg.instruments()
    unknown = [v for v in cfg.proxy_for.values() if v not in inst]
    if unknown:
        raise click.ClickException(f"proxy_for names unknown instruments: {unknown}")
    from .registry import FeeBook, load_data_registry, classify
    reg, fees = load_data_registry(), FeeBook()
    for s in cfg.symbols:
        e = classify(s, reg)
        if cfg.proxy_for.get(s, s) != e["vest_symbol"]:
            raise click.ClickException(f"{s}: config says {cfg.proxy_for.get(s, s)}, data registry says {e['vest_symbol']}")
    hours = {s: inst[cfg.proxy_for.get(s, s)] for s in cfg.symbols if cfg.proxy_for.get(s, s) in inst}
    for s in [s for s, i in hours.items() if i.trading_hours is None]:
        click.secho(f"{s}: trading hours unknown, all candles kept", fg="yellow")
        del hours[s]
    for cls in sorted({reg[s]["classification"] for s in cfg.symbols}):     # one directory, one ranking per class
        part = [x for x in ds if reg[x[0]]["classification"] == cls]
        if not part:
            continue
        o = out / cls.lower()
        click.secho(f"{cls}: {len(part)} datasets", bold=True)
        research.run(part, {x[0]: fees.costs(reg[x[0]]["vest_symbol"]) for x in part}, cfg.min_sample, o, workers=workers, log=click.echo,
                     hours=hours, classification=cls)
        if (d / "import_reports.json").exists():
            keep = {k: v for k, v in json.loads((d / "import_reports.json").read_text()).items() if k.rsplit("_", 1)[0] in {x[0] for x in part}}
            (o / "import_reports.json").write_text(json.dumps(keep, indent=1))
        click.secho(f"reports: {rp.build(o)}", fg="green")


@data.command("registry")
def data_registry():
    """Every registered dataset, its class, and the coverage measured from the files."""
    from .registry import load_data_registry
    d = Config.load().feed.get("dir", "data")
    d = Path(d if os.path.isabs(d) else ROOT / d)
    f = d / "import_reports.json"
    reps = json.loads(f.read_text()) if f.exists() else {}
    rows = []
    for s, e in load_data_registry().items():
        r = next((v for k, v in reps.items() if k == f"{s}_5m"), {})
        rows.append({"vest": e["vest_symbol"], "data": s, "class": e["classification"], "first": r.get("first", "not downloaded")[:10],
                     "last": r.get("last", "")[:10], "rows": r.get("rows_kept"), "missing": r.get("missing_candles"), "ok": r.get("ok")})
    table(rows)


@main.command()
def instruments():
    """Instrument registry and which specifications are still missing."""
    table([{"symbol": i.symbol, "class": i.asset_class, "status": i.status, "funded_lev": i.max_leverage, "taker_bps": i.commission_bps, "verified": i.verified, "live_ready": i.live_ready(),
            "missing": ", ".join(i.missing_specs()) or "-"} for i in Config.load().instruments().values()])
    click.echo("\nOnly rows marked verified (copied from Vest's own specifications) with nothing missing can be used in live mode.")


# ------------------------------------------------------------------ ten-system platform
@main.group()
def platform():
    """Ten independent trading systems in paper mode, with a shared-account simulation."""


def _phome():
    h = Config.load().path("platform")
    h.mkdir(parents=True, exist_ok=True)
    return h


def _manual(home, set_=None):
    f = home / "manager.json"
    cur = json.loads(f.read_text()) if f.exists() else {}
    if set_ is not None:
        cur.update(set_)
        cur = {k: v for k, v in cur.items() if v}
        f.write_text(json.dumps(cur, indent=1))
    return cur


@platform.command("update")
@click.option("--offline", is_flag=True, help="Replay the candles already downloaded.")
@click.option("--out", default=None, help="report directory (default var/platform/report)")
def platform_update(offline, out):
    """Download finished days, paper trade all ten systems, rebuild reports and dashboards."""
    from .platform import report as rp, runner, update as up
    home = _phome()
    dev, src = home / "development.pkl", ROOT / "data"
    if not offline:
        up.prepare()
    if not dev.exists() or any(f.stat().st_mtime > dev.stat().st_mtime for f in src.glob("*_5m.csv")):
        click.echo("replaying the retired history for comparison")
        tr, errs, _ = runner.run("development", log=click.echo)
        if errs:
            raise click.ClickException(f"development run failed: {errs[0]}")
        tr.to_pickle(dev)
    fi = home / "fetch.json"
    tr, errs, cov, problems, info = up.update(home / "ledger", not offline, log=click.echo)
    if info:
        fi.write_text(json.dumps(info))
    info = info or json.loads(fi.read_text())
    for e in errs:
        click.secho(f"SYSTEM ERROR {e[0]} {e[1]} {e[2]}: {e[3]}", fg="red")
    for x in problems:
        click.secho(f"LEDGER MISMATCH {x}", fg="red")
    o = Path(out) if out else home / "report"
    r = rp.build(pd.read_pickle(dev), tr, cov, now_utc(), o, _manual(home), info)
    (home / "last_report").write_text(str(o.resolve()))
    _platform_tables(o)
    click.secho(f"dashboards: {o / 'dashboards' / 'index.html'}", fg="green")
    if errs or problems:
        sys.exit(1)


def _platform_tables(o):
    st, h, c = (pd.read_csv(o / f"{x}.csv") for x in ("manager", "hypotheses", "systems"))
    c = c[c.period == "prospective"].set_index("system")
    table([{"system": s.system, "status": s.status, "trades": s.trades, "gross_r": c.gross_expectancy.get(s.system), "net_r": c.net_expectancy.get(s.system),
            "hypothesis": h.set_index("system").verdict[s.system]} for s in st.itertuples()])


@platform.command("status")
def platform_status():
    """Systems, pauses and hypothesis verdicts from the last update."""
    from .platform import freeze
    c = freeze.changed()
    click.echo("rules: " + ("NOT FROZEN" if c is None else "frozen and unchanged" if not c else f"CHANGED SINCE THE FREEZE: {c}"))
    ptr = _phome() / "last_report"
    o = Path(ptr.read_text()) if ptr.exists() else _phome() / "report"
    if not (o / "manager.csv").exists():
        raise click.ClickException("no results yet: run `bot platform update`")
    _platform_tables(o)
    a = pd.read_csv(o / "accounts.csv")
    table(a[(a.period == "prospective")][["account", "kind", "trades", "pnl", "end", "max_drawdown", "halted_at"]].to_dict("records"))
    click.echo("Vest drawdown calculation: UNVERIFIED. Live execution: disabled.")


@platform.command("pause")
@click.argument("system")
@click.argument("reason", default="paused by the owner")
def platform_pause(system, reason):
    """Keep SYSTEM out of the shared account from the next update. Its own paper record continues."""
    from .platform.base import SYSTEMS
    if system not in SYSTEMS:
        raise click.ClickException(f"unknown system; choose from {', '.join(SYSTEMS)}")
    _manual(_phome(), {system: f"{now_utc():%Y-%m-%dT%H:%M:%SZ} {reason}"})
    click.echo(f"{system} paused")


@platform.command("unpause")
@click.argument("system")
def platform_unpause(system):
    """Lift a manual pause. Pauses set by the risk or quality rules stay."""
    _manual(_phome(), {system: None})
    click.echo(f"manual pause of {system} lifted")


@main.group()
def scalp():
    """SCALPER_5S_15S: independent 5-second scalper. Paper only."""


def _scalp_frozen():
    from .scalper import plan
    c = plan.changed()
    return "NOT FROZEN" if c is None else f"FROZEN FILES CHANGED: {c}" if c else "rules and test plan frozen"


@scalp.command("start")
@click.option("--markets", default=None, help="comma separated, e.g. BTCUSDT,ETHUSDT (default depends on the source)")
@click.option("--exit", "exit_name", type=click.Choice(["1R", "1.5R", "2R", "TIME90"]), default="1.5R", show_default=True)
@click.option("--delay", type=click.Choice(["250", "500", "1000"]), default="500", show_default=True, help="simulated order delay in ms")
@click.option("--source", type=click.Choice(["ws", "rest", "coinbase"]), default="ws", show_default=True, help="ws, rest: Binance futures. coinbase: crypto spot quotes, about 7 s behind, where Binance is not available")
@click.option("--replay", default=None, metavar="DATE", help="play a stored day (YYYY-MM-DD) through the same engine instead of live data")
@click.option("--seconds", type=int, default=None, help="stop after this many seconds")
@click.option("--foreground", is_flag=True)
def scalp_start(markets, exit_name, delay, source, replay, seconds, foreground):
    """Start the paper service (real market data, simulated fills)."""
    from .scalper import data as sd, service as sv
    base = {"ws": "BTCUSDT,ETHUSDT,SOLUSDT,HYPEUSDT,ZECUSDT,XAUUSDT,NVDAUSDT", "rest": "BTCUSDT,ETHUSDT,HYPEUSDT,ZECUSDT,XAUUSDT"}
    M = [m.strip().upper() for m in (markets or base.get(source) or ",".join(sv.PAIRS)).split(",") if m.strip()]
    if replay:
        days = [d for m in M for d in [sd.load(m, replay, "quote") or sd.load(m, replay, "trade")] if d]
        if not days:
            raise click.ClickException(f"no stored tick data for {replay}; run `bot scalp backtest --fetch --start {replay} --end {replay}`")
        s = sv.Service([d.symbol for d in days], exit_name, int(delay), replay=True)
        s.run_id = f"replay {replay} {s.run_id}"
        with s.db.c:
            s.db.c.execute("DELETE FROM ev WHERE run=?", (s.run_id,))
        s.play(days)
        click.echo(f"replayed {replay} on {', '.join(d.symbol for d in days)} ({'quotes' if all(d.mode == 'quote' for d in days) else 'trade prices, INDICATIVE ONLY'})")
        return _scalp_paper(s.db.events(run=s.run_id))
    if source == "ws":
        try:
            import websockets  # noqa: F401
        except ImportError:
            raise click.ClickException("the websocket source needs `pip install -e .[scalp]` (or use --source rest)")
    db = sv.DB()
    hb = db.get("heartbeat") or {}
    if hb.get("status") == "running" and pid_alive(hb.get("pid")):
        raise click.ClickException(f"already running (pid {hb['pid']})")
    if foreground or seconds:
        s = sv.Service(M, exit_name, int(delay), recorder=sv.Recorder(sd.DIR / ("live_coinbase" if source == "coinbase" else "live")))
        s.run_id += f" {source}"
        s.start(source, seconds)
        return click.echo(f"stopped. {s.n}" + (f" last error: {s.err}" if s.err else ""))
    sv.Service(M, exit_name, int(delay))                            # fails here, visibly, if the configuration is wrong
    args = [sys.executable, "-m", "vestbot.cli", "scalp", "start", "--foreground", "--markets", ",".join(M), "--exit", exit_name, "--delay", delay, "--source", source]
    out = open(sv.HOME / "service.out", "a")
    p = subprocess.Popen(args, stdout=out, stderr=out, start_new_session=True, cwd=ROOT)
    for _ in range(24):
        time.sleep(0.5)
        hb = db.get("heartbeat") or {}
        if p.poll() is not None:
            raise click.ClickException(f"service exited - see {sv.HOME / 'service.out'}")
        if hb.get("pid") == p.pid and (hb.get("error") or hb.get("last_data")):
            break
    if hb.get("last_data") and not hb.get("error"):
        return click.secho(f"started (pid {p.pid}), PAPER only. Each market needs 30 minutes of candles before its first signal; `bot scalp status` shows progress.", fg="green")
    click.secho(f"started (pid {p.pid}) but there is NO LIVE DATA, so it cannot trade: {hb.get('error')}. It keeps retrying; `bot scalp stop` ends it.", fg="red")


@scalp.command("stop")
def scalp_stop():
    """Stop the paper service. An open simulated position is closed at the real quote first."""
    from .scalper import service as sv
    db = sv.DB()
    hb = db.get("heartbeat") or {}
    if hb.get("status") != "running" or not pid_alive(hb.get("pid")):
        return click.echo("not running")
    os.kill(hb["pid"], signal.SIGTERM)
    for _ in range(80):
        time.sleep(0.1)
        if (db.get("heartbeat") or {}).get("status") == "stopped":
            return click.echo("stopped")
    click.echo(f"stop sent to pid {hb['pid']}, still closing down")


@scalp.command("status")
def scalp_status():
    """Service state, data freshness, account and limits."""
    from .scalper import service as sv
    from .scalper.account import limits
    from .scalper.engine import CFG
    db, L = sv.DB(), limits()
    hb, a, p = db.get("heartbeat") or {}, db.get("account") or {}, db.get("position")
    up = hb.get("status") == "running" and pid_alive(hb.get("pid"))
    click.secho("SCALPER_5S_15S  PAPER ONLY, no live execution exists in this module", bold=True)
    click.echo(f"  rules      {_scalp_frozen()}")
    click.echo(f"  service    {'running, pid ' + str(hb['pid']) + ', ' + hb['run'] if up else 'not running'}")
    if up:
        age = (time.time() * 1000 - hb["last_data"]) / 1000 if hb.get("last_data") else None
        click.secho(f"  data       {'NO LIVE DATA' if age is None else f'last event {age:.1f}s ago'}{'  error: ' + hb['error'] if hb.get('error') else ''}", fg="red" if age is None or age > 10 else "green")
        table([dict(market=m, candles=n, ready="yes" if n >= 3 * CFG["warmup_15s"] + 3 else "warming up", spread_bps=hb["spreads"].get(m)) for m, n in hb["warm"].items()])
    eq = a.get("equity", L["start"])
    click.echo(f"  equity     ${eq:.2f}  (safety floor ${L['floor']:.2f}, provisional; official drawdown rule UNVERIFIED)")
    click.echo(f"  state      {'EMERGENCY STOP' if a.get('stopped') else a.get('paused') or 'entries allowed'}")
    click.echo(f"  position   {'%s %s at %s, stop %s' % (p['symbol'], 'long' if p['side'] > 0 else 'short', p['entry'], p['stop']) if p else 'none'}")
    click.echo(f"  cost limit {CFG['max_cost_r']}R per trade (EXPERIMENTAL)")


@scalp.command("resume")
@click.confirmation_option(prompt="Have you reviewed the two losing trades (`bot scalp report`)?")
def scalp_resume():
    """Lift the two-loss pause after your review. The emergency stop cannot be lifted here."""
    from .scalper import service as sv
    db = sv.DB()
    hb = db.get("heartbeat") or {}
    if hb.get("status") == "running" and pid_alive(hb.get("pid")):
        db.set("resume", True)
    elif (a := db.get("account")):
        db.set("account", a | {"paused": None, "streak": 0})
    click.echo("pause lifted")


@scalp.command("signals")
@click.option("-n", default=20)
def scalp_signals(n):
    """Latest signals, with the reason when one was refused."""
    from .scalper import service as sv
    table([dict(time=str(pd.Timestamp(e["time"], unit="ms"))[:19], market=e["symbol"], side="long" if e["side"] > 0 else "short", cost_r=e.get("cost_r"), latency_ms=e["signal_latency_ms"],
                result=e["reason"] or "ACCEPTED") for e in sv.DB().events("signal", limit=n)])


def _scalp_paper(ev):
    from .scalper.report import paper
    r = paper(ev)
    click.echo(f"  signals {r['signals']}, entries {r['entries']}, exits {r['exits']}, missed {r['missed']}, duplicates {r['duplicates']}, lost {r['lost']}")
    for k, v in sorted(r["refused"].items(), key=lambda x: -x[1]):
        click.echo(f"    refused {v:5d}  {k}")
    if r["exits"]:
        click.echo(f"  P&L ${r['pnl']:+.2f}, win rate {r['win_rate']:.0%}, gross {r['gross_r']:+.3f}R, net {r['net_r']:+.3f}R per trade, average hold {r['hold_s']:.0f}s")
        table(r["quality"])


@scalp.command("report")
def scalp_report():
    """Paper results and execution quality, then the latest backtest."""
    from .scalper import service as sv
    click.secho("Live paper trading", bold=True)
    _scalp_paper(sv.DB().events())
    f = sv.HOME / "backtest" / "latest.json"
    if f.exists():
        d = json.loads(f.read_text())
        click.secho(f"\nLast backtest: {d['title']}", bold=True)
        click.secho(f"  {d['label']}", fg="yellow")
        table(d["versions"], ["entry", "exit", "trades", "win_rate", "hold_s", "gross_r", "mid_r", "net_r", "t", "profit_factor", "cost_r"])
        click.echo(f"  all tables: {d['dir']}")


@scalp.command("backtest")
@click.option("--mode", type=click.Choice(["trade", "quote"]), default="trade", show_default=True, help="quote: real bid/ask (2023-24, BTC ETH SOL). trade: executed prices, indicative only")
@click.option("--start", default="2026-11-01", show_default=True)
@click.option("--end", default="2026-11-30", show_default=True)
@click.option("--markets", default=None)
@click.option("--fetch", is_flag=True, help="download missing days first")
@click.option("--view", type=click.Choice(["quote", "trade", "trades of quote days"]), default=None, hidden=True)
@click.option("--out", default=None)
def scalp_backtest(mode, start, end, markets, fetch, view, out):
    """Replay stored tick data through all four exits, four delays and matched random entries."""
    from .scalper import backtest as sb, data as sd, plan, report as sr, service as sv
    from .scalper.engine import CFG
    M = [m.strip().upper() for m in markets.split(",")] if markets else list(CFG["markets"])
    if end >= sd.UNSEEN:
        plan.require_frozen()
    if fetch:
        for m in M:
            for d in pd.date_range(start, end):
                if sd.build(m, str(d.date()), mode) is None:
                    click.echo(f"  not in the archive: {m} {d.date()} {mode}")
    days = [(m, d, mode, view or mode) for m, d in sb.files(mode, start, end) if m in M]
    if not days:
        raise click.ClickException("no stored days match; add --fetch")
    T, info, plans = sb.run(days)
    o = Path(out) if out else sv.HOME / "backtest" / f"{view or mode}_{start}_{end}".replace(" ", "_")
    o.mkdir(parents=True, exist_ok=True)
    tb = sr.tables(T) if len(T) else {}
    tb["signals"] = sr.funnel(info)
    if view != "trades of quote days":
        tb["account"] = sr.accounts(plans)
    for k, v in tb.items():
        v.to_csv(o / f"{k}.csv", index=False, float_format="%.5g")
    label = "REAL BID/ASK, Binance not Vest" if (view or mode) == "quote" else "INDICATIVE ONLY: no bid/ask data, executed trade prices from Binance, not Vest"
    if end < sd.UNSEEN:
        label += "; retired data, cannot confirm anything"
    title = f"{len(days)} market-days, {start} to {end}"
    sv.HOME.mkdir(parents=True, exist_ok=True)
    (sv.HOME / "backtest").mkdir(exist_ok=True)
    (sv.HOME / "backtest" / "latest.json").write_text(json.dumps(dict(title=title, label=label, dir=str(o), versions=json.loads(tb["versions"].to_json(orient="records")) if len(T) else [])))
    if len(T):
        T.to_pickle(o / "trades.pkl")
    click.secho(title, bold=True)
    click.secho(f"  {label}", fg="yellow")
    for k in ("signals", "versions", "delays", "no_cost_filter", "account"):
        if k in tb:
            click.secho(f"\n{k.replace('_', ' ')}", bold=True)
            c = ["entry", "exit", "delay_ms", "trades", "win_rate", "hold_s", "gross_r", "mid_r", "net_r", "t", "profit_factor", "max_dd_r", "spread_bps", "slip_bps", "cost_r"]
            table(tb[k].astype(object).where(tb[k].notna(), None).to_dict("records"), [x for x in c if x in tb[k]] if k not in ("signals", "account") else None)
    click.echo(f"\nfiles: {o}")


@main.group()
def retest():
    """Breakout and retest: two independent systems, RETEST_GOLD and RETEST_SILVER. Paper only."""


_metal = click.option("--market", type=click.Choice(["gold", "silver"]), default="gold", show_default=True)


def _retest(market):
    """(system module, its own folder)"""
    if market == "silver":
        from .retest_silver import run as rr
        return rr, Config.load().path("retest_silver")
    from .retest import run as rr
    return rr, Config.load().path("retest")


def _rshow(rr, r, label):
    tr, ctl, fun = r
    click.secho(f"\n{label}", bold=True)
    table(fun.to_dict("records"))
    t = rr.table(tr, ctl)
    table(t.astype(object).where(t.notna(), None).to_dict("records"), ["version", "tf", "entry", "trades", "win_rate", "gross_expectancy", "net_expectancy", "cost_per_trade", "profit_factor", "max_drawdown_r", "holding_hours", "t"])
    rows = []
    for v in rr.SYSTEM.entries:
        a = rr.account(tr, v)
        rows.append(dict(version=v, trades=len(a["taken"]), end_equity=a["end"], pnl=a["pnl"], max_drawdown=a["max_drawdown"], halted=str(a["halted"])[:10] if a["halted"] is not None else "no", refused=sum(a["rejected"].values())))
    click.echo("  $500 account, all limits applied:")
    table(rows)
    return t, pd.DataFrame(rows)


@retest.command("backtest")
@_metal
@click.option("--out", default=None, help="also write the tables as CSV")
def retest_backtest(market, out):
    """Retired history to 2026-11-30. Describes the system, confirms nothing."""
    rr, _ = _retest(market)
    r = rr.trades("development")
    t, a = _rshow(rr, r, f"{market.capitalize()}, Binance prices (not Vest), to 2026-11-30: RETIRED DATA, confirms nothing")
    if out:
        o = Path(out)
        o.mkdir(parents=True, exist_ok=True)
        for n, x in (("results", t), ("account", a), ("funnel", r[2]), ("trades", r[0]), ("random_trades", r[1])):
            x.to_csv(o / f"{n}.csv", index=False, float_format="%.6g")


@retest.command("update")
@_metal
@click.option("--offline", is_flag=True, help="use the candles already downloaded")
@click.option("--out", default=None, help="also write the tables as CSV")
def retest_update(market, offline, out):
    """Download finished days and extend the paper record (one day behind)."""
    from .platform import update as up
    rr, home = _retest(market)
    rr.require_frozen()
    home.mkdir(parents=True, exist_ok=True)
    if not offline:
        up.fetch(log=click.echo)
    r = rr.trades("prospective")
    for x in rr.ledger(r[0], home / "trades.csv"):
        click.secho(f"LEDGER MISMATCH {x}", fg="red")
    t, a = _rshow(rr, r, f"{market.capitalize()} since 2026-12-01, Binance prices (not Vest). December 2026 is a first look, not confirmation")
    j = rr.judge(r[0], r[1], now_utc())
    click.echo(f"  confirmation (counts only trades from {rr.CONFIRM_FROM:%Y-%m-%d}; decision {rr.LOOK:%Y-%m-%d}):")
    table(j.astype(object).where(j.notna(), None).to_dict("records"), ["version", "trades", "net_r", "random_net_r", "t", "verdict"])
    (home / "status.json").write_text(json.dumps(dict(updated=str(now_utc().floor("s")), verdicts=dict(zip(j.version, j.verdict)), trades=dict(zip(j.version, map(int, j.trades))), accounts=json.loads(a.to_json(orient="records")))))
    if out:
        o = Path(out)
        o.mkdir(parents=True, exist_ok=True)
        for n, x in (("results", t), ("account", a), ("funnel", r[2]), ("trades", r[0]), ("random_trades", r[1]), ("decision", j)):
            x.to_csv(o / f"{n}.csv", index=False, float_format="%.6g")


@retest.command("status")
@_metal
def retest_status(market):
    """Freeze check, last update, verdicts and accounts."""
    rr, home = _retest(market)
    c = rr.changed()
    click.secho(f"RETEST_{market.upper()}  PAPER ONLY", bold=True)
    click.echo(f"  rules     {'NOT FROZEN' if c is None else f'FROZEN FILES CHANGED: {c}' if c else 'frozen'}")
    f = home / "status.json"
    if not f.exists():
        return click.echo("  no paper run yet: `bot retest update`")
    d = json.loads(f.read_text())
    click.echo(f"  updated   {d['updated']}")
    for v, x in d["verdicts"].items():
        click.echo(f"  {v:9s} {x}, {d['trades'][v]} counted trades")
    table(d["accounts"])


@retest.command("signals")
@_metal
@click.option("-n", default=20)
def retest_signals(market, n):
    """Latest paper trades."""
    f = _retest(market)[1] / "trades.csv"
    if not f.exists():
        return click.echo("no paper run yet: `bot retest update`")
    d = pd.read_csv(f).sort_values("entry_time").tail(n)
    table(d[["setup", "tf", "side", "entry_time", "entry", "stop", "exit", "exit_reason", "net_r"]].to_dict("records"))


@main.group()
def engines():
    """Twelve independent 5-second scalping engines. Paper only."""


def _engines_write(out):
    from .scalpers import plan, report as er
    D = er.read()
    if not D:
        raise click.ClickException("no results yet: run `bot engines backtest` or `bot engines update`")
    T, *_ = er.stored("2027-01-01", "9999")
    v = plan.judge(T, now_utc())
    o = Path(out) if out else er.HOME / "reports"
    er.write_reports(D, v, o)
    er.write_ranking(D, v, o)
    er.dashboard(D, v, o / "dashboard.html")
    return D, v, o


@engines.command("backtest")
@click.option("--set", "name", type=click.Choice(["quotes", "november"]), default="november", show_default=True, help="quotes: real bid/ask 2023-24. november: trade prices, indicative only")
@click.option("--fetch", is_flag=True, help="download missing days first (large)")
@click.option("--out", default=None, help="folder for the reports")
def engines_backtest(name, fetch, out):
    """All engines on retired data. Describes, never confirms."""
    from .scalper import data as sd
    from .scalper.engine import CFG
    from .scalpers import backtest as eb, flow, report as er
    mode = "quote" if name == "quotes" else "trade"
    lo, hi = ("2023-01-01", "2024-12-31") if mode == "quote" else ("2026-11-01", "2026-11-30")
    if fetch:
        days = [(m, f"{y}-{d}") for m in ("BTCUSDT", "ETHUSDT", "SOLUSDT") for y, d in [(p.year, f"{p.month:02d}-{k}") for p in pd.period_range("2023-06", "2024-03", freq="M") for k in ("05", "15", "25")]] if mode == "quote" else [
            (m, str(d.date())) for m in CFG["markets"] for d in pd.date_range(lo, hi)]
        for m, d in days:
            if sd.build(m, d, mode) is None or flow.build(m, d) is None:
                click.echo(f"  not in the archive: {m} {d}")
    days = [x for x in eb.days(mode, lo, hi) if (sd.DIR / "flow" / f"{x[0]}_{x[1]}.npz").exists()]
    if not days:
        raise click.ClickException("no stored days; add --fetch")
    er.save(name, er.results(eb.run(days)))
    D, v, o = _engines_write(out)
    click.secho(f"{er.SETS[name][0]}. {er.SETS[name][1]}", fg="yellow")
    table(er.ranking(D[name]).drop(columns="name").round(3).to_dict("records"))
    click.echo(f"  reports and dashboard: {o}")


@engines.command("update")
@click.option("--offline", is_flag=True, help="no downloads, use stored ticks")
@click.option("--out", default=None, help="folder for the reports")
def engines_update(offline, out):
    """Download finished days, run every engine on them and extend the paper record (one day behind)."""
    from .scalper.engine import CFG
    from .scalpers import plan, report as er, sim
    done = er.update(list(CFG["markets"]), offline=offline)
    click.echo("  market-days: " + (", ".join(f"{sum(r == k for _, r in done)} {k}" for k in sorted({r for _, r in done})) or "nothing new"))
    for name, lo, hi in (("december", "2026-12-01", "2027-01-01"), ("new", sim.CFG["confirm_from"], "9999")):
        R = er.stored(lo, hi)
        if len(R[3]) and (any(lo <= d < hi and r == "added" for (_, d), r in done) or not (er.HOME / f"{name}.json").exists()):
            er.save(name, er.results(R))
    D, v, o = _engines_write(out)
    _engines_show(D, v)
    click.echo(f"  reports and dashboard: {o}")


def _engines_show(D, v):
    from .scalpers import report as er
    k = list(D)[-1]
    click.secho(f"{er.SETS[k][0]}. {er.SETS[k][1]}", fg="yellow")
    table(er.ranking(D[k], v, D).drop(columns=["name", "gross_r", "t"]).round(3).to_dict("records"))
    a = D[k]["shared"]
    click.echo(f"  shared $500 account: ${a['end']:.2f}, {a['trades']} trades of {a['offered']} offered, largest fall ${a['dd']:.2f}{', STOPPED at the floor' if a['stopped'] else ''}")


@engines.command("status")
def engines_status():
    """Freeze, decision state and the ranking of the newest data."""
    from .scalpers import plan, report as er, sim
    c = plan.changed()
    click.secho("TWELVE SCALPING ENGINES  PAPER ONLY, no live execution exists in this module", bold=True)
    click.echo(f"  rules     {'NOT FROZEN' if c is None else f'FROZEN FILES CHANGED: {c}' if c else 'frozen'}")
    D, T = er.read(), er.stored(sim.CFG["confirm_from"], "9999")[0]
    v = plan.judge(T, now_utc())
    click.echo(f"  decision  {sim.CFG['look']}, needs {sim.CFG['min_trades']} trades on {sim.CFG['min_days']} days; counted so far {min(x['trades'] for x in v.values())} to {max(x['trades'] for x in v.values())} per engine")
    if D:
        _engines_show(D, v)


@engines.command("dashboard")
@click.option("--out", default=None, help="folder for the reports and dashboard")
def engines_dashboard(out):
    """Write the dashboard and the twelve reports from the stored results."""
    click.echo(f"  {_engines_write(out)[2] / 'dashboard.html'}")


def entry():
    try:
        main()
    except ConfigError as e:
        click.secho(f"config error: {e}", fg="red", err=True)
        sys.exit(2)


if __name__ == "__main__":
    entry()

import numpy as np
import pandas as pd
import pytest

from vestbot.config import ROOT, ConfigError
from vestbot.core import Bars
from vestbot.platform.base import Frame, params_for, signals, simulate
from vestbot.retest import run
from vestbot.retest.strategy import SYSTEM, breakout_retest, breakouts

# The owner's example chart (EUR/USD 5m, 04:30 to 08:45), read off the screenshot in pixels from the top: open, high, low, close. A drawing, not market data.
PX = """808 782 820 811;811 796 836 828;828 783 828 783;783 735 820 799;799 790 828 793;793 752 808 767;767 717 792 739;741 648 747 653;653 646 712 696;696 665 712 687;688 680 718 683;
684 652 726 656;656 655 695 678;678 627 680 647;648 625 668 632;631 622 642 634;634 613 662 646;645 633 668 662;662 661 710 696;696 690 726 722;722 670 722 682;682 673 728 674;674 655 703 673;
673 668 683 680;680 678 745 739;739 738 780 764;764 760 785 783;783 750 783 756;756 714 758 745;745 605 750 606;607 500 636 532;532 444 550 449;449 437 488 487;487 456 510 489;488 477 535 528;
528 513 560 551;551 535 581 543;543 513 545 516;516 498 522 515;515 508 558 548;548 534 560 542;542 505 552 505;505 498 583 563;563 530 583 569;569 532 576 567;569 543 584 549;549 528 568 543;
543 480 558 511;511 493 524 504;504 503 571 570;570 550 663 555;555 537 565 545"""
BREAK, REJECT = 29, 50
E = SYSTEM.entries["as_drawn"]
P = params_for(SYSTEM, E)


def chart(edit=None, n=None):
    a = 2000 - np.array([[float(v) for v in r.split()] for r in PX.replace("\n", "").split(";")])
    if edit:
        for (i, k), v in edit.items():
            a[i, k] = v
    d = pd.DataFrame(a[:n], columns=["open", "high", "low", "close"], index=pd.date_range("2020-01-01 04:30", periods=len(a[:n]), freq="5min", tz="UTC"))
    return d.assign(volume=1.0)


def walk(seed, n=40_000):
    r = np.random.default_rng(seed)
    c = 2000 + np.cumsum(r.standard_t(3, n))
    o = np.r_[c[0], c[:-1]]
    return pd.DataFrame(dict(open=o, high=np.maximum(o, c) + r.exponential(.6, n), low=np.minimum(o, c) - r.exponential(.6, n), close=c, volume=1.0), index=pd.date_range("2020-01-01", periods=n, freq="5min", tz="UTC"))


def test_finds_the_trade_marked_on_the_owners_chart():
    b = Bars(chart())
    assert breakouts(b, P) == [(BREAK, 2000 - 613)]
    assert breakout_retest(b, P) == [(REJECT, 2000 - 663, "breakout retest")]


def test_relaxed_version_also_finds_the_charts_trade():
    d = chart()
    quiet = pd.DataFrame(dict(open=1190.0, high=1215.0, low=1165.0, close=1190.0, volume=1.0), index=pd.date_range(end=d.index[0], periods=31, freq="5min")[:-1])      # the chart shows too little history
    assert [x[0] - 30 for x in breakout_retest(Bars(pd.concat([quiet, d])), params_for(SYSTEM, SYSTEM.entries["relaxed"]))] == [REJECT]


def test_finds_the_mirrored_short():
    d = chart()
    m = pd.DataFrame(dict(open=4000 - d.open, high=4000 - d.low, low=4000 - d.high, close=4000 - d.close, volume=1.0))
    assert breakout_retest(Bars(m), P) == [] and [x[0] for x in breakout_retest(Bars(m, mirrored=True), P)] == [REJECT]


@pytest.mark.parametrize("why,edit", [
    ("weak breakout body", {(BREAK, 0): 1340.0}),
    ("breakout does not close above the level", {(BREAK, 3): 1386.0}),
    ("level touched only once", {(i, 1): 1370.0 for i in (13, 14, 15)}),
    ("close back below the level", {(40, 3): 1380.0, (40, 2): 1379.0}),
    ("no rejection wick", {(REJECT, 2): 1425.0}),
])
def test_each_rule_is_needed(why, edit):
    assert breakout_retest(Bars(chart(edit)), P) == [], why


def test_causal_and_shorts_mirror_longs():
    d = walk(1)
    for mir in (False, True):
        full = breakout_retest(Bars(d, mirrored=mir), P)
        assert len(full) > 5
        for n in range(300, len(d), 2657):
            assert sorted(breakout_retest(Bars(d.iloc[:n], mirrored=mir), P)) == sorted(s for s in full if s[0] < n)


def test_fill_stop_and_target():
    from vestbot.backtest import Costs
    d = walk(1)
    fr = Frame("X", "5m", d)
    t = simulate(SYSTEM, E, fr, Costs(commission_bps=0, spread_bps=0, slippage_bps=0, funding_bps_per_8h=0))
    done = [x for x in t if x["exit_reason"] == "target"]
    assert len(t) > 10 and done
    for x in t:
        i = d.index.get_loc(x["entry_time"])
        assert x["entry_time"] - x["signal_time"] == pd.Timedelta("5min") and x["entry"] == pytest.approx(d.open.iloc[i]) and x["bars"] <= 97
    assert all(x["net_r"] == pytest.approx(2.0) for x in done)


def test_random_entries_match_side_and_stop_and_come_later():
    fr = Frame("X", "5m", walk(2))
    s = signals(SYSTEM, E, fr)
    c = run.random_entries(fr, s, np.random.default_rng(0))
    k = lambda x: round((fr.b[x[1]].c[x[0]] - x[2]) / fr.b[x[1]].atr[x[0]], 6)
    assert len(c) > 0.8 * len(s) and {k(x) for x in c} <= {k(x) for x in s}
    assert min(x[0] for x in c) >= min(x[0] for x in s) + 12


def _tr(net, start="2027-02-01", setup="relaxed", tf="5m"):
    t = pd.date_range(start, periods=len(net), freq="D", tz="UTC")
    return pd.DataFrame(dict(setup=setup, tf=tf, status="closed", entry_time=t, exit_time=t, net_r=net, market="X", side="long", signal_time=t))


def test_decision_rule():
    good, zero = _tr(np.tile([1.0, 0.2], 100)), _tr(np.zeros(200))
    early, late = pd.Timestamp("2027-10-01", tz="UTC"), pd.Timestamp("2029-01-01", tz="UTC")
    v = lambda *a: run.judge(*a).set_index("version").verdict["relaxed"]
    assert v(good, zero, early).startswith("WAIT") and v(good, zero, late) == "CONFIRMED"
    assert v(good, _tr(np.ones(200)), late) == "NOT CONFIRMED"                       # not better than random
    assert v(_tr(np.tile([-1.0, -0.2], 100)), zero, early).startswith("STOPPED")
    assert v(good.iloc[:49], zero, late) == "INSUFFICIENT DATA"
    assert v(_tr(np.ones(25), "2026-12-01"), zero, late) == "INSUFFICIENT DATA"      # December never counts


def test_ledger_never_rewrites(tmp_path):
    f = tmp_path / "t.csv"
    a = _tr(np.array([1.0, 2.0]))
    assert run.ledger(a, f) == [] and run.ledger(_tr(np.array([1.0, 2.0, 3.0])), f) == [] and len(pd.read_csv(f)) == 3
    assert run.ledger(_tr(np.array([9.0, 2.0, 3.0])), f) and pd.read_csv(f).net_r.iloc[0] == 1.0


def test_unseen_candles_need_the_freeze(monkeypatch, tmp_path):
    monkeypatch.setattr(run, "FILE", tmp_path / "none.json")
    with pytest.raises(ConfigError):
        run.trades("prospective")


def test_independent_and_gold_only():
    assert SYSTEM.config["filters"]["markets"] == ["BINANCE-XAUUSDT"]
    for f in (ROOT / "vestbot" / "retest").glob("*.py"):
        s = f.read_text()
        assert not any(x in s for x in ("vestbot.systems", "..systems", "..strategies", "..scalper", "vest_ui", "..execution"))


def test_commands():
    from click.testing import CliRunner
    from vestbot import cli
    assert {"backtest", "update", "status", "signals"} == set(cli.retest.commands)
    r = CliRunner().invoke(cli.main, ["retest", "status"])
    assert r.exit_code == 0 and "PAPER ONLY" in r.output

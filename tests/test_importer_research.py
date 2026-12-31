import numpy as np
import pandas as pd
import pytest

from vestbot import report, research
from vestbot.backtest import Costs
from vestbot.config import Instrument
from vestbot.data import DataError, SyntheticFeed
from vestbot.importer import import_csv, save

ROWS = [("2026-01-05 00:00", 1, 2, 0.5, 1.5, 10), ("2026-01-05 00:05", 1.5, 2, 1, 1.2, 11), ("2026-01-05 00:10", 1.2, 1.4, 1, 1.1, 12),
        ("2026-01-05 00:15", 1.1, 1.3, 1, 1.2, 9)]


def write(tmp_path, rows, header="time,open,high,low,close,volume", name="X_5m.csv", sep=","):
    p = tmp_path / name
    p.write_text("\n".join(([header] if header else []) + [sep.join(map(str, r)) for r in rows]) + "\n")
    return p


def test_basic_naive_time_is_flagged_and_tz_applied(tmp_path):
    p = write(tmp_path, ROWS)
    df, rep = import_csv(p)
    assert rep.ok and (rep.symbol, rep.timeframe) == ("X", "5m") and rep.timezone_assumed and rep.warnings
    assert rep.coverage_pct == 100 and df.index[0] == pd.Timestamp("2026-01-05", tz="UTC")
    df, rep = import_csv(p, tz="America/New_York")
    assert df.index[0] == pd.Timestamp("2026-01-05 05:00", tz="UTC") and not rep.timezone_assumed


@pytest.mark.parametrize("mult,unit", [(1, "s"), (10**3, "ms"), (10**6, "us")])
def test_epochs(tmp_path, mult, unit):
    df, rep = import_csv(write(tmp_path, [((1767571200 + 300 * i) * mult, *r[1:]) for i, r in enumerate(ROWS)]))
    assert rep.ok and unit in rep.timestamp_format and df.index[0] == pd.Timestamp(1767571200, unit="s", tz="UTC")


def test_offsets_metatrader_semicolon(tmp_path):
    df, rep = import_csv(write(tmp_path, [(r[0].replace(" ", "T") + ":00+02:00", *r[1:]) for r in ROWS]))
    assert rep.ok and not rep.timezone_assumed and df.index[0] == pd.Timestamp("2026-01-04 22:00", tz="UTC")
    mt = [(*r[0].replace("-", ".").split(" "), *r[1:]) for r in ROWS]
    df, rep = import_csv(write(tmp_path, mt, header=None))
    assert rep.ok and df.index[1] == pd.Timestamp("2026-01-05 00:05", tz="UTC")
    df, rep = import_csv(write(tmp_path, ROWS, sep=";", header="Date;Open;High;Low;Close;Volume"))
    assert rep.ok and len(df) == 4


def test_day_month_order(tmp_path):
    f = lambda d: [(f"{d} 00:{5 * i:02d}", *r[1:]) for i, r in enumerate(ROWS)]
    assert import_csv(write(tmp_path, f("25/01/2026")))[0].index[0].day == 25
    assert import_csv(write(tmp_path, f("01/25/2026")))[0].index[0].day == 25
    with pytest.raises(DataError, match="ambiguous"):
        import_csv(write(tmp_path, f("05/01/2026")))


def test_duplicates_gaps_ohlc_volume(tmp_path):
    rows = [ROWS[0], ROWS[1], ROWS[1], (ROWS[1][0], 1.5, 2, 1, 1.9, 11), ROWS[2], ("2026-01-05 00:30", 1, 2, 0.5, 1, 1)]
    df, rep = import_csv(write(tmp_path, rows), tf="5m")
    assert rep.duplicates_conflicting == 1 and rep.missing_candles == 3 and rep.gaps == 1 and rep.ok
    _, rep = import_csv(write(tmp_path, [*ROWS[:3], ("2026-01-05 00:15", 1, 0.9, 1, 1, 5)]))
    assert rep.ohlc_violations == 1 and not rep.ok
    _, rep = import_csv(write(tmp_path, [r[:5] for r in ROWS], header="time,open,high,low,close"))
    assert rep.volume_status == "absent" and rep.ok and any("volume" in w for w in rep.warnings)
    _, rep = import_csv(write(tmp_path, [*ROWS[:3], (*ROWS[3][:5], -1)]))
    assert not rep.ok
    _, rep = import_csv(write(tmp_path, ROWS), tf="15m")
    assert not rep.ok


def test_instrument_unknown_specs_block_live():
    i = Instrument("X", trading_hours=None, verified=True)
    assert "tick_size" in i.missing_specs() and not i.live_ready() and not i.is_open(pd.Timestamp("2026-01-05", tz="UTC"))


def test_bh():
    p = pd.Series([0.0001, 0.04, 0.5, 0.9, np.nan])
    assert report.benjamini_hochberg(p, 0.10).tolist() == [True, True, False, False, False]


def test_pipeline_finds_nothing_in_noise_and_writes_reports(tmp_path):
    save(SyntheticFeed().candles("N", "5m", pd.Timestamp("2026-08-01", tz="UTC"), 12000), tmp_path, "N", "5m")
    keys = ["trend.donchian", "ict.fvg", "smc.fvg", "mean_reversion.rsi", "trend.sma_cross"]
    f = research.run([("N", "5m", tmp_path / "N_5m.csv", "5m")], Costs(commission_bps=2), 50, tmp_path / "o", keys, workers=1, log=lambda m: None)
    assert len(f["results"]) == 5
    out = report.build(tmp_path / "o")
    assert len(list(out.glob("0*.md"))) == 8
    rk = pd.read_csv(out / "ranking.csv")
    assert "smc.fvg" not in set(rk["setup"])              # alias removed
    assert not (rk["final"] == "CANDIDATE").any()         # a random walk with costs must not yield a winner


def test_choice_of_rr_ignores_later_data():
    df = SyntheticFeed().candles("N", "5m", pd.Timestamp("2026-08-01", tz="UTC"), 8000)
    alt = df.copy()
    k = int(len(df) * 0.6)
    alt.iloc[k:, :4] = alt.iloc[k:, :4] * 1.5
    from vestbot.data import regimes
    a, b = (research.evaluate_setup("trend.donchian", x, "N", "5m", Costs(), 50, regimes(x))["row"] for x in (df, alt))
    assert a["chosen_rr"] == b["chosen_rr"] and a["train_exp_r"] == b["train_exp_r"]


@pytest.mark.parametrize("key", ["ict.fvg", "trend.donchian", "mean_reversion.rsi", "ict.liquidity_sweep"])
def test_fastsim_equals_reference_simulator(key):
    from vestbot.backtest import RR_GRID, simulate
    from vestbot.strategies import detect
    df = SyntheticFeed().candles("N", "5m", pd.Timestamp("2026-08-01", tz="UTC"), 6000)
    c = Costs(commission_bps=1, spread_bps=2, slippage_bps=1, funding_bps_per_8h=1)
    sig = detect(key, df, "N", "5m")
    fs = research.FastSim(df, sig, c, "5m")
    for rr in RR_GRID:
        for s, e in ((0, 3600), (3600, 4800), (4800, 6000), (700, 1900)):
            ref = [t.r for t in simulate(df, sig, rr, c, "5m", start=s, end=e)]
            assert fs.r(rr, s, e) == pytest.approx(ref, abs=1e-9)

from vestbot.platform.base import params_for
from vestbot.platform.runner import Markets
from vestbot.retest import run as gold
from vestbot.retest_silver import run as silver


def test_same_rules_different_market_and_gold_untouched():
    assert (gold.MARKET, silver.MARKET) == ("BINANCE-XAUUSDT", "BINANCE-XAGUSDT")
    assert gold.SYSTEM.config["filters"]["markets"] == ["BINANCE-XAUUSDT"] and silver.SYSTEM.config["filters"]["markets"] == ["BINANCE-XAGUSDT"]
    assert gold.SYSTEM.name == "retest_gold" and silver.SYSTEM.name == "retest_silver"
    for v in ("as_drawn", "relaxed"):
        a, b = gold.SYSTEM.entries[v], silver.SYSTEM.entries[v]
        assert a.fn is b.fn and params_for(gold.SYSTEM, a) == params_for(silver.SYSTEM, b)
    assert gold.FILE != silver.FILE and (gold.ALPHA, silver.ALPHA) == (0.05, 0.025)
    assert (str(gold.LOOK.date()), str(silver.LOOK.date())) == ("2028-12-01", "2027-12-01")
    assert gold.Markets is Markets


def test_silver_pays_the_wider_spread():
    a, b = Markets("development").costs, silver.Markets("development").costs
    s = "BINANCE-XAGUSDT"
    assert b[s].spread_bps == 2.2 and a[s].spread_bps == 1.0 and b[s].commission_bps == a[s].commission_bps == 0.25
    assert all(a[k] == b[k] for k in a if k != s)


def test_freeze_covers_rules_and_silver_files():
    assert {"vestbot/retest/strategy.py", "vestbot/retest/config.json", "vestbot/retest/run.py", "vestbot/retest_silver/__init__.py", "vestbot/retest_silver/config.json"} <= set(silver.NAMES)
    assert not any("silver" in n for n in gold.NAMES)

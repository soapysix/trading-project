import json

import pytest

from vestbot.config import Config, ConfigError
from vestbot.registry import FeeBook, classify, load_data_registry


def test_no_dataset_claims_to_be_vest_unless_it_is(tmp_path):
    reg = load_data_registry()
    assert reg and all(d["classification"] != "EXACT_VEST" for d in reg.values() if "Binance" in d["provider"])
    bad = dict(next(iter(reg.values())), classification="EXACT_VEST")
    p = tmp_path / "r.json"
    p.write_text(json.dumps({"datasets": [bad]}))
    with pytest.raises(ConfigError, match="reserved"):
        load_data_registry(p)
    with pytest.raises(ConfigError, match="no entry"):
        classify("BINANCE-SPXUSDT")


def test_fees_per_instrument_and_order_type():
    f, inst = FeeBook(), Config().instruments()
    t = lambda s, o="market": f.fee_bps(s, o)
    assert (t("BTC-PERP"), t("GOLD-PERP"), t("SP500-PERP"), t("EUR-USD-PERP"), t("TSLA-USD-PERP")) == (1.0, .25, .25, .15, 1.0)
    assert t("BTC-PERP", "limit_resting_post_only") == 0 and t("BTC-PERP", "stop_market") == 1.0
    assert f.costs("BTC-PERP").commission_bps == 1.0          # simulator uses market orders, so never the maker fee
    with pytest.raises(ConfigError):
        t("BTC-PERP", "mystery")
    with pytest.raises(ConfigError):
        f.costs("NOPE")
    for s, x in f.by_symbol.items():
        assert inst[s].commission_bps == x["taker_bps"] and inst[s].maker_bps == x["maker_bps"]


def test_research_profile_matches_registry():
    c, reg = Config.load("config/research.json"), load_data_registry()
    assert set(c.symbols) <= set(reg) and all(reg[s]["vest_symbol"] == c.proxy_for[s] for s in c.symbols)

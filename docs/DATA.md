# Market data

## Data classes

| Class | Meaning | Currently |
|---|---|---|
| `EXACT_VEST` | Candles exported from Vest for that Vest market | none |
| `COMPARABLE_EXTERNAL` | Same underlying, same kind of contract, another venue | 46 Binance perpetuals |
| `PROXY_ONLY` | Different instrument that tends to move with it (spot FX for an FX perpetual, SPY for SP500-PERP) | none in use |

`bot validate` refuses unregistered datasets and writes a separate report folder and ranking per class; they are never mixed.

## Source comparison

| Source | Covers | Would be classed | Differences from Vest | State |
|---|---|---|---|---|
| Vest export | all Vest markets | EXACT_VEST | none | **Best option.** No candle export is described in Vest's docs; ask support (docs/VEST_COMPLIANCE.md, question 8) |
| Binance futures archive | crypto, gold, silver, platinum, copper, oil, gas, some US stocks and ETFs | COMPARABLE_EXTERNAL | other order book, USDT vs USDC, own index/funding, trades when Vest is locked (trimmed) | in use |
| Dukascopy historical export | FX, index CFDs, commodities | PROXY_ONLY | one bank's OTC bid or ask quotes, not a perpetual; check the time-zone setting when exporting | not reachable here; you can export and import it |
| Exchange futures data (paid vendors) | index, metals, energy, FX futures | PROXY_ONLY | dated contracts with rolls and basis | not evaluated |

Similar names are not the same thing: Binance `SPXUSDT` is the SPX6900 token, not the S&P 500.

## CSV format for manual exports

One file per market and timeframe, named `VEST-<symbol>_<timeframe>.csv`, e.g. `VEST-EUR-USD-PERP_5m.csv`:

```
time,open,high,low,close,volume
2026-01-05T00:00:00Z,1.17210,1.17254,1.17198,1.17240,1532
2026-01-05T00:05:00Z,1.17240,1.17261,1.17220,1.17225,1210
```

* `time` is the candle's **opening** time. Best: UTC with a `Z`. Also accepted: other offsets, Unix seconds/ms/us, MetaTrader date + time columns.
  Without an offset pass `--tz`, e.g. `--tz America/New_York`. Dates like `05/01/2026` are rejected when day/month order cannot be proven.
* Timeframe: `1m 5m 15m 30m 1h 4h 1d`. If you can export only one, export the smallest: larger ones are built from it.
* `volume` is optional, but Wyckoff, VSA and VWAP setups need it. Comma, semicolon and tab separators all work.
* Length: at least 12 months of 5m if possible.

```bash
bot data validate VEST-EUR-USD-PERP_5m.csv
```

```bash
bot data import VEST-EUR-USD-PERP_5m.csv
```

Checks: timestamp format and zone, duplicates (identical vs conflicting), gaps, off-grid times, OHLC consistency, volume, flat and spike candles.
Files with inconsistent prices, bad volume or the wrong timeframe are not imported. Then add the file to `config/data_registry.json`
(provider `Vest Markets`, class `EXACT_VEST`) and to `symbols` / `proxy_for` in a research config.

## Reproducing the research

```bash
bot data fetch BTCUSDT --tf 5m --start 2025-01 --end 2026-11
```

```bash
VESTBOT_CONFIG=config/research.json bot validate --out reports/my_run
```

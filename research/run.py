import sys, itertools
import numpy as np, pandas as pd
from engine import *
from indicators import FAMILY
pd.set_option("display.width", 220, "display.max_rows", 200)
g = int(sys.argv[1]); ppy = 365 * 86400 / g
data = load(g); S = {c: signals(d) for c, d in data.items()}
names = list(next(iter(S.values())).columns)
# causality: signals on truncated history must equal the full-history ones
d = data["ETH"]; cut = len(d) * 2 // 3
assert (signals(d[:cut]).to_numpy() == S["ETH"][:cut].to_numpy()).all(), "look-ahead!"
print("causality check passed;", len(names), "rules;", list(data))
def split(idx, r):
    tr = idx < SPLIT
    return stats(r[tr], ppy), stats(r[~tr], ppy)
def table(pos, labels):
    idx, r = panel(pos, data); a, b = split(idx, r)
    t = a.add_prefix("train_").join(b.add_prefix("test_")); t.index = labels; return t, idx, r
hold, idx, hr = table({c: np.ones((len(d), 1)) for c, d in data.items()}, ["BUY & HOLD"])
L, _, lr = table({c: s.clip(lower=0).to_numpy() for c, s in S.items()}, names)
LS, _, _ = table({c: s.to_numpy() for c, s in S.items()}, names)
for lab, lo, hi in (("train", None, SPLIT), ("test", SPLIT, None)):
    pf, wr, n = [], [], []
    for x in names:
        t = np.array(sum((trades(S[c][x].clip(lower=0).to_numpy(), data[c], lo, hi) for c in data), []))
        pf.append(t[t > 0].sum() / -t[t < 0].sum()); wr.append((t > 0).mean()); n.append(len(t))
    L[lab + "_pf"], L[lab + "_win"], L[lab + "_n"] = pf, wr, n
L["family"] = [FAMILY[x] for x in names]
L["LS_train_sharpe"], L["LS_test_sharpe"] = LS.train_sharpe, LS.test_sharpe
L.to_csv(f"{HERE}/results_single_{g}.csv")
print(hold.round(2).to_string()); print(L.sort_values("train_sharpe", ascending=False).round(2).to_string())
print("rank corr train/test sharpe", round(L.train_sharpe.rank().corr(L.test_sharpe.rank()), 2))
# one trend + one momentum + one volatility/volume; 2-of-3 or 3-of-3
by = lambda *f: [i for i, x in enumerate(names) if FAMILY[x] in f]
T = list(itertools.product(by("trend"), by("momentum"), by("volatility", "volume")))
T = np.array(T); M = {c: (s.to_numpy() > 0) for c, s in S.items()}
res = []
for need in (2, 3):
    pos = {c: (m[:, T[:, 0]].astype(np.int8) + m[:, T[:, 1]] + m[:, T[:, 2]] >= need) for c, m in M.items()}
    t, _, _ = table(pos, [f"{need}/3 | " + " + ".join(names[j] for j in x) for x in T]); res.append(t)
C = pd.concat(res).sort_values("train_sharpe", ascending=False); C.to_csv(f"{HERE}/results_combo_{g}.csv")
print(len(C), "combos; top 12 by TRAIN:"); print(C.head(12).round(2).to_string())
print("combo medians:", C.median().round(2).to_dict())
print("top-50-by-train, median test:", C.head(50)[["test_sharpe", "test_cagr", "test_maxdd"]].median().round(2).to_dict())

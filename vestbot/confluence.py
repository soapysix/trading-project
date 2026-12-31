"""Strategy confluence: compares signals from independent setups on one bar.

Setups sharing a correlation `group` (e.g. ict.fvg and smc.fvg, or every
moving-average trend signal) count as ONE confirmation. The output is a count
of independent groups, not a probability; historical evidence is quoted only
when a stored backtest on real data exists."""
from __future__ import annotations

from dataclasses import dataclass, field

from .backtest import Costs
from .core import Direction, Signal


@dataclass
class Opportunity:
    instrument: str
    direction: Direction
    primary: Signal
    rr: float
    target: float
    htf_bias: int
    supporting: list = field(default_factory=list)      # other setups, same direction
    conflicting: list = field(default_factory=list)     # setups in the opposite direction
    independent_confirmations: int = 1                   # distinct correlation groups incl. the primary
    conflicting_groups: int = 0
    regime: str = "?"
    data_quality: str = "?"
    est_cost: float = 0.0                                # per unit, price terms
    est_cost_r: float = 0.0                              # as a fraction of 1R
    evidence: str = "no validated backtest on real data"

    def describe(self) -> dict:
        p = self.primary
        return {"instrument": self.instrument, "direction": self.direction.value, "strategy": p.setup, "entry": p.entry,
                "stop": p.stop, "target": self.target, "rr": self.rr,
                "htf_bias": {1: "bullish", -1: "bearish", 0: "neutral"}[self.htf_bias],
                "supporting": self.supporting, "conflicting": self.conflicting,
                "independent_confirmations": self.independent_confirmations, "regime": self.regime,
                "data_quality": self.data_quality, "est_cost_r": round(self.est_cost_r, 3), "evidence": self.evidence}


def evaluate(signals: list[Signal], bias: int, regime: str, quality: str, costs: Costs, rr: float | None = None,
             store=None) -> list[Opportunity]:
    out = []
    for d in (Direction.LONG, Direction.SHORT):
        same = [s for s in signals if s.direction is d]
        if not same:
            continue
        opp_ = [s for s in signals if s.direction is not d]
        primary = next((s for s in same if not s.experimental), same[0])
        r = rr or primary.default_rr
        cost = costs.round_trip(primary.entry)
        o = Opportunity(primary.instrument, d, primary, r, primary.target(r), int(bias),
                        supporting=sorted({s.setup for s in same if s.setup != primary.setup}),
                        conflicting=sorted({s.setup for s in opp_}),
                        independent_confirmations=len({s.group for s in same}),
                        conflicting_groups=len({s.group for s in opp_}),
                        regime=regime, data_quality=quality, est_cost=cost,
                        est_cost_r=cost / primary.risk if primary.risk else float("inf"))
        bt = store.backtest(primary.setup, primary.instrument, primary.timeframe) if store else None
        if bt and bt["data_source"] != "synthetic":
            m = bt["metrics"]
            o.evidence = (f"backtest {m.get('status')}: {m.get('trades')} trades, "
                          f"expectancy {m.get('expectancy_r', float('nan')):+.2f}R at {bt['rr']}R")
        out.append(o)
    return out


def decide(o: Opportunity, min_confluence: int = 1, require_htf_alignment: bool = True) -> tuple[bool, str]:
    if o.conflicting_groups >= o.independent_confirmations:
        return False, f"conflicting signals ({', '.join(o.conflicting)})"
    if o.independent_confirmations < min_confluence:
        return False, f"only {o.independent_confirmations} independent confirmation(s), need {min_confluence}"
    if require_htf_alignment and o.htf_bias == -o.direction.sign:
        return False, "against higher-timeframe bias"
    return True, "ok"

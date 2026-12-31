"""System 6: session trading. Exit: 2R target, and always flat at 16:00 New York (weekly sweeps: after 5 days)."""
from ...core import TF_MINUTES
from ...platform.base import Exit, System
from ...strategies import classic as x
from ...strategies.base import level_sweep, session_range


def exit_rule(b, p, name):
    if name == "prev_week_sweep":
        return Exit(rr=p["rr"], max_bars=p["week_bars"])
    hrs = b.local("America/New_York")[0]
    return Exit(rr=p["rr"], flag=(hrs >= p["flat_hour"] - p["bar_hours"]) & (hrs < p["flat_hour"]), max_bars=p["day_bars"])


SYSTEM = S = System("session", "Session Trading", exit_rule)
S.use("london_breakout", x.london_breakout, "First close beyond the 00-07 UTC range during 07-10 UTC.", tz="UTC", pre=(0.0, 7.0), window=(7.0, 10.0))
S.use("asian_range_breakout", x.asian_range_breakout, "First close beyond the completed 00-06 UTC range.", tz="UTC", asia=(0.0, 6.0))


@S.entry("new_york_reversal", "09:30-11:30 New York: the London-session (03-08 New York time) low is swept and the bar closes back above it.", window=(9.5, 11.5))
def new_york_reversal(b, p):
    _, lo, hrs, day = session_range(b, "America/New_York", 3.0, 8.0)
    return level_sweep(b, lo, day, hrs, p["window"], "New York reversal")


S.use("opening_range_breakout", x.opening_range, "First close beyond the 09:30-10:00 New York range before 16:00.", tz="America/New_York", open=9.5, minutes=30, close=16.0)
S.use("prev_day_sweep", x.prev_day_sweep, "Previous day's low swept with a close back above it.", tz="UTC")
S.use("prev_week_sweep", x.prev_week_sweep, "Previous week's low swept with a close back above it.", tz="UTC")

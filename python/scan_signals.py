#!/usr/bin/env python3
"""Reference implementation of the 20/10 breakout system with a 2x ATR(14) stop.

Rules
  Entry: a bar closes above the highest high of the previous `entry` bars.
  Stop:  entry price - mult * ATR(atr), fixed at the moment of entry.
  Exit:  the bar's low touches the stop, or the close falls below the lowest
         low of the previous `exit` bars, whichever happens first.

Input: a CSV file with a header row and the columns date,open,high,low,close.

Usage:
    python3 scan_signals.py prices.csv
    python3 scan_signals.py prices.csv --entry 20 --exit 10 --atr 14 --mult 2

This is a reference implementation of the logic, not a backtester. It applies
no commission, no slippage and no position sizing, and it makes no performance
claim. Use it to check that a chart agrees with the rules.
"""
from __future__ import annotations

import argparse
import csv
import sys


def load_rows(path):
    with open(path, newline="") as fh:
        reader = csv.DictReader(fh)
        names = {(c or "").strip().lower() for c in (reader.fieldnames or [])}
        missing = {"high", "low", "close"} - names
        if missing:
            sys.exit("CSV is missing columns: " + ", ".join(sorted(missing)))
        rows = []
        for raw in reader:
            r = {(k or "").strip().lower(): v for k, v in raw.items()}
            rows.append(
                {
                    "date": (r.get("date") or "").strip(),
                    "high": float(r["high"]),
                    "low": float(r["low"]),
                    "close": float(r["close"]),
                }
            )
    if not rows:
        sys.exit("CSV has no data rows")
    return rows


def wilder_atr(rows, length):
    """Average true range, Wilder's smoothing. None until the first full window."""
    trs = []
    for i, r in enumerate(rows):
        if i == 0:
            trs.append(r["high"] - r["low"])
        else:
            prev_close = rows[i - 1]["close"]
            trs.append(
                max(
                    r["high"] - r["low"],
                    abs(r["high"] - prev_close),
                    abs(r["low"] - prev_close),
                )
            )
    atr = [None] * len(rows)
    if len(rows) < length:
        return atr
    atr[length - 1] = sum(trs[:length]) / length
    for i in range(length, len(rows)):
        atr[i] = (atr[i - 1] * (length - 1) + trs[i]) / length
    return atr


def run(rows, entry_len, exit_len, atr_len, mult):
    atr = wilder_atr(rows, atr_len)
    start = max(entry_len, atr_len) + 1
    trade = None
    closed = []

    for i in range(start, len(rows)):
        bar = rows[i]
        high_level = max(r["high"] for r in rows[i - entry_len : i])
        low_level = min(r["low"] for r in rows[i - exit_len : i])

        if trade is None:
            if bar["close"] > high_level:
                trade = {
                    "entry_index": i,
                    "entry_date": bar["date"],
                    "entry": bar["close"],
                    "stop": bar["close"] - mult * atr[i],
                }
                print(
                    "ENTRY  {date}  price {entry:.4f}  stop {stop:.4f}  "
                    "(broke {level:.4f})".format(
                        date=bar["date"] or "row %d" % (i + 1),
                        entry=trade["entry"],
                        stop=trade["stop"],
                        level=high_level,
                    )
                )
            continue

        reason = None
        exit_price = None
        if bar["low"] <= trade["stop"]:
            reason = "stop"
            exit_price = trade["stop"]
        elif bar["close"] < low_level:
            reason = "close below %d-bar low" % exit_len
            exit_price = bar["close"]

        if reason is not None:
            pct = (exit_price - trade["entry"]) / trade["entry"] * 100
            print(
                "EXIT   {date}  price {price:.4f}  {pct:+.2f}%  ({reason})".format(
                    date=bar["date"] or "row %d" % (i + 1),
                    price=exit_price,
                    pct=pct,
                    reason=reason,
                )
            )
            trade["exit_index"] = i
            trade["exit"] = exit_price
            trade["pct"] = pct
            closed.append(trade)
            trade = None

    if trade is not None:
        last = rows[-1]
        pct = (last["close"] - trade["entry"]) / trade["entry"] * 100
        print(
            "OPEN   entered {date} at {entry:.4f}, stop {stop:.4f}, "
            "last close {last:.4f} ({pct:+.2f}%)".format(
                date=trade["entry_date"] or "?",
                entry=trade["entry"],
                stop=trade["stop"],
                last=last["close"],
                pct=pct,
            )
        )

    print("")
    print("Closed trades: %d" % len(closed))
    if closed:
        wins = sum(1 for t in closed if t["pct"] > 0)
        print("Winners: %d (%.1f%%)" % (wins, wins / len(closed) * 100))
        print("Worst trade: %+.2f%%" % min(t["pct"] for t in closed))
        print("Best trade:  %+.2f%%" % max(t["pct"] for t in closed))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("csv_path")
    ap.add_argument("--entry", type=int, default=20)
    ap.add_argument("--exit", dest="exit_len", type=int, default=10)
    ap.add_argument("--atr", dest="atr_len", type=int, default=14)
    ap.add_argument("--mult", type=float, default=2.0)
    args = ap.parse_args()

    rows = load_rows(args.csv_path)
    run(rows, args.entry, args.exit_len, args.atr_len, args.mult)


if __name__ == "__main__":
    main()

# 20/10 Breakout with 2x ATR Stop (TradingView, Pine Script v5)

An open-source Pine Script v5 indicator for a simple trend-following breakout system. It works on any market and any timeframe.

The rules, in one line each:

- **Entry:** a bar closes above the highest high of the last 20 bars.
- **Exit:** a bar closes below the lowest low of the last 10 bars, or the stop is hit, whichever comes first.
- **Stop:** entry price minus 2 x ATR(14).

The indicator draws the two channel levels, the fixed stop line of the open trade, entry and exit markers, three alert conditions, and a small table with the number of trades, the win rate and the worst trade. Every signal is evaluated on a confirmed bar only, so the script does not repaint.


## Install

1. Open a chart on TradingView and open **Pine Editor** in the bottom panel.
2. Copy the whole of [`indicator/20-10-atr.pine`](indicator/20-10-atr.pine) and paste it into the editor.
3. Press **Save**, then **Add to chart**.
4. For alerts: open the Alert dialog, set **Condition** to `20/10 + ATR`, and pick `Entry signal`, `Exit signal` or `Stop hit`.

## Settings

| Setting | Default | What it does |
| --- | --- | --- |
| Entry: highest high of last N bars | 20 | Lookback for the breakout level |
| Exit: lowest low of last N bars | 10 | Lookback for the trailing exit level |
| ATR length | 14 | Lookback for average true range |
| Stop: ATR multiple | 2.0 | Distance of the stop below the entry price |
| Show channel lines | on | Draws the 20-bar high and 10-bar low |

## How the rules behave

The stop is placed once, at the moment of entry, and does not move afterwards. It is the only thing that ends a trade early; the 10-bar exit ends a trade slowly, after the price has already turned. That combination is the point of the system: a fixed, volatility-scaled stop catches the sharp failure, and the 10-bar low lets a normal pullback breathe.

Because the ATR is measured in price units, the stop widens on a stock that moves a lot and tightens on a quiet one. A fixed percentage stop does the opposite of what the chart is doing: it is too wide in quiet markets and too tight in volatile ones.

Signals use `barstate.isconfirmed` and compare the close with the previous bar's channel, so a bar cannot break a level that it also creates, and a signal does not appear and disappear while the bar is still forming.

## Backtest

The rules were tested on 15 sharia-compliant stocks from the Egyptian Exchange, daily bars, December 2021 to 7 December 2026, equal-weight portfolio, long only, execution at the next day's open, 0.30% commission round trip, and compared with a 20/50 moving average cross, an RSI(14) mean reversion system and buy and hold on the same stocks.

Backtest results to be published. This section carries no performance numbers until the run behind them is documented and can be reproduced. A number in a README is only worth reading when the method, the data and the assumptions are next to it.

Two things the study already showed, and they are not numbers:

- The stop is there to cut the worst single trade, not to raise the return. Any stop that is wide enough to survive normal noise also gives back part of the move.
- On a strongly rising market, a trend system will usually trail buy and hold on total return and beat it on drawdown. If the goal is to feel less pain, that is the trade. If the goal is maximum return, the system is not the answer.

None of this is investment advice, and past results do not indicate future performance.

## Files

- `indicator/20-10-atr.pine` - the indicator, ready to paste into Pine Editor.
- `python/scan_signals.py` - a reference implementation of the same rules in Python, for checking a chart against your own CSV of prices.

## Python reference implementation

```bash
python3 python/scan_signals.py prices.csv --entry 20 --exit 10 --atr 14 --mult 2
```

The CSV needs a header and the columns `date,open,high,low,close`. The script prints each entry, each exit and the reason for the exit. It applies no commission and no slippage, and it makes no performance claim: it exists so the logic can be read, tested and compared with the chart.

## License

MIT. Use it, change it, ship it.

## Links

- More tools and templates: https://payhip.com/MASTrading
- Other open-source projects: https://github.com/mastrading-eg

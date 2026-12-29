# Automated Algorithmic Trading System

A self-initiated project that automates the **Fractal Model** — the same strategy behind my TradingView Pine Script checklist indicator — in Python for MetaTrader 5, with an MQL5 Expert Advisor version.

## What it does
- Monitors market conditions automatically and checks the full Fractal sequence on every new candle:
  1. **Daily bias** from the previous daily candle closure (Candle 2)
  2. **Higher-timeframe reversal** — sweep of the prior HTF extreme, then close back through the prior HTF open
  3. **CISD** (change in state of delivery) — close crosses the open of the last opposing candle
  4. **Protected swing break** as the entry trigger, stop beyond the protected swing, target at a configurable reward:risk (default 2R)
- Executes trades through the MetaTrader 5 API when all criteria are met.
- **Every parameter is configurable in `config.json`** — symbol, entry/HTF timeframe, lot size, reward:risk, swing length, whether HTF reversal / fair value gap confirmation is required — so the setup can be adapted across markets and conditions without changing the underlying algorithm.

## Project structure
- `src/strategy.py` — pure Fractal signal logic (bias, reversal, CISD, swing break, FVG)
- `src/mt5_bot.py` — MT5 monitoring + execution layer (dry-run by default)
- `src/backtest.py` — backtest runner; writes `results/backtest_trades.csv`
- `mql5/Fractal_Fractal_EA.mq5` — same logic as a native MT5 Expert Advisor
- `pine/Fractal_APlus_Checklist.pine` — TradingView checklist indicator version
- `results/Backtest_Report.xlsx` — backtest summary, trade log and configuration
- `tests/test_strategy.py` — unit tests for bias/CISD logic
- `config.json` — all user-configurable parameters

## How to run
```bash
pip install -r requirements.txt
python tests/test_strategy.py     # sanity checks
python src/backtest.py            # sample-data backtest
python src/mt5_bot.py             # monitor MT5 (dry_run=true by default)
```
Set `"dry_run": false` in `config.json` only on a demo account first.

## Notes
- The discretionary parts of the fractal model are implemented as rule-based approximations; confirm setups visually.
- The included backtest uses deterministic sample data to verify the engine end-to-end — it is **not** a claim of live trading performance. Run `src/backtest.py` on real exported MT5 history for meaningful results.
- Educational project only, not financial advice.

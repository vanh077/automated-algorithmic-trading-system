"""Backtest the Fractal logic on deterministic sample data (or your own CSV
with columns time,open,high,low,close). Writes results/backtest_trades.csv
and prints win rate / net R. Sample data is illustrative, not live results."""
import csv, json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from strategy import Candle, evaluate

ROOT = pathlib.Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "config.json").read_text())

def sample_candles(n=600):
    candles, price = [], 2000.0
    for i in range(n):
        drift = 1.8 * math.sin(i / 28.0) + 0.5 * math.sin(i / 7.0)
        o = price; c = price + drift + (0.8 if i % 17 == 0 else 0)
        h = max(o, c) + 1.2 + 0.8 * abs(math.sin(i*1.7)); l = min(o, c) - 1.2 - 0.8 * abs(math.cos(i*1.3))
        candles.append(Candle(f"bar-{i}", round(o,2), round(h,2), round(l,2), round(c,2)))
        price = c
    return candles

def aggregate(candles, size):
    out = []
    for i in range(0, len(candles) - size + 1, size):
        chunk = candles[i:i+size]
        out.append(Candle(chunk[0].time, chunk[0].open, max(c.high for c in chunk),
                          min(c.low for c in chunk), chunk[-1].close))
    return out

def run(candles):
    trades, i = [], 60
    while i < len(candles) - 1:
        window = candles[:i+2]
        daily = aggregate(window, 96); htf = aggregate(window, 16)
        result = evaluate(daily, htf, window, CFG)
        if result and result["signal"]:
            s = result["signal"]; bias = result["bias"]; outcome, exit_bar = "open", None
            for j in range(i+1, min(i+97, len(candles))):
                c = candles[j]
                if bias == 1 and c.low <= s["stop_loss"]: outcome, exit_bar = "loss", j; break
                if bias == 1 and c.high >= s["take_profit"]: outcome, exit_bar = "win", j; break
                if bias == -1 and c.high >= s["stop_loss"]: outcome, exit_bar = "loss", j; break
                if bias == -1 and c.low <= s["take_profit"]: outcome, exit_bar = "win", j; break
            r = CFG["reward_risk_ratio"] if outcome == "win" else (-1 if outcome == "loss" else 0)
            trades.append({**s, "entry_bar": i, "exit_bar": exit_bar, "outcome": outcome, "R": r})
            i = (exit_bar or i) + 1
        else:
            i += 1
    return trades

if __name__ == "__main__":
    trades = run(sample_candles())
    out = ROOT / "results" / "backtest_trades.csv"
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["direction","entry","stop_loss","take_profit","entry_bar","exit_bar","outcome","R"])
        w.writeheader(); w.writerows(trades)
    closed = [t for t in trades if t["outcome"] != "open"]
    wins = sum(t["outcome"] == "win" for t in closed)
    print(f"Trades: {len(trades)} | Closed: {len(closed)} | Wins: {wins} | "
          f"Win rate: {(wins/len(closed)*100 if closed else 0):.1f}% | Net R: {sum(t['R'] for t in trades):.1f}")
    print("Wrote", out)

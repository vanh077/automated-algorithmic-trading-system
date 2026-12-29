"""Live/dry-run MT5 execution layer. Parameters live in config.json so the
strategy can be adapted without changing the underlying algorithm."""
import json, time, pathlib
from strategy import Candle, evaluate

ROOT = pathlib.Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "config.json").read_text())

def to_candles(rates):
    return [Candle(str(r["time"]), float(r["open"]), float(r["high"]),
                   float(r["low"]), float(r["close"])) for r in rates]

def main():
    try:
        import MetaTrader5 as mt5
    except ImportError:
        print("MetaTrader5 package not installed. Run: pip install -r requirements.txt")
        print("Dry-run logic is in src/backtest.py and tests/test_strategy.py")
        return
    if not mt5.initialize():
        print("MT5 initialize failed:", mt5.last_error()); return
    tf = {"M5": mt5.TIMEFRAME_M5, "M15": mt5.TIMEFRAME_M15,
          "H1": mt5.TIMEFRAME_H1, "H4": mt5.TIMEFRAME_H4, "D1": mt5.TIMEFRAME_D1}
    symbol = CFG["symbol"]
    print(f"Monitoring {symbol} | dry_run={CFG['dry_run']} | Ctrl+C to stop")
    try:
        while True:
            daily = to_candles(mt5.copy_rates_from_pos(symbol, tf["D1"], 0, 10))
            htf = to_candles(mt5.copy_rates_from_pos(symbol, tf[CFG["htf_timeframe"]], 0, 50))
            ltf = to_candles(mt5.copy_rates_from_pos(symbol, tf[CFG["entry_timeframe"]], 0, 100))
            result = evaluate(daily, htf, ltf, CFG)
            print(result)
            if result and result["signal"] and not CFG["dry_run"]:
                s = result["signal"]
                tick = mt5.symbol_info_tick(symbol)
                price = tick.ask if s["direction"] == "BUY" else tick.bid
                request = {
                    "action": mt5.TRADE_ACTION_DEAL, "symbol": symbol,
                    "volume": CFG["lot_size"],
                    "type": mt5.ORDER_TYPE_BUY if s["direction"] == "BUY" else mt5.ORDER_TYPE_SELL,
                    "price": price, "sl": s["stop_loss"], "tp": s["take_profit"],
                    "deviation": CFG["deviation_points"], "magic": CFG["magic_number"],
                    "comment": "Fractal Bot", "type_time": mt5.ORDER_TIME_GTC,
                    "type_filling": mt5.ORDER_FILLING_IOC,
                }
                print(mt5.order_send(request))
            time.sleep(CFG["poll_seconds"])
    except KeyboardInterrupt:
        print("Stopped.")
    finally:
        mt5.shutdown()

if __name__ == "__main__":
    main()

import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "src"))
from strategy import Candle, daily_bias, cisd, evaluate
CFG = json.loads((pathlib.Path(__file__).parent.parent / "config.json").read_text())
def C(o,h,l,c): return Candle("t",o,h,l,c)
def test_daily_bias():
    assert daily_bias([C(100,105,99,104), C(104,106,103,105)]) == 1
    assert daily_bias([C(104,105,99,100), C(100,101,98,99)]) == -1
def test_cisd():
    candles=[C(100,101,98,99),C(99,100,97,98),C(98,103,97,102),C(102,103,101,102)]
    assert cisd(candles,1) is True
if __name__=="__main__":
    test_daily_bias(); test_cisd(); print("All tests passed")

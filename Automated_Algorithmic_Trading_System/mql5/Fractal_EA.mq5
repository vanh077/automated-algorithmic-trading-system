//+------------------------------------------------------------------+
//| Fractal_Fractal_EA.mq5 - Fractal Model rule approximation  |
//| Educational project only. Test on demo before any live use.      |
//+------------------------------------------------------------------+
#property strict
input double LotSize = 0.01;
input double RewardRisk = 2.0;
input int    SwingLength = 5;
input int    MagicNumber = 20261229;
input bool   DryRun = true;

int DailyBias()
  {
   double o=iOpen(_Symbol,PERIOD_D1,1), c=iClose(_Symbol,PERIOD_D1,1);
   if(c>o) return 1; if(c<o) return -1; return 0;
  }
bool HtfReversal(int bias)
  {
   double ph=iHigh(_Symbol,PERIOD_H4,2), pl=iLow(_Symbol,PERIOD_H4,2), po=iOpen(_Symbol,PERIOD_H4,2);
   double lh=iHigh(_Symbol,PERIOD_H4,1), ll=iLow(_Symbol,PERIOD_H4,1), lc=iClose(_Symbol,PERIOD_H4,1);
   if(bias==1)  return (ll<pl && lc>po);
   if(bias==-1) return (lh>ph && lc<po);
   return false;
  }
bool Cisd(int bias)
  {
   double lastClose=iClose(_Symbol,_Period,1);
   for(int i=2;i<30;i++)
     {
      double o=iOpen(_Symbol,_Period,i), c=iClose(_Symbol,_Period,i);
      if(bias==1 && c<o)  return lastClose>o;
      if(bias==-1 && c>o) return lastClose<o;
     }
   return false;
  }
bool SwingBreak(int bias)
  {
   double lastClose=iClose(_Symbol,_Period,1);
   double hi=-1e100, lo=1e100;
   for(int i=2;i<SwingLength+2;i++)
     { hi=MathMax(hi,iHigh(_Symbol,_Period,i)); lo=MathMin(lo,iLow(_Symbol,_Period,i)); }
   if(bias==1)  return lastClose>hi;
   if(bias==-1) return lastClose<lo;
   return false;
  }
void OnTick()
  {
   static datetime lastBar=0;
   datetime bar=iTime(_Symbol,_Period,0);
   if(bar==lastBar) return; lastBar=bar;
   int bias=DailyBias();
   if(bias==0 || !HtfReversal(bias) || !Cisd(bias) || !SwingBreak(bias)) return;
   double entry=iClose(_Symbol,_Period,1);
   double stop=(bias==1)? iLow(_Symbol,_Period,iLowest(_Symbol,_Period,MODE_LOW,SwingLength*2,1))
                        : iHigh(_Symbol,_Period,iHighest(_Symbol,_Period,MODE_HIGH,SwingLength*2,1));
   double risk=MathAbs(entry-stop);
   double tp=entry+bias*risk*RewardRisk;
   Print("Fractal signal bias=",bias," entry=",entry," SL=",stop," TP=",tp," DryRun=",DryRun);
   if(DryRun) return;
   MqlTradeRequest req={}; MqlTradeResult res={};
   req.action=TRADE_ACTION_DEAL; req.symbol=_Symbol; req.volume=LotSize;
   req.type=(bias==1)?ORDER_TYPE_BUY:ORDER_TYPE_SELL;
   req.price=(bias==1)?SymbolInfoDouble(_Symbol,SYMBOL_ASK):SymbolInfoDouble(_Symbol,SYMBOL_BID);
   req.sl=stop; req.tp=tp; req.magic=MagicNumber; req.comment="Fractal EA";
   OrderSend(req,res);
  }

"""V7.2 parallel reconciliation; does not run trading logic or mutate portfolio."""
import datetime as dt,json,math
from pathlib import Path
from decimal import Decimal,ROUND_HALF_UP
P=Path('docs');C=Decimal('0.01')
def D(v):
 x=Decimal(str(v))
 if not x.is_finite():raise ValueError('Nonfinite number')
 return x
def rnd(v):return v.quantize(C,rounding=ROUND_HALF_UP)
def read(n):return json.loads((P/n).read_text(encoding='utf-8'))
def main():
 result={'mode':'PARALEL GOZLEM - SANAL ISLEM YOK','updated_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'status':'INCELE','warnings':[],'checks':{},'legacy':{},'shadow':{}}
 try:
  paper=read('paper_state.json');sim=read('sim.json');data=read('data.json');ledger=read('ledger_v66.json')
  quotes={x['symbol']:D(x['price']) for x in data['stocks'] if x.get('price') is not None}
  cash=D(paper['cash']);legacy_cash=D(sim['cash']);legacy_equity=D(sim['equity']);value=Decimal('0')
  for sym,p in paper['positions'].items():
   if sym not in quotes:raise ValueError('Missing quote '+sym)
   value+=D(p['qty'])*quotes[sym]
  shadow_equity=rnd(cash+value)
  result['legacy']={'cash_tl':str(rnd(legacy_cash)),'equity_tl':str(rnd(legacy_equity))}
  result['shadow']={'cash_tl':str(rnd(cash)),'equity_tl':str(shadow_equity),'recorded_realized_tl':str(rnd(D(ledger['realized_pnl_tl']))),'recorded_unrealized_tl':str(rnd(D(ledger['unrealized_pnl_tl'])))}
  result['checks']['cash_match']=abs(cash-legacy_cash)<=C
  result['checks']['equity_match']=abs(shadow_equity-legacy_equity)<=C
  result['checks']['position_symbols_match']=set(paper['positions'])==set(sim['positions'])
  result['checks']['ledger_reconciled']=ledger.get('reconciled') is True
  # Profit bridge: do not silently use estimated fees as recorded ones.
  initial=Decimal('100000');bridge=rnd((legacy_equity-initial)-(D(ledger['realized_pnl_tl'])+D(ledger['unrealized_pnl_tl'])))
  result['shadow']['unexplained_profit_gap_tl']=str(bridge)
  result['checks']['profit_bridge_match']=abs(bridge)<=C
  if not all(result['checks'].values()):result['warnings'].append('En az bir paralel muhasebe kontrolu basarisiz; eski sistemi degistirmeyin.')
  else:result['status']='OK'
 except Exception as e:result['warnings'].append('Rapor olusturulamadi: '+str(e))
 P.mkdir(exist_ok=True)
 (P/'parallel_v72.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
 print(result['status'],result['warnings'])
if __name__=='__main__':main()

"""V7 accounting baseline: deterministic IDs, fee provenance, strict P/L bridge."""
import datetime as dt, hashlib, json, math
from pathlib import Path
P=Path('docs');INITIAL=100000.0

def load(name):
 p=P/name
 return json.loads(p.read_text(encoding='utf-8')) if p.exists() else None
def num(v):
 x=float(v)
 if not math.isfinite(x):raise ValueError('Nonfinite number')
 return x
def main():
 out={'updated_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'mode':'SADECE RAPOR - ISLEM YOK','status':'INCELE','warnings':[],'transactions':[],'checks':{},'initial_capital_tl':INITIAL}
 try:
  state=load('paper_state.json');sim=load('sim.json');legacy=load('v65_trades.json') or {'trades':[]};data=load('data.json')
  if not state or not sim or not data:raise ValueError('Missing portfolio files')
  rows=[('paper',i,t) for i,t in enumerate(state.get('trades',[]))]+[('v65',i,t) for i,t in enumerate(legacy.get('trades',[]))]
  seen=set();cash_flow=0;estimated_fees=0;lots={};realized=0
  for src,i,t in rows:
   symbol=str(t['symbol']);side=str(t['side']).upper();qty=num(t['qty']);price=num(t['price']);gross=round(qty*price,2)
   if qty<=0 or price<=0:raise ValueError('Invalid trade')
   key=str(t.get('id') or hashlib.sha256(json.dumps([src,i,t],sort_keys=True,ensure_ascii=False).encode()).hexdigest()[:20])
   if key in seen:raise ValueError('Duplicate trade ID '+key)
   seen.add(key)
   recorded='fee' in t
   fee=num(t['fee']) if recorded else round(gross*.001,2)
   if not recorded:estimated_fees+=fee
   lots.setdefault(symbol,[])
   if side in ('AL','BUY','SANAL_AL'):
    cash_flow-=gross+(fee if recorded else 0)
    lots[symbol].append([qty,price+(fee/qty if recorded else 0)])
   elif side in ('SAT','SELL','SANAL_SAT'):
    cash_flow+=gross-(fee if recorded else 0)
    remaining=qty;cost=0
    while remaining>1e-8:
     if not lots[symbol]:raise ValueError('Sale without purchase '+symbol)
     lot=lots[symbol][0];used=min(lot[0],remaining);cost+=used*lot[1];lot[0]-=used;remaining-=used
     if lot[0]<1e-8:lots[symbol].pop(0)
    realized+=gross-(fee if recorded else 0)-cost
   else:raise ValueError('Unknown side '+side)
   out['transactions'].append({'id':key,'symbol':symbol,'side':side,'qty':qty,'price':price,'fee_tl':round(fee,2),'fee_provenance':'RECORDED' if recorded else 'ESTIMATE_ONLY','source':src})
  quotes={x['symbol']:num(x['price']) for x in data['stocks'] if x.get('price') is not None}
  unreal=0;market=0
  for symbol,p in state['positions'].items():
   qty=num(p['qty']);held=sum(l[0] for l in lots.get(symbol,[]))
   if abs(qty-held)>1e-6:raise ValueError('Quantity mismatch '+symbol)
   if symbol not in quotes:raise ValueError('Missing quote '+symbol)
   value=qty*quotes[symbol];market+=value
   unreal+=value-sum(l[0]*l[1] for l in lots[symbol])
  cash=num(state['cash']);equity=num(sim['equity']);expected=INITIAL+cash_flow
  out.update(cash_tl=round(cash,2),equity_tl=round(equity,2),realized_pnl_recorded_costs_tl=round(realized,2),unrealized_pnl_recorded_costs_tl=round(unreal,2),estimated_missing_fees_tl=round(estimated_fees,2),cash_gap_tl=round(cash-expected,2),pnl_gap_tl=round(equity-INITIAL-realized-unreal,2))
  out['checks']={'cash_equals_sim':abs(cash-num(sim['cash']))<=.02,'market_value_reconciles':abs(cash+market-equity)<=max(2,equity*.002),'cash_flow_reconciles':abs(cash-expected)<=.02,'profit_reconciles':abs(equity-INITIAL-realized-unreal)<=.02,'all_fees_recorded':estimated_fees==0}
  if not all(out['checks'].values()):out['warnings'].append('Muhasebe mutabakati eksik. Varsayimsal komisyonlar bakiyeye islenmedi.')
  else:out['status']='OK'
 except Exception as e:out['warnings'].append(str(e))
 P.mkdir(exist_ok=True)
 (P/'v7_accounting.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
 print(out['status'],out['warnings'])
if __name__=='__main__':main()

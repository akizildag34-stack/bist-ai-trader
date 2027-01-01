"""V7.1 shadow accounting engine. No orders, no mutation of existing portfolio."""
import json, hashlib, datetime as dt
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
P=Path('docs'); CENT=Decimal('0.01'); RATE=Decimal('0.001')
def D(x):return Decimal(str(x))
def rnd(x):return x.quantize(CENT,rounding=ROUND_HALF_UP)
def trade_id(symbol,side,day,qty,price):
 return hashlib.sha256(f'{symbol}|{side}|{day}|{qty}|{price}'.encode()).hexdigest()[:24]
def apply(state,symbol,side,day,qty,price):
 qty=int(qty);price=D(price)
 if qty<=0 or price<=0:raise ValueError('Invalid order')
 side=side.upper();gross=rnd(price*qty);fee=rnd(gross*RATE)
 key=trade_id(symbol,side,day,qty,price)
 if any(x['id']==key for x in state['journal']):return state,False
 positions=state['positions'];cash=D(state['cash'])
 if side=='AL':
  if cash<gross+fee:raise ValueError('Insufficient cash')
  old=positions.get(symbol,{'qty':0,'cost_tl':'0'})
  positions[symbol]={'qty':old['qty']+qty,'cost_tl':str(rnd(D(old['cost_tl'])+gross+fee))}
  cash-=gross+fee
 elif side=='SAT':
  old=positions.get(symbol)
  if not old or old['qty']<qty:raise ValueError('Insufficient shares')
  cost=D(old['cost_tl'])*D(qty)/D(old['qty'])
  old['qty']-=qty;old['cost_tl']=str(rnd(D(old['cost_tl'])-cost))
  if old['qty']==0:del positions[symbol]
  cash+=gross-fee
  state['realized_tl']=str(rnd(D(state['realized_tl'])+gross-fee-cost))
 else:raise ValueError('Invalid side')
 state['cash']=str(rnd(cash))
 state['journal'].append({'id':key,'date':day,'symbol':symbol,'side':side,'qty':qty,'price_tl':str(price),'gross_tl':str(gross),'fee_tl':str(fee)})
 return state,True
def main():
 # synthetic isolated tests, no existing portfolio files read or written
 state={'cash':'100000.00','positions':{},'journal':[],'realized_tl':'0'}
 state,created=apply(state,'TEST','AL','2027-01-01',10,'100')
 assert created and state['cash']=='98999.00'
 state,created=apply(state,'TEST','AL','2027-01-01',10,'100')
 assert not created and len(state['journal'])==1
 state,created=apply(state,'TEST','SAT','2027-01-03',2,'110')
 assert created and state['positions']['TEST']['qty']==8
 assert state['realized_tl']=='19.58'
 report={'updated_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'mode':'SHADOW TEST ONLY','status':'PASS','sample':state,'note':'Existing sim.py and paper_state.json unchanged'}
 P.mkdir(exist_ok=True)
 (P/'v71_shadow.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
 print('PASS')
if __name__=='__main__':main()

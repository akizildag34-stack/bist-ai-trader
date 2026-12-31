"""V6.6 read-only consolidated virtual trade journal and reconciliation."""
import json, math, datetime as dt
from pathlib import Path
P=Path('docs')
def read(name,default=None):
    p=P/name
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else default
def number(v):
    x=float(v)
    if not math.isfinite(x):raise ValueError('Nonfinite number')
    return x
def main():
    out={'updated_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'mode':'RAPOR - ISLEM YOK','status':'KONTROL','warnings':[],'trades':[],'positions':{},'realized_pnl_tl':0,'unrealized_pnl_tl':0,'reconciled':False}
    try:
        paper=read('paper_state.json');sim=read('sim.json');data=read('data.json')
        if not all([paper,sim,data]):raise ValueError('Required file missing')
        raw=[]
        for i,t in enumerate(paper.get('trades',[])):
            raw.append({'id':'paper-'+str(i),'date':t.get('date'),'symbol':t['symbol'],'side':t['side'],'qty':number(t['qty']),'price':number(t['price']),'fee':number(t.get('fee',0)),'source':'paper_state'})
        for t in (read('v65_trades.json',{'trades':[]}) or {'trades':[]})['trades']:
            raw.append({'id':t['id'],'date':t.get('time_utc'),'symbol':t['symbol'],'side':t['side'],'qty':number(t['qty']),'price':number(t['price']),'fee':number(t.get('fee',0)),'source':'v65_trades'})
        # Ledger ordering: legacy trades then V6.5. Stable deduplication by unique ID.
        ids=set();lots={}; realized=0
        for t in raw:
            if t['id'] in ids:continue
            ids.add(t['id']);symbol=t['symbol'];side=t['side'].upper();q=t['qty'];p=t['price'];fee=t['fee']
            if q<=0 or p<=0 or fee<0:raise ValueError('Invalid trade')
            lots.setdefault(symbol,[])
            if side in ('AL','BUY','SANAL_AL'):
                lots[symbol].append([q,p+fee/q])
            elif side in ('SAT','SELL','SANAL_SAT'):
                remain=q;cost=0
                while remain>1e-8:
                    if not lots[symbol]:raise ValueError('Sale exceeds recorded buys: '+symbol)
                    l=lots[symbol][0];used=min(remain,l[0]);cost+=used*l[1];l[0]-=used;remain-=used
                    if l[0]<1e-8:lots[symbol].pop(0)
                realized+=q*p-fee-cost
            else:raise ValueError('Unknown trade side: '+side)
            out['trades'].append(t)
        quotes={x['symbol']:number(x['price']) for x in data['stocks'] if x.get('price') is not None}
        unrealized=0;value=0
        for sym,position in paper['positions'].items():
            qty=number(position['qty']);held=sum(x[0] for x in lots.get(sym,[]))
            if abs(qty-held)>1e-6:raise ValueError('Position and ledger quantity mismatch: '+sym)
            if sym not in quotes:raise ValueError('Missing price: '+sym)
            cost=sum(x[0]*x[1] for x in lots[sym]);mark=qty*quotes[sym];value+=mark;unrealized+=mark-cost
            out['positions'][sym]={'qty':qty,'average_cost':round(cost/qty,4) if qty else None,'market_value_tl':round(mark,2),'unrealized_pnl_tl':round(mark-cost,2)}
        for sym,l in lots.items():
            if sym not in paper['positions'] and sum(x[0] for x in l)>1e-6:raise ValueError('Untracked position: '+sym)
        cash=number(paper['cash']);equity=number(sim['equity'])
        if abs(cash-number(sim['cash']))>.02:raise ValueError('Cash mismatch')
        if abs(cash+value-equity)>max(2,equity*.002):raise ValueError('Equity mismatch')
        out.update(status='OK',realized_pnl_tl=round(realized,2),unrealized_pnl_tl=round(unrealized,2),cash_tl=round(cash,2),equity_tl=round(equity,2),reconciled=True)
    except Exception as exc:
        out['status']='INCELE';out['warnings'].append(str(exc))
    P.mkdir(exist_ok=True)
    (P/'ledger_v66.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
    print(out['status'],out['warnings'])
if __name__=='__main__':main()

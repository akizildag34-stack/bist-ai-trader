"""V6.9: audit historical fee omissions without touching balances or orders."""
import datetime as dt, hashlib, json, math
from pathlib import Path
P=Path('docs');RATE=.001

def read(name):
    path=P/name
    return json.loads(path.read_text(encoding='utf-8')) if path.exists() else None

def money(v):
    n=float(v)
    if not math.isfinite(n):raise ValueError('Nonfinite amount')
    return n

def main():
    out={'updated_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'mode':'SADECE RAPOR - BAKIYE DEGISMEZ','status':'INCELE','warnings':[],'entries':[],'assumptions':{'fee_rate':RATE,'legacy_fee_is_estimate':True}}
    try:
        state=read('paper_state.json');old=read('v65_trades.json') or {'trades':[]};sim=read('sim.json');ledger=read('ledger_v66.json')
        if not state or not sim or not ledger:raise ValueError('Missing portfolio files')
        raw=[]
        for i,t in enumerate(state.get('trades',[])):
            raw.append((f'legacy-{i}',t,'paper_state'))
        for t in old.get('trades',[]):raw.append((t['id'],t,'v65_trades'))
        seen=set();estimated_missing=0
        for identifier,t,source in raw:
            if identifier in seen:continue
            seen.add(identifier)
            qty=money(t['qty']);price=money(t['price']);gross=round(qty*price,2)
            if qty<=0 or price<=0:raise ValueError('Invalid trade')
            fee_present='fee' in t
            fee=money(t['fee']) if fee_present else round(gross*RATE,2)
            if not fee_present:estimated_missing+=fee
            out['entries'].append({'id':identifier,'source':source,'symbol':t['symbol'],'side':t['side'],'qty':qty,'price':price,'gross_tl':gross,'fee_tl':round(fee,2),'fee_status':'RECORDED' if fee_present else 'ESTIMATED_NOT_POSTED','date':t.get('date',t.get('time_utc'))})
        out['estimated_unrecorded_fees_tl']=round(estimated_missing,2)
        out['cash_tl']=money(state['cash']);out['equity_tl']=money(sim['equity'])
        out['cash_gap_from_v67_tl']=None
        prior=read('reconcile_v67.json')
        if prior:out['cash_gap_from_v67_tl']=prior.get('cash_flow_gap_tl')
        out['warnings'].append('Legacy fee estimates are NOT confirmed; no cash or P/L adjustment performed.')
        out['warnings'].append('Check original sim.py and historical commits before backfilling fees.')
    except Exception as e:out['warnings'].append('Audit failed: '+str(e))
    P.mkdir(exist_ok=True)
    (P/'accounting_v69.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
    print(out['status'],out['warnings'])
if __name__=='__main__':main()

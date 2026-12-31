"""V6.7 read-only P/L bridge: never invent a balancing transaction."""
import json, math, datetime as dt
from pathlib import Path
P=Path('docs'); INITIAL=100000.0

def load(name):return json.loads((P/name).read_text(encoding='utf-8'))
def n(x):
    y=float(x)
    if not math.isfinite(y):raise ValueError('Gecersiz sayi')
    return y

def main():
    out={'updated_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'mode':'SADECE DENETIM','status':'INCELE','initial_capital_tl':INITIAL,'warnings':[],'checks':{}}
    try:
        paper=load('paper_state.json');sim=load('sim.json');ledger=load('ledger_v66.json');data=load('data.json')
        cash=n(paper['cash']);simcash=n(sim['cash']);equity=n(sim['equity'])
        realized=n(ledger['realized_pnl_tl']);unreal=n(ledger['unrealized_pnl_tl'])
        pnl=equity-INITIAL; explained=realized+unreal;diff=round(pnl-explained,2)
        out.update(cash_tl=round(cash,2),equity_tl=round(equity,2),total_pnl_tl=round(pnl,2),realized_pnl_tl=round(realized,2),unrealized_pnl_tl=round(unreal,2),ledger_explained_pnl_tl=round(explained,2),unexplained_difference_tl=diff)
        out['checks']['cash_match']=abs(cash-simcash)<=.02
        out['checks']['positions_match']=set(paper['positions'])==set(sim['positions'])
        quotes={x['symbol']:n(x['price']) for x in data['stocks'] if x.get('price') is not None}
        market=0
        for sym,pos in paper['positions'].items():
            if sym not in quotes:raise ValueError('Eksik fiyat: '+sym)
            market+=n(pos['qty'])*quotes[sym]
        out['checks']['market_value_match']=abs(cash+market-equity)<=max(2,equity*.002)
        out['checks']['ledger_reconciled']=ledger.get('reconciled') is True
        out['checks']['pnl_bridge_match']=abs(diff)<=.02
        # Cash flow implied by recorded trades, for diagnosis only.
        trades=ledger.get('trades',[]); flows=0
        for t in trades:
            qty=n(t['qty']);price=n(t['price']);fee=n(t.get('fee',0));side=t['side'].upper()
            if side in ('AL','BUY','SANAL_AL'):flows-=qty*price+fee
            elif side in ('SAT','SELL','SANAL_SAT'):flows+=qty*price-fee
            else:raise ValueError('Bilinmeyen islem tipi')
        expected_cash=INITIAL+flows
        out['expected_cash_from_recorded_trades_tl']=round(expected_cash,2)
        out['cash_flow_gap_tl']=round(cash-expected_cash,2)
        if abs(out['cash_flow_gap_tl'])>.02:out['warnings'].append('Islem defterindeki nakit akisi ile mevcut nakit uyusmuyor; eksik kayit veya baslangic farki olabilir.')
        if abs(diff)>.02:out['warnings'].append('Toplam kar ile gerceklesmis+gerceklesmemis kar uyusmuyor. Otomatik duzeltme yapilmadi.')
        if not all(out['checks'].values()):out['warnings'].append('En az bir mutabakat kontrolu basarisiz.')
        out['status']='OK' if not out['warnings'] else 'INCELE'
    except Exception as exc:out['warnings'].append('Denetim tamamlanamadi: '+str(exc))
    P.mkdir(exist_ok=True)
    (P/'reconcile_v67.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
    print(out['status'],out['warnings'])
if __name__=='__main__':main()

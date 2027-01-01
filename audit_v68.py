"""V6.8: read-only forensic audit of virtual portfolio history."""
import json, math, datetime as dt
from pathlib import Path
P=Path('docs')
def read(name):
    p=P/name
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else None
def num(v):
    x=float(v)
    if not math.isfinite(x):raise ValueError('Nonfinite number')
    return x
def main():
    out={'mode':'SALT OKUNUR - BAKIYE DEGISMEZ','updated_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'status':'INCELE','warnings':[],'evidence':{},'hypotheses':[]}
    try:
        paper=read('paper_state.json');sim=read('sim.json');ledger=read('ledger_v66.json');prior=read('reconcile_v67.json');v65=read('v65_trades.json');data=read('data.json')
        if any(x is None for x in (paper,sim,ledger,prior,data)):raise ValueError('Gerekli rapor/dosya eksik')
        cash=num(paper['cash']);equity=num(sim['equity']);initial=num(prior['initial_capital_tl'])
        realized=num(ledger['realized_pnl_tl']);unrealized=num(ledger['unrealized_pnl_tl'])
        cashflows=[];net=0;buy_gross=0;buy_fee=0;sell_gross=0;sell_fee=0
        for t in ledger['trades']:
            q=num(t['qty']);p=num(t['price']);fee=num(t.get('fee',0));side=t['side'].upper()
            if q<=0 or p<=0 or fee<0:raise ValueError('Gecersiz islem')
            if side in ('AL','BUY','SANAL_AL'):
                flow=-(q*p+fee);buy_gross+=q*p;buy_fee+=fee
            elif side in ('SAT','SELL','SANAL_SAT'):
                flow=q*p-fee;sell_gross+=q*p;sell_fee+=fee
            else:raise ValueError('Bilinmeyen islem tipi')
            net+=flow
            cashflows.append({'id':t.get('id'),'symbol':t['symbol'],'side':side,'gross_tl':round(q*p,2),'recorded_fee_tl':round(fee,2),'net_cash_change_tl':round(flow,2),'source':t.get('source')})
        expected=initial+net;cash_gap=round(cash-expected,2);pnl_gap=round((equity-initial)-(realized+unrealized),2)
        out['evidence']={'starting_cash_assumption_tl':initial,'cash_tl':round(cash,2),'equity_tl':round(equity,2),'recorded_buy_gross_tl':round(buy_gross,2),'recorded_buy_fees_tl':round(buy_fee,2),'recorded_sell_gross_tl':round(sell_gross,2),'recorded_sell_fees_tl':round(sell_fee,2),'cash_expected_from_ledger_tl':round(expected,2),'cash_gap_tl':cash_gap,'total_pnl_tl':round(equity-initial,2),'ledger_pnl_tl':round(realized+unrealized,2),'pnl_gap_tl':pnl_gap,'trade_cashflows':cashflows,'legacy_trade_count':len(paper.get('trades',[])),'v65_trade_count':len((v65 or {}).get('trades',[])),'ledger_reconciled':ledger.get('reconciled')}
        if abs(cash_gap)>.02:out['warnings'].append('Nakit akisi eksik veya baslangic bakiyesi varsayimi yanlis olabilir.')
        if abs(pnl_gap)>.02:out['warnings'].append('Toplam kar ile islem bazli kar farkli.')
        # Only scenario estimates, never automatically post a missing commission.
        if buy_gross>0:
            out['hypotheses'].append({'label':'Kayitsiz alis komisyonu senaryosu (%0,1)','hypothetical_fee_tl':round(buy_gross*.001,2),'cash_gap_after_hypothesis_tl':round(cash_gap+buy_gross*.001,2),'verified':False})
        out['hypotheses'].append({'label':'Eksik tarihsel nakit hareketi veya devir bakiyesi','verified':False,'note':'GitHub commit gecmisi ve orijinal sim.py hesaplama kurallari incelenmeli.'})
        if not out['warnings']:out['status']='OK'
    except Exception as e:out['warnings'].append('Denetim tamamlanamadi: '+str(e))
    P.mkdir(exist_ok=True)
    (P/'audit_v68.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
    print(out['status'],out['warnings'])
if __name__=='__main__':main()

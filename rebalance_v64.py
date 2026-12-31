"""V6.4: sanal pozisyon azaltma onerisi; varsayilan salt-okunur."""
import datetime as dt, json, math, os
from pathlib import Path
P=Path('docs'); P.mkdir(exist_ok=True)
TARGET=.10; TRIGGER=.105; COMMISSION=.001

def load(name): return json.loads((P/name).read_text(encoding='utf-8'))
def finite(x):
    x=float(x)
    if not math.isfinite(x): raise ValueError('Gecersiz sayi')
    return x

def run():
    result={'updated_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'mode':'ONERI - ISLEM YOK','status':'KONTROL','proposals':[],'warnings':[],'commission_rate':COMMISSION}
    try:
        paper=load('paper_state.json'); sim=load('sim.json'); data=load('data.json')
        equity=finite(sim['equity']); cash=finite(paper['cash'])
        if equity<=0 or cash<0 or abs(cash-finite(sim['cash']))>.02: raise ValueError('Nakit/portfoy mutabakatsizligi')
        positions=paper['positions']; sim_positions=sim['positions']
        if set(positions)!=set(sim_positions): raise ValueError('Pozisyon sembolleri uyusmuyor')
        quotes={str(row['symbol']):finite(row['price']) for row in data['stocks'] if row.get('price') is not None}
        total=0
        for sym,pos in positions.items():
            if sym not in quotes or quotes[sym]<=0: raise ValueError(sym+' fiyati yok')
            qty=finite(pos['qty']); price=quotes[sym]
            if qty<0: raise ValueError(sym+' negatif miktar')
            value=qty*price; total+=value
            weight=value/equity
            if weight>TRIGGER:
                # tam hisse adetleri; komisyon hesabi varsayimsaldir
                sell=min(int(qty),max(0,math.ceil((value-TARGET*equity)/price)))
                gross=sell*price; fee=round(gross*COMMISSION,2)
                result['proposals'].append({'symbol':sym,'current_qty':qty,'current_weight_pct':round(weight*100,3),'target_weight_pct':10.0,'suggested_sell_qty':sell,'price_reference':price,'estimated_gross_tl':round(gross,2),'estimated_commission_tl':fee,'estimated_net_tl':round(gross-fee,2),'note':'Yalnizca sanal teklif; emir gonderilmedi'})
        if abs(cash+total-equity)>max(2,equity*.002): raise ValueError('Guncel fiyatlar ile portfoy degeri uyusmuyor')
        result['status']='ONERI_HAZIR' if result['proposals'] else 'AZALTMA_GEREKMIYOR'
    except Exception as exc:
        result['status']='VERI_HATASI';result['warnings'].append(str(exc));result['proposals']=[]
    (P/'rebalance_v64.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(result['status'],result['proposals'],result['warnings'])
if __name__=='__main__':run()

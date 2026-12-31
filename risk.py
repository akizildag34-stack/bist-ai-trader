"""V6.1 sanal risk kapisi: sim.json tek deger kaynagi, durum mutabakati.
Gercek emir iletmez. Risk kapisi sadece sim.py calismasini engelleyebilir.
"""
import datetime as dt
import json
import math
import os
from pathlib import Path
from zoneinfo import ZoneInfo

DOCS=Path('docs')
NOW=dt.datetime.now(dt.timezone.utc)
TODAY=NOW.astimezone(ZoneInfo('Europe/Istanbul')).date().isoformat()

def load(name):
    p=DOCS/name
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else None

def num(value):
    x=float(value)
    if not math.isfinite(x):raise ValueError('Sonlu olmayan deger')
    return x

def main():
    reasons=[]
    data=load('data.json'); sim=load('sim.json'); paper=load('paper_state.json')
    previous=load('risk_state.json') or {'day':TODAY,'day_start':None,'peak':None}
    equity=None; exposure=None; cash=None
    if not data or not data.get('stocks'):
        reasons.append('Tarama verisi yok')
    else:
        try:
            stamp=dt.datetime.fromisoformat(data['updated_utc'].replace('Z','+00:00'))
            if stamp.tzinfo is None or not (-300<=(NOW-stamp).total_seconds()<=10800):
                reasons.append('Tarama zamani gecersiz veya 3 saatten eski')
            if sum(x.get('price') is not None for x in data['stocks'])<3:
                reasons.append('3 hisseden azinda fiyat var')
        except (ValueError,TypeError,KeyError):reasons.append('Tarama zamani veya fiyat bilgisi gecersiz')
    if sim is None or paper is None:
        reasons.append('sim.json veya paper_state.json eksik')
    else:
        try:
            cash=num(paper['cash']); equity=num(sim['equity'])
            sim_cash=num(sim['cash']); positions=paper['positions']; sim_positions=sim['positions']
            if abs(cash-sim_cash)>.02:reasons.append('Nakit mutabakatsizligi')
            if set(positions)!=set(sim_positions):reasons.append('Pozisyon sembolleri mutabakatsiz')
            exposure=equity-cash
            if equity<=0 or cash<0 or exposure<-.02:reasons.append('Gecersiz sanal bakiye')
            if equity>0 and exposure/equity>.30:reasons.append('Toplam pozisyon agirligi %30 ustunde')
            # Her pozisyonu ayni kaynakta bulunan son fiyatla mutabik kil.
            # sim.json toplam degerin kaynagidir; risk ikinci farkli deger uretmez.
            quote={x['symbol']:x for x in (data or {}).get('stocks',[]) if x.get('price') is not None}
            value_sum=0.0
            for sym,p in positions.items():
                if sym not in sim_positions or p!=sim_positions[sym]:
                    reasons.append(sym+' pozisyon kaydi farkli');continue
                if sym not in quote:
                    reasons.append(sym+' guncel fiyat yok');continue
                qty=num(p['qty']); price=num(quote[sym]['price'])
                if qty<0 or price<=0:raise ValueError('Gecersiz fiyat/adet')
                value=qty*price;value_sum+=value
                if equity>0 and value/equity>.105:reasons.append(sym+' agirligi %10,5 ustunde')
            # Veri tarihleri uyusmuyorsa yanlis pozitif karari engelle.
            if positions:
                implied=cash+value_sum
                tolerance=max(2.0,abs(equity)*.002)
                if abs(implied-equity)>tolerance:
                    reasons.append('Portfoy fiyat mutabakatsizligi: '+str(round(implied-equity,2))+' TL')
            if previous.get('day')!=TODAY:
                previous={'day':TODAY,'day_start':equity,'peak':max(equity,num(previous.get('peak') or equity))}
            if previous.get('day_start') is None:previous['day_start']=equity
            if previous.get('peak') is None:previous['peak']=equity
            previous['peak']=max(num(previous['peak']),equity)
            if equity<num(previous['day_start'])*.98:reasons.append('Gunluk sanal kayip %2 ustunde')
            if equity<num(previous['peak'])*.90:reasons.append('Zirveden sanal dusus %10 ustunde')
        except (ValueError,TypeError,KeyError,ZeroDivisionError):reasons.append('Sanal portfoy degerleri gecersiz')
    if Path('STOP_BOT.txt').exists():reasons.append('STOP_BOT.txt manuel durdurma')
    status='DURDURULDU' if reasons else 'ACIK'
    DOCS.mkdir(exist_ok=True)
    DOCS.joinpath('risk_state.json').write_text(json.dumps(previous,ensure_ascii=False,indent=2),encoding='utf-8')
    DOCS.joinpath('health.json').write_text(json.dumps({
        'updated_utc':NOW.isoformat(),'status':status,'reasons':reasons,
        'equity':round(equity,2) if equity is not None else None,
        'cash':round(cash,2) if cash is not None else None,
        'exposure':round(exposure,2) if exposure is not None else None,
        'valuation_source':'docs/sim.json (risk ve portfoy ekrani ayni toplam degeri kullanir)',
        'scope':'Yalnizca sanal sim.py calistirma kapisi; gercek emir yok'
    },ensure_ascii=False,indent=2),encoding='utf-8')
    with open(os.environ.get('GITHUB_OUTPUT','/dev/null'),'a',encoding='utf-8') as f:
        f.write('allowed='+('false' if reasons else 'true')+'\n')
    print(status, ' | '.join(reasons) if reasons else 'Mutabakat ve risk kontrolleri gecti')
if __name__=='__main__':main()

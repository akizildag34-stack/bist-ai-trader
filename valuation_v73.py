"""V7.3 independent read-only portfolio valuation and stale data gate."""
import json, datetime as dt
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
P=Path('docs');CENT=Decimal('0.01');TOL=CENT

def dec(x):
    v=Decimal(str(x))
    if not v.is_finite():raise ValueError('Gecersiz sayi')
    return v

def load(n):return json.loads((P/n).read_text(encoding='utf-8'))
def main():
    now=dt.datetime.now(dt.timezone.utc)
    out={'updated_utc':now.isoformat(),'mode':'SADECE DENETIM - ISLEM YOK','status':'DURDURULDU','allow_new_paper_buys':False,'reasons':[],'positions':{}}
    try:
        paper=load('paper_state.json');sim=load('sim.json');data=load('data.json')
        stamp=dt.datetime.fromisoformat(data['updated_utc'].replace('Z','+00:00'))
        if stamp.tzinfo is None:raise ValueError('Veri zamani saat dilimi icermiyor')
        age=(now-stamp).total_seconds()/3600
        out['data_age_hours']=round(age,2)
        if age<-.1 or age>3:out['reasons'].append('Tarama verisi 3 saatten eski veya zaman damgasi gecersiz')
        quotes={}
        for row in data['stocks']:
            symbol=str(row['symbol'])
            if symbol in quotes:raise ValueError('Yinelenen sembol: '+symbol)
            quotes[symbol]=row
        cash=dec(paper['cash']);oldcash=dec(sim['cash']);old_equity=dec(sim['equity'])
        if cash<0 or abs(cash-oldcash)>TOL:out['reasons'].append('Nakit tutarsiz')
        total=cash
        for sym,pos in paper['positions'].items():
            if sym not in quotes:out['reasons'].append(sym+' fiyati yok');continue
            row=quotes[sym];price=dec(row['price']);qty=dec(pos['qty'])
            if price<=0 or qty<0:raise ValueError('Gecersiz pozisyon/fiyat: '+sym)
            candle=dt.date.fromisoformat(row['date']);days=(now.date()-candle).days
            if days<0 or days>5:out['reasons'].append(sym+' fiyat tarihi eski/gelecek')
            value=(price*qty).quantize(CENT,rounding=ROUND_HALF_UP);total+=value
            out['positions'][sym]={'qty':str(qty),'price_tl':str(price),'price_date':row['date'],'value_tl':str(value)}
        if set(paper['positions'])!=set(sim['positions']):out['reasons'].append('Pozisyon sembolleri farkli')
        new_equity=total.quantize(CENT,rounding=ROUND_HALF_UP)
        diff=(old_equity-new_equity).quantize(CENT,rounding=ROUND_HALF_UP)
        out.update(cash_tl=str(cash),legacy_equity_tl=str(old_equity),recalculated_equity_tl=str(new_equity),difference_legacy_minus_new_tl=str(diff))
        if abs(diff)>TOL:out['reasons'].append('Portfoy degerleme farki: '+str(diff)+' TL')
        if not out['reasons']:out['status']='ACIK';out['allow_new_paper_buys']=True
    except (OSError,KeyError,ValueError,TypeError,InvalidOperation,OverflowError) as e:
        out['reasons'].append('Denetim hatasi: '+str(e))
    P.mkdir(exist_ok=True)
    (P/'valuation_v73.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
    print(out['status'],out['reasons'])
if __name__=='__main__':main()

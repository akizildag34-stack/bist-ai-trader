"""V5 bagimsiz denetim: piyasa filtresi, islem kar/zarar, iki tarihsel test bolumu.
Gecmis veride ayni parametreler kullanilir; out-of-sample iddiasi yoktur.
"""
import json,datetime as dt,statistics
from pathlib import Path
import yfinance as yf
from zoneinfo import ZoneInfo
from scan import analyze,getbars
TZ=ZoneInfo('Europe/Istanbul')
SYMS=['THYAO','ASELS','GARAN']; FEE=.001

def market_history():
    df=yf.Ticker('XU100.IS').history(period='2y',interval='1d',auto_adjust=False,timeout=15)
    today=dt.datetime.now(TZ).date()
    return {str(t.date()):float(r['Close']) for t,r in df.iterrows() if t.date()<today and float(r['Close'])>0}

def evaluate(b,market,lo,hi):
    cash=100000.;qty=0;entry=0;cost=0;closed=[];curve=[];blocked=0
    for i in range(lo,hi):
        if i<65:continue
        history=[x['close'] for x in b[:i]];signal=analyze(history)['signal']
        date=b[i-1]['date']; prior_market=[v for d,v in market.items() if d<=date]
        # Piyasa verisi yoksa yeni alis yapilmaz; satis islemleri engellenmez.
        allowed=len(prior_market)>=50 and prior_market[-1]>statistics.mean(prior_market[-50:])
        op=b[i]['open']
        if qty and (signal=='SAT/UYARI' or history[-1]<=entry*.95 or history[-1]>=entry*1.10):
            proceeds=qty*op*(1-FEE);cash+=proceeds;closed.append(round(proceeds-cost,2));qty=0
        elif not qty and signal=='AL ADAYI':
            if not allowed:blocked+=1
            else:
                n=int(min(cash,10000)/(op*(1+FEE)))
                if n:qty=n;entry=op;cost=n*op*(1+FEE);cash-=cost
        curve.append(cash+qty*b[i]['close'])
    peak=100000.;dd=0
    for x in curve:peak=max(peak,x);dd=min(dd,x/peak-1)
    end=curve[-1] if curve else 100000.
    wins=[x for x in closed if x>0];losses=[x for x in closed if x<0]
    return {'return_pct':round((end/100000-1)*100,2),'max_drawdown_pct':round(dd*100,2),
            'closed_trades':len(closed),'wins':len(wins),'losses':len(losses),
            'avg_win_tl':round(statistics.mean(wins),2) if wins else None,
            'avg_loss_tl':round(statistics.mean(losses),2) if losses else None,
            'blocked_buys':blocked}

def main():
    errors=[];reports=[]
    try:market=market_history()
    except Exception as e:market={};errors.append('XU100.IS: '+type(e).__name__)
    for sym in SYMS:
        try:
            b=getbars(sym,'2y')
            if len(b)<140:raise ValueError('Yetersiz tarihsel veri')
            # Dondurulmus parametrelerle kronolojik iki bolum; egitim ve test ayri optimize edilmiyor.
            mid=65+(len(b)-65)//2
            reports.append({'symbol':sym,'first':evaluate(b,market,65,mid),
                            'second':evaluate(b,market,mid,len(b)),
                            'first_dates':[b[65]['date'],b[mid-1]['date']],
                            'second_dates':[b[mid]['date'],b[-1]['date']]})
        except Exception as e:errors.append(sym+': '+type(e).__name__)
    output={'updated_utc':dt.datetime.now(dt.timezone.utc).isoformat(),
            'market_filter':'XU100.IS onceki kapanis > son 50 kapanis ortalamasi; eksik veri durumunda yeni AL engellenir',
            'mode':'GECMIS TEST / SANAL / GERCEK EMIR YOK','reports':reports,'errors':errors,
            'disclaimer':'Iki bolum kronolojik olsa da kurallar daha onceki sonuclardan etkilenmistir; bagimsiz ileriye donuk dogrulama degildir.'}
    Path('docs/audit.json').write_text(json.dumps(output,ensure_ascii=False,indent=2))
    print('Denetim raporu:',len(reports),'Hatalar:',errors)
if __name__=='__main__':main()

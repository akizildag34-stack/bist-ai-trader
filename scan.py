"""V2: Ucretsiz gecikmeli veriyle tarama; gercek emir gondermez."""
import datetime as dt
import json
import math
import os
from pathlib import Path
from zoneinfo import ZoneInfo
import yfinance as yf

TZ = ZoneInfo('Europe/Istanbul')

def ema(values, span):
    a=2/(span+1); out=[]; e=None
    for x in values:
        e=x if e is None else a*x+(1-a)*e
        out.append(e)
    return out

def rsi(values, period=14):
    if len(values)<period+2:return None
    diffs=[values[i]-values[i-1] for i in range(1,len(values))]
    gains=[max(x,0) for x in diffs]; losses=[max(-x,0) for x in diffs]
    g=sum(gains[:period])/period; l=sum(losses[:period])/period
    for i in range(period,len(diffs)):
        g=(g*(period-1)+gains[i])/period
        l=(l*(period-1)+losses[i])/period
    return 100 if l==0 else round(100-100/(1+g/l),1)

def analyze(values):
    if len(values)<65:return None
    ma20=sum(values[-20:])/20; ma50=sum(values[-50:])/50
    e12=ema(values,12); e26=ema(values,26)
    macd=[a-b for a,b in zip(e12,e26)]
    hist=macd[-1]-ema(macd,9)[-1]
    rv=rsi(values)
    # Yalnizca gosterge tabanli izleme sinyali, garanti veya tavsiye degil.
    bullish=values[-1]>ma20>ma50 and hist>0 and 40<=rv<=70
    bearish=values[-1]<ma20<ma50 and hist<0
    sig='AL ADAYI' if bullish else 'SAT/UYARI' if bearish else 'BEKLE'
    return {'signal':sig,'rsi':rv,'macd_hist':round(hist,4), 'ma20':round(ma20,2), 'ma50':round(ma50,2), 'stop_example':round(values[-1]*0.95,2), 'target_example':round(values[-1]*1.10,2), 'reason':'Trend, MACD histogrami ve RSI birlikte degerlendirildi'}

def main():
    raw=Path('symbols.txt').read_text(encoding='utf-8')
    symbols=list(dict.fromkeys(w.upper() for line in raw.splitlines() if not line.lstrip().startswith('#') for w in line.split() if w.isascii() and w.isalpha()))[:120]
    now=dt.datetime.now(TZ)
    result=[]
    for sym in symbols:
        item={'symbol':sym,'signal':'VERI YOK','price':None,'date':None,'reason':'Veri alinamadi'}
        try:
            df=yf.Ticker(sym+'.IS').history(period='1y',interval='1d',auto_adjust=False,timeout=12)
            if not df.empty:
                df=df[[d.date()<now.date() for d in df.index]]
                closes=[float(x) for x in df['Close'].dropna().tolist() if math.isfinite(float(x)) and float(x)>0]
                if len(closes)>=65:
                    item.update(analyze(closes))
                    item['price']=round(closes[-1],2)
                    item['date']=str(df.index[-1].date())
                else:item['reason']='65 tamamlanmis mum bulunamadi'
        except Exception as e:item['reason']='Veri hatasi: '+type(e).__name__
        result.append(item)
    result.sort(key=lambda x:({'AL ADAYI':0,'BEKLE':1,'SAT/UYARI':2,'VERI YOK':3}.get(x['signal'],4),x['symbol']))
    payload={'updated_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'mode':'ANALIZ / SANAL IZLEME; GERCEK EMIR YOK','universe':'symbols.txt manuel izleme listesi; resmi BIST100 uyelik garantisi yok','count':len(result),'stocks':result}
    Path('docs').mkdir(exist_ok=True)
    Path('docs/data.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Taranan:',len(result),'Verili:',sum(x['price'] is not None for x in result))

if __name__=='__main__':main()

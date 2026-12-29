import datetime as dt,json,math,statistics
from pathlib import Path
from zoneinfo import ZoneInfo
import yfinance as yf
TZ=ZoneInfo('Europe/Istanbul')
def ema(a,n):
 out=[]; v=None; k=2/(n+1)
 for x in a:
  v=x if v is None else k*x+(1-k)*v;out.append(v)
 return out
def analyze(a):
 if len(a)<65:return None
 ma20=statistics.mean(a[-20:]);ma50=statistics.mean(a[-50:]);m=[x-y for x,y in zip(ema(a,12),ema(a,26))];hist=m[-1]-ema(m,9)[-1]
 dif=[a[i]-a[i-1] for i in range(1,len(a))];g=statistics.mean(max(x,0) for x in dif[:14]);l=statistics.mean(max(-x,0) for x in dif[:14])
 for d in dif[14:]:g=(13*g+max(d,0))/14;l=(13*l+max(-d,0))/14
 r=100 if l==0 else 100-100/(1+g/l)
 signal='AL ADAYI' if a[-1]>ma20>ma50 and hist>0 and 40<=r<=70 else 'SAT/UYARI' if a[-1]<ma20<ma50 and hist<0 else 'BEKLE'
 return {'signal':signal,'rsi':round(r,1),'macd_hist':round(hist,4),'ma20':round(ma20,2),'ma50':round(ma50,2),'stop_example':round(a[-1]*.95,2),'target_example':round(a[-1]*1.10,2)}
def getbars(s,period='1y'):
 df=yf.Ticker(s+'.IS').history(period=period,interval='1d',auto_adjust=False,timeout=12)
 if df.empty:return []
 today=dt.datetime.now(TZ).date();rows=[]
 for t,row in df.iterrows():
  if t.date()>=today:continue
  o,c=float(row['Open']),float(row['Close'])
  if math.isfinite(o) and math.isfinite(c) and o>0 and c>0:rows.append({'date':str(t.date()),'open':o,'close':c})
 return rows
def main():
 raw=Path('symbols.txt').read_text();symbols=list(dict.fromkeys(w for line in raw.splitlines() if not line.startswith('#') for w in line.split()))[:100];res=[]
 for s in symbols:
  x={'symbol':s,'signal':'VERI YOK','price':None,'date':None,'reason':'Yetersiz veri'}
  try:
   b=getbars(s)
   if len(b)>=65:x.update(analyze([z['close'] for z in b]));x.update(price=round(b[-1]['close'],2),date=b[-1]['date'],reason='RSI, MACD ve trend')
  except Exception as e:x['reason']=type(e).__name__
  res.append(x)
 res.sort(key=lambda x:({'AL ADAYI':0,'BEKLE':1,'SAT/UYARI':2,'VERI YOK':3}.get(x['signal'],4),x['symbol']))
 Path('docs/data.json').write_text(json.dumps({'updated_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'stocks':res,'mode':'SADECE ANALIZ, GERCEK EMIR YOK','universe':'Manuel izleme listesi; resmi BIST100 uyeligi garanti degil'},ensure_ascii=False))
 print('Taranan',len(res))
if __name__=='__main__':main()

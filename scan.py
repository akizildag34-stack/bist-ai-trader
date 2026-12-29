import datetime as dt
import json
from pathlib import Path
import statistics
import yfinance as yf

SYMBOLS = ['THYAO', 'ASELS', 'GARAN']
results = []
for symbol in SYMBOLS:
    item = {'symbol':symbol, 'signal':'VERI YOK', 'reason':'', 'price':None, 'date':None}
    try:
        df = yf.Ticker(symbol+'.IS').history(period='1y', interval='1d', auto_adjust=False)
        if not df.empty:
            # Yalnizca onceki tamamlanmis gunluk barlar.
            today = dt.datetime.now(dt.timezone(dt.timedelta(hours=3))).date()
            df = df[[x.date() < today for x in df.index]]
            closes = [float(x) for x in df['Close'].dropna().tolist() if float(x)>0]
            if len(closes)>=51:
                f, s = statistics.mean(closes[-20:]), statistics.mean(closes[-50:])
                pf, ps = statistics.mean(closes[-21:-1]), statistics.mean(closes[-51:-1])
                item['signal'] = 'AL' if pf<=ps and f>s else 'SAT' if pf>=ps and f<s else 'BEKLE'
                item['reason'] = '20/50 gunluk ortalama kesisimi'
                item['price'] = round(closes[-1],2)
                item['date'] = str(df.index[-1].date())
            else: item['reason'] = 'Yetersiz fiyat gecmisi'
        else: item['reason'] = 'Veri kaynagi bos dondu'
    except Exception as exc:
        item['reason'] = 'Veri hatasi: ' + type(exc).__name__
    results.append(item)
output = {'updated_utc':dt.datetime.now(dt.timezone.utc).isoformat(), 'source':'Yahoo Finance / yfinance (resmi olmayan, gecikmeli olabilir)', 'mode':'YALNIZCA SINYAL - GERCEK EMIR YOK', 'stocks':results}
Path('docs').mkdir(exist_ok=True)
Path('docs/data.json').write_text(json.dumps(output, ensure_ascii=False, indent=2),encoding='utf-8')
print(json.dumps(output,ensure_ascii=False))

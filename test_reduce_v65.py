"""V6.5 tek seferlik sanal azaltma testi; basarisizsa degisiklik yapmaz."""
import json, math, os, tempfile, datetime as dt
from pathlib import Path
P=Path('docs'); TX='V65-ASELS-2-LOT-TEST'; FEE=.001

def load(n): return json.loads((P/n).read_text(encoding='utf-8'))
def val(x):
    y=float(x)
    if not math.isfinite(y): raise ValueError('Gecersiz sayi')
    return y
def write_atomic(path,obj):
    tmp=path.with_suffix(path.suffix+'.tmp')
    tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
    os.replace(tmp,path)
def main():
    report={'id':TX,'time_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'mode':'SADECE SANAL','status':'RED','reason':'','trade':None}
    try:
        if Path('STOP_BOT.txt').exists(): raise ValueError('Manuel durdurma aktif')
        paper=load('paper_state.json'); sim=load('sim.json'); prop=load('rebalance_v64.json'); data=load('data.json')
        journal=load('v65_trades.json') if (P/'v65_trades.json').exists() else {'trades':[]}
        if any(t.get('id')==TX for t in journal['trades']):
            report['status']='ZATEN_UYGULANDI';report['reason']='Ayni sanal test tekrarlanmaz';return
        if prop['status']!='ONERI_HAZIR' or prop['mode']!='ONERI - ISLEM YOK': raise ValueError('Gecerli teklif yok')
        options=[x for x in prop['proposals'] if x['symbol']=='ASELS']
        if len(options)!=1 or int(options[0]['suggested_sell_qty'])!=2: raise ValueError('2 lot ASELS teklifi bulunamadi')
        price=val(options[0]['price_reference'])
        quotes=[val(x['price']) for x in data['stocks'] if x.get('symbol')=='ASELS']
        if len(quotes)!=1 or abs(quotes[0]-price)>.01: raise ValueError('Fiyat degisti, teklifi yenile')
        p=paper['positions']['ASELS']; s=sim['positions']['ASELS']
        if not isinstance(p,dict) or not isinstance(s,dict) or 'qty' not in p or 'qty' not in s: raise ValueError('Pozisyon semasi uyumsuz')
        qty=val(p['qty']); equity=val(sim['equity']);cash=val(paper['cash'])
        if qty!=27 or val(s['qty'])!=qty or abs(val(sim['cash'])-cash)>.02 or equity<=0: raise ValueError('27 lot / bakiye mutabakati saglanmadi')
        gross=round(2*price,2); fee=round(gross*FEE,2); net=round(gross-fee,2)
        if abs(gross-val(options[0]['estimated_gross_tl']))>.01: raise ValueError('Teklif tutari uyusmuyor')
        p['qty']=25; s['qty']=25; paper['cash']=round(cash+net,2);sim['cash']=paper['cash'];sim['equity']=round(equity-fee,2)
        if 'pnl' in sim: sim['pnl']=round(val(sim['pnl'])-fee,2)
        trade={'id':TX,'symbol':'ASELS','side':'SANAL_SAT','qty':2,'price':price,'gross':gross,'fee':fee,'net':net,'time_utc':report['time_utc']}
        journal['trades'].append(trade)
        # Bu betik mevcut kayitlarin semasini tamamen bilmediginden islemi tek tek dosyalara uygular.
        # GitHub commit adiminda birlikte saklanir; onceki committen geri alinabilir.
        write_atomic(P/'paper_state.json',paper);write_atomic(P/'sim.json',sim);write_atomic(P/'v65_trades.json',journal)
        report['status']='UYGULANDI';report['reason']='2 lot sanal azaltma kaydedildi';report['trade']=trade
    except Exception as e: report['reason']=str(e)
    finally:
        write_atomic(P/'v65_result.json',report)
        print(report['status'],report['reason'])
if __name__=='__main__':main()

"""Sanal portfoy V6.3: risk kapisi kapaliyken sadece pozisyon azaltan degisiklikleri kaydet."""
import json, math, os, subprocess, sys
from pathlib import Path
P=Path('docs'); names=('paper_state.json','sim.json')
def get(n): return json.loads((P/n).read_text(encoding='utf-8'))
def n(x):
    y=float(x)
    if not math.isfinite(y): raise ValueError('Gecersiz sayi')
    return y
def quantities(state): return {k:n(v['qty']) for k,v in state['positions'].items()}
def verify(before,after,blocked):
    b=quantities(before); a=quantities(after)
    if any(q<0 for q in a.values()): raise ValueError('Negatif adet')
    if blocked:
        if any(a.get(s,0)>b.get(s,0)+1e-9 for s in set(a)|set(b)): raise ValueError('Risk kapali: yeni alis engellendi')
        if not any(a.get(s,0)<b.get(s,0)-1e-9 for s in set(a)|set(b)): raise ValueError('Risk kapali: azaltma yok')
    sim=get('sim.json'); cash=n(after['cash']); equity=n(sim['equity'])
    if equity<=0 or cash<0 or abs(cash-n(sim['cash']))>.02 or set(a)!=set(sim['positions']): raise ValueError('Portfoy mutabakatsiz')
    quotes={str(x['symbol']):n(x['price']) for x in get('data.json')['stocks'] if x.get('price') is not None}
    value=0
    for s,q in a.items():
        if s not in quotes: raise ValueError('Fiyat eksik: '+s)
        v=q*quotes[s]; value+=v
        if not blocked and v/equity>.105: raise ValueError('Tek hisse limiti: '+s)
    if not blocked and value/equity>.305: raise ValueError('Toplam hisse limiti')
    if abs(cash+value-equity)>max(2,equity*.002): raise ValueError('Deger mutabakatsiz')
def main():
    blocked=os.environ.get('RISK_ALLOWED','false').lower()!='true'
    backups={k:(P/k).read_bytes() for k in names}
    before=get('paper_state.json')
    reason=''
    try:
        if Path('STOP_BOT.txt').exists(): raise ValueError('Manuel durdurma aktif')
        subprocess.run([sys.executable,'sim.py'],check=True)
        verify(before,get('paper_state.json'),blocked)
        status='KABUL'; reason='Risk azaltma' if blocked else 'Limitlere uygun sanal sim'
    except Exception as exc:
        for k,v in backups.items(): (P/k).write_bytes(v)
        status='RED'; reason=str(exc)
    (P/'trade_guard.json').write_text(json.dumps({'status':status,'reason':reason,'risk_gate_open':not blocked},ensure_ascii=False,indent=2),encoding='utf-8')
    print(status,reason)
    # Red, beklenen koruma davranisidir; workflow sonraki denetimleri surdurur.
if __name__=='__main__':main()

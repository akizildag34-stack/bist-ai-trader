"""V6.2: sim.py sanal islemlerini commit etmeden once portfoy sinirlarini denetler."""
import json, math, subprocess, sys
from pathlib import Path

DOCS=Path('docs')
FILES=['paper_state.json','sim.json']

def read(name):
    return json.loads((DOCS/name).read_text(encoding='utf-8'))

def valid():
    sim=read('sim.json'); paper=read('paper_state.json'); data=read('data.json')
    equity=float(sim['equity']); cash=float(paper['cash'])
    if not all(math.isfinite(x) for x in (equity,cash)) or equity<=0 or cash<0: return False,'Gecersiz bakiye'
    if abs(cash-float(sim['cash']))>.02: return False,'Nakit mutabakatsiz'
    positions=paper['positions']
    if set(positions)!=set(sim['positions']): return False,'Pozisyon mutabakatsiz'
    quotes={str(s['symbol']):float(s['price']) for s in data['stocks'] if s.get('price') is not None}
    total=0.0
    for symbol, position in positions.items():
        if symbol not in quotes: return False,f'{symbol} fiyati eksik'
        qty=float(position['qty']); value=qty*quotes[symbol]
        if not math.isfinite(value) or qty<0: return False,f'{symbol} gecersiz miktar'
        if value/equity>0.105: return False,f'{symbol} agirligi %10,5 ustunde'
        total+=value
    if total/equity>0.305: return False,'Toplam hisse agirligi %30,5 ustunde'
    if abs(cash+total-equity)>max(2,equity*.002): return False,'Fiyat ve portfoy degeri uyusmuyor'
    return True,'OK'

def main():
    backups={f:(DOCS/f).read_bytes() if (DOCS/f).exists() else None for f in FILES}
    try:
        subprocess.run([sys.executable,'sim.py'],check=True)
        ok,reason=valid()
        if not ok: raise ValueError(reason)
        print('V6.2: Sanal islem sonrasi limitler uygun.')
    except Exception as exc:
        for f,content in backups.items():
            path=DOCS/f
            if content is None: path.unlink(missing_ok=True)
            else: path.write_bytes(content)
        print('V6.2: Yeni sanal islem kaydedilmedi, onceki portfoy korundu:',exc)
        # nonzero: workflow risk denetimi sonrasi yine calissin, commit yapmasin
        raise SystemExit(1)
if __name__=='__main__': main()

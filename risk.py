"""V6: sanal sim.py calismadan once risk kapisi. Gercek emir yok."""
import datetime as dt,json,os
from pathlib import Path
from zoneinfo import ZoneInfo
NOW=dt.datetime.now(dt.timezone.utc)
TODAY=NOW.astimezone(ZoneInfo('Europe/Istanbul')).date().isoformat()
ROOT=Path('docs')
def read(name):
 p=ROOT/name
 return json.loads(p.read_text(encoding='utf-8')) if p.exists() else None

def run():
 reasons=[];data=read('data.json');sim=read('sim.json');paper=read('paper_state.json')
 state=read('risk_state.json') or {'day':TODAY,'day_start':100000.0,'peak':100000.0}
 if not data or not data.get('stocks'):reasons.append('Tarama verisi yok')
 else:
  try:
   ts=dt.datetime.fromisoformat(data['updated_utc'].replace('Z','+00:00'))
   if ts.tzinfo is None:raise ValueError('timezone yok')
   if (NOW-ts).total_seconds()>10800 or ts>NOW+dt.timedelta(minutes=5):reasons.append('Tarama 3 saatten eski veya zaman damgasi hatali')
  except (KeyError,ValueError,TypeError):reasons.append('Tarama zamani gecersiz')
  valid=sum(x.get('price') is not None for x in data['stocks'])
  if valid<3:reasons.append('3 hisseden azinda fiyat var')
 if not paper:reasons.append('Sanal portfoy durum dosyasi yok')
 equity=None;exposure=0.0
 if paper:
  try:
   cash=float(paper['cash']);positions=paper['positions']
   if cash<0:reasons.append('Negatif sanal nakit')
   for s,p in positions.items():
    qty=float(p['qty']);mark=float(p.get('mark',p.get('entry',0)))
    if qty<0 or mark<=0:raise ValueError('pozisyon')
    exposure+=qty*mark
   equity=cash+exposure
   if equity<=0:reasons.append('Gecersiz portfoy degeri')
   if equity>0 and exposure/equity>.30:reasons.append('Toplam hisse agirligi %30 ustunde')
   if equity>0 and any(float(p['qty'])*float(p.get('mark',p.get('entry',0)))/equity>.105 for p in positions.values()):reasons.append('Tek hisse agirligi %10,5 ustunde')
  except (KeyError,TypeError,ValueError,ZeroDivisionError):reasons.append('Sanal portfoy kaydi gecersiz')
 if equity is not None:
  if state.get('day')!=TODAY:
   state['day']=TODAY;state['day_start']=equity
  state['peak']=max(float(state.get('peak',equity)),equity)
  if equity<float(state['day_start'])*.98:reasons.append('Gunluk sanal kayip %2 ustunde')
  if equity<float(state['peak'])*.90:reasons.append('Sanal zirveden dusus %10 ustunde')
 # Kullanici manuel durdurma: repo kokunde STOP_BOT.txt dosyasi varsa kapali.
 if Path('STOP_BOT.txt').exists():reasons.append('STOP_BOT.txt ile manuel durduruldu')
 status='DURDURULDU' if reasons else 'ACIK'
 ROOT.mkdir(exist_ok=True)
 ROOT.joinpath('risk_state.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
 ROOT.joinpath('health.json').write_text(json.dumps({'updated_utc':NOW.isoformat(),'status':status,'reasons':reasons,'equity':round(equity,2) if equity is not None else None,'exposure':round(exposure,2),'checks':'Tarama tazeligi, veri kapsami, sanal bakiye, pozisyon siniri, gunluk kayip, zirveden dusus, manuel STOP','scope':'Sadece sim.py calistirma kapisi; gercek emir veya borsa acikligi kontrolu degil'},ensure_ascii=False,indent=2),encoding='utf-8')
 with open(os.environ.get('GITHUB_OUTPUT','/dev/null'),'a',encoding='utf-8') as f:f.write('allowed='+('false' if reasons else 'true')+'\n')
 print(status, '; '.join(reasons) if reasons else 'Risk kontrolleri gecti')
if __name__=='__main__':run()

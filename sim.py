import json,datetime as dt
from pathlib import Path
from scan import getbars,analyze
CASH=100000.;FEE=.001
SYMS=['THYAO','ASELS','GARAN']
def test(b,s):
 cash=CASH;qty=0;entry=0;eq=[];tr=[]
 for i in range(65,len(b)):
  a=analyze([x['close'] for x in b[:i]]);prev=b[i-1]['close'];op=b[i]['open'];day=b[i]['date']
  if qty and (a['signal']=='SAT/UYARI' or prev<=entry*.95 or prev>=entry*1.10):
   cash+=qty*op*(1-FEE);tr.append({'date':day,'side':'SAT','qty':qty,'price':round(op,2)});qty=0
  elif not qty and a['signal']=='AL ADAYI':
   n=int(min(cash,(cash+qty*op)*.10)/(op*(1+FEE)))
   if n:cash-=n*op*(1+FEE);qty=n;entry=op;tr.append({'date':day,'side':'AL','qty':n,'price':round(op,2)})
  eq.append(cash+qty*b[i]['close'])
 peak=CASH;dd=0
 for x in eq:peak=max(peak,x);dd=min(dd,x/peak-1)
 end=eq[-1] if eq else CASH
 return {'symbol':s,'return_pct':round((end/CASH-1)*100,2),'max_drawdown_pct':round(dd*100,2),'trade_count':len(tr),'from':b[65]['date'],'to':b[-1]['date'],'trades':tr[-20:]}
def main():
 # Ayrik tek-hisse geriye donuk testler. Canli sanal portfoy bugun sifirdan baslar.
 path=Path('docs/paper_state.json');state=json.loads(path.read_text()) if path.exists() else {'cash':CASH,'positions':{},'last_date':{},'trades':[]}
 tests=[];errors=[];prices={}
 for s in SYMS:
  try:
   b=getbars(s,'2y')
   if len(b)<80:raise ValueError('Yetersiz veri')
   tests.append(test(b,s));prices[s]=b[-1]['close']
   # Ilk baslatmada gecmise ait sanal islemleri gerceklesmis gibi kaydetme.
   if s not in state['last_date']:state['last_date'][s]=b[-1]['date'];continue
   for i in range(65,len(b)):
    if b[i]['date']<=state['last_date'][s]:continue
    a=analyze([x['close'] for x in b[:i]]);prev=b[i-1]['close'];op=b[i]['open'];pos=state['positions'].get(s)
    if pos and (a['signal']=='SAT/UYARI' or prev<=pos['entry']*.95 or prev>=pos['entry']*1.10):
     state['cash']+=pos['qty']*op*(1-FEE);state['trades'].append({'date':b[i]['date'],'symbol':s,'side':'SAT','qty':pos['qty'],'price':round(op,2)});del state['positions'][s]
    elif not pos and a['signal']=='AL ADAYI':
     equity=state['cash']+sum(p['qty']*prices.get(k,p['entry']) for k,p in state['positions'].items());n=int(min(state['cash'],equity*.10)/(op*(1+FEE)))
     if n:state['cash']-=n*op*(1+FEE);state['positions'][s]={'qty':n,'entry':op};state['trades'].append({'date':b[i]['date'],'symbol':s,'side':'AL','qty':n,'price':round(op,2)})
    state['last_date'][s]=b[i]['date']
  except Exception as e:errors.append(s+': '+type(e).__name__)
 state['trades']=state['trades'][-100:];path.write_text(json.dumps(state,ensure_ascii=False,indent=2))
 equity=state['cash']+sum(p['qty']*prices.get(s,p['entry']) for s,p in state['positions'].items())
 Path('docs/sim.json').write_text(json.dumps({'updated_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'cash':round(state['cash'],2),'equity':round(equity,2),'pnl':round(equity-CASH,2),'positions':state['positions'],'trades':state['trades'][-30:],'backtests':tests,'errors':errors,'mode':'SANAL PORTFOY; GERCEK EMIR YOK'},ensure_ascii=False))
 print('Sanal portfoy',round(equity,2),'test',len(tests),'hata',errors)
if __name__=='__main__':main()

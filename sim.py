"""V4: gercek emir yok; ertesi gun acilisina dayali varsayimsal backtest ve sanal takip."""
import json,datetime as dt
from pathlib import Path
from scan import getbars,analyze
CASH=100000.; FEE=.001; SYMS=['THYAO','ASELS','GARAN']

def test(b,s):
    cash=CASH;qty=0;entry=0;buy_cost=0;curve=[];trades=[];closed=[]
    for i in range(65,len(b)):
        sig=analyze([x['close'] for x in b[:i]])['signal'];prev=b[i-1]['close'];op=b[i]['open'];day=b[i]['date']
        if qty and (sig=='SAT/UYARI' or prev<=entry*.95 or prev>=entry*1.10):
            proceeds=qty*op*(1-FEE);cash+=proceeds
            closed.append(round(proceeds-buy_cost,2))
            trades.append({'date':day,'side':'SAT','qty':qty,'price':round(op,2),'realized_pnl':round(proceeds-buy_cost,2)})
            qty=0;buy_cost=0
        elif not qty and sig=='AL ADAYI':
            n=int(min(cash,CASH*.10)/(op*(1+FEE)))
            if n:
                buy_cost=n*op*(1+FEE);cash-=buy_cost;qty=n;entry=op
                trades.append({'date':day,'side':'AL','qty':n,'price':round(op,2)})
        curve.append(cash+qty*b[i]['close'])
    final=curve[-1] if curve else CASH;peak=CASH;dd=0
    for val in curve:peak=max(peak,val);dd=min(dd,val/peak-1)
    # Ayni 100k nakit icinde ilk gunde en fazla %10'luk AL-TUT karsilastirmasi.
    first=b[65]['open'];n=int((CASH*.10)/(first*(1+FEE)))
    bh=CASH-n*first*(1+FEE)+n*b[-1]['close']
    # Diger %90 nakit, faiz ve enflasyon etkisi dahil degil.
    midpoint=len(curve)//2
    half1=round((curve[midpoint-1]/CASH-1)*100,2) if midpoint else None
    half2=round((final/curve[midpoint-1]-1)*100,2) if midpoint and curve[midpoint-1]>0 else None
    wins=sum(p>0 for p in closed)
    return {'symbol':s,'return_pct':round((final/CASH-1)*100,2),
            'buyhold_pct':round((bh/CASH-1)*100,2),
            'max_drawdown_pct':round(dd*100,2),'trade_count':len(trades),
            'closed_count':len(closed),'wins':wins,'losses':sum(p<0 for p in closed),
            'win_rate_pct':round(wins/len(closed)*100,1) if closed else None,
            'realized_pnl':round(sum(closed),2),'first_half_pct':half1,'second_half_pct':half2,
            'from':b[65]['date'],'to':b[-1]['date'],'trades':trades[-20:],
            'method':'Sinyal onceki kapanis, islem ertesi acilis; kayma/vergiler yok'}

def main():
    path=Path('docs/paper_state.json')
    state=json.loads(path.read_text()) if path.exists() else {'cash':CASH,'positions':{},'last_date':{},'trades':[]}
    tests=[];errors=[];prices={}
    for s in SYMS:
        try:
            b=getbars(s,'2y')
            if len(b)<80:raise ValueError('Yetersiz veri')
            tests.append(test(b,s));prices[s]=b[-1]['close']
            # Ilk baslatmada gecmisi gercekten yapilmis sanal islem gibi kaydetme.
            if s not in state['last_date']:
                state['last_date'][s]=b[-1]['date'];continue
            for i in range(65,len(b)):
                if b[i]['date']<=state['last_date'][s]:continue
                sig=analyze([x['close'] for x in b[:i]])['signal'];prev=b[i-1]['close'];op=b[i]['open'];pos=state['positions'].get(s)
                if pos and (sig=='SAT/UYARI' or prev<=pos['entry']*.95 or prev>=pos['entry']*1.10):
                    state['cash']+=pos['qty']*op*(1-FEE)
                    state['trades'].append({'date':b[i]['date'],'symbol':s,'side':'SAT','qty':pos['qty'],'price':round(op,2)})
                    del state['positions'][s]
                elif not pos and sig=='AL ADAYI':
                    equity=state['cash']+sum(p['qty']*prices.get(k,p['entry']) for k,p in state['positions'].items())
                    n=int(min(state['cash'],equity*.10)/(op*(1+FEE)))
                    if n:
                        state['cash']-=n*op*(1+FEE);state['positions'][s]={'qty':n,'entry':op}
                        state['trades'].append({'date':b[i]['date'],'symbol':s,'side':'AL','qty':n,'price':round(op,2)})
                state['last_date'][s]=b[i]['date']
        except Exception as e:errors.append(s+': '+type(e).__name__)
    state['trades']=state['trades'][-100:]
    path.write_text(json.dumps(state,ensure_ascii=False,indent=2))
    equity=state['cash']+sum(p['qty']*prices.get(s,p['entry']) for s,p in state['positions'].items())
    report={'updated_utc':dt.datetime.now(dt.timezone.utc).isoformat(),
            'cash':round(state['cash'],2),'equity':round(equity,2),'pnl':round(equity-CASH,2),
            'positions':state['positions'],'trades':state['trades'][-30:],
            'backtests':tests,'errors':errors,'mode':'SADECE SANAL, GERCEK EMIR YOK'}
    Path('docs/sim.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print('Test sayisi:',len(tests),'Sanal portfoy:',round(equity,2),'Hatalar:',errors)
if __name__=='__main__':main()

#!/usr/bin/env python3
"""PRED_20261129 最終候選：守住型 + σ 正規化邊際。
檢查日 2026-12-01（路徑 11-29→11-30→12-01）。
σ：份額單日 0.0357pt（今日實測）／AWR 單日 0.1870pt（19日實測 N>=1000）；檢查日為 T+2 → σ×√2。"""
import collections, datetime, json, math, statistics

def agg(day):
    j=json.load(open(f'memory/ptcgp_meta_{day}_std_comb.json',encoding='utf-8'))
    out=collections.defaultdict(lambda:{'share':0.0,'w':0,'n':0,'decks':0})
    for r in j['rows']:
        a=out[r['name']]
        for k in ('share','w','n','decks'): a[k]+=r[k]
    return {k:{'share':v['share'],'awr':(v['w']+12)/(v['n']+25)*100 if v['n'] else 0,
                'n':v['n'],'decks':v['decks']} for k,v in out.items()}

D=['20261122','20261123','20261124','20261125','20261126','20261127','20261128','20261129']
H={d:agg(d) for d in D}
DICT=json.load(open('ptcgp_deck_dictionary.json'))
DN=DICT['deck_names']; CN=DICT['card_names']
def zh(n): return DN.get(n) or CN.get(n) or n
TOTD={d:sum(v['decks'] for v in H[d].values()) for d in D}
K=1.2472; DT=882; TT=TOTD['20261129']+DT
SIG_SH=0.0357*math.sqrt(2); SIG_AWR=0.1870*math.sqrt(2)
USED={('Hydreigon','awr'),('Mega Greninja ex','share'),('Hoopa ex','share'),
      ('Magnezone','awr'),('Suicune ex','share'),('Chien Pao ex','share'),
      ('Hydreigon','share'),('Dedenne ex','share'),('Mega Altaria ex','share')}
def conc_hist(k):
    o=[]
    for i in range(1,len(D)):
        c,p=D[i],D[i-1]
        if k in H[c] and k in H[p] and TOTD[c]-TOTD[p]>0:
            o.append((H[c][k]['decks']-H[p][k]['decks'])/(TOTD[c]-TOTD[p])*100)
    return o
def dmax(k):
    o=[H[D[i]][k]['decks']-H[D[i-1]][k]['decks'] for i in range(1,len(D)) if k in H[D[i]] and k in H[D[i-1]]]
    return max(o) if o else 0

cands=[]
for k,r in H['20261129'].items():
    if r['n']<300: continue
    for metric,label,sig in [('share','份額',SIG_SH),('awr','AWR',SIG_AWR)]:
        if (k,metric) in USED: continue
        v26=H['20261126'][k][metric]; v27=H['20261127'][k][metric]
        v28=H['20261128'][k][metric]; v29=r[metric]
        tr='down' if v29<v26-0.05 else ('up' if v29>v26+0.05 else 'flat')
        for direction in ['down','up']:
            if tr!=direction: continue
            if direction=='down':
                base=max(v28,v29); opts=[(math.ceil(base*100)+j)/100 for j in range(1,41)]
            else:
                base=min(v28,v29); opts=[(math.floor(base*100)-j)/100 for j in range(1,41)]
            for X in opts:
                if direction=='down':
                    if not (v28<X and v29<X): continue
                    marg=min(X-v28,X-v29)
                else:
                    if not (v28>X and v29>X): continue
                    marg=min(v28-X,v29-X)
                if marg<0.02: continue
                z=marg/sig
                if metric=='share':
                    if direction=='down':
                        dD=X/100/K*TT-r['decks']; risk=dD/DT*100
                    else:
                        dD=r['decks']-X/100/K*TT; risk=dD/DT*100
                    pos=[x for x in conc_hist(k) if x>0]
                    med=statistics.median(pos) if pos else 0
                    rr=risk/med if med else 99
                else:
                    risk=marg/sig*100; rr=0
                cands.append(dict(label=label,dirn=direction,zh=zh(k),en=k,X=X,v26=v26,v27=v27,
                    v28=v28,v29=v29,tr=tr,n=r['n'],decks=r['decks'],marg=marg,z=z,risk=risk,rr=rr,med=med,metric=metric))
best={}
for c in cands:
    key=(c['label'],c['dirn'],c['en'])
    if key not in best or c['z']>best[key]['z']: best[key]=c
out=sorted(best.values(), key=lambda c:(-c['z']))
print('=== 守住型候選（門檻 T-1/T 雙跨、趨勢同向）按 σ 正規化邊際排序 ===')
print('牌組 方向 指標 門檻 11-26 11-28 11-29 margin z 風險% r N')
for c in out[:40]:
    print('%-18s %-5s %-5s %9.4f %9.4f %9.4f %9.4f %8.4f %6.2f %7.2f %6.2f %5d' % (c['zh'][:18], c['dirn'], c['label'], c['X'], c['v26'], c['v28'], c['v29'], c['marg'], c['z'], c['risk'], c['rr'], c['n']))
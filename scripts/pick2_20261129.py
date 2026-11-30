#!/usr/bin/env python3
"""PRED_20261129 最終候選：守住型（門檻於 T-1 與 T 雙跨）＋趨勢同向＋margin 與反向風險。"""
import collections, datetime, json, math, statistics

def agg(day):
    j=json.load(open(f'memory/ptcgp_meta_{day}_std_comb.json',encoding='utf-8'))
    out=collections.defaultdict(lambda:{'share':0.0,'w':0,'n':0,'decks':0})
    for r in j['rows']:
        a=out[r['name']]
        for k in ('share','w','n','decks'): a[k]+=r[k]
    return {k:{'share':v['share'],'awr':(v['w']+12)/(v['n']+25)*100 if v['n'] else 0,
                'n':v['n'],'decks':v['decks']} for k,v in out.items()}

D=['20261124','20261125','20261126','20261127','20261128','20261129']
H={d:agg(d) for d in D}
DICT=json.load(open('ptcgp_deck_dictionary.json'))
DN=DICT['deck_names']; CN=DICT['card_names']
def zh(n): return DN.get(n) or CN.get(n) or n
TOTD={d:sum(v['decks'] for v in H[d].values()) for d in D}
K=1.2472
# 去重：近三輪已用（1124/1125/1126），1127/1128 空缺故併入 1124
USED={('Hydreigon','awr'),('Mega Greninja ex','share'),('Hoopa ex','share'),
      ('Magnezone','awr'),('Suicune ex','share'),('Chien Pao ex','share'),
      ('Hydreigon','share'),('Dedenne ex','share'),('Mega Altaria ex','share')}
DT=882   # 檢查日增量（副牌）
TT=TOTD['20261129']+DT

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

rows=[]
for k,r in H['20261129'].items():
    if r['n']<300: continue
    for metric,label in [('share','份額'),('awr','AWR')]:
        if (k,metric) in USED: continue
        v25=H['20261125'][k][metric]; v26=H['20261126'][k][metric]
        v28=H['20261128'][k][metric]; v29=r[metric]
        trend3='down' if v29<v26-0.05 else ('up' if v29>v26+0.05 else 'flat')
        if trend3=='flat': continue
        for direction in ['down','up']:
            if direction=='down':
                base=max(v28,v29); opts=[(math.ceil(base*100)+k2)/100 for k2 in (1,2,3,4,5)]
            else:
                base=min(v28,v29); opts=[(math.floor(base*100)-k2)/100 for k2 in (1,2,3,4,5)]
            for X in opts:
                if direction=='down':
                    if not (v28<X and v29<X): continue
                    marg=min(X-v28,X-v29)
                    if trend3!='down': continue
                else:
                    if not (v28>X and v29>X): continue
                    marg=min(v28-X,v29-X)
                    if trend3!='up': continue
                if marg<0.05: continue
                # 反向風險：需要吸收多少副才會讓條件失效
                if metric=='share':
                    dD=X/100/K*TT-H['20261129'][k]['decks'] if direction=='down' else H['20261129'][k]['decks']-X/100/K*TT
                    risk=dD/DT*100
                else:
                    # AWR 反向風險：粗估用單日 AWR 波動 σ=0.187pt（實測 N>=1000）
                    risk=(marg/0.187)*100
                pos=[x for x in conc_hist(k) if x>0]
                med=statistics.median(pos) if pos else 0
                rr=risk/med if (med and metric=='share') else 0
                rows.append(dict(label=label,dirn=direction,zh=zh(k),en=k,X=X,
                    v25=v25,v26=v26,v28=v28,v29=v29,tr=trend3,n=r['n'],decks=r['decks'],
                    marg=marg,risk=risk,rr=rr,med=med,metric=metric))
seen=set(); out=[]
for row in sorted(rows,key=lambda x:(x['label'],x['dirn'],-x['marg'])):
    key=(row['label'],row['dirn'],row['en'])
    if key in seen: continue
    seen.add(key); out.append(row)
print('=== 守住型候選（趨勢同向、margin≥0.05）===')
print('牌組 方向 指標 門檻 11-25 11-28 11-29 margin 風險% r N')
for u in out:
    print('%-18s %-5s %-6s %9.4f %9.4f %9.4f %8.4f %8.2f %6.2f %5d  %s' % (
        u['zh'][:18],u['dirn'],u['label'],u['X'],u['v25'],u['v28'],u['v29'],
        u['marg'],u['risk'],u['rr'],u['n'],u['tr']))
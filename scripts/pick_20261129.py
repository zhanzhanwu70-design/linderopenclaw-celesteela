#!/usr/bin/env python3
"""PRED_20261129 候選選擇：守住型（門檻在 T-1 與 T 雙跨）＋趨勢同向＋反向吸收風險評分。"""
import collections, datetime, json, math, statistics

def agg(day):
    j=json.load(open(f'memory/ptcgp_meta_{day}_std_comb.json',encoding='utf-8'))
    out=collections.defaultdict(lambda:{'share':0.0,'w':0,'n':0,'decks':0})
    for r in j['rows']:
        a=out[r['name']]
        for k in ('share','w','n','decks'): a[k]+=r[k]
    return {k:{'share':v['share'],'awr':(v['w']+12)/(v['n']+25)*100 if v['n'] else 0,
                'n':v['n'],'decks':v['decks'],'w':v['w']} for k,v in out.items()}

D=['20261125','20261126','20261127','20261128','20261129']
H={d:agg(d) for d in D}
DICT=json.load(open('ptcgp_deck_dictionary.json'))
DN=DICT['deck_names']; CN=DICT['card_names']
def zh(n): return DN.get(n) or CN.get(n) or n
TOTD={d:sum(v['decks'] for v in H[d].values()) for d in D}
K=1.2472
EXCLUDED={('Hydreigon','awr'),('Mega Greninja ex','share'),('Hoopa ex','share'),
          ('Magnezone','awr'),('Suicune ex','share'),('Chien Pao ex','share')}

def hist_conc(k):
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
        if (k,metric) in EXCLUDED: continue
        v26=H['20261126'][k][metric]; v27=H['20261127'][k][metric]
        v28=H['20261128'][k][metric]; v29=r[metric]
        tr='down' if v29<v26-0.05 else ('up' if v29>v26+0.05 else 'flat')
        for direction in ['down','up']:
            # 守住型：門檻 X 必須已被 T-1 與 T 雙雙超越
            # down（條件 值<X）：X 需大於兩日實測值 → 從 max(v28,v29) 往上取整
            # up  （條件 值>X）：X 需小於兩日實測值 → 從 min(v28,v29) 往下取整
            if direction=='down':
                base=max(v28,v29)
                opts=[(math.ceil(base*100)+k)/100 for k in (1,2,3)]
            else:
                base=min(v28,v29)
                opts=[(math.floor(base*100)-k)/100 for k in (1,2,3)]
            for X in opts:
                if direction=='down':
                    if not (v28<X and v29<X): continue
                    marg=min(X-v28,X-v29)
                else:
                    if not (v28>X and v29>X): continue
                    marg=min(v28-X,v29-X)
                if marg<0.03: continue
                # 反向風險：需要多少吸收才會跌破門檻
                if direction=='down':
                    # 需吸收多少副才會讓份額回升到 X 之上
                    TT=TOTD['20261129']+882
                    dD=X/100/K*TT-H['20261129'][k]['decks']
                    risk=dD/882*100
                    med=statistics.median([x for x in hist_conc(k) if x>0]) if [x for x in hist_conc(k) if x>0] else 0
                    rr=risk/med if med else 99
                else:
                    TT=TOTD['20261129']+882
                    dD=H['20261129'][k]['decks']-X/100/K*TT
                    risk=dD/882*100
                    med=statistics.median([x for x in hist_conc(k) if x>0]) if [x for x in hist_conc(k) if x>0] else 0
                    rr=risk/med if med else 99
                rows.append(dict(label=label,direction=direction,zh=zh(k),en=k,X=X,
                    v26=v26,v27=v27,v28=v28,v29=v29,tr=tr,n=r['n'],decks=r['decks'],
                    marg=marg,risk=risk,rr=rr,med=med,metric=metric))
seen=set(); uniq=[]
for row in sorted(rows,key=lambda x:(x['label'],x['direction'],-x['marg'])):
    key=(row['label'],row['direction'],row['en'])
    if key in seen: continue
    seen.add(key); uniq.append(row)
print('=== 守住型候選（T-1 與 T 雙跨，門檻已成立）===')
print('%-18s %-5s %-6s %9s %9s %9s %9s %7s %7s %6s'%('牌組','方向','指標','門檻','11-26','11-28','11-29','margin','風險%','r'))
for u in uniq:
    if u['marg']<0.03 or u['rr']>3.0: continue
    print('%-18s %-5s %-6s %9.4f %9.4f %9.4f %9.4f %7.4f %7.2f %6.2f  N=%d tr=%s'%(
        u['zh'][:18],u['direction'],u['label'],u['X'],u['v26'],u['v28'],u['v29'],u['marg'],u['risk'],u['rr'],u['n'],u['tr']))

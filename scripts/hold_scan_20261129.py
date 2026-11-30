#!/usr/bin/env python3
"""守住型候選掃描（修正版）：門檻 X 需同時被 T-1(11-28) 與 T(11-29) 超越，且超越量 ≥ margin。
續航基準（19日回測）：份額型 88~100%、AWR型 85~96%。"""
import collections, datetime, json, math

def agg(day):
    j=json.load(open(f'memory/ptcgp_meta_{day}_std_comb.json',encoding='utf-8'))
    out=collections.defaultdict(lambda:{'share':0.0,'w':0,'n':0,'decks':0})
    for r in j['rows']:
        a=out[r['name']]
        for k in ('share','w','n','decks'): a[k]+=r[k]
    return {k:{'share':v['share'],'awr':(v['w']+12)/(v['n']+25)*100 if v['n'] else 0,
                'n':v['n'],'decks':v['decks']} for k,v in out.items()}

D=['20261125','20261126','20261127','20261128','20261129']
H={d:agg(d) for d in D}
DICT=json.load(open('ptcgp_deck_dictionary.json'))
DN=DICT['deck_names']; CN=DICT['card_names']
def zh(n): return DN.get(n) or CN.get(n) or n

print('%-20s %-5s %-8s %9s %9s %9s %8s %6s'%('牌組','方向','指標','11-27','11-28','11-29','近3日趨勢','N'))
cands=[]
for k,r in H['20261129'].items():
    if r['n']<300: continue
    for metric,label in [('share','份額'),('awr','AWR')]:
        for direction in ['down','up']:
            # 找門檻 X：使 11-28 與 11-29 都超越，且取最小 margin 者
            v27=H['20261127'][k][metric]; v28=H['20261128'][k][metric]; v29=r[metric]
            v26=H['20261126'][k][metric]
            if direction=='down':
                X=max(v28,v29)
                m28=v28-X; m29=v29-X
                if m28>-0.0001 or m29>-0.0001: continue
                sat=lambda d: H[d][k][metric] < X
            else:
                X=min(v28,v29)
                m28=v28-X; m29=v29-X
                if m28<0.0001 or m29<0.0001: continue
                sat=lambda d: H[d][k][metric] > X
            # 取整到 2 位小數的自然門檻
            # down: 條件為 值<X，需 X 大於兩日實測 → 取整後仍大於；up: 條件為 值>X，需 X 小於兩日實測
            Xr = (math.floor(X*100)+1)/100 if direction=='down' else (math.ceil(X*100)-1)/100
            # 趨勢：近3日(11-26→11-29)
            tr='down' if v29<v26-0.05 else ('up' if v29>v26+0.05 else 'flat')
            # margin 用自然門檻重算
            if direction=='down':
                marg=min(Xr-v28, Xr-v29)
            else:
                marg=min(v28-Xr, v29-Xr)
            if marg < 0.005: continue
            cands.append((label,direction,zh(k),k,Xr,v27,v28,v29,tr,r['n'],marg,metric))
import math
cands.sort(key=lambda x:(x[0],x[1],-x[10]))
seen=set()
for cd in cands:
    key=(cd[0],cd[1],cd[3])
    if key in seen: continue
    seen.add(key)
    if cd[10]<0.03: continue
    print('%-20s %-5s %-8s %9.4f %9.4f %9.4f  %-6s %6d  門檻%.4f margin %.4f'%(
        cd[2][:20],cd[1],cd[0],cd[5],cd[6],cd[7],cd[8],cd[9],cd[4],cd[10]))

#!/usr/bin/env python3
"""PRED_20261129 最終候選：守住型（條件在 11-28 與 11-29 已成立 + 近3日趨勢同向 + 門檻距離 0.05~0.20pt）。
檢查日 2026-12-01（T+2）。基礎率取自 backtest4/5（守住型續航率 88~99%）。
門檻方向：down = 條件「值 < X」；up = 條件「值 > X」。X 取自然值（2 位小數）。"""
import collections, json, math

def agg(day):
    j=json.load(open(f'memory/ptcgp_meta_{day}_std_comb.json',encoding='utf-8'))
    out=collections.defaultdict(lambda:{'share':0.0,'w':0,'n':0,'decks':0})
    for r in j['rows']:
        a=out[r['name']]
        for k in ('share','w','n','decks'): a[k]+=r[k]
    return {k:{'share':v['share'],'awr':(v['w']+12)/(v['n']+25)*100 if v['n'] else 0,'n':v['n'],'decks':v['decks']}
            for k,v in out.items()}

D=['20261126','20261127','20261128','20261129']
H={d:agg(d) for d in D}
DICT=json.load(open('ptcgp_deck_dictionary.json'))
DN=DICT['deck_names']; CN=DICT['card_names']
def zh(n): return DN.get(n) or CN.get(n) or n

USED={('Hydreigon','awr'),('Mega Greninja ex','share'),('Hoopa ex','share'),
      ('Magnezone','awr'),('Suicune ex','share'),('Chien Pao ex','share')}

out=[]
for k,r in H['20261129'].items():
    if r['n']<300: continue
    if not all(k in H[d] for d in D): continue
    for metric,label in [('share','份額'),('awr','AWR')]:
        if (k,metric) in USED: continue
        v26,v28,v29 = H['20261126'][k][metric], H['20261128'][k][metric], r[metric]
        tr='down' if v29<v26-0.05 else ('up' if v29>v26+0.05 else 'flat')
        if tr=='flat': continue
        for direction in ('down','up'):
            if direction=='down':   # 條件 值<X：X 需高於 11-28 與 11-29
                cands=[]
                for off in (0.05,0.08,0.10,0.12,0.15,0.18,0.20,0.25,0.30):
                    X=round(math.ceil(v29*100)/100 + off, 2)
                    if X<=v28 or X<=v29: continue
                    cands.append((X, min(X-v28, X-v29)))
            else:                    # 條件 值>X：X 需低於 11-28 與 11-29
                cands=[]
                for off in (0.05,0.08,0.10,0.12,0.15,0.18,0.20,0.25,0.30):
                    X=round(math.floor(v29*100)/100 - off, 2)
                    if X>=v28 or X>=v29: continue
                    cands.append((X, min(v28-X, v29-X)))
            cands=[c for c in cands if c[1]>=0.05]
            if not cands: continue
            # 取最小合格距離（保留失敗風險，同時落在實測可靠帶內）
            X,m=min(cands, key=lambda c: c[1])
            out.append((label,direction,zh(k),k,X,v26,v28,v29,m,tr,r['n'],r['decks']))
out.sort(key=lambda c:(c[0],c[1],-c[8]))
print('%-22s %-5s %-6s %8s %9s %9s %9s %7s %-6s %6s %5s'%('牌組','方向','指標','門檻','11-26','11-28','11-29','距離','趨勢','N','副'))
for c in out:
    print('%-22s %-5s %-6s %8.4f %9.4f %9.4f %9.4f %7.4f %-6s %6d %5d'%(c[2][:22],c[1],c[0],c[4],c[5],c[6],c[7],c[8],c[9],c[10],c[11]))
print('候選數', len(out))

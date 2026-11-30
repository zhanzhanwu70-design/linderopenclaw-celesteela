#!/usr/bin/env python3
"""PRED_20261129 候選：守住型門檻（T-1=11-28 與 T=11-29 雙跨，且近3日趨勢同向）。
檢查日 2026-12-01（T=11-29, T+2）。去重：排除 PRED_20261125 / PRED_20261126 已用 (牌組,指標)。"""
import collections, datetime, json, math

def agg(day):
    j=json.load(open(f'memory/ptcgp_meta_{day}_std_comb.json',encoding='utf-8'))
    out=collections.defaultdict(lambda:{'share':0.0,'w':0,'l':0,'d':0,'n':0,'decks':0})
    for r in j['rows']:
        a=out[r['name']]
        a['share']+=r['share']
        for k in ('w','l','d','n','decks'): a[k]+=r[k]
    return {k:{'name':k,'share':v['share'],'awr':(v['w']+12)/(v['n']+25)*100 if v['n'] else 0,
                'raw':(v['w']/v['n']*100 if v['n'] else 0),'n':v['n'],'decks':v['decks'],'w':v['w']}
            for k,v in out.items()}

D=[(datetime.date(2026,11,29)-datetime.timedelta(days=i)).strftime('%Y%m%d') for i in range(20)][::-1]
H={d:agg(d) for d in D}
DICT=json.load(open('ptcgp_deck_dictionary.json'))
DN=DICT['deck_names']; CN=DICT['card_names']
def zh(n): return DN.get(n) or CN.get(n) or n

USED={('Hydreigon','awr'),('Mega Greninja ex','share'),('Hoopa ex','share'),
      ('Magnezone','awr'),('Suicune ex','share'),('Chien Pao ex','share')}

cands=[]
for k,r in H['20261129'].items():
    if r['n']<300: continue
    if not all(k in H[d] for d in ('20261126','20261127','20261128')): continue
    for metric,label in [('share','份額'),('awr','AWR')]:
        if (k,metric) in USED: continue
        v26=H['20261126'][k][metric]; v27=H['20261127'][k][metric]
        v28=H['20261128'][k][metric]; v29=r[metric]
        tr='down' if v29<v26-0.05 else ('up' if v29>v26+0.05 else 'flat')
        if tr=='flat': continue
        # 方向與趨勢一致：down → 條件 值<X；up → 條件 值>X
        if tr=='down':
            for off in (0.05,0.10,0.15,0.20,0.25,0.30,0.40,0.50):
                X=round(math.ceil((max(v28,v29))*100)/100 + off, 2)
                marg=min(X-v28, X-v29)
                if marg < 0.03: continue
                cands.append((label,'down',zh(k),k,X,v26,v27,v28,v29,marg,tr,r['n'],r['decks'],metric))
        else:
            for off in (0.05,0.10,0.15,0.20,0.25,0.30,0.40,0.50):
                X=round(math.floor(min(v28,v29)*100)/100 - off, 2)
                marg=min(v28-X, v29-X)
                if marg < 0.03: continue
                cands.append((label,'up',zh(k),k,X,v26,v27,v28,v29,marg,tr,r['n'],r['decks'],metric))
cands.sort(key=lambda c:(c[0],c[1],-c[9]))
print('%-22s %-5s %-5s %9s %9s %9s %9s %9s %7s %-6s %6s %5s'%('牌組','方向','指標','門檻','11-26','11-27','11-28','11-29','margin','趨勢','N','副'))
for c in cands:
    print('%-22s %-5s %-5s %9.4f %9.4f %9.4f %9.4f %9.4f %7.4f %-6s %6d %5d'%(c[2][:22],c[1],c[0],c[4],c[5],c[6],c[7],c[8],c[9],c[10],c[11],c[12]))
print('總候選', len(cands))

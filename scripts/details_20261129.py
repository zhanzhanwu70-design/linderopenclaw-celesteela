#!/usr/bin/env python3
"""2026-11-29 環境細節：拆列、新名稱、分支進出、B4a 凍結、C1 頁一致性、吸收者。"""
import collections, json, statistics

D = json.load(open('ptcgp_deck_dictionary.json', encoding='utf-8'))
DN, CN = D['deck_names'], D['card_names']
def zh(n): return DN.get(n) or CN.get(n) or n

def agg(rows):
    out = collections.defaultdict(lambda: {'share':0.0,'w':0,'l':0,'d':0,'n':0,'decks':0,'rows':0})
    for r in rows:
        a = out[r['name']]
        a['share'] += r['share']
        for k in ('w','l','d','n','decks'): a[k] += r[k]
        a['rows'] += 1
    res=[]
    for k,v in out.items():
        v=dict(v); v['name']=k
        v['awr']=(v['w']+12)/(v['n']+25)*100 if v['n'] else 0
        res.append(v)
    return res

def raw(day, kind='std_comb'):
    return json.load(open(f'memory/ptcgp_meta_{day}_{kind}.json', encoding='utf-8'))

T_raw = raw('20261129'); Y_raw = raw('20261128')
T = agg(T_raw['rows']); Y = agg(Y_raw['rows'])
TB = raw('20261129','std')['rows']; YB = raw('20261128','std')['rows']
IT = {r['name']: r for r in T}; IY = {r['name']: r for r in Y}

print('### 拆列名稱（合併頁同名多列）')
for r in sorted(T, key=lambda x:-x['share']):
    if r['rows']>1:
        print(f"  {zh(r['name'])[:28]:30} 列數 {r['rows']} 份額 {r['share']:.4f}% N={r['n']} 副={r['decks']}")

print('\n### 合併頁新名稱')
for r in T:
    if r['name'] not in IY:
        print(f"  {zh(r['name'])} / {r['name']}  份額 {r['share']:.4f}% N={r['n']} 副={r['decks']} AWR {r['awr']:.4f}%")
print('### 合併頁消失名稱')
for r in Y:
    if r['name'] not in IT:
        print(f"  {zh(r['name'])} 份額 {r['share']:.4f}%")

print('\n### 分支新增／消失（vs 11-28）')
tb_names = {r['name'] for r in TB}; yb_names = {r['name'] for r in YB}
new = [r for r in TB if r['name'] not in yb_names]
print('  新增', len(new))
for r in sorted(new, key=lambda x:-x['share'])[:20]:
    print(f"    {zh(r['name'])[:32]:34} {r['share']:.4f}% N={r['n']} 副={r['decks']} AWR {r['awr']:.4f}%")
dis = [r for r in YB if r['name'] not in tb_names]
print('  消失', len(dis))
for r in sorted(dis, key=lambda x:-x['share'])[:20]:
    print(f"    {zh(r['name'])[:32]:34} {r['share']:.4f}% N={r['n']}")

print('\n### 分支前 40 進出')
t40 = TB[:40]; y40 = YB[:40]
tn = [r['name'] for r in t40]; yn = [r['name'] for r in y40]
print('  進：', [(zh(x)[:22], round([r for r in t40 if r['name']==x][0]['share'],4)) for x in tn if x not in yn])
print('  退：', [(zh(x)[:22], round([r for r in y40 if r['name']==x][0]['share'],4)) for x in yn if x not in tn])

print('\n### B4a 頁')
b = raw('20261129','B4a')
print('  header', b['header'], 'rows', len(b['rows']))
b28 = raw('20261128','B4a')
print('  11-28 header', b28['header'])

print('\n### C1 頁 vs 標準頁一致性')
c1 = raw('20261129','C1')
c1c = raw('20261129','C1_comb')
print('  C1 rows', len(c1['rows']), 'header', c1['header'])
print('  C1_comb rows', len(c1c['rows']), 'header', c1c['header'])
print('  C1_comb == std_comb ?', c1c == T_raw)

print('\n### 今日吸收者（合併口徑，Δ副牌）')
deltas = sorted(((r['decks']-IY[r['name']]['decks'], r['name']) for r in T if r['name'] in IY), reverse=True)
DT = sum(r['decks'] for r in T)-sum(r['decks'] for r in Y)
print('  ΔT =', DT)
pos = sum(d for d,_ in deltas if d>0); neg = sum(d for d,_ in deltas if d<0)
print(f'  增加組數 {sum(1 for d,_ in deltas if d>0)}  持平 {sum(1 for d,_ in deltas if d==0)}  減少組數 {sum(1 for d,_ in deltas if d<0)}')
print(f'  吸收合計 +{pos} / 流失合計 {neg}')
print('  增加前 12：')
for d,n in deltas[:12]:
    r = IT[n]
    print(f"    {zh(n)[:24]:26} {d:+5d} 副 濃度 {d/DT*100:6.2f}%  份額 {r['share']:7.4f}% AWR {r['awr']:8.4f}% N={r['n']}")
print('  減少：')
for d,n in deltas:
    if d<0:
        r = IT[n]
        print(f"    {zh(n)[:24]:26} {d:+5d} 副  份額 {r['share']:7.4f}% AWR {r['awr']:8.4f}% N={r['n']}")

print('\n### 份額前 12 的 3 日份額軌跡')
for name in [r['name'] for r in T[:12]]:
    tr=[]
    for day in ('20261126','20261127','20261128','20261129'):
        rr = agg(raw(day)['rows'])
        m = {x['name']:x for x in rr}
        tr.append(f"{m[name]['share']:.4f}" if name in m else '--')
    print(f"  {zh(name)[:22]:24} " + ' → '.join(tr))

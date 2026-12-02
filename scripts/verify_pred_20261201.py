#!/usr/bin/env python3
"""2026-12-01：預測驗證明細 + 候選序列 + 頁面一致性檢查。"""
import collections
import json

DAYS = ['20261126', '20261127', '20261128', '20261129', '20261130', '20261201']
D = json.load(open('ptcgp_deck_dictionary.json', encoding='utf-8'))
DN, CN = D['deck_names'], D['card_names']


def zh(n):
    return DN.get(n) or CN.get(n) or n


def agg(day, kind='std_comb'):
    rows = json.load(open(f'memory/ptcgp_meta_{day}_{kind}.json', encoding='utf-8'))['rows']
    out = collections.defaultdict(lambda: {'share': 0.0, 'w': 0, 'l': 0, 'd': 0, 'n': 0, 'decks': 0})
    for r in rows:
        a = out[r['name']]
        a['share'] += r['share']
        for k in ('w', 'l', 'd', 'n', 'decks'):
            a[k] += r[k]
    res = []
    for k, v in out.items():
        v = dict(v)
        v['name'] = k
        v['awr'] = (v['w'] + 12) / (v['n'] + 25) * 100 if v['n'] else 0
        res.append(v)
    return res


H = {d: {r['name']: r for r in agg(d)} for d in DAYS}
TOTN = {d: sum(r['n'] for r in agg(d)) for d in DAYS}
TOTD = {d: sum(r['decks'] for r in agg(d)) for d in DAYS}

print('### PRED_20261129 驗證（檢查日 2026-12-01）')
print('A 月亮伊布 合併份額 < 7.36%')
for d in DAYS:
    r = H[d].get('Umbreon')
    if r:
        print(f"   {d}: 份額 {r['share']:8.4f}% AWR {r['awr']:8.4f}% N佔比 {r['n']*100/TOTN[d]:6.3f}% N={r['n']} 副{r['decks']}")
print('B 超級七夕青鳥 ex 合併 AWR < 53.60%')
for d in DAYS:
    r = H[d].get('Mega Altaria ex')
    if r:
        print(f"   {d}: AWR {r['awr']:8.4f}% 份額 {r['share']:8.4f}% N佔比 {r['n']*100/TOTN[d]:6.3f}% N={r['n']} 副{r['decks']}")
print('C 騎拉帝納 ex 合併份額 < 4.15%')
for d in DAYS:
    r = H[d].get('Giratina ex')
    if r:
        print(f"   {d}: 份額 {r['share']:8.4f}% AWR {r['awr']:8.4f}% N佔比 {r['n']*100/TOTN[d]:6.3f}% N={r['n']} 副{r['decks']}")

print('\n### 候選序列（份額 / AWR）')
CANDS = ['Mega Lucario ex', 'Mega Mewtwo X ex', 'Mega Greninja ex', 'Mega Manectric ex',
         'Greninja ex', 'Entei ex', 'Mega Tyranitar ex', 'Hoopa ex', 'Mega Charizard Y ex',
         'Mega Skarmory ex', 'Milotic ex', 'Mega Sceptile ex', 'Dedenne ex', 'Magnezone',
         'Suicune ex', 'Hydreigon', 'Mega Altaria ex', 'Pikachu ex', 'Lopunny',
         'Mega Sharpedo ex', 'Dragonair', 'Umbreon', 'Giratina ex', 'Vespiquen ex',
         'Chien Pao ex', 'Toxapex', 'Mega Altaria ex']
for k in dict.fromkeys(CANDS):
    cells = []
    for d in DAYS:
        r = H[d].get(k)
        cells.append(f"{r['share']:7.4f}%/{r['awr']:7.4f}%" if r else '    --      ')
    print(f"{zh(k)[:20]:22} " + ' | '.join(cells))

print('\n### 頁面一致性（B4a 凍結 / C1 頁 = 標準頁）')
for d in DAYS:
    h = json.load(open(f'memory/ptcgp_meta_{d}_std.json', encoding='utf-8'))['header']
    hc = json.load(open(f'memory/ptcgp_meta_{d}_C1.json', encoding='utf-8'))['header']
    hb = json.load(open(f'memory/ptcgp_meta_{d}_B4a.json', encoding='utf-8'))['header']
    n_std = len(json.load(open(f'memory/ptcgp_meta_{d}_std.json', encoding='utf-8'))['rows'])
    n_c1 = len(json.load(open(f'memory/ptcgp_meta_{d}_C1.json', encoding='utf-8'))['rows'])
    print(f"  {d}: std {h} | C1 {hc} | B4a {hb} | rows std={n_std} C1={n_c1}")

print('\n### 12-01 vs 11-30 頭部變動（合併）')
T = agg('20261201')
Y = {r['name']: r for r in agg('20261130')}
for r in T[:24]:
    p = Y.get(r['name'])
    if p:
        print(f"  {zh(r['name'])[:20]:22} 份額 {r['share']:8.4f}% Δ{r['share']-p['share']:+7.4f}pt | AWR {r['awr']:8.4f}% Δ{r['awr']-p['awr']:+7.4f}pt | 副Δ{r['decks']-p['decks']:+d} | N {r['n']} (昨 {p['n']})")
    else:
        print(f"  {zh(r['name'])[:20]:22} NEW {r['share']:8.4f}% N={r['n']}")

print('\n### 頭部 N 佔比變化 12-01 vs 11-30')
for r in T[:20]:
    p = Y.get(r['name'])
    if p:
        print(f"  {zh(r['name'])[:20]:22} N佔比 {r['n']*100/TOTN['20261201']:6.3f}% (昨 {p['n']*100/TOTN['20261130']:6.3f}%) Δ{r['n']*100/TOTN['20261201']-p['n']*100/TOTN['20261130']:+.3f}pt")

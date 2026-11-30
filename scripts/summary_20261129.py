#!/usr/bin/env python3
"""2026-11-29 PTCGP Meta 摘要：合併頁同名加總、調整後勝率、多日比較、新舊卡與進榜變化。"""
import collections
import json
import statistics

D = json.load(open('ptcgp_deck_dictionary.json', encoding='utf-8'))
DN = D['deck_names']
CN = D['card_names']


def zh(n):
    return DN.get(n) or CN.get(n) or n


def agg_rows(rows):
    out = collections.defaultdict(lambda: {'share': 0.0, 'w': 0, 'l': 0, 'd': 0, 'n': 0, 'decks': 0, 'slugs': []})
    for r in rows:
        a = out[r['name']]
        a['share'] += r['share']
        for k in ('w', 'l', 'd', 'n', 'decks'):
            a[k] += r[k]
        a['slugs'].append(r['slug'])
    result = []
    for name, a in out.items():
        a = dict(a)
        a['name'] = name
        a['awr'] = (a['w'] + 12) / (a['n'] + 25) * 100 if a['n'] else 0.0
        a['raw_wr'] = a['w'] / a['n'] * 100 if a['n'] else 0.0
        result.append(a)
    result.sort(key=lambda r: -r['share'])
    return result


def load(day, combined=True):
    kind = 'std_comb' if combined else 'std'
    data = json.load(open(f'memory/ptcgp_meta_{day}_{kind}.json', encoding='utf-8'))
    return data['header'], (agg_rows(data['rows']) if combined else data['rows'])


H, T = load('20261129', True)
_, TB = load('20261129', False)
H1, Y = load('20261128', True)
_, YB = load('20261128', False)
H2, Y2 = load('20261127', True)
H3, Y3 = load('20261126', True)


def index(rows):
    return {r['name']: r for r in rows}


IT, IY, IY2, IY3 = index(T), index(Y), index(Y2), index(Y3)

print('### 環境')
print(H, 'branch_rows', len(TB), 'combined_rows', len(T), 'merged_groups', len(IT))
print('11-28', H1, '| 11-27', H2, '| 11-26', H3)
print(f"增量 tournaments {H['tournaments']-H1['tournaments']:+d} players {H['players']-H1['players']:+d} matches {H['matches']-H1['matches']:+d} ({(H['matches']/H1['matches']-1)*100:+.2f}%)")
print('總副牌', sum(r['decks'] for r in T), '昨', sum(r['decks'] for r in Y), 'Δ', sum(r['decks'] for r in T) - sum(r['decks'] for r in Y))
print('合併頁新名稱', [r['name'] for r in T if r['name'] not in IY], '消失', [r['name'] for r in Y if r['name'] not in IT])
print('拆列數', sum(1 for r in json.load(open('memory/ptcgp_meta_20261129_std_comb.json', encoding='utf-8'))['rows'] if r['name'] in {x['name'] for x in T}))
print('份額總和 %.4f' % sum(r['share'] for r in T))
print('全環境加權 AWR %.4f' % ((sum(r['w'] for r in T)+12)/(sum(r['n'] for r in T)+25)*100), 'N=', sum(r['n'] for r in T))
print('昨全環境加權 AWR %.4f' % ((sum(r['w'] for r in Y)+12)/(sum(r['n'] for r in Y)+25)*100), 'N=', sum(r['n'] for r in Y))

print('\n### 合併份額前 30')
for i, r in enumerate(T[:30], 1):
    y = IY.get(r['name'])
    d = f"Δshare {r['share']-y['share']:+.4f}pt Δawr {r['awr']-y['awr']:+.4f}pt" if y else 'NEW'
    dd = f"副Δ{r['decks']-y['decks']:+d}" if y else ''
    print(f"{i:2}. {zh(r['name'])[:30]:32} {r['share']:8.4f}% AWR {r['awr']:8.4f}% 副 {r['decks']:4} N {r['n']:5} {r['w']}-{r['l']}-{r['d']} | {d} {dd}")

print('\n### AWR 前 30（合併口徑，N>=100）')
for i, r in enumerate(sorted([x for x in T if x['n'] >= 100], key=lambda x: -x['awr'])[:30], 1):
    y = IY.get(r['name'])
    print(f"{i:2}. {zh(r['name'])[:30]:32} AWR {r['awr']:8.4f}% 份額 {r['share']:7.4f}% N {r['n']:5} 副 {r['decks']:4} | 昨 {y['awr'] if y else 0:8.4f}% | Δ {(r['awr']-y['awr']) if y else 0:+8.4f}pt")

print('\n### 最差 20（N>=50）')
for r in sorted([x for x in T if x['n'] >= 50], key=lambda x: x['awr'])[:20]:
    print(f"  {zh(r['name'])[:32]:34} {r['awr']:8.4f}% 份額 {r['share']:7.4f}% N={r['n']}")

print('\n### 四日關鍵趨勢（合併同名加總）')
keys = ['Mega Charizard Y ex', 'Umbreon', 'Mega Altaria ex', 'Suicune ex', 'Mega Greninja ex',
        'Hoopa ex', 'Mega Lucario ex', 'Mega Mewtwo X ex', 'Vespiquen ex', 'Magnezone',
        'Giratina ex', 'Mega Manectric ex', 'Mega Sceptile ex', 'Hydreigon', 'Pikachu ex',
        'Chien Pao ex', 'Mega Skarmory ex', 'Mega Blaziken ex', 'Lopunny', 'Miraidon ex',
        'Alolan Exeggutor ex', 'Dragonair', 'Mega Dragonite ex', 'Absol ex', 'Mega Bouffalant ex',
        'Pidgeot ex', 'Arceus ex', 'Rampardos ex', 'Zapdos ex', 'Eevee', 'Latias ex',
        'Sylveon', 'Dedenne ex', 'Mega Mewtwo Y ex', 'Butterfree', 'Entei ex', 'Milotic ex',
        'Mega Diancie ex', 'Mega Steelix ex', 'Vespiquen', 'Gengar', 'Mismagius', 'Milotic',
        'Dondozo ex', 'Electivire', 'Wigglytuff ex', 'Ambipom', 'Whiscash', 'Absol']
for name in keys:
    t, y, y2, y3 = IT.get(name), IY.get(name), IY2.get(name), IY3.get(name)

    def fmt(r):
        return f"{r['share']:7.4f}%/{r['awr']:8.4f}% N={r['n']:5} 副{r['decks']:4}" if r else ' -- '
    print(f"{zh(name)[:30]:32} 今 {fmt(t)} | 昨 {fmt(y)} | 前 {fmt(y2)} | 前2 {fmt(y3)}")

print('\n### 分支口徑前 45')
for i, r in enumerate(TB[:45], 1):
    y = {x['name']: x for x in YB}.get(r['name'])
    d = f"Δ{r['share']-y['share']:+.4f}pt" if y else 'NEW'
    print(f"{i:2}. {zh(r['name'])[:34]:36} {r['share']:7.4f}% AWR {r['awr']:8.4f}% N {r['n']:5} 副 {r['decks']:4} | {d}")

print('\n### 分支 AWR 前 15（N>=100）')
for i, r in enumerate(sorted([x for x in TB if x['n'] >= 100], key=lambda x: -x['awr'])[:15], 1):
    print(f"{i:2}. {zh(r['name'])[:34]:36} AWR {r['awr']:8.4f}% 份額 {r['share']:7.4f}% N {r['n']:5}")

# 吸收者
print('\n### 今日吸收者（副牌增加）與流失者')
deltas = [(r['decks'] - IY[r['name']]['decks'], r['name'], r['share'], r['n'], r['awr']) for r in T if r['name'] in IY]
deltas.sort(reverse=True)
tot_d = sum(r['decks'] for r in T) - sum(r['decks'] for r in Y)
print('ΔT =', tot_d)
print('  增加前 12：')
for d in deltas[:12]:
    print(f"    {zh(d[1])[:26]:28} {d[0]:+5d} 副  份額 {d[2]:7.4f}% AWR {d[4]:8.4f}% N={d[3]}")
print('  減少：')
for d in deltas[::-1]:
    if d[0] < 0:
        print(f"    {zh(d[1])[:26]:28} {d[0]:+5d} 副  份額 {d[2]:7.4f}% AWR {d[4]:8.4f}% N={d[3]}")

# 份額噪音帶
print('\n### 今日份額變動分布（合併口徑，N>=200）')
dd = [(r['share'] - IY[r['name']]['share'], r['name'], r['share'], r['n']) for r in T if r['name'] in IY and r['n'] >= 200]
dd.sort()
vals = [x[0] for x in dd]
print(f"  可比牌組數 {len(vals)}  最大上升 {vals[-1]:+.4f}pt  最大下降 {vals[0]:+.4f}pt  中位 {statistics.median(vals):+.4f}pt  平均 {statistics.mean(vals):+.4f}pt  標準差 {statistics.pstdev(vals):.4f}pt  2σ={2*statistics.pstdev(vals):.4f}pt")
print('  上升前 10：')
for x in dd[-10:][::-1]:
    print(f"    {zh(x[1])[:30]:32} {x[0]:+.4f}pt 份額 {x[2]:.4f}% N={x[3]}")
print('  下降前 10：')
for x in dd[:10]:
    print(f"    {zh(x[1])[:30]:32} {x[0]:+.4f}pt 份額 {x[2]:.4f}% N={x[3]}")

# K 值
T0 = sum(r['decks'] for r in T)
ks = [r['share'] / (r['decks'] / T0 * 100) for r in T if r['n'] >= 200 and r['decks'] > 0]
print('\n### K 值 = %.4f（中位）n=%d' % (statistics.median(ks), len(ks)))

# N 佔比
print('\n### N 佔比（合併口徑）')
TOTN = sum(r['n'] for r in T)
TOTN1 = sum(r['n'] for r in Y)
for name in ['Mega Altaria ex', 'Hoopa ex', 'Magnezone', 'Mega Greninja ex', 'Umbreon',
             'Mega Charizard Y ex', 'Suicune ex', 'Vespiquen ex', 'Mega Lucario ex', 'Giratina ex',
             'Mega Mewtwo X ex', 'Mega Manectric ex', 'Chien Pao ex', 'Mega Sceptile ex',
             'Mega Skarmory ex', 'Hydreigon', 'Mega Blaziken ex', 'Pikachu ex', 'Entei ex',
             'Dedenne ex', 'Mega Mewtwo Y ex', 'Mega Dragonite ex', 'Lopunny', 'Mega Bouffalant ex']:
    r = IT.get(name); y = IY.get(name)
    if not r:
        continue
    print(f"  {zh(name)[:22]:24} 今 {r['n']/TOTN*100:7.4f}% 昨 {y['n']/TOTN1*100 if y else 0:7.4f}%")

# 新舊卡
cards = json.load(open('memory/ptcgp_cards_full.json', encoding='utf-8'))
C1N = {c.get('name') for k, c in cards.items() if k.startswith('C1_') and c.get('name')}


def has_c1(name):
    n = name.replace('’', "'")
    return any(n.startswith(c.replace('’', "'")) or n.startswith(c.replace('’', "'").replace(' ex', 'ex')) for c in C1N)


print('\n### 新舊卡差距（合併口徑）')
for label, rows in [('11-26', Y3), ('11-27', Y2), ('11-28', Y), ('11-29', T)]:
    a = [r for r in rows if has_c1(r['name'])]
    b = [r for r in rows if not has_c1(r['name'])]

    def stat(g):
        s = sum(r['share'] for r in g); w = sum(r['w'] for r in g); n = sum(r['n'] for r in g)
        return s, (w + 12) / (n + 25) * 100 if n else 0, n
    sa, aa, na = stat(a); sb, ab, nb = stat(b)
    print(f"{label}: 含新卡 {sa:.4f}%/{aa:.4f}% N={na} | 不含 {sb:.4f}%/{ab:.4f}% N={nb} | 差距 {ab-aa:.4f}pt")

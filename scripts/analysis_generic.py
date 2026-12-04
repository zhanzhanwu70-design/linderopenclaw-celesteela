#!/usr/bin/env python3
"""通用每日 Meta 分析（合併口徑）。所有報告數字必須出自本腳本輸出。

用法: python3 scripts/analysis_generic.py YYYYMMDD [YYYYMMDD ...]
      由舊到新排列（1~5 個）；不足 5 個時以前日補齊。
輸出: stdout 為分析區塊；另寫 memory/analysis_<D>.txt 供報告腳本引用。
設計: 由 analysis_20261203.py 平移而來，唯一差異是日期參數化。
"""
import collections
import datetime
import json
import os
import re
import statistics
import sys

os.chdir(os.environ.get('PTCGP_WS', '/home/amr/.openclaw/workspace-celesteela'))
_args = sys.argv[1:]
if not _args:
    raise SystemExit('usage: analysis_generic.py YYYYMMDD [...]')
for _a in _args:
    if not re.fullmatch(r'\d{8}', _a):
        raise SystemExit('bad date arg: ' + _a)
_dts = list(_args)
if len(_dts) > 5:
    raise SystemExit('too many date args (max 5)')
# 不足 5 個時以前一「日曆日」補齊（不可重複同一日期，否則所有增量/噪音帶計算會失真）
while len(_dts) < 5:
    _d = datetime.date(int(_dts[0][:4]), int(_dts[0][4:6]), int(_dts[0][6:])) - datetime.timedelta(days=1)
    _dts.insert(0, _d.strftime('%Y%m%d'))
DAY4, DAY3, DAY2, DAY1, DAY0 = _dts[-5:]   # DAY0 = 最新日
MD0 = DAY0[4:6] + '-' + DAY0[6:]
MD1 = DAY1[4:6] + '-' + DAY1[6:]
MD2 = DAY2[4:6] + '-' + DAY2[6:]
MD3 = DAY3[4:6] + '-' + DAY3[6:]


class _Tee:
    def __init__(self, *streams):
        self._s = streams
    def write(self, x):
        for s in self._s:
            s.write(x)
    def flush(self):
        for s in self._s:
            s.flush()


_FH = open('memory/analysis_%s.txt' % DAY0, 'w', encoding='utf-8')
sys.stdout = _Tee(sys.stdout, _FH)

DICT = json.load(open('ptcgp_deck_dictionary.json', encoding='utf-8'))
DN, CN = DICT['deck_names'], DICT['card_names']
CARDS = json.load(open('memory/ptcgp_cards_full.json', encoding='utf-8'))


def zh(n):
    return DN.get(n) or CN.get(n) or n


def agg(rows):
    out = collections.defaultdict(lambda: {'share': 0.0, 'w': 0, 'l': 0, 'd': 0, 'n': 0, 'decks': 0, 'rows': 0})
    for r in rows:
        a = out[r['name']]
        a['share'] += r['share']
        for k in ('w', 'l', 'd', 'n', 'decks'):
            a[k] += r[k]
        a['rows'] += 1
    res = []
    for k, v in out.items():
        v = dict(v)
        v['name'] = k
        v['awr'] = (v['w'] + 12) / (v['n'] + 25) * 100 if v['n'] else 0
        v['raw'] = v['w'] / v['n'] * 100 if v['n'] else 0
        res.append(v)
    res.sort(key=lambda r: -r['share'])
    return res


def raw(day, kind='std_comb'):
    return json.load(open(f'memory/ptcgp_meta_{day}_{kind}.json', encoding='utf-8'))


DAYS = [DAY4, DAY3, DAY2, DAY1, DAY0]
H = {d: raw(d)['header'] for d in DAYS}
T = {d: agg(raw(d)['rows']) for d in DAYS}
TB = {d: raw(d, 'std')['rows'] for d in DAYS}
IT = {d: {r['name']: r for r in T[d]} for d in DAYS}
TOTN = {d: sum(r['n'] for r in T[d]) for d in DAYS}
TOTD = {d: sum(r['decks'] for r in T[d]) for d in DAYS}

print('=' * 90)
print('### 環境總覽')
for i, d in enumerate(DAYS):
    print(f"{d}: 錦標賽 {H[d]['tournaments']:4} 玩家 {H[d]['players']:6} 對局 {H[d]['matches']:6} | 分支 {len(TB[d]):4} 條 | 合併 {len(raw(d)['rows']):4} 列 → {len(T[d]):3} 組 | 總副牌 {TOTD[d]:6} | 全環境 AWR {(sum(r['w'] for r in T[d])+12)/(TOTN[d]+25)*100:.4f}% N={TOTN[d]}")
print('增量 ' + MD0 + ' vs ' + MD1 + ': 場次 %+d 玩家 %+d 對局 %+d (%.2f%%) 副牌 %+d' % (
    H[DAY0]['matches'] - H[DAY1]['matches'],
    H[DAY0]['players'] - H[DAY1]['players'],
    H[DAY0]['matches'] - H[DAY1]['matches'],
    (H[DAY0]['matches'] - H[DAY1]['matches']) / H[DAY1]['matches'] * 100,
    TOTD[DAY0] - TOTD[DAY1]))
print('增量 ' + MD1 + ' vs ' + MD2 + ': 場次 %+d 玩家 %+d 對局 %+d (%.2f%%) 副牌 %+d' % (
    H[DAY1]['matches'] - H[DAY2]['matches'],
    H[DAY1]['players'] - H[DAY2]['players'],
    H[DAY1]['matches'] - H[DAY2]['matches'],
    (H[DAY1]['matches'] - H[DAY2]['matches']) / H[DAY2]['matches'] * 100,
    TOTD[DAY1] - TOTD[DAY2]))

print('\n### 合併頁新名稱 / 消失（vs %s）' % MD1)
prev = IT[DAY1]
for r in T[DAY0]:
    if r['name'] not in prev:
        print('  新', zh(r['name']), '|', r['name'], f"{r['share']:.4f}% N={r['n']} 副{r['decks']} AWR {r['awr']:.4f}%")
for r in T[DAY2]:
    if r['name'] not in IT[DAY0]:
        print('  退', zh(r['name']), '|', r['name'], f"昨 {r['share']:.4f}% N={r['n']}")
prevb = {x['name'] for x in TB[DAY1]}
print('分支新增（全部）:')
for r in TB[DAY0]:
    if r['name'] not in prevb:
        print('   新', zh(r['name'])[:36], '|', r['name'], f"{r['share']:.4f}% N={r['n']} 副{r['decks']}")
print('分支前 40 進:', [zh(r['name']) for r in TB[DAY0][:40] if r['name'] not in {x['name'] for x in TB[DAY2][:40]}],
      '退:', [zh(r['name']) for r in TB[DAY2][:40] if r['name'] not in {x['name'] for x in TB[DAY0][:40]}])

print('\n### 合併份額前 12（vs %s / %s）' % (MD1, MD2))
for i, r in enumerate(T[DAY0][:12], 1):
    p1 = prev.get(r['name'])
    p2 = IT[DAY3].get(r['name'])
    s1 = f"{p1['share']:8.4f}%" if p1 else '      --'
    s2 = f"{p2['share']:8.4f}%" if p2 else '      --'
    d1 = f"{r['share']-p1['share']:+8.4f}pt" if p1 else '       --'
    print(f"{i:2}. {zh(r['name'])[:24]:26} {r['share']:8.4f}% AWR {r['awr']:8.4f}% 副{r['decks']:5} N{r['n']:6} | 昨 {s1} Δ{d1} | {MD2} {s2}")

print('\n### AWR 前 12（合併，N>=100）')
for i, r in enumerate(sorted([x for x in T[DAY0] if x['n'] >= 100], key=lambda x: -x['awr'])[:12], 1):
    p1 = prev.get(r['name'])
    print(f"{i:2}. {zh(r['name'])[:24]:26} AWR {r['awr']:8.4f}% 份額 {r['share']:7.4f}% N{r['n']:6} 副{r['decks']:5} | 昨 AWR {p1['awr']:8.4f}% Δ {r['awr']-p1['awr']:+7.4f}pt | 昨份額 {p1['share']:7.4f}%")

print('\n### 頭部牌組 N 佔比（n / 全環境 n）與 AWR 序列')
KEYS = ['Mega Charizard Y ex', 'Mega Altaria ex', 'Hoopa ex', 'Suicune ex', 'Umbreon',
        'Mega Greninja ex', 'Mega Lucario ex', 'Vespiquen ex', 'Magnezone',
        'Mega Mewtwo X ex', 'Giratina ex', 'Hydreigon', 'Greninja ex', 'Entei ex',
        'Mega Manectric ex', 'Mega Sceptile ex', 'Chien-Pao ex', 'Dedenne ex',
        'Pikachu ex', 'Lopunny', 'Mega Skarmory ex', 'Mega Dragonite ex',
        'Mega Bouffalant ex', 'Mega Diancie ex', 'Milotic ex', 'Milotic']
for k in KEYS:
    cells = []
    for d in DAYS:
        r = IT[d].get(k)
        if r:
            cells.append(f"{r['share']:7.4f}%/{r['awr']:7.4f}%/{r['n']*100/TOTN[d]:5.3f}%")
        else:
            cells.append('    --     ')
    print(f"{zh(k)[:22]:24} " + ' | '.join(cells))

print('\n### 份額噪音帶（可比牌組 N>=200，兩兩相鄰日）')
for a, b in [(DAY4, DAY3), (DAY3, DAY2), (DAY2, DAY1), (DAY1, DAY0)]:
    ds = []
    for k in IT[a]:
        if IT[a][k]['n'] >= 200 and k in IT[b] and IT[b][k]['n'] >= 200:
            ds.append(IT[b][k]['share'] - IT[a][k]['share'])
    if ds:
        print(f"  {a}→{b}: n={len(ds)} σ={statistics.pstdev(ds):.4f}pt 中位 {statistics.median(ds):+.4f}pt 均值 {statistics.mean(ds):+.4f}pt 最大 {max(ds):+.4f}pt 最小 {min(ds):+.4f}pt")
    else:
        ds2 = []
        for k in IT[a]:
            if IT[a][k]['n'] >= 200 and k in IT[b]:
                ds2.append(IT[b][k]['share'] - IT[a][k]['share'])
        if ds2:
            print(f"  {a}→{b}: n={len(ds2)} σ={statistics.pstdev(ds2):.4f}pt 中位 {statistics.median(ds2):+.4f}pt 最大 {max(ds2):+.4f}pt 最小 {min(ds2):+.4f}pt")

print('\n### AWR 單日變動（N>=1000 / N>=2000）')
for a, b in [(DAY3, DAY2), (DAY2, DAY1), (DAY1, DAY0)]:
    for lim in (1000, 2000):
        ds = [IT[b][k]['awr'] - IT[a][k]['awr'] for k in IT[a] if IT[a][k]['n'] >= lim and k in IT[b] and IT[b][k]['n'] >= lim]
        if ds:
            print(f"  {a}→{b} N>={lim}: n={len(ds)} 中位 {statistics.median(ds):+.4f}pt 平均 {statistics.mean(ds):+.4f}pt σ={statistics.pstdev(ds):.4f}pt p90 {sorted(ds)[int(len(ds)*0.9)]:+.4f}pt")

print('\n### K 值（份額 % / 副牌數）')
for d in DAYS:
    ks = []
    for r in T[d]:
        if r['decks'] >= 20 and r['share'] > 0:
            ks.append(r['share'] / (r['decks'] / TOTD[d] * 100))
    if ks:
        print(f"  {d}: n={len(ks)} K={statistics.mean(ks):.4f} σ={statistics.pstdev(ks):.6f}")

print('\n### 副牌吸收（%s vs %s）' % (MD0, MD1))
inc = sorted(((r['name'], r['decks'] - prev[r['name']]['decks']) for r in T[DAY0] if r['name'] in prev),
             key=lambda x: -x[1])
tot_inc = TOTD[DAY0] - TOTD[DAY2]
pos = sum(v for _, v in inc if v > 0)
print(f"  總增量 {tot_inc:+d}；增加 {sum(1 for _, v in inc if v>0)} 組、持平 {sum(1 for _, v in inc if v==0)} 組、減少 {sum(1 for _, v in inc if v<0)} 組")
print('  增加前 15:', [(zh(n)[:14], v) for n, v in inc[:15]])
print('  減少:', [(zh(n)[:14], v) for n, v in inc if v < 0])
print(f"  吸收集中度 {pos/tot_inc*100:.2f}%" if tot_inc else '')

print('\n### 拆列名稱（合併頁同名多列）')
for r in sorted(T[DAY0], key=lambda x: -x['share']):
    if r['rows'] > 1:
        print(f"  {zh(r['name'])[:26]:28} 列數 {r['rows']} 份額 {r['share']:.4f}% N={r['n']} 副={r['decks']}")

print('\n### 族群 AWR（合併口徑）')


def grp(n):
    N = n.lower()
    if "team rocket" in N or "slowking" in N or "raticate" in N or "weezing" in N:
        return '火箭隊系'
    if any(k in N for k in ["greninja", "suicune", "baxcalibur", "milotic", "gyarados", "sharpedo", "vaporeon", "wailord", "swanna", "pyukumuku", "wishiwashi", "palafin", "blissey", "chien-pao", "blastoise", "whiscash", "clodsire", "furfret"]):
        return '水系'
    if any(k in N for k in ["magnezone", "miraidon", "dedenne", "heliolisk", "manectric", "zeraora", "rotom", "jolteon", "bellibolt", "electrode", "zapdos", "meowstic", "raikou", "indeedee", "pikachu", "pachirisu", "pawmot", "oricorio", "dialga", "palkia", "articuno", "meltan", "morpeko", "togekiss"]):
        return '電系'
    if any(k in N for k in ["umbreon", "espeon", "leafeon", "eevee", "glaceon", "sylveon", "flareon", "meowth"]):
        return '超能系'
    if any(k in N for k in ["charizard", "moltres", "entei", "typhlosion", "incineroar", "landorus", "heatmor", "skeledirge", "blaziken", "fuecoco", "gardevoir", "mimikyu", "meloetta", "alcremie", "tinkaton", "sandslash", "simisear", "charcadet", "centiskorch", "scovillain", "tsareena", "decidueye", "meowscarada", "chesnaught", "mewtwo", "mew", "miltank", "tauros", "audino", "carbink", "wobbbufett"]):
        return '火/超能系'
    if any(k in N for k in ["altaria", "igglybuff", "chingling", "happiny", "duraludon", "dragonite", "salamence", "flygon", "dragonair", "garchomp", "goomy", "haxorus", "goodra", "drampa", "latios", "noivern", "archaludon", "bagon", "shelgon", "rayquaza", "hydreigon", "tyranitar", "giratina", "zoroark", "absol", "darkrai", "sableye", "banette", "nihilego", "gengar", "mismagius", "hatterene", "hoopa", "grimmsnarl", "guzzlord", "dragalge"]):
        return '龍/惡系'
    if any(k in N for k in ["lucario", "hitmon", "medicham", "gallade", "machamp", "annihilape", "primeape", "infernape", "hitmontop", "aegislash", "gholdengo", "excadrill", "mienfoo", "toxicroak", "scrafty", "sceptile", "buzzwole", "pheromosa", "venomoth", "beautifly", "dustox", "beedrill", "ledian", "volcarona", "exeggutor", "venusaur", "abomasnow", "torterra", "lilligant", "serperior", "celebi", "lurantis", "bonsly", "cherubi", "chikorita", "treecko", "scizor", "revavroom", "ribombee", "dragapult", "iron", "steelix", "skarmory", "mawile"]):
        return '格鬥/草/鋼系'
    if any(k in N for k in ["pidgeot", "swellow", "talonflame", "staraptor", "farfetch", "rufflet", "fletchling"]):
        return '飛行系'
    if any(k in N for k in ["azumarill", "lopunny", "raboot", "pawmot", "wigglytuff", "clefairy", "clefable", "tinkaton", "sylveon", "miltank", "tauros"]):
        return '一般/妖精系'
    return '其他'


def grpstat(d):
    G = collections.defaultdict(lambda: [0.0, 0, 0])
    for r in T[d]:
        g = grp(r['name'])
        G[g][0] += r['share']
        G[g][1] += r['w']
        G[g][2] += r['n']
    return {g: (s, (w + 12) / (n + 25) * 100 if n else 0, n) for g, (s, w, n) in G.items()}


G = {d: grpstat(d) for d in DAYS}
allg = set()
for d in DAYS:
    allg |= set(G[d])
rows = []
for g in allg:
    s, a, n = G[DAY0].get(g, (0, 0, 0))
    ps, pa, pn = G[DAY2].get(g, (0, 0, 0))
    p2s, p2a, _ = G[DAY3].get(g, (0, 0, 0))
    rows.append((a, g, s, a, ps, pa, p2a, n))
for a, g, s, a, ps, pa, p2a, n in sorted(rows, reverse=True):
    print(f"  {g:10} 份額 {s:6.4f}% AWR {a:8.4f}% N={n:6} | 昨 {ps:6.4f}%/{pa:8.4f}% Δ{s-ps:+.4f}pt/Δ{a-pa:+.4f}pt | {MD2} AWR {p2a:8.4f}%")

print('\n### 新舊卡差距（合併口徑，C1 起算）')
C1N = {c.get('name') for k, c in CARDS.items() if k.startswith('C1_') and c.get('name')}


def has_c1(name):
    n = name.replace('’', "'")
    return any(n.startswith(c.replace('’', "'")) or n.startswith(c.replace('’', "'").replace(' ex', 'ex')) for c in C1N)


for d in DAYS:
    a = [r for r in T[d] if has_c1(r['name'])]
    b = [r for r in T[d] if not has_c1(r['name'])]
    sa = sum(r['share'] for r in a)
    wa = sum(r['w'] for r in a)
    na = sum(r['n'] for r in a)
    sb = sum(r['share'] for r in b)
    wb = sum(r['w'] for r in b)
    nb = sum(r['n'] for r in b)
    aa = (wa + 12) / (na + 25) * 100
    ab = (wb + 12) / (nb + 25) * 100
    print(f"  {d}: 含新卡 {sa:.4f}%/{aa:.4f}% N={na} | 不含 {sb:.4f}%/{ab:.4f}% N={nb} | 差距 {ab-aa:.4f}pt")

print('\n### HP 分桶（合併口徑）')
rev = {}
for en, z in CN.items():
    rev.setdefault(z, en)
hp = collections.defaultdict(list)
for k, c in CARDS.items():
    if c.get('name') and isinstance(c.get('hp'), int) and c.get('hp') > 0:
        hp[c['name']].append(c['hp'])
HP_OVERRIDE = {'超級路卡利歐 ex': 190}


def find_hp(en, z):
    if z in HP_OVERRIDE:
        return HP_OVERRIDE[z]
    if en in hp:
        return max(hp[en])
    if en and en.replace(' ex', '') in hp:
        return max(hp[en.replace(' ex', '')])
    norm = lambda s: re.sub(r'\s+', '', s)
    for cand_en, cand_zh in CN.items():
        if norm(cand_zh) == norm(z) and cand_en in hp:
            return max(hp[cand_en])
    return None


def bucket(h):
    if h is None:
        return '未知'
    if h <= 120:
        return '≤120HP'
    if h <= 160:
        return '130-160HP'
    if h <= 200:
        return '170-200HP'
    return '210+HP'


for d in DAYS:
    G2 = collections.defaultdict(lambda: [0.0, 0, 0])
    for r in T[d]:
        z = zh(r['name'])
        en = rev.get(z)
        h = find_hp(en, z)
        b = bucket(h)
        G2[b][0] += r['share']
        G2[b][1] += r['w']
        G2[b][2] += r['n']
    out = [(b, s, (w + 12) / (n + 25) * 100, n) for b, (s, w, n) in G2.items() if b != '未知' and n >= 30]
    print(f'  --- {d} ---')
    for b, s, a, n in sorted(out, key=lambda x: -x[2]):
        print(f'    {b:12} 份額 {s:6.2f}%  AWR {a:6.4f}%  N={n}')

print('\n### 頭部牌組 HP 對照（%s）' % MD0)
for r in T[DAY0][:24]:
    z = zh(r['name'])
    h = find_hp(rev.get(z), z)
    print(f"  {z[:26]:28} HP={str(h):>5}  份額 {r['share']:>6.4f}%  AWR {r['awr']:>7.4f}%  N={r['n']:>5} 副={r['decks']}")

print('\n### 分支前 30（%s）' % MD0)
for i, r in enumerate(TB[DAY0][:30], 1):
    print(f"  {i:2}. {zh(r['name'])[:34]:36} {r['share']:7.4f}% AWR {r['awr']:8.4f}% N{r['n']:6} 副{r['decks']:5} {r['w']}-{r['l']}-{r['d']}")

print('\n### 分支 AWR 前 14（N>=100）')
for i, r in enumerate(sorted([x for x in TB[DAY0] if x['n'] >= 100], key=lambda x: -x['awr'])[:14], 1):
    print(f"  {i:2}. {zh(r['name'])[:34]:36} AWR {r['awr']:8.4f}% 份額 {r['share']:7.4f}% N{r['n']:6}")

print('\n### 最差 15（合併，N>=50）')
for r in sorted([x for x in T[DAY0] if x['n'] >= 50], key=lambda x: x['awr'])[:15]:
    print(f"  {zh(r['name'])[:26]:28} AWR {r['awr']:8.4f}% 份額 {r['share']:7.4f}% N={r['n']}")

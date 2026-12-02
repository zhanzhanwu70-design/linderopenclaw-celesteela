#!/usr/bin/env python3
"""2026-12-01：守住型候選條件篩選 + 檢查日增量推估（供 PRED_20261130 補建與 PRED_20261201）。"""
import collections
import datetime
import json
import statistics

DAYS = ['20261110', '20261111', '20261112', '20261113', '20261114', '20261115', '20261116', '20261117',
        '20261118', '20261119', '20261120', '20261121', '20261122', '20261123', '20261124', '20261125',
        '20261126', '20261127', '20261128', '20261129', '20261130', '20261201']


def agg(day):
    j = json.load(open(f'memory/ptcgp_meta_{day}_std_comb.json', encoding='utf-8'))
    out = collections.defaultdict(lambda: {'share': 0.0, 'w': 0, 'n': 0, 'decks': 0})
    for r in j['rows']:
        a = out[r['name']]
        for k in ('share', 'w', 'n', 'decks'):
            a[k] += r[k]
    return {k: {'share': v['share'], 'awr': (v['w'] + 12) / (v['n'] + 25) * 100 if v['n'] else 0,
                'n': v['n'], 'decks': v['decks']} for k, v in out.items()}


H = {}
for d in DAYS:
    try:
        H[d] = agg(d)
    except FileNotFoundError:
        print('skip', d)

D = json.load(open('ptcgp_deck_dictionary.json', encoding='utf-8'))
DN, CN = D['deck_names'], D['card_names']


def zh(n):
    return DN.get(n) or CN.get(n) or n


print('=== 檢查日增量：weekday 對局／副牌增量 ===')
hd = {}
for d in DAYS:
    if d in H:
        hd[d] = (sum(v['decks'] for v in H[d].values()), H[d])
for a, b in [('20261110', '20261111'), ('20261117', '20261118'), ('20261124', '20261125'),
             ('20261111', '20261112'), ('20261118', '20261119'), ('20261125', '20261126'),
             ('20261112', '20261113'), ('20261119', '20261120'), ('20261126', '20261127'),
             ('20261113', '20261114'), ('20261120', '20261121'), ('20261127', '20261128'),
             ('20261114', '20261115'), ('20261121', '20261122'), ('20261128', '20261129'),
             ('20261115', '20261116'), ('20261122', '20261123'), ('20261129', '20261130'),
             ('20261116', '20261117'), ('20261123', '20261124'), ('20261130', '20261201')]:
    if a in hd and b in hd:
        dt = hd[b][0] - hd[a][0]
        dw = datetime.date(int(a[:4]), int(a[4:6]), int(a[6:8]))
        print(f'  {a}→{b} ({dw.strftime("%a")}) 副牌 {dt:+d}')

print('\n=== weekday 中位（副牌）===')
pairs = {}
for a, b in [('20261110', '20261111'), ('20261117', '20261118'), ('20261124', '20261125'),
             ('20261111', '20261112'), ('20261118', '20261119'), ('20261125', '20261126'),
             ('20261112', '20261113'), ('20261119', '20261120'), ('20261126', '20261127'),
             ('20261113', '20261114'), ('20261120', '20261121'), ('20261127', '20261128'),
             ('20261114', '20261115'), ('20261121', '20261122'), ('20261128', '20261129'),
             ('20261115', '20261116'), ('20261122', '20261123'), ('20261129', '20261130'),
             ('20261116', '20261117'), ('20261123', '20261124'), ('20261130', '20261201')]:
    if a in hd and b in hd:
        dt = hd[b][0] - hd[a][0]
        dw = datetime.date(int(a[:4]), int(a[4:6]), int(a[6:8]))
        pairs.setdefault(dw.strftime('%a'), []).append(dt)
for k, v in pairs.items():
    print(f'  {k}: n={len(v)} 中位 {statistics.median(v):+.0f} 範圍 {min(v):+d}~{max(v):+d} 明細 {v}')

print('\n=== 守住型候選（PRED_20261130 錨 11-30，檢查 12-02）===')
# 已用過的 (牌組, 指標) 組合：近兩輪 PRED_20261125 / PRED_20261126 / PRED_20261129
USED = {('三首惡龍', 'awr'), ('超級甲賀忍蛙 ex', 'share'), ('胡帕 ex', 'share'),
        ('自爆磁怪', 'awr'), ('水君 ex', 'share'), ('古劍豹 ex', 'share'),
        ('月亮伊布', 'share'), ('超級七夕青鳥 ex', 'awr'), ('騎拉帝納 ex', 'share')}


def candidates(anchor, prev, third, metric, label):
    print(f'\n-- 錨 {anchor} / T-1 {prev} / T-3 {third} / {label} --')
    res = []
    for k in H[anchor]:
        if k not in H[prev] or k not in H[third]:
            continue
        if H[anchor][k]['n'] < 300 or H[prev][k]['n'] < 300:
            continue
        v_t = H[anchor][k][metric]
        v_p = H[prev][k][metric]
        v_3 = H[third][k][metric]
        # 3 日趨勢
        if v_t < v_3 - 0.05:
            mode = 'down'
        elif v_t > v_3 + 0.05:
            mode = 'up'
        else:
            continue
        for margin in (0.05, 0.10, 0.20, 0.30):
            if mode == 'down':
                X = max(v_p, v_t) + margin
                if v_p > X or v_t > X:
                    continue
                dist_t = X - v_t
                dist_p = X - v_p
            else:
                X = min(v_p, v_t) - margin
                if v_p < X or v_t < X:
                    continue
                dist_t = v_t - X
                dist_p = v_p - X
            if dist_t > 0.30:
                continue
            res.append((dist_t, k, metric, mode, X, dist_p, v_t, v_p, v_3))
    res.sort()
    for dist_t, k, metric, mode, X, dist_p, v_t, v_p, v_3 in res[:40]:
        flag = 'USED' if (zh(k), 'share' if metric == 'share' else 'awr') in USED or (k, metric) in USED else ''
        print(f"  {zh(k)[:22]:24} {mode:4} X={X:8.4f} 今日{v_t:8.4f}(距{dist_t:.4f}) 昨{v_p:8.4f}(距{dist_p:.4f}) T-3 {v_3:8.4f} N={H[anchor][k]['n']:6} {flag}")


candidates('20261130', '20261129', '20261127', 'share', '份額')
candidates('20261130', '20261129', '20261127', 'awr', 'AWR')

print('\n=== 守住型候選（PRED_20261201 錨 12-01，檢查 12-03）===')
candidates('20261201', '20261130', '20261128', 'share', '份額')
candidates('20261201', '20261130', '20261128', 'awr', 'AWR')

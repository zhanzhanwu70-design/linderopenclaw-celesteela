#!/usr/bin/env python3
"""2026-11-29 補齊 Limitless 新出現牌組名；以既有官方卡名字典分段翻譯（非即興機翻）。
同時補 11-27 與 11-28 兩日的合併頁與分支頁缺漏。
"""
import collections
import functools
import json
import shutil

P = 'ptcgp_deck_dictionary.json'
shutil.copyfile(P, P + '.bak_20261128')
D = json.load(open(P, encoding='utf-8'), object_pairs_hook=collections.OrderedDict)
cn = D['card_names']
dn = D['deck_names']

ALIAS = {
    'Porygon Z': '多邊獸Ｚ',
}

keys = sorted(cn, key=len, reverse=True)


@functools.lru_cache(maxsize=None)
def segment(s):
    if not s:
        return ((),)
    out = []
    for k in keys:
        if s.startswith(k + ' ') or s == k:
            for rest in segment(s[len(k):].lstrip()):
                out.append((k,) + rest)
    return tuple(out)


missing = set()
for day in ('20261127', '20261128', '20261129'):
    for kind in ('std', 'std_comb'):
        f = f'memory/ptcgp_meta_{day}_{kind}.json'
        for r in json.load(open(f, encoding='utf-8'))['rows']:
            n = r['name']
            if n not in dn and n not in cn:
                missing.add(n)

added = []
for n in sorted(missing):
    if n in ALIAS:
        dn[n] = ALIAS[n]
        added.append((n, ALIAS[n]))
        continue
    options = segment(n)
    if not options:
        raise RuntimeError(f'cannot translate: {n}')
    parts = min(options, key=lambda x: (len(x), sum(len(k) for k in x)))
    zh = ' '.join(cn[k] for k in parts)
    dn[n] = zh
    added.append((n, zh))

D['metadata']['deck_names_count'] = len(dn)
D['metadata']['card_names_count'] = len(cn)
D['metadata']['version'] = '4.29'
D['metadata']['last_updated'] = '2026-11-29'
D['last_updated'] = '2026-11-29'
json.dump(D, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

print('added', len(added), 'deck_names', len(dn), 'card_names', len(cn))
for n, z in added:
    print(' ', n, '->', z)

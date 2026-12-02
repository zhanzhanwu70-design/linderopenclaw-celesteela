#!/usr/bin/env python3
"""2026-12-01：補齊缺漏翻譯（合併頁 + 分支頁），並修正字典既有錯誤。
口徑：牌組英文名以「貪婪最長匹配」切成卡名 token，再逐 token 查官方中文名
      （card_names → deck_names），不做即興機翻。
"""
import json
import shutil

P = 'ptcgp_deck_dictionary.json'
shutil.copy(P, P + '.bak_20261201b')
D = json.load(open(P, encoding='utf-8'))
DN, CN = D['deck_names'], D['card_names']

# 1) 修正既有錯誤：Solgaleo ex Skarmory 誤植為「傑拉奧拉 ex 盔甲鳥」（索爾迦雷歐 ≠ 傑拉奧拉）
if DN.get('Solgaleo ex Skarmory') == '傑拉奧拉 ex 盔甲鳥':
    DN['Solgaleo ex Skarmory'] = '索爾迦雷歐ex 盔甲鳥'
    print('FIX  Solgaleo ex Skarmory -> 索爾迦雷歐ex 盔甲鳥')

# 2) 歧義 token 覆寫（deck_names 優先於 card_names 的例外）
TOKEN_FIX = {
    'Zeraora': '傑拉奧拉',
    'Zeraora ex': '傑拉奧拉 ex',
    'Skarmory': '盔甲鳥',
    'Chien-Pao ex': '古劍豹ex',
    'Chien Pao ex': '古劍豹ex',
    'Milotic': '美納斯',
    'Mew': '夢幻ex',
    'Team Rockets Moltres ex': '火箭隊的火焰鳥 ex',
    "Team Rocket's Moltres ex": '火箭隊的火焰鳥 ex',
    'Alolan Ninetales ex': '阿羅拉 九尾ex',
    'Toxtricity ex': '電音魔 ex',
}

# 候選 token 集合（長度降序），用於貪婪最長匹配
CAND = sorted(set(list(CN.keys()) + list(DN.keys()) + list(TOKEN_FIX.keys())), key=len, reverse=True)


def tok(t):
    if t in TOKEN_FIX:
        return TOKEN_FIX[t]
    if t in CN:
        return CN[t]
    if t in DN:
        return DN[t]
    return None


def translate(name):
    s = name
    out = []
    i = 0
    while i < len(s):
        if s[i] == ' ':
            i += 1
            continue
        hit = None
        for c in CAND:
            if s.startswith(c, i) and (i + len(c) == len(s) or s[i + len(c)] == ' '):
                hit = c
                break
        if hit is None:
            return None
        v = tok(hit)
        if v is None:
            return None
        out.append(v)
        i += len(hit)
    return ' '.join(out) if out else None


TARGETS = [
    'Team Rockets Moltres ex',
    'Magnezone Greninja',
    'Dustox Teal Mask Ogerpon ex',
    "Team Rocket's Moltres ex Moltres ex",
    'Luxray Zeraora',
    'Wigglytuff Espeon',
    'Aegislash Skarmory',
    'Alolan Ninetales ex Suicune ex',
    'Celesteela Guzzlord',
    'Charizard ex Ho-Oh ex',
    'Darkrai ex Magnezone',
    'Dragonair Magby',
    'Eevee ex Blastoise',
    'Galarian Cursola Tyrantrum',
    'Gardevoir Mega Mewtwo Y ex',
    'Gholdengo ex Mega Skarmory ex',
    'Ho-Oh ex Mega Rayquaza ex',
    'Jolteon ex Sylveon ex',
    'Lunala Mega Mewtwo Y ex',
    'Mega Ampharos ex Raikou ex',
    'Mega Mewtwo Y ex Gardevoir',
    'Mega Sceptile ex Minior',
    'Milotic ex Oricorio',
    'Mismagius ex Malamar',
    'Pikachu ex Greninja',
    'Porygon-Z Armaldo',
    'Raticate Rampardos',
    'Snorlax ex Sylveon ex',
    'Toxtricity ex Heliolisk',
]

for name in TARGETS:
    zh = translate(name)
    if zh is None:
        print(f'  SKIP (token 缺翻譤) {name}')
        continue
    if name in DN:
        if DN[name] != zh:
            print(f'  UPDATE {name}: {DN[name]} -> {zh}')
            DN[name] = zh
    else:
        DN[name] = zh
        print(f'  ADD {name} -> {zh}')

D['deck_names_count'] = len(DN)
D['card_names_count'] = len(CN)
D['last_updated'] = '2026-12-01'
D['version'] = '4.30'
json.dump(D, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('deck_names', len(DN), 'card_names', len(CN))

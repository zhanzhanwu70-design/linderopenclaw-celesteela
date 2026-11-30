#!/usr/bin/env python3
"""逐日資料卡：11-27 / 11-28 / 11-29（用於補寫缺漏筆記與今日報告，全部數字由腳本輸出）。"""
import collections, json, statistics, sys
DICT=json.load(open('ptcgp_deck_dictionary.json'))
DN=DICT['deck_names']; CN=DICT['card_names']
def zh(n): return DN.get(n) or CN.get(n) or n

def raw(d,k='std_comb'): return json.load(open(f'memory/ptcgp_meta_{d}_{k}.json',encoding='utf-8'))
def agg(rows):
    out=collections.defaultdict(lambda:{'share':0.0,'w':0,'l':0,'d':0,'n':0,'decks':0,'rows':0})
    for r in rows:
        a=out[r['name']]; a['share']+=r['share']
        for k in ('w','l','d','n','decks'): a[k]+=r[k]
        a['rows']+=1
    res=[]
    for k,v in out.items():
        v=dict(v); v['name']=k
        v['awr']=(v['w']+12)/(v['n']+25)*100 if v['n'] else 0
        v['raw']=(v['w']/v['n']*100 if v['n'] else 0)
        res.append(v)
    res.sort(key=lambda r:-r['share'])
    return res

for day in ('20261127','20261128','20261129'):
    prev=str(int(day)-1)
    j=raw(day); jb=raw(day,'std')
    T=agg(j['rows']); Y=agg(raw(prev)['rows'])
    IT={r['name']:r for r in T}; IY={r['name']:r for r in Y}
    TB=jb['rows']; YB=raw(prev,'std')['rows']
    tot=sum(r['decks'] for r in T); ptot=sum(r['decks'] for r in Y)
    print('#'*100)
    print(f'### {day}')
    print('header', j['header'], '| prev', raw(prev)['header'])
    print(f"增量 場次 {j['header']['matches']-raw(prev)['header']['matches']:+d} 玩家 {j['header']['players']-raw(prev)['header']['players']:+d} 副牌 {tot-ptot:+d} (tot {ptot}→{tot})")
    print(f"分支 {len(TB)} 條 / 合併頁 {len(j['rows'])} 列 → {len(T)} 組")
    print(f"全環境加權 AWR {(sum(r['w'] for r in T)+12)/(sum(r['n'] for r in T)+25)*100:.4f}%  N={sum(r['n'] for r in T)}  | 昨 {(sum(r['w'] for r in Y)+12)/(sum(r['n'] for r in Y)+25)*100:.4f}% N={sum(r['n'] for r in Y)}")
    print('合併新名稱:', [(zh(r['name']), r['n'], r['decks']) for r in T if r['name'] not in IY])
    print('合併消失:', [zh(r['name']) for r in Y if r['name'] not in IT])
    bn=[r for r in TB if r['name'] not in {x['name'] for x in YB}]
    print('分支新增', len(bn), [(zh(r['name']), r['n']) for r in sorted(bn,key=lambda x:-x['n'])[:10]])
    print('分支前40 進:', [zh(r['name']) for r in TB[:40] if r['name'] not in {x['name'] for x in YB[:40]}],
          '退:', [zh(r['name']) for r in YB[:40] if r['name'] not in {x['name'] for x in TB[:40]}])
    print('\n-- AWR 前 8 (N>=100) --')
    for i,r in enumerate(sorted([x for x in T if x['n']>=100], key=lambda x:-x['awr'])[:8],1):
        y=IY.get(r['name'])
        print(f"  {i}. {zh(r['name'])[:22]:24} AWR {r['awr']:8.4f}% 份額 {r['share']:7.4f}% N {r['n']:5} 副 {r['decks']:4} {r['w']}-{r['l']}-{r['d']} | 昨 {y['awr'] if y else 0:8.4f}% Δ {(r['awr']-y['awr']) if y else 0:+8.4f}pt 副Δ{r['decks']-y['decks']:+d}" if y else '')
    print('\n-- 份額前 5 --')
    for i,r in enumerate(T[:5],1):
        y=IY.get(r['name'])
        print(f"  {i}. {zh(r['name'])[:22]:24} {r['share']:8.4f}% AWR {r['awr']:8.4f}% N {r['n']:5} 副 {r['decks']:4} | 昨 {y['share'] if y else 0:8.4f}% Δ {(r['share']-y['share']) if y else 0:+8.4f}pt")
    dl=sorted(((r['decks']-IY[r['name']]['decks'], r['name']) for r in T if r['name'] in IY), reverse=True)
    print('\n-- 吸收者 --')
    for d,n in dl[:12]:
        r=IT[n]; print(f"  {zh(n)[:22]:24} {d:+5d} 副 濃度 {d/(tot-ptot)*100:6.2f}%  份額 {r['share']:7.4f}% AWR {r['awr']:8.4f}%")
    neg=[(d,zh(n)) for d,n in dl if d<0]
    print('  減少:', neg)
    print(f"  增加 {sum(1 for d,_ in dl if d>0)} / 持平 {sum(1 for d,_ in dl if d==0)} / 減少 {len(neg)}")
    dd=sorted((r['share']-IY[r['name']]['share'], r['name'], r['share'], r['n']) for r in T if r['name'] in IY and r['n']>=200)
    vals=[x[0] for x in dd]
    print(f"\n-- 份額噪音帶 (N>=200, {len(vals)} 支): 最大升 {vals[-1]:+.4f} 最大降 {vals[0]:+.4f} 中位 {statistics.median(vals):+.4f} 標準差 {statistics.pstdev(vals):.4f}")
    print('  升:', [(zh(x[1])[:14], f"{x[0]:+.4f}") for x in dd[-5:][::-1]])
    print('  降:', [(zh(x[1])[:14], f"{x[0]:+.4f}") for x in dd[:5]])
    print('\n-- 最差 10 (N>=50) --')
    for r in sorted([x for x in T if x['n']>=50], key=lambda x:x['awr'])[:10]:
        print(f"  {zh(r['name'])[:24]:26} AWR {r['awr']:8.4f}% 份額 {r['share']:7.4f}% N {r['n']}")
    print()

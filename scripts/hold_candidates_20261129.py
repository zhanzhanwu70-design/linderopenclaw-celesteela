#!/usr/bin/env python3
"""找出「守住型」候選：門檻在 T-1 已達標、T 仍達標，且近3日趨勢同向。
回測基準：守住型+趨勢確認 續航率 88~99%（vs 跨越型 6~16%）。"""
import collections, datetime, json, statistics

def agg(day):
    j=json.load(open(f'memory/ptcgp_meta_{day}_std_comb.json',encoding='utf-8'))
    out=collections.defaultdict(lambda:{'share':0.0,'w':0,'n':0,'decks':0})
    for r in j['rows']:
        a=out[r['name']]
        for k in ('share','w','n','decks'): a[k]+=r[k]
    return {k:{'share':v['share'],'awr':(v['w']+12)/(v['n']+25)*100 if v['n'] else 0,
                'n':v['n'],'decks':v['decks']} for k,v in out.items()}

D=['20261126','20261127','20261128','20261129']
H={d:agg(d) for d in D}
DICT=json.load(open('ptcgp_deck_dictionary.json'))
DN=DICT['deck_names']; CN=DICT['card_names']
def zh(n): return DN.get(n) or CN.get(n) or n

TOTD={d:sum(v['decks'] for v in H[d].values()) for d in D}
K=1.2472
print('T0(11-29)=%d  T-1(11-28)=%d  ΔT=%d'%(TOTD['20261129'],TOTD['20261128'],TOTD['20261129']-TOTD['20261128']))
print()
print('=== 守住型候選掃描：門檻在 11-28 已達標，11-29 仍達標，近3日趨勢同向 ===')
rows=[]
for k,r in H['20261129'].items():
    if r['n']<300: continue
    prev=H['20261128'].get(k); p3=H['20261126'].get(k)
    if not prev or not p3: continue
    for metric,label in [('share','份額'),('awr','AWR')]:
        # 候選門檻：略低於當前值的 round number
        for direction in ['down','up']:
            v=r[metric]; vp=prev[metric]; v3=p3[metric]
            trend='down' if v<v3-0.05 else ('up' if v>v3+0.05 else 'flat')
            if trend!=direction: continue
            for off in [0.10,0.15,0.20,0.25,0.30,0.40,0.50]:
                if direction=='down':
                    thr=round(v-off,4)
                    if not (vp<thr and v<thr): continue
                else:
                    thr=round(v+off,4)
                    if not (vp>thr and v>thr): continue
                # 續航風險：反向吸收檢驗
                rows.append((label,direction,zh(k),k,thr,v,off,r['n'],r['decks']))
# 依牌組列出最貼近當前值的門檻
best={}
for row in rows:
    key=(row[0],row[2])
    if key not in best or row[7]<best[key][7]: best[key]=row
for (label,nm),row in sorted(best.items(), key=lambda x:(x[0][0],-x[1][5])):
    print('  %s %-6s %-18s 門檻 %9.4f%%  今日 %9.4f%%  距 %.2fpt  N=%d 副=%d'%(
        label,row[1],row[2],row[4],row[5],row[6],row[7],row[8]))

#!/usr/bin/env python3
"""守住型續航率 vs 邊際距（margin）與趨勢確認的聯合效果。
條件：門檻 X 已被 T-1 與 T 雙雙超越，且超越量 ≥ margin；檢查 T+2 是否仍超越。"""
import collections, datetime, json

def agg(day):
    j=json.load(open(f'memory/ptcgp_meta_{day}_std_comb.json',encoding='utf-8'))
    out=collections.defaultdict(lambda:{'share':0.0,'w':0,'n':0,'decks':0})
    for r in j['rows']:
        a=out[r['name']]
        for k in ('share','w','n','decks'): a[k]+=r[k]
    return {k:{'share':v['share'],'awr':(v['w']+12)/(v['n']+25)*100 if v['n'] else 0,
                'n':v['n'],'decks':v['decks']} for k,v in out.items()}

base=datetime.date(2026,11,29)
D=[(base-datetime.timedelta(days=i)).strftime('%Y%m%d') for i in range(20)][::-1]
H={d:agg(d) for d in D}
START='20261112'

def run(metric,mode,margin,need_trend):
    h=t=0
    for i in range(3,len(D)-2):
        c=D[i]; c1=D[i-1]; c3=D[i-3]; f=D[i+2]
        if c<START: continue
        for k in H[c]:
            if k not in H[f] or k not in H[c1] or k not in H[c3]: continue
            if H[c][k]['n']<300 or H[f][k]['n']<300: continue
            v3=H[c3][k][metric]
            if mode=='down':
                X=v3
                m1=H[c1][k][metric]-X; m2=H[c][k][metric]-X
                if not (m1<=-margin and m2<=-margin): continue
                sat=lambda d: H[d][k][metric]<X
            else:
                X=v3
                m1=H[c1][k][metric]-X; m2=H[c][k][metric]-X
                if not (m1>=margin and m2>=margin): continue
                sat=lambda d: H[d][k][metric]>X
            if need_trend:
                v0=H[D[i-3]][k][metric]; v1=H[c][k][metric]
                tr='down' if v1<v0-0.05 else ('up' if v1>v0+0.05 else 'flat')
                if tr!=mode: continue
            t+=1
            if sat(f): h+=1
    return h,t

print('=== 守住型續航率：邊際距 × 趨勢確認 ===')
for metric,label in [('share','份額'),('awr','AWR')]:
    for mode in ['down','up']:
        for margin in [0.0,0.05,0.10,0.20,0.30,0.50]:
            h,t=run(metric,mode,margin,False)
            h2,t2=run(metric,mode,margin,True)
            print('  %s %-4s 距≥%.2f  無趨勢 %3d/%3d=%5.1f%%  |  有趨勢 %3d/%3d=%5.1f%%'%(
                label,mode,margin,h,t,h/t*100 if t else 0,h2,t2,h2/t2*100 if t2 else 0))
    print()

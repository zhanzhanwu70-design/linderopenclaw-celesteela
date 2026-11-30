#!/usr/bin/env python3
"""條件化回測：以「近3日趨勢方向」為條件，檢驗份額型/AWR型門檻在 T→T+2 的命中率是否顯著高於無條件基線。"""
import collections, datetime, json, statistics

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
START='20261110'

def cond_share_trend(c,i,k,lookback=3):
    """近 lookback 日份額累積方向：down/up/flat"""
    s0=H[D[i-lookback]][k]['share']; s1=H[D[i]][k]['share']
    if s1 < s0 - 0.05: return 'down'
    if s1 > s0 + 0.05: return 'up'
    return 'flat'

def cond_awr_trend(c,i,k,lookback=3):
    a0=H[D[i-lookback]][k]['awr']; a1=H[D[i]][k]['awr']
    if a1 < a0 - 0.10: return 'down'
    if a1 > a0 + 0.10: return 'up'
    return 'flat'

def run(metric, dist, condfn, direction):
    h=t=0
    for i in range(3, len(D)-2):
        c=D[i]; f=D[i+2]
        if c<START: continue
        for k in H[c]:
            if k not in H[f] or H[c][k]['n']<300 or H[f][k]['n']<300: continue
            if condfn(c,i,k)!=direction: continue
            base_v=H[c][k][metric]
            thr=base_v + (dist if direction=='up' else -dist)
            t+=1
            if direction=='down' and H[f][k][metric]<thr: h+=1
            if direction=='up' and H[f][k][metric]>thr: h+=1
    return h,t

print('=== 份額型：條件 = 近3日份額趨勢同向 ===')
for dist in [0.10,0.15,0.20,0.25,0.30]:
    row=[]
    for d in ['down','up']:
        h,t=run('share',dist,cond_share_trend,d)
        row.append('%s %3d/%3d=%5.1f%%'%(d,h,t,h/t*100 if t else 0))
    # 對照：反方向
    h2,t2=run('share',dist,cond_share_trend,'down' if True else 'up')
    print('  距%.2fpt  %s'%(dist,'   |   '.join(row)))

print()
print('=== AWR型：條件 = 近3日 AWR 趨勢同向 ===')
for dist in [0.15,0.20,0.30,0.40,0.50]:
    row=[]
    for d in ['down','up']:
        h,t=run('awr',dist,cond_awr_trend,d)
        row.append('%s %3d/%3d=%5.1f%%'%(d,h,t,h/t*100 if t else 0))
    print('  距%.2fpt  %s'%(dist,'   |   '.join(row)))

print()
print('=== 份額型：條件 = 近3日份額趨勢同向 且 距≥0.15pt 且 r 檢驗通過（零吸收命中 & 最大吸收不命中）===')
K=1.2472
def decks_total(day): return sum(v['decks'] for v in H[day].values())
def conc(k,i):
    d=TOTD[D[i]]-TOTD[D[i-1]] if False else 0
    return None
TOTD={d:decks_total(d) for d in D}
def hist_conc(k):
    o=[]
    for i in range(1,len(D)):
        c,p=D[i],D[i-1]
        if k in H[c] and k in H[p] and TOTD[c]-TOTD[p]>0:
            o.append((H[c][k]['decks']-H[p][k]['decks'])/(TOTD[c]-TOTD[p])*100)
    return o
def dmax(k):
    o=[H[D[i]][k]['decks']-H[D[i-1]][k]['decks'] for i in range(1,len(D)) if k in H[D[i]] and k in H[D[i-1]]]
    return max(o) if o else 0
h=t=0; hz=t0=0
for i in range(3, len(D)-2):
    c=D[i]; f=D[i+2]
    if c<START: continue
    for k in H[c]:
        if k not in H[f] or H[c][k]['n']<300 or H[f][k]['n']<300: continue
        cond=cond_share_trend(c,i,k)
        if cond=='flat': continue
        dT=882
        med=statistics.median([x for x in hist_conc(k) if x>0]) if [x for x in hist_conc(k) if x>0] else 0
        dm=dmax(k)
        for dist in [0.15,0.20,0.25,0.30]:
            thr=H[c][k]['share'] + (dist if cond=='up' else -dist)
            TT=TOTD[c]+dT
            D1=thr/100/K*TT; dD=D1-H[c][k]['decks']
            cn=dD/dT*100; rr=cn/med if med else 0
            zero=K*H[c][k]['decks']/TT*100; mx=K*(H[c][k]['decks']+2*dm)/TT*100
            ok0=(cond=='down' and zero<thr) or (cond=='up' and zero>thr)
            okm=(cond=='down' and mx<thr) or (cond=='up' and mx>thr)
            if not ok0 or okm or rr>1.0: continue
            t+=1
            hit=(cond=='down' and H[f][k]['share']<thr) or (cond=='up' and H[f][k]['share']>thr)
            if hit: h+=1
print('  條件化+r檢驗通過: %d/%d = %.1f%%'%(h,t,h/t*100 if t else 0))

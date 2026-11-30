#!/usr/bin/env python3
"""回測關鍵機制：門檻在 T-1 已達標（「守住型」）時，T+2 的續航率 vs 未達標時。"""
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

def test(metric, dist, direction):
    """T-1 已達標（守住型續航）vs 未達標（跨越型）"""
    res={'hold_h':0,'hold_t':0,'cross_h':0,'cross_t':0}
    for i in range(2, len(D)-2):
        c=D[i]; c1=D[i-1]; f=D[i+2]
        if c<START: continue
        for k in H[c]:
            if k not in H[f] or k not in H[c1]: continue
            if H[c][k]['n']<300 or H[f][k]['n']<300: continue
            thr=H[c][k][metric] + (dist if direction=='up' else -dist)
            crossed_at_c1 = (direction=='down' and H[c1][k][metric]<thr) or (direction=='up' and H[c1][k][metric]>thr)
            crossed_at_c = (direction=='down' and H[c][k][metric]<thr) or (direction=='up' and H[c][k][metric]>thr)
            hit_f = (direction=='down' and H[f][k][metric]<thr) or (direction=='up' and H[f][k][metric]>thr)
            if crossed_at_c1 and crossed_at_c:
                res['hold_t']+=1; res['hold_h']+= 1 if hit_f else 0
            elif not crossed_at_c:
                res['cross_t']+=1; res['cross_h']+= 1 if hit_f else 0
    return res

print('=== 「守住型」（T-1 已達標）續航率 vs 「跨越型」（T 未達標）命中率 ===')
for metric,label in [('share','份額'),('awr','AWR')]:
    for dist in [0.10,0.15,0.20,0.30]:
        for d in ['down','up']:
            r=test(metric,dist,d)
            hh = r['hold_h']/r['hold_t']*100 if r['hold_t'] else 0
            ch = r['cross_h']/r['cross_t']*100 if r['cross_t'] else 0
            print('  %s型 距%.2f %-4s 守住型 %3d/%3d=%5.1f%%  |  跨越型 %3d/%3d=%5.1f%%'%(label,dist,d,r['hold_h'],r['hold_t'],hh,r['cross_h'],r['cross_t'],ch))
    print()

print('=== 份額型：T-1 已達標 且 近3日趨勢同向 且 距0.15~0.30pt 的續航率 ===')
for dist in [0.15,0.20,0.25,0.30]:
    for d in ['down','up']:
        h=t=0
        for i in range(3, len(D)-2):
            c=D[i]; c1=D[i-1]; f=D[i+2]
            if c<START: continue
            for k in H[c]:
                if k not in H[f] or k not in H[c1]: continue
                if H[c][k]['n']<300 or H[f][k]['n']<300: continue
                s0=H[D[i-3]][k]['share']; s1=H[c][k]['share']
                trend = 'down' if s1<s0-0.05 else ('up' if s1>s0+0.05 else 'flat')
                if trend!=d: continue
                thr=H[c][k]['share'] + (dist if d=='up' else -dist)
                if not ((d=='down' and H[c1][k]['share']<thr) or (d=='up' and H[c1][k]['share']>thr)): continue
                if not ((d=='down' and H[c][k]['share']<thr) or (d=='up' and H[c][k]['share']>thr)): continue
                t+=1
                if (d=='down' and H[f][k]['share']<thr) or (d=='up' and H[f][k]['share']>thr): h+=1
        print('  距%.2f %-4s %3d/%3d = %5.1f%%'%(dist,d,h,t,h/t*100 if t else 0))

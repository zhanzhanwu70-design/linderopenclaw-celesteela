#!/usr/bin/env python3
"""正確版回測：門檻用「固定絕對值 X」；在 T 日判定條件是否已滿足（守住 vs 尚未跨越），再看 T+2 是否仍成立。
X 錨定在 T-3 日的值，以產生「已滿足／未滿足」兩種自然樣本。"""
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
START='20261112'

def run(metric, mode):
    """mode: 'down' 表示條件為 值 < X；'up' 表示 值 > X"""
    out={'hold_h':0,'hold_t':0,'cross_h':0,'cross_t':0}
    for i in range(3, len(D)-2):
        c=D[i]; c1=D[i-1]; c3=D[i-3]; f=D[i+2]
        if c<START: continue
        for k in H[c]:
            if k not in H[f] or k not in H[c1] or k not in H[c3]: continue
            if H[c][k]['n']<300 or H[f][k]['n']<300: continue
            X=H[c3][k][metric]
            if mode=='down':
                sat = lambda d: H[d][k][metric] < X
            else:
                sat = lambda d: H[d][k][metric] > X
            if sat(c1):
                out['hold_t']+=1; out['hold_h'] += 1 if sat(f) else 0
            elif not sat(c):
                out['cross_t']+=1; out['cross_h'] += 1 if sat(f) else 0
    return out

print('=== 守住型（T-1 已滿足 → T+2 是否仍滿足）vs 跨越型（T 尚未滿足 → T+2 是否跨越）===')
for metric,label in [('share','份額'),('awr','AWR')]:
    for mode in ['down','up']:
        r=run(metric,mode)
        hh=r['hold_h']/r['hold_t']*100 if r['hold_t'] else 0
        ch=r['cross_h']/r['cross_t']*100 if r['cross_t'] else 0
        print('  %s型 %-4s  守住型 %3d/%3d = %5.1f%%   |  跨越型 %3d/%3d = %5.1f%%'%(
            label,mode,r['hold_h'],r['hold_t'],hh,r['cross_h'],r['cross_t'],ch))

print()
print('=== 守住型：加入「近3日趨勢同向」後續航率 ===')
for metric,label in [('share','份額'),('awr','AWR')]:
    for mode in ['down','up']:
        h=t=0
        for i in range(3, len(D)-2):
            c=D[i]; c1=D[i-1]; c3=D[i-3]; f=D[i+2]
            if c<START: continue
            for k in H[c]:
                if k not in H[f] or k not in H[c1] or k not in H[c3]: continue
                if H[c][k]['n']<300 or H[f][k]['n']<300: continue
                X=H[c3][k][metric]
                sat=(lambda d: H[d][k][metric]<X) if mode=='down' else (lambda d: H[d][k][metric]>X)
                if not sat(c1): continue
                v0=H[D[i-3]][k][metric]; v1=H[c][k][metric]
                trend='down' if v1<v0-0.05 else ('up' if v1>v0+0.05 else 'flat')
                if trend!=mode: continue
                t+=1
                if sat(f): h+=1
        print('  %s型 %-4s  %3d/%3d = %5.1f%%'%(label,mode,h,t,h/t*100 if t else 0))

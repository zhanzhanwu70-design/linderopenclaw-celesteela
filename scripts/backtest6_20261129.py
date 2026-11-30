#!/usr/bin/env python3
"""安慰劑檢驗：守住型續航率是否只是「任何門檻都會持續」的序列自相關假象？
(a) X = T-3 值（今日採用的口徑）
(b) X = T-3 值 ± 隨機擾動 0.05~0.30pt（安慰劑）
(c) 隨機門檻（環境中位數附近的任意值）
比較續航率 → 若三者相近，代表續航來自自相關而非選門檻技巧。"""
import collections, datetime, json, random

random.seed(20261129)

def agg(day):
    j=json.load(open(f'memory/ptcgp_meta_{day}_std_comb.json',encoding='utf-8'))
    out=collections.defaultdict(lambda:{'share':0.0,'w':0,'n':0,'decks':0})
    for r in j['rows']:
        a=out[r['name']]
        for k in ('share','w','n','decks'): a[k]+=r[k]
    return {k:{'share':v['share'],'awr':(v['w']+12)/(v['n']+25)*100 if v['n'] else 0,'n':v['n'],'decks':v['decks']}
            for k,v in out.items()}

base=datetime.date(2026,11,29)
D=[(base-datetime.timedelta(days=i)).strftime('%Y%m%d') for i in range(20)][::-1]
H={d:agg(d) for d in D}
START='20261112'

def run(metric, mode, jitter=None):
    h=t=0
    for i in range(3,len(D)-2):
        c=D[i]; c1=D[i-1]; c3=D[i-3]; f=D[i+2]
        if c<START: continue
        for k in H[c]:
            if k not in H[f] or k not in H[c1] or k not in H[c3]: continue
            if H[c][k]['n']<300 or H[f][k]['n']<300: continue
            X=H[c3][k][metric]
            if jitter is not None:
                X=X+random.choice([-1,1])*random.uniform(*jitter)
            if mode=='down':
                sat=lambda d: H[d][k][metric]<X
            else:
                sat=lambda d: H[d][k][metric]>X
            if sat(c1) and sat(c):
                t+=1
                if sat(f): h+=1
    return h,t

print('=== 守住型續航率：(a) X=T-3 值  vs  (b) 安慰劑（X 隨機擾動）vs (c) 只看 T-1/T 皆同側 ===')
for metric,label in [('share','份額'),('awr','AWR')]:
    for mode in ['down','up']:
        ha,ta=run(metric,mode)
        hp,tp=run(metric,mode,jitter=(0.05,0.30))
        print('  %s型 %-4s  (a) X=T-3: %3d/%3d=%5.1f%%   (b) 安慰劑: %3d/%3d=%5.1f%%' % (
            label,mode,ha,ta,ha/ta*100 if ta else 0, hp,tp,hp/tp*100 if tp else 0))

print()
print('=== 基準線：任意門檻（取 11-29 環境中位數）的續航率 ===')
med_share=sorted(v['share'] for v in H['20261129'].values())[len(H['20261129'])//2]
med_awr=sorted(v['awr'] for v in H['20261129'].values())[len(H['20261129'])//2]
print(f"  環境份額中位 {med_share:.4f}%  AWR 中位 {med_awr:.4f}%")
for metric,label,X0 in [('share','份額',med_share),('awr','AWR',med_awr)]:
    for mode in ['down','up']:
        h=t=0
        for i in range(3,len(D)-2):
            c=D[i]; c1=D[i-1]; c3=D[i-3]; f=D[i+2]
            if c<START: continue
            for k in H[c]:
                if k not in H[f] or k not in H[c1] or k not in H[c3]: continue
                if H[c][k]['n']<300 or H[f][k]['n']<300: continue
                X=H[c3][k][metric]
                # 固定基準：該牌組 T-3 值與環境中位的平均
                X=(X+X0)/2
                sat=(lambda d: H[d][k][metric]<X) if mode=='down' else (lambda d: H[d][k][metric]>X)
                if sat(c1) and sat(c):
                    t+=1
                    if sat(f): h+=1
        print(f"  {label}型 {mode}: {h}/{t} = {h/t*100 if t else 0:.1f}%")

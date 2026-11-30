#!/usr/bin/env python3
"""PRED_20261129 規則的精確回測（照抄今日採用的規則）＋分層。
規則：守住型 —— 門檻 X（2位小數自然值），條件 值<X (down) 或 值>X (up)；
必須在 T-1 與 T 雙雙成立（距離 >=0.05pt），且近3日趨勢同向；命中 = T+2 仍成立。
分層：依 T+1/T+2 期間的 ΔT（大增量日 vs 小增量日）與樣本量。"""
import collections, datetime, json, math, statistics

def agg(day):
    j=json.load(open(f'memory/ptcgp_meta_{day}_std_comb.json',encoding='utf-8'))
    out=collections.defaultdict(lambda:{'share':0.0,'w':0,'n':0,'decks':0})
    for r in j['rows']:
        a=out[r['name']]
        for k in ('share','w','n','decks'): a[k]+=r[k]
    return {k:{'share':v['share'],'awr':(v['w']+12)/(v['n']+25)*100 if v['n'] else 0,'n':v['n'],'decks':v['decks']}
            for k,v in out.items()}

base=datetime.date(2026,11,29)
D=[(base-datetime.timedelta(days=i)).strftime('%Y%m%d') for i in range(19)][::-1]
H={d:agg(d) for d in D}
TOTD={d:sum(v['decks'] for v in H[d].values()) for d in D}
START='20261113'
MIN_MARGIN=0.05

def gen(T, metric, direction, margin):
    """在 T 日產生所有守住型條件（門檻自然值）。"""
    out=[]
    v26,v28,v29 = H[D[D.index(T)-3]][k] if False else None,None,None
    for k in H[T]:
        if k not in H[D[D.index(T)-1]] or k not in H[D[D.index(T)-3]]: continue
        if H[T][k]['n']<300: continue
        v3=H[D[D.index(T)-3]][k][metric]; v1=H[D[D.index(T)-1]][k][metric]; v0=H[T][k][metric]
        tr='down' if v0<v3-0.05 else ('up' if v0>v3+0.05 else 'flat')
        if tr!=direction: continue
        if direction=='down':
            X=round(math.ceil(v0*100)/100+margin,2)
            if not (v1<X and v0<X): continue
            m=min(X-v1,X-v0)
        else:
            X=round(math.floor(v0*100)/100-margin,2)
            if not (v1>X and v0>X): continue
            m=min(v1-X,v0-X)
        if m<0.05: continue
        out.append((k,X))
    return out

def evaluate(metric, direction, margin):
    res=[]
    for i in range(3,len(D)-3):
        T=D[i]; T2=D[i+2]; T3=D[i+3]
        if T<START: continue
        if T2 not in H or T3 not in H: continue
        for k,X in gen(T, metric, direction, margin):
            if k not in H[T2] or k not in H[T3]: continue
            if H[T3][k]['n']<300: continue
            sat = (H[T3][k][metric]<X) if direction=='down' else (H[T3][k][metric]>X)
            dT = TOTD[T2]-TOTD[T]
            res.append((sat, dT, H[T][k]['n']))
    return res

print('=== 規則：守住型 + 近3日趨勢同向 + 門檻自然值 + 距離>=0.05 ===')
for metric,label in [('share','份額'),('awr','AWR')]:
    for direction in ('down','up'):
        for margin in (0.05, 0.10, 0.15, 0.20):
            res=evaluate(metric,direction,margin)
            if not res: continue
            h=sum(1 for s,_,_ in res if s); t=len(res)
            big=[r for r in res if r[1]>=500]; small=[r for r in res if r[1]<500]
            hb=sum(1 for s,_,_ in big if s); tb=len(big)
            hs=sum(1 for s,_,_ in small if s); ts=len(small)
            print(f"  {label}型 {direction:4} 距≥{margin:.2f}: 全體 {h}/{t}={h/t*100:5.1f}%  | ΔT>=500 {hb}/{tb}={hb/tb*100 if tb else 0:5.1f}%  | ΔT<500 {hs}/{ts}={hs/ts*100 if ts else 0:5.1f}%")
    print()

print('=== 對照：無趨勢確認（純守住型）===')
def evaluate2(metric, direction, margin):
    res=[]
    for i in range(3,len(D)-3):
        T=D[i]; T3=D[i+3]
        if T<START or T3 not in H: continue
        for k in H[T]:
            if k not in H[D[D.index(T)-1]] or k not in H[D[D.index(T)-3]]: continue
            if H[T][k]['n']<300 or H[T3][k]['n']<300: continue
            v3=H[D[D.index(T)-3]][k][metric]; v1=H[D[D.index(T)-1]][k][metric]; v0=H[T][k][metric]
            if direction=='down':
                X=round(math.ceil(v0*100)/100+margin,2)
                if not (v1<X and v0<X): continue
            else:
                X=round(math.floor(v0*100)/100-margin,2)
                if not (v1>X and v0>X): continue
            sat=(H[T3][k][metric]<X) if direction=='down' else (H[T3][k][metric]>X)
            res.append(sat)
    return res
for metric,label in [('share','份額'),('awr','AWR')]:
    for direction in ('down','up'):
        res=evaluate2(metric,direction,0.05)
        print(f"  {label}型 {direction:4}: {sum(res)}/{len(res)} = {sum(res)/len(res)*100:.1f}%")

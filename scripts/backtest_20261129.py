#!/usr/bin/env python3
"""門檻命中率回測：以 2026-11-10～11-27 的實際資料驗證「份額型／AWR型門檻」的歷史命中率。
口徑：於 T 日用 T 的資料設定門檻，檢查 T+2 的實測值是否跨越。
"""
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
NAMES=[k for k,v in H[D[-1]].items() if v['n']>=300]

print('=== 份額型門檻回測（T→T+2）===')
print('門檻距離   命中/總數   命中率    (門檻=今日值±距離，方向隨機取上/下)')
for dist in [0.05,0.10,0.15,0.20,0.25,0.30,0.40]:
    for direction in ['down','up']:
        h=t=0
        for i in range(len(D)-2):
            c=D[i]; f=D[i+2]
            if c<'20261110': continue
            for k in NAMES:
                if k not in H[c] or k not in H[f]: continue
                if H[c][k]['n']<300 or H[f][k]['n']<300: continue
                thr=H[c][k]['share'] + (dist if direction=='up' else -dist)
                t+=1
                if direction=='down' and H[f][k]['share']<thr: h+=1
                if direction=='up' and H[f][k]['share']>thr: h+=1
        print('  %.2fpt %-4s  %3d/%3d  %5.1f%%'%(dist,direction,h,t,h/t*100 if t else 0))

print()
print('=== AWR型門檻回測（T→T+2）===')
for dist in [0.15,0.20,0.30,0.40,0.50,0.70]:
    for direction in ['down','up']:
        h=t=0
        for i in range(len(D)-2):
            c=D[i]; f=D[i+2]
            if c<'20261110': continue
            for k in NAMES:
                if k not in H[c] or k not in H[f]: continue
                if H[c][k]['n']<300 or H[f][k]['n']<300: continue
                thr=H[c][k]['awr'] + (dist if direction=='up' else -dist)
                t+=1
                if direction=='down' and H[f][k]['awr']<thr: h+=1
                if direction=='up' and H[f][k]['awr']>thr: h+=1
        print('  %.2fpt %-4s  %3d/%3d  %5.1f%%'%(dist,direction,h,t,h/t*100 if t else 0))

print()
print('=== 動能延續性（T+2 的 AWR 方向 vs T 的方向）===')
for k in ['Hydreigon','Hoopa ex','Mega Altaria ex','Magnezone','Suicune ex','Mega Greninja ex','Umbreon','Mega Lucario ex','Giratina ex','Chien Pao ex','Mega Mewtwo X ex','Entei ex','Dedenne ex','Mega Manectric ex','Mega Sceptile ex','Vespiquen ex']:
    seq=[]
    for i in range(len(D)-2):
        c,p,f=D[i],D[i-1],D[i+2]
        if c<'20261110' or k not in H[c] or k not in H[p] or k not in H[f]: continue
        d1=H[c][k]['awr']-H[p][k]['awr']; d2=H[f][k]['awr']-H[c][k]['awr']
        seq.append((d1,d2))
    if len(seq)<4: continue
    cont=sum(1 for a,b in seq if a*b>0)
    print('  %-20s n=%d 同向延續 %d/%d = %.0f%%'%(k,len(seq),cont,len(seq),cont/len(seq)*100))

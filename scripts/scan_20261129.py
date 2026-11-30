#!/usr/bin/env python3
"""2026-11-29 候選門檻全面掃描：份額型（三把尺＋r）與 AWR 型（z 可行性）。"""
import collections, datetime, json, math, statistics, sys

TODAY='20261129'
def agg(day):
    j=json.load(open(f'memory/ptcgp_meta_{day}_std_comb.json',encoding='utf-8'))
    out=collections.defaultdict(lambda:{'share':0.0,'w':0,'l':0,'d':0,'n':0,'decks':0})
    for r in j['rows']:
        a=out[r['name']]
        for k in ('share','w','l','d','n','decks'): a[k]+=r[k]
    res={}
    for k,v in out.items():
        res[k]={'name':k,'share':v['share'],'awr':(v['w']+12)/(v['n']+25)*100 if v['n'] else 0,
                'raw':(v['w']/v['n']*100 if v['n'] else 0),'n':v['n'],'decks':v['decks'],'w':v['w']}
    return res
D=[(datetime.date(2026,11,29)-datetime.timedelta(days=i)).strftime('%Y%m%d') for i in range(19)][::-1]
H={d:agg(d) for d in D}
TOTD={d:sum(r['decks'] for r in H[d].values()) for d in D}
HD={d:json.load(open(f'memory/ptcgp_meta_{d}_std_comb.json',encoding='utf-8'))['header'] for d in D}
ENVN={d:sum(r['n'] for r in H[d].values()) for d in D}
T0=TOTD[TODAY]; prev=D[D.index(TODAY)-1]
K=statistics.median([r['share']/(r['decks']/T0*100) for r in H[TODAY].values() if r['n']>=200 and r['decks']>0])
pm=H[prev]
deltas=[(r['share']-pm[r['name']]['share']) for r in H[TODAY].values() if r['name'] in pm and r['n']>=200]
SIG=statistics.pstdev(deltas)
print(f"K={K:.4f} σ={SIG:.4f} 2σ={2*SIG:.4f} T0={T0} ENV_N={ENVN[TODAY]}")
def conc(name):
    o=[]
    for i in range(1,len(D)):
        c,p=D[i],D[i-1]
        if name in H[c] and name in H[p] and TOTD[c]-TOTD[p]>0:
            o.append((H[c][name]['decks']-H[p][name]['decks'])/(TOTD[c]-TOTD[p])*100)
    return o
def dmax(name):
    o=[H[D[i]][name]['decks']-H[D[i-1]][name]['decks'] for i in range(1,len(D)) if name in H[D[i]] and name in H[D[i-1]]]
    return max(o) if o else 0
# 檢查日增量：11-29(六?) → 11-30 → 12-01
# 11-29 是星期日。路徑 Sun→Mon→Tue
SH_HZ={'保守':604,'中央':882,'積極':1159}
MT_HZ={'保守':972,'中央':1948,'積極':2436}

print('\n########## 份額型候選（門檻距離必須 ≥ 三把尺有效距離，且 r ≤ 1.0） ##########')
rows=[]
for name,r in H[TODAY].items():
    if r['n']<200: continue
    cs=conc(name); pos=[x for x in cs if x>0]
    med=statistics.median(pos) if pos else 0; dm=dmax(name)
    sh=[H[d][name]['share'] for d in D if name in H[d]][-8:]
    mv=[abs(sh[i]-sh[i-1]) for i in range(1,len(sh))][-5:]
    eff=max(0.15,2*SIG,(max(mv) if mv else 0)/2)
    for direction in ('down','up'):
        if direction=='down':
            thr=round(r['share']-0.001*math.ceil(0.16/0.001),4)
            cands=[round(r['share']-x,4) for x in (0.16,0.18,0.20,0.25,0.30,0.35,0.40,0.50)]
        else:
            cands=[round(r['share']+x,4) for x in (0.16,0.18,0.20,0.25,0.30,0.35,0.40,0.50)]
        for thr in cands:
            dist=abs(thr-r['share'])
            if dist<eff: continue
            TT=T0+SH_HZ['中央']; D1=thr/100/K*TT; dD=D1-r['decks']
            cn=dD/SH_HZ['中央']*100; rr=cn/med if med else 0
            zero=K*r['decks']/TT*100; mx=K*(r['decks']+2*dm)/TT*100
            hit0 = (thr<r['share'] and zero<thr) or (thr>r['share'] and zero>thr)
            hitmx = (thr<r['share'] and mx<thr) or (thr>r['share'] and mx>thr)
            if not hit0 or hitmx: continue
            if rr>1.0: continue
            rows.append((rr,name,direction,thr,dist,eff,rr,med,dm,cn,zero,mx,r['n'],r['awr']))
rows.sort()
for rr,name,d,thr,dist,eff,r2,med,dm,cn,zero,mx,n,awr in rows:  
    if d!='up': continue
    print(f" r={r2:.2f} {name[:26]:28} {d:4} 門檻 {thr:7.4f}% 距 {dist:.4f} 有效 {eff:.4f} 需吸收 {cn:5.2f}% (中位 {med:.2f}%) 零吸收 {zero:.4f} 最大吸收 {mx:.4f} N={n} AWR {awr:.4f}")

print('\n########## AWR 型候選（距離 ≥0.4pt 且 檢查日 z ≤ 1.6） ##########')
rows2=[]
for name,r in H[TODAY].items():
    if r['n']<100: continue
    aw=[H[d][name]['awr'] for d in D if name in H[d]][-5:]
    ratio=r['n']/ENVN[TODAY]
    for direction in ('down','up'):
        for off in (0.40,0.50,0.60,0.80,1.00,1.30):
            thr=r['awr']-off if direction=='down' else r['awr']+off
            best=None
            for lab,dm in MT_HZ.items():
                newrec=2*dm*ratio
                if newrec<8: continue
                N1=r['n']+newrec
                needw=thr/100*(N1+25)-12
                needwins=needw-r['w']
                if needwins<0: needwins=0
                req=needwins/newrec*100
                sig=math.sqrt(0.25/newrec)*100
                z=abs(r['raw']-req)/sig
                if best is None or z<best[0]: best=(z,lab,newrec,req,sig)
            if best is None: continue
            if best[0]<=1.6:
                rows2.append((best[0],name,direction,round(thr,4),r['awr'],r['n'],best))
rows2.sort()
for z,name,d,thr,awr,n,b in rows2[:30]:
    print(f" z={z:.2f} {name[:26]:28} {d:4} 門檻 {thr:7.4f}% 今日 {awr:.4f}% N={n}  [{b[1]}] 新記錄 {b[2]:.0f} 需勝率 {b[3]:.1f}% σ={b[4]:.1f}%")

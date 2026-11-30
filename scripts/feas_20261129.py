#!/usr/bin/env python3
"""2026-11-29 門檻可行性：正確處理「新對局→新記錄」對應（每場對局 2 筆記錄）。"""
import collections, datetime, json, statistics, os

TODAY='20261129'
def agg(day):
    j=json.load(open(f'memory/ptcgp_meta_{day}_std_comb.json',encoding='utf-8'))
    out=collections.defaultdict(lambda:{'share':0.0,'w':0,'l':0,'d':0,'n':0,'decks':0})
    for r in j['rows']:
        a=out[r['name']]
        for k in ('share','w','l','d','n','decks'): a[k]+=r[k]
    res={}
    for k,v in out.items():
        res[k]={'name':k,'share':v['share'],'awr':(v['w']+12)/(v['n']+25)*100,'raw':(v['w']/v['n']*100 if v['n'] else 0.0),
                'n':v['n'],'decks':v['decks'],'w':v['w'],'l':v['l'],'d':v['d']}
    return res
D=[(datetime.date(2026,11,29)-datetime.timedelta(days=i)).strftime('%Y%m%d') for i in range(19)][::-1]
H={d:agg(d) for d in D}
TOTD={d:sum(r['decks'] for r in H[d].values()) for d in D}
MATCH={}
for d in D:
    MATCH[d]=json.load(open(f'memory/ptcgp_meta_{d}_std_comb.json',encoding='utf-8'))['header']['matches']
ENVN={d:sum(r['n'] for r in H[d].values()) for d in D}
T0=TOTD[TODAY]; prev=D[D.index(TODAY)-1]
print(f"T0={T0} 昨={TOTD[prev]} ΔT={T0-TOTD[prev]:+d}")
print(f"對局 {MATCH[TODAY]} (昨 {MATCH[prev]}) Δ{MATCH[TODAY]-MATCH[prev]:+d}")
print(f"ENV_N={ENVN[TODAY]}  ENV_AWR={(sum(r['w'] for r in H[TODAY].values())+12)/(ENVN[TODAY]+25)*100:.4f}%")
ks=[r['share']/(r['decks']/T0*100) for r in H[TODAY].values() if r['n']>=200 and r['decks']>0]
K=statistics.median(ks); print(f"K={K:.4f} ({len(ks)} 支)")
pm=H[prev]
deltas=[(r['share']-pm[r['name']]['share']) for r in H[TODAY].values() if r['name'] in pm and r['n']>=200]
SIG=statistics.pstdev(deltas)
print(f"噪音帶 max {max(deltas):+.4f} min {min(deltas):+.4f} med {statistics.median(deltas):+.4f} σ={SIG:.4f} 2σ={2*SIG:.4f}")
# 歷史吸收
def conc(name):
    out=[]
    for i in range(1,len(D)):
        c,p=D[i],D[i-1]
        if name in H[c] and name in H[p]:
            dT=TOTD[c]-TOTD[p]
            if dT>0: out.append((H[c][name]['decks']-H[p][name]['decks'])/dT*100)
    return out
def dmax(name):
    out=[]
    for i in range(1,len(D)):
        c,p=D[i],D[i-1]
        if name in H[c] and name in H[p]: out.append(H[c][name]['decks']-H[p][name]['decks'])
    return max(out) if out else 0

def share_model(name,thr,horizon):
    r=H[TODAY][name]; cs=conc(name); pos=[x for x in cs if x>0]
    med=statistics.median(pos) if pos else 0; dm=dmax(name)
    sh=[H[d][name]['share'] for d in D[-8:] if name in H[d]]
    mv=[abs(sh[i]-sh[i-1]) for i in range(1,len(sh))][-5:]
    need=max(0.15,2*SIG,(max(mv) if mv else 0)/2)
    dist=abs(thr-r['share'])
    print(f"\n== {name} 份額門檻 {thr}%  今日 {r['share']:.4f}%  距離 {dist:.4f}pt  有效距離 {need:.4f}  {'✅' if dist>=need else '❌'}")
    print(f"   近8日份額 {' → '.join(f'{x:.4f}' for x in sh)}")
    print(f"   歷史正吸收濃度中位 {med:.2f}%  單日最大吸收 +{dm} 副")
    for lab,dt in horizon.items():
        TT=T0+dt; D1=thr/100/K*TT; dD=D1-r['decks']
        cn=dD/dt*100 if dt else 0
        zero=K*r['decks']/TT*100; mx=K*(r['decks']+2*dm)/TT*100
        print(f"   [{lab}] ΔT={dt:+d} T1={TT} 需吸收 {dD:+.1f} 副 濃度 {cn:5.2f}% r={cn/med if med else 0:.2f} | 零吸收 {zero:.4f}% | 最大吸收(+{dm}×2) {mx:.4f}%")

def awr_model(name,thr,horizon):
    r=H[TODAY][name]
    aw=[H[d][name]['awr'] for d in D[-5:] if name in H[d]]
    band=(max(aw)-min(aw))/2
    dist=abs(thr-r['awr'])
    print(f"\n== {name} AWR 門檻 {thr}%  今日 {r['awr']:.4f}%（raw {r['raw']:.2f}%）N={r['n']}  距離 {dist:.4f}pt  近5日帶 {min(aw):.4f}~{max(aw):.4f} 半寬 {band:.4f}  {'✅' if dist>=0.4 else '❌(<0.4pt)'}")
    ratio=r['n']/ENVN[TODAY]
    for lab,dm in horizon.items():
        newrec=2*dm*ratio
        N1=r['n']+newrec
        # 需要新記錄的勝場下限
        needw=(thr/100*(N1+25)-12)
        maxnew=r['w']+(needw-r['w'])  # 累計勝場需達 needw
        newwin_needed=maxnew-r['w']
        if newwin_needed<0: newwin_needed=0
        req_wr=newwin_needed/newrec*100 if newrec>0 else 0
        sig=math.sqrt(0.5*0.5/newrec)*100 if newrec>0 else 0
        z=(r['raw']-req_wr)/sig if sig else 0
        print(f"   [{lab}] Δ對局 {dm:+d} → 新記錄 {newrec:.0f}（累計 N1={N1:.0f}）需新記錄勝率 {req_wr:.1f}%（今日 raw {r['raw']:.2f}%）σ={sig:.1f}% → 需 {z:.1f}σ 劣於基準")
import math, sys
if __name__=='__main__':
    HZ_SH={'保守':604,'中央':882,'積極':1159}
    HZ_MT={'保守':972,'中央':1948,'積極':2436}
    for a in sys.argv[1:]:
        k,n,t=a.split('|')
        if k=='share': share_model(n,float(t),HZ_SH)
        else: awr_model(n,float(t),HZ_MT)

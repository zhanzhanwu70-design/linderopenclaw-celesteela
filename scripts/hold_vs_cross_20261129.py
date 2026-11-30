#!/usr/bin/env python3
"""把框架自身歷來預測逐條分類為「守住型」（門檻在 T-1 已達標）或「跨越型」（尚未達標），再與實際結果對照。
這是本輪最重要的驗證：用框架自己的 60+ 筆預測檢驗「守住型優勢」是否真實存在。"""
import collections, datetime, json, re, statistics

def agg(day):
    try:
        j=json.load(open(f'memory/ptcgp_meta_{day}_std_comb.json',encoding='utf-8'))
    except FileNotFoundError:
        return None
    out=collections.defaultdict(lambda:{'share':0.0,'w':0,'n':0,'decks':0})
    for r in j['rows']:
        a=out[r['name']]
        for k in ('share','w','n'): 
            if k in r: a[k]+=r[k]
        if 'decks' in r: a['decks']+=r['decks']
    return {k:{'share':v['share'],'awr':(v['w']+12)/(v['n']+25)*100 if v['n'] else 0,
                'n':v['n'],'decks':v['decks']} for k,v in out.items()}

PRED=json.load(open('memory/meta_predictions/predictions.json',encoding='utf-8'))
# 門檻解析： "<deck> 合併份額 >=8.60%" / "<deck> 合併 AWR <53.00%"
PAT=re.compile(r'(.+?)\s*合併\s*(份額|AWR)\s*(>=|<=|<|>)\s*([\d.]+)%')
ZH2EN={}
DICT=json.load(open('ptcgp_deck_dictionary.json',encoding='utf-8'))
for en,zh in DICT['deck_names'].items(): ZH2EN.setdefault(zh,en)
for en,zh in DICT['card_names'].items(): ZH2EN.setdefault(zh,en)

rows=[]
for p in PRED:
    pid=p.get('id'); dstr=p.get('date'); chk=p.get('check_date')
    if not pid or not dstr or not chk: continue
    T=dstr.replace('-',''); C=chk.replace('-','')
    HT=agg(T); HC=agg(C)
    if not HT or not HC: continue
    for s in p.get('predictions',[]):
        nm=(s.get('name') or '').strip()
        m=PAT.search(nm)
        if not m: continue
        zhdeck,metric,op,thr=m.group(1).strip(),m.group(2),m.group(3),float(m.group(4))
        en=ZH2EN.get(zhdeck)
        if en is None or en not in HT or en not in HC: continue
        if HT[en]['n']<300 or HC[en]['n']<300: continue
        # 判定 T-1 是否已達標（守住型）
        try: HT1=agg((datetime.date(int(T[:4]),int(T[4:6]),int(T[6:8]))-datetime.timedelta(days=1)).strftime('%Y%m%d'))
        except Exception: HT1=None
        def met(row):
            v=row[metric]
            return v>=thr if op in ('>=','>') else v<=thr
        crossed_T=met(HT[en])
        crossed_C=met(HC[en])
        crossed_T1 = met(HT1[en]) if (HT1 and en in HT1) else None
        if crossed_T1 is None: continue
        kind='守住型' if crossed_T1 else '跨越型'
        rows.append(dict(pid=pid,date=dstr,chk=chk,deck=zhdeck,metric=metric,op=op,thr=thr,
                         kind=kind,hit=crossed_C, T=HT[en][metric], C=HC[en][metric], n=HT[en]['n']))
print('框架歷來預測（可解析門檻、具 T-1 與檢查日資料、N≥300）共 %d 條'%len(rows))
c=collections.Counter((r['kind'], 'HIT' if r['hit'] else 'MISS') for r in rows)
for kind in ['守住型','跨越型']:
    h=c[(kind,'HIT')]; m=c[(kind,'MISS')]
    print('  %s  命中 %2d / 未命中 %2d  命中率 %5.1f%%'%(kind,h,m,h/(h+m)*100 if h+m else 0))
print()
print('逐條明細：')
for r in rows:
    print('  %-16s %s→%s  %-16s %-4s %-3s %7.2f%%  %-6s T=%8.4f C=%8.4f  %s'%(
        r['pid'],r['date'][5:],r['chk'][5:],r['deck'][:16],r['metric'],r['op'],r['thr'],
        r['kind'],r['T'],r['C'],'HIT' if r['hit'] else 'MISS'))

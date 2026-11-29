#!/usr/bin/env python3
"""泛用模型：門檻可行性（份額型／AWR 型）＋歷史吸收濃度＋檢查日增量預估。
用法： python3 scripts/model_generic.py <今日YYYYMMDD> [條件行...]
條件行格式： kind|name|threshold   （kind = share 或 awr）
"""
import collections
import datetime
import json
import os
import statistics
import sys

TODAY = sys.argv[1] if len(sys.argv) > 1 else '20261128'

DAYS = []
d0 = datetime.date(int(TODAY[:4]), int(TODAY[4:6]), int(TODAY[6:8]))
for i in range(19):
    DAYS.append((d0 - datetime.timedelta(days=i)).strftime('%Y%m%d'))
DAYS.reverse()

SUF = {}
for d in DAYS:
    for s in ['', '_re2', '_re']:
        p = f'memory/ptcgp_meta_{d}_std_comb{s}.json'
        if os.path.exists(p):
            SUF[d] = s
            break


def agg(day):
    j = json.load(open(f'memory/ptcgp_meta_{day}_std_comb{SUF[day]}.json', encoding='utf-8'))
    out = collections.defaultdict(lambda: {'share': 0.0, 'decks': 0, 'n': 0, 'w': 0})
    for r in j['rows']:
        a = out[r['name']]
        for k in ('share', 'decks', 'n', 'w'):
            a[k] += r[k]
    res = []
    for k, v in out.items():
        v = dict(v)
        v['name'] = k
        v['awr'] = (v['w'] + 12) / (v['n'] + 25) * 100 if v['n'] else 0
        v['raw'] = v['w'] / v['n'] * 100 if v['n'] else 0
        res.append(v)
    return j['header'], res


HIST = {}
HEAD = {}
TOTD = {}
MATCH = {}
for d in DAYS:
    HEAD[d], rows = agg(d)
    HIST[d] = {r['name']: r for r in rows}
    TOTD[d] = sum(r['decks'] for r in rows)
    MATCH[d] = HEAD[d]['matches']

T0 = TOTD[TODAY]
prev = DAYS[DAYS.index(TODAY) - 1]
print(f"今日({TODAY}) 總副牌 T0={T0}  昨日({prev})={TOTD[prev]}  ΔT={T0-TOTD[prev]:+d}")
print(f"對局 {MATCH[TODAY]} (昨 {MATCH[prev]})  Δ{MATCH[TODAY]-MATCH[prev]:+d} ({(MATCH[TODAY]/MATCH[prev]-1)*100:+.2f}%)")
ENV_N = sum(r['n'] for r in HIST[TODAY].values())
ENV_W = sum(r['w'] for r in HIST[TODAY].values())
print(f"環境 N={ENV_N} AWR {(ENV_W+12)/(ENV_N+25)*100:.4f}%")

ks = [r['share'] / (r['decks'] / T0 * 100) for r in HIST[TODAY].values()
      if r['n'] >= 200 and r['decks'] > 0]
K = statistics.median(ks)
print(f"K={K:.4f}（{len(ks)} 支可比）")

# 份額噪音帶（今日 vs 昨日，N>=200）
prevmap = HIST[prev]
deltas = [(r['share'] - prevmap[r['name']]['share'], r['name'])
          for r in HIST[TODAY].values() if r['name'] in prevmap and r['n'] >= 200]
vals = [x[0] for x in deltas]
SIG = statistics.pstdev(vals)
print(f"份額噪音帶：可比 {len(vals)} 支  最大升 {max(vals):+.4f}  最大降 {min(vals):+.4f}  中位 {statistics.median(vals):+.4f}  標準差 {SIG:.4f}pt  2σ={2*SIG:.4f}pt")


def wd_pairs(a, b):
    out = []
    for i in range(1, len(DAYS)):
        p, c = DAYS[i - 1], DAYS[i]
        dt = datetime.date(int(c[:4]), int(c[4:6]), int(c[6:8]))
        pdt = datetime.date.fromordinal(dt.toordinal() - 1)
        if dt.weekday() == b and pdt.weekday() == a:
            out.append((c, MATCH[c] - MATCH[p], TOTD[c] - TOTD[p]))
    return out


WD = {0: 'Mon', 1: 'Tue', 2: 'Wed', 3: 'Thu', 4: 'Fri', 5: 'Sat', 6: 'Sun'}
pairs = {}
for a in range(7):
    for b in range(7):
        r = wd_pairs(a, b)
        if r:
            pairs[(a, b)] = r

print('\n### 星期轉移中位數（對局／副牌）')
for (a, b), r in sorted(pairs.items()):
    if len(r) >= 2:
        print(f"  {WD[a]}→{WD[b]}: n={len(r)} 對局中位 {statistics.median([x[1] for x in r]):+.0f} "
              f"副牌中位 {statistics.median([x[2] for x in r]):+.0f}  範圍 對局 {min(x[1] for x in r):+d}~{max(x[1] for x in r):+d} "
              f"副牌 {min(x[2] for x in r):+d}~{max(x[2] for x in r):+d}")


def series(name, upto=None):
    days = DAYS[:DAYS.index(upto) + 1] if upto else DAYS
    sh, conc = [], []
    for i in range(1, len(days)):
        p, c = days[i - 1], days[i]
        rb, ra = HIST[c].get(name), HIST[p].get(name)
        if not rb or not ra:
            continue
        dT = TOTD[c] - TOTD[p]
        sh.append((c, rb['share'], rb['awr'], rb['n'], rb['decks']))
        if dT > 0:
            conc.append((c, (rb['decks'] - ra['decks']) / dT * 100, rb['decks'] - ra['decks']))
    return sh, conc


def model(name, thr, kind='share', base_day=None, known_delta=0, horizon='auto'):
    """base_day: 設定門檻那天的資料日；known_delta: 已知（今日實測）的副牌增量；
    horizon: 檢查日的推估增量情境 dict {label: decks}"""
    base = base_day or TODAY
    r = HIST[base].get(name)
    if not r:
        print(f'!! {name} 不存在於 {base}')
        return
    sh, conc = series(name, upto=base)
    pos = [x[1] for x in conc if x[1] > 0]
    med = statistics.median(pos) if pos else 0
    dmax = max((x[2] for x in conc), default=0)
    print(f"\n== {name}  [{base}]  份額 {r['share']:.4f}%／AWR {r['awr']:.4f}%／副 {r['decks']}／N {r['n']}")
    print(f"   歷史單日最大吸收 {dmax:+d} 副  歷史正吸收濃度中位 {med:.2f}%")
    print("   近 8 日份額: " + ' → '.join(f"{x[1]:.4f}" for x in sh[-8:]))
    print("   近 8 日 AWR:  " + ' → '.join(f"{x[2]:.4f}" for x in sh[-8:]))
    print("   近 8 日吸收濃度(%): " + ' → '.join(f"{x[1]:.2f}" for x in conc[-8:]))
    # 近 5 日單日最大份額變動
    mv = [abs(sh[i][1] - sh[i - 1][1]) for i in range(1, len(sh))][-5:]
    mvmax = max(mv) if mv else 0
    if kind == 'share':
        dist = abs(thr - r['share'])
        need = max(0.15, 2 * SIG, mvmax / 2)
        print(f"   門檻 {thr:.4f}%  距離 {dist:.4f}pt   三把尺：0.15pt／2σ={2*SIG:.4f}／近5日最大變動一半={mvmax/2:.4f} → 有效距離 {need:.4f}pt  {'✅通過' if dist >= need else '❌不足'}")
        for lab, dt_ in horizon.items():
            TT = T0 + dt_
            D1 = thr / 100 / K * TT
            dD = D1 - r['decks']
            cn_ = dD / dt_ * 100 if dt_ else 0
            zero = K * r['decks'] / TT * 100
            mx = K * (r['decks'] + 2 * dmax) / TT * 100
            print(f"   [{lab}] ΔT={dt_:+.0f} T1={TT:.0f} 需吸收 {dD:+.1f} 副  濃度 {cn_:5.2f}%  r={cn_/med if med else 0:.2f}"
                  f" | 零吸收 {zero:.4f}% | 最大吸收(+{dmax}×2) {mx:.4f}%")
    else:
        dist = abs(thr - r['awr'])
        band = [x[2] for x in sh[-5:]]
        print(f"   AWR 門檻 {thr:.4f}%  距離 {dist:.4f}pt   近5日 AWR 帶 {min(band):.4f}~{max(band):.4f}%  半寬 {(max(band)-min(band))/2:.4f}pt")
        for lab, dm_ in horizon.items():
            N1 = r['n'] + dm_ * (r['n'] / ENV_N)
            needW = thr / 100 * (N1 + 25) - 12
            print(f"   [{lab}] Δ對局 {dm_:+.0f} N1≈{N1:.0f}  需原始勝率 {needW/N1*100:.2f}%（今日 {r['raw']:.2f}%，需 {needW/N1*100-r['raw']:+.2f}pt）")


if __name__ == '__main__':
    HORIZON = json.loads(os.environ.get('HORIZON', '{}'))
    HORIZON = {k: v for k, v in HORIZON.items()}
    for line in sys.argv[2:]:
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        kind, name, thr = line.split('|')
        model(name.strip(), float(thr), kind.strip(), base_day=os.environ.get('BASE_DAY') or TODAY,
              horizon=HORIZON)

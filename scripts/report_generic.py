#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""通用每日 Meta 報告生成器（deterministic，零模型依賴）。

用法:
    python3 scripts/report_generic.py YYYYMMDD
    python3 scripts/report_generic.py YYYYMMDD --force   # 跳過新鮮度守門（僅供補產歷史日）

流程（全部本機、無模型）:
    1. 新鮮度守門：memory/ptcgp_meta_<D>_std.json 與前一日 md5 相同 → 直接中止，不寫任何 artifact。
       （Limitless 未翻版時會命中此守門，杜絕用前日資料冒充當日報告。）
    2. 以 scripts/analysis_generic.py 取得當日分析區塊（唯一數字來源）。
    3. 產生八節報告 memory/ptcgp_meta_discord_<D>.md。
    4. 驗證 check_date == D 的既有預測（門檻解析 + 指標比對），寫入 reflections.md 與 predictions.json。
    5. 以 deterministic 守住型規則產生新預測 PRED_<D>（檢查日 D+2），寫入 predictions.json / reflections.md。
    6. 追加 memory/YYYY-MM-DD.md 每日筆記。

不做的事：不發 Discord、不碰 cron 排程。
"""
import collections
import datetime
import importlib.util
import io
import contextlib
import json
import math
import os
import re
import shutil
import statistics
import sys

W = os.environ.get('PTCGP_WS', '/home/amr/.openclaw/workspace-celesteela')
os.chdir(W)
MARK = '<!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->'

if len(sys.argv) < 2 or not re.fullmatch(r'\d{8}', sys.argv[1]):
    raise SystemExit('usage: report_generic.py YYYYMMDD [--force]')
D = sys.argv[1]
FORCE = '--force' in sys.argv[2:]
assert re.fullmatch(r'\d{8}', D)
NOW = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')


def ymd(d):
    return '%s-%s-%s' % (d[:4], d[4:6], d[6:])


def md(d):
    return '%s-%s' % (d[4:6], d[6:])


def prevday(d):
    dt = datetime.date(int(d[:4]), int(d[4:6]), int(d[6:])) - datetime.timedelta(days=1)
    return dt.strftime('%Y%m%d')


def nextday(d):
    dt = datetime.date(int(d[:4]), int(d[4:6]), int(d[6:])) + datetime.timedelta(days=1)
    return dt.strftime('%Y%m%d')


# ---------------------------------------------------------------- 1. 新鮮度守門
def md5(path):
    import hashlib
    with open(path, 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()


STD = 'memory/ptcgp_meta_%s_std.json' % D
COMB = 'memory/ptcgp_meta_%s_std_comb.json' % D
if not (os.path.exists(STD) and os.path.exists(COMB)):
    raise SystemExit('ABORT: 缺少 %s / %s，先跑 scripts/meta_fetch_parse.py %s' % (STD, COMB, D))

PD = prevday(D)
FRESH_BLOCK = None
if os.path.exists('memory/ptcgp_meta_%s_std.json' % PD):
    if md5(STD) == md5('memory/ptcgp_meta_%s_std.json' % PD):
        FRESH_BLOCK = ('Limitless 尚未翻版：%s 與 %s 的解析結果 md5 完全相同（%s）。'
                       '依規則不得以與前日相同的快照冒充當日報告。'
                       % (D, PD, md5(STD)))
if FRESH_BLOCK and not FORCE:
    print('ABORT: ' + FRESH_BLOCK)
    print('（確認要補產可用 --force，但僅限歷史日；當日請等翻版後重跑。）')
    sys.exit(2)
if FRESH_BLOCK:
    print('WARN: --force 覆蓋新鮮度守門：' + FRESH_BLOCK)

# ---------------------------------------------------------------- 2. 分析區塊
sys.argv = ['analysis_generic.py', D]
spec = importlib.util.spec_from_file_location('an_generic', 'scripts/analysis_generic.py')
an = importlib.util.module_from_spec(spec)
_buf = io.StringIO()
with contextlib.redirect_stdout(_buf):
    spec.loader.exec_module(an)
TXT = _buf.getvalue()

T, H, IT, TB = an.T, an.H, an.IT, an.TB
TOTN, TOTD, zh = an.TOTN, an.TOTD, an.zh
DAYS = an.DAYS                      # [D-4 .. D]
D1, D2 = an.DAY1, an.DAY2           # 前一日 / 前二日
MD0, MD1, MD2 = an.MD0, an.MD1, an.MD2


def blk(title, nxt, limit=3000):
    i = TXT.find(title)
    if i < 0:
        return '(區塊缺漏: %s)' % title
    j = TXT.find(nxt, i + 5) if nxt else -1
    if j < 0 or j - i > limit:
        j = i + limit
    return TXT[i:j].rstrip()


def awr_of(r):
    return (r['w'] + 12) / (r['n'] + 25) * 100 if r['n'] else 0.0


def env_awr(day):
    return sum(r['w'] + 12 for r in T[day]) / sum(r['n'] + 25 for r in T[day]) * 100


rows_raw = an.raw(D)['rows']
groups = len(T[D])
E = env_awr(D)
top_awr = sorted([x for x in T[D] if x['n'] >= 100], key=lambda x: -awr_of(x))[:5]
top_share = T[D][:5]
trap = sorted([x for x in T[D] if x['n'] >= 100 and awr_of(x) < E - 2.5], key=lambda x: awr_of(x))

# 環境連續天數：分支新增數為 0 的連續天數 / 副牌無減少的連續天數
def streak_newbranch():
    n = 0
    cur = D
    while True:
        p = prevday(cur)
        f = 'memory/ptcgp_meta_%s_std.json' % cur
        pf = 'memory/ptcgp_meta_%s_std.json' % p
        if not (os.path.exists(f) and os.path.exists(pf)):
            break
        a = {r['name'] for r in json.load(open(f, encoding='utf-8'))['rows']}
        b = {r['name'] for r in json.load(open(pf, encoding='utf-8'))['rows']}
        if a - b:
            break
        n += 1
        cur = p
    return n


def streak_nodecay():
    n = 0
    cur = D
    while True:
        p = prevday(cur)
        try:
            tt = an.agg(json.load(open('memory/ptcgp_meta_%s_std_comb.json' % cur, encoding='utf-8'))['rows'])
            tp = an.agg(json.load(open('memory/ptcgp_meta_%s_std_comb.json' % p, encoding='utf-8'))['rows'])
        except Exception:
            break
        mp = {r['name']: r['decks'] for r in tp}
        if any(r['decks'] < mp.get(r['name'], 0) for r in tt):
            break
        n += 1
        cur = p
    return n


SB = streak_newbranch()
SD = streak_nodecay()

# 噪音帶 / K 值（重算，與分析區塊一致）
def noise_band(a, b):
    ds = []
    for k in IT[a]:
        if IT[a][k]['n'] >= 200 and k in IT[b] and IT[b][k]['n'] >= 200:
            ds.append(IT[b][k]['share'] - IT[a][k]['share'])
    if not ds:
        return None
    return {'n': len(ds), 'sd': statistics.pstdev(ds), 'med': statistics.median(ds),
            'avg': statistics.mean(ds), 'max': max(ds), 'min': min(ds)}


NB = noise_band(D1, D)
NB_PREV = noise_band(D2, D1)


def kval(day):
    ks = []
    for r in T[day]:
        if r['decks'] >= 20 and r['share'] > 0:
            ks.append(r['share'] / (r['decks'] / TOTD[day] * 100))
    return statistics.mean(ks) if ks else 0.0


K = kval(D)


def c1_gap(day):
    a = [r for r in T[day] if an.has_c1(r['name'])]
    b = [r for r in T[day] if not an.has_c1(r['name'])]
    na = sum(r['n'] for r in a); nb = sum(r['n'] for r in b)
    wa = sum(r['w'] for r in a); wb = sum(r['w'] for r in b)
    aa = (wa + 12) / (na + 25) * 100
    ab = (wb + 12) / (nb + 25) * 100
    return ab - aa


GAP = c1_gap(D)
GAP_PREV = c1_gap(D1)

# ---------------------------------------------------------------- 3. 翻譯反查
DICT = an.DICT
REV = {}
for _tbl in ('deck_names', 'card_names'):
    for _en, _zh in DICT[_tbl].items():
        if isinstance(_en, str) and isinstance(_zh, str):
            REV.setdefault(re.sub(r'\s+', '', _zh), _en)
            REV.setdefault(re.sub(r'\s+', '', _en), _en)


def en_of(zhname):
    return REV.get(re.sub(r'\s+', '', zhname))


# ---------------------------------------------------------------- 4. 預測鏈讀寫
PJ = 'memory/meta_predictions/predictions.json'
RP = 'memory/meta_predictions/reflections.md'
preds = json.load(open(PJ, encoding='utf-8'))

TH_RE = re.compile(r'^(?P<deck>.+?)\s*合併?\s*(?P<metric>份額|AWR)\s*<\s*(?P<val>[0-9.]+)\s*%$')


def parse_threshold(text):
    m = TH_RE.match((text or '').strip())
    if not m:
        return None
    deck = m.group('deck').strip()
    metric = 'share' if m.group('metric') == '份額' else 'awr'
    return {'deck_zh': deck, 'deck_en': en_of(deck), 'metric': metric,
            'metric_zh': m.group('metric'), 'val': float(m.group('val'))}


def metric_of(row, metric):
    return row['share'] if metric == 'share' else awr_of(row)


# 已用過的 (牌組, 指標) 組合（去重）
# 本日自身的既有條目不列入去重，否則重跑會自我排除、破壞 idempotency
CUR_ID = 'PRED_%s' % D
USED = set()
for p in preds:
    if p.get('id') == CUR_ID:
        continue
    for s in p.get('predictions', []):
        th = parse_threshold(s.get('threshold', ''))
        if th and th['deck_en']:
            USED.add((th['deck_en'], th['metric']))
    es = p.get('excluded_signals', '')
    if isinstance(es, str):
        es_lines = es.split('\n')
    elif isinstance(es, list):
        es_lines = [str(x) for x in es]
    else:
        es_lines = []
    for s in es_lines:
        th = parse_threshold(s.strip().lstrip('①②③④⑤⑥⑦⑧ ').replace('**', ''))
        if th and th['deck_en']:
            USED.add((th['deck_en'], th['metric']))

# ---------------------------------------------------------------- 5. 到期預測驗證
def verify(pred):
    out = []
    for s in pred.get('predictions', []):
        th = parse_threshold(s.get('threshold', ''))
        if not th or not th['deck_en']:
            out.append({'code': s.get('scenario'), 'threshold': s.get('threshold'),
                        'status': 'UNPARSED', 'hit': None})
            continue
        row = IT[D].get(th['deck_en'])
        if not row:
            out.append({'code': s.get('scenario'), 'threshold': s.get('threshold'),
                        'status': 'NO_DATA', 'hit': None})
            continue
        val = metric_of(row, th['metric'])
        hit = val < th['val']
        p1 = IT[D1].get(th['deck_en'])
        out.append({'code': s.get('scenario'), 'threshold': s.get('threshold'),
                    'deck_zh': th['deck_zh'], 'deck_en': th['deck_en'],
                    'metric_zh': th['metric_zh'], 'metric': th['metric'],
                    'val': val, 'th': th['val'], 'hit': bool(hit),
                    'dist': th['val'] - val,
                    'prev_val': metric_of(p1, th['metric']) if p1 else None,
                    'status': 'OK'})
    return out


due = [p for p in preds if p.get('check_date') == ymd(D)]
verifications = {p['id']: verify(p) for p in due}

# ---------------------------------------------------------------- 6. 新預測（守住型 deterministic）
def ceil2(x):
    return math.ceil(x * 100 - 1e-9) / 100.0


def maxprob_label(pick):
    if not pick:
        return '（無）'
    if len(pick) >= 2 and abs(pick[0]['prob'] - pick[1]['prob']) < 1e-9:
        return '%s 與 %s 並列（%.2f）' % (chr(65), chr(65 + 1), pick[0]['prob'])
    return '%s（%.2f）' % (chr(65), pick[0]['prob'])


def candidates():
    """守住型候選（deterministic，規則固定可重現）。

    條件：
      1. 近 3 日嚴格下降（D-2 > D-1 > D）
      2. 門檻高於今日值 → 條件今日已成立
      3. 門檻亦高於昨日值 → 條件「雙日成立」
      4. 門檻距離今日值落在 [0.04, 0.30]pt
    門檻錨定規則：thr = ceil2(今日值 + margin)，margin = clamp(2σ_noise, 0.05, 0.30)
      （σ_noise = 當日可比牌組單日份額變動標準差；距噪音帶越遠的門檻越有意義）
    機制標籤由 AWR/份額方向自動判定。
    """
    res = []
    for name in IT[D]:
        r0, r1, r2 = IT[D].get(name), IT[D1].get(name), IT[D2].get(name)
        if not (r0 and r1 and r2):
            continue
        if r0['n'] < 100:
            continue
        for metric in ('share', 'awr'):
            v2 = metric_of(r2, metric)
            v1 = metric_of(r1, metric)
            v0 = metric_of(r0, metric)
            if not (v2 > v1 > v0):
                continue
            thr = ceil2(v0 + MARGIN)
            d1 = thr - v1
            d2 = thr - v0
            if not (0.04 <= d2 <= 0.30):
                continue
            if thr <= v1:
                continue
            if (name, metric) in USED:
                continue
            # 機制標籤：依「被預測的指標」分類，另一指標用來區分機制
            a_today = awr_of(r0); a_prev = awr_of(r1)
            s_today = r0['share']; s_prev = r1['share']
            TOL = 1e-9
            if metric == 'share':
                # 份額型：份額必然下跌（守住型條件），AWR 方向決定機制
                if a_today < a_prev - TOL:
                    mech = '真退坑'
                else:
                    mech = '純分母稀釋'
            else:
                # AWR 型：AWR 必然下跌，份額方向決定機制
                if s_today < s_prev - TOL:
                    mech = '真退坑'
                else:
                    mech = '量守價跌'
            res.append({
                'deck_en': name, 'deck_zh': zh(name), 'metric': metric,
                'metric_zh': '份額' if metric == 'share' else 'AWR',
                'thr': thr,
                'v_today': v0, 'v_prev': v1, 'v_prev2': v2,
                'd_today': d2, 'd_prev': d1,
                'mech': mech,
                'awr_today': a_today, 'awr_prev': a_prev,
                'share_today': s_today, 'share_prev': s_prev,
                'n': r0['n'], 'decks': r0['decks'],
                'prob': 0.35 if metric == 'share' else 0.30,
            })
    # 排序：距門檻越遠者優先（訊號越強），再依機制偏好、最後依 N
    order = {'純分母稀釋': 0, '真退坑': 1, '量守價跌': 2, '價升量跌': 3}
    res.sort(key=lambda x: (-x['d_today'], order[x['mech']], -x['n']))
    return res


# 門檻距離邊際：依當日份額噪音帶決定（距噪音帶越遠越有意義）
MARGIN = max(0.05, min(0.30, math.ceil((NB['sd'] if NB else 0.0) * 2 * 100) / 100.0))

CANDS = candidates()
PICK = []
_seen = set()
for c in CANDS:
    if c['deck_en'] in _seen:
        continue
    _seen.add(c['deck_en'])
    PICK.append(c)
    if len(PICK) == 3:
        break

EXCLUDED = []
for c in CANDS:
    if c in PICK:
        continue
    if any(c['deck_en'] == p['deck_en'] for p in PICK):
        continue
    EXCLUDED.append(c)
    if len(EXCLUDED) == 5:
        break

# ---------------------------------------------------------------- 7. 報告本文
L = []
A = L.append
A('# PTCGP Meta 每日報告 %s（C1 標準賽制） %s' % (ymd(D), MARK))
A('')
A('> 資料來源：play.limitlesstcg.com（%s 抓取；Limitless 每日統計約 19:00-20:05 TPE 之間才翻版，本檔為翻版後資料）。'
  '本檔由 `scripts/report_generic.py` deterministic 產生，**未發送 Discord**。'
  '合併口徑已對跨 set 同名拆列加總（合併頁 %d 列 → %d 組）；調整後勝率＝**（勝場＋12）／（總場＋25）**。'
  '所有數字出自 `scripts/analysis_generic.py` 輸出。' % (NOW, len(rows_raw), groups))
A('')
A('## 一、環境總覽 %s' % MARK)
A('- C1 標準賽制：**%d 錦標賽／%s 玩家／%s 對局**（較 %s：**%+d 場／%+d 人／%+d 對局／%+.2f%%**）——%s'
  '。全環境加權 AWR **%.4f%%**（%+.4fpt，雙邊計數 N=%s）。'
  % (H[D]['tournaments'], format(H[D]['players'], ','), format(H[D]['matches'], ','), MD1,
     H[D]['tournaments'] - H[D1]['tournaments'], H[D]['players'] - H[D1]['players'],
     H[D]['matches'] - H[D1]['matches'],
     (H[D]['matches'] - H[D1]['matches']) / H[D1]['matches'] * 100,
     ('增量萎縮日' if (H[D]['matches'] - H[D1]['matches']) / H[D1]['matches'] < 0.01 else '正常增量日'),
     E, E - env_awr(D1), format(TOTN[D], ',')))
A('- 分支 **%d 條**（較昨日 %+d）、合併頁 **%d 列**（同名加總後 **%d 組**）；分支前 40 進退見分析區塊 → **環境連續第%d日無新突襲線**。'
  % (len(TB[D]), len(TB[D]) - len(TB[D1]), len(rows_raw), groups, SB))
A('- **環境總副牌數 %s → %s（%+d 副）**；副牌只增不減的紀錄%s。'
  % (format(TOTD[D1], ','), format(TOTD[D], ','), TOTD[D] - TOTD[D1],
     ('連續**第%d日**成立' % SD) if SD else '已中斷'))
A('- 噪音帶 σ=**%.4fpt**（%s 前一日為 %.4fpt）、K=%.4f、C1 新舊卡差距 %.4fpt（前一日 %.4fpt）。'
  % (NB['sd'] if NB else 0.0, MD1, NB_PREV['sd'] if NB_PREV else 0.0, K, GAP, GAP_PREV))
A('')
A('## 二、推薦前五（依調整後勝率；合併口徑，N≥100） %s' % MARK)
for i, r in enumerate(top_awr, 1):
    pv = IT[D1].get(r['name'], {})
    if not pv:
        tag = '新進榜'
    elif awr_of(r) > awr_of(pv) and r['share'] < pv['share']:
        tag = '價升量跌'
    elif awr_of(r) < awr_of(pv) and r['share'] < pv['share']:
        tag = '真退坑'
    elif awr_of(r) < awr_of(pv) and r['share'] >= pv['share']:
        tag = '量守價跌'
    else:
        tag = '價升量升'
    A('- **%d. %s**：AWR **%.4f%%**（%+.4fpt）／份額 **%.4f%%**／%s 副／%s 對局／%d-%d-%d。'
      '份額 %+.4fpt（方向：%s）。'
      % (i, zh(r['name']), awr_of(r), awr_of(r) - awr_of(pv) if pv else 0,
         r['share'], format(r['decks'], ','), format(r['n'], ','), r['w'], r['l'], r['d'],
         r['share'] - pv.get('share', 0), tag))
A('')
A('## 三、合併份額前五 %s' % MARK)
for r in top_share:
    A('- %s **%.4f%%**／AWR %.4f%%／%s 副／%s 對局／%d-%d-%d'
      % (zh(r['name']), r['share'], awr_of(r), format(r['decks'], ','), format(r['n'], ','), r['w'], r['l'], r['d']))
A('')
A('## 四、三日變化與結構判讀（%s → %s → %s） %s' % (MD2, MD1, MD0, MARK))
A(blk('### 合併份額前 12（vs %s / %s）' % (MD1, MD2), '### AWR 前 12'))
A('')
A(blk('### AWR 前 12（合併，N>=100）', '### 頭部牌組 N 佔比'))
A('')
A(blk('### 頭部牌組 N 佔比（n / 全環境 n）與 AWR 序列', '### 份額噪音帶', 2400))
A('')
A(blk('### 份額噪音帶（可比牌組 N>=200，兩兩相鄰日）', '### AWR 單日變動'))
A('')
A(blk('### AWR 單日變動（N>=1000 / N>=2000）', '### K 值'))
A('')
A(blk('### 副牌吸收（%s vs %s）' % (MD0, MD1), '### 拆列名稱'))
A('')
A(blk('### 族群 AWR（合併口徑）', '### 新舊卡差距'))
A('')
A('## 五、新卡／規則影響 %s' % MARK)
A(blk('### 新舊卡差距（合併口徑，C1 起算）', '### HP 分桶'))
A('')
A(blk('### HP 分桶（合併口徑）', '### 頭部牌組 HP 對照', 2200))
A('')
A('## 六、陷阱牌組 %s' % MARK)
A('- 全環境加權 AWR %.4f%%；下列牌組 AWR 低於大盤 2.5pt 以上（N≥100）：' % E)
for r in trap[:7]:
    pv = IT[D1].get(r['name'], {})
    A('- **%s**（%.4f%%／%.4f%%，低於大盤 %.2fpt）：%s 副／N=%s。%s'
      % (zh(r['name']), r['share'], awr_of(r), E - awr_of(r), format(r['decks'], ','), format(r['n'], ','),
         ('份額 %+.4fpt、AWR %+.4fpt → %s。' % (r['share'] - pv.get('share', 0), awr_of(r) - awr_of(pv),
                                        '同步下滑，真退坑' if pv and r['share'] < pv.get('share', 0) and awr_of(r) < awr_of(pv) else '結構變動'))
         if pv else '新進榜組。'))
mu = 'memory/mu_matrix_%s_c1.json' % D
A('- 對位矩陣：%s' % ('本節不列對位勝率（mu_matrix_%s_c1.json 尚未產生）。' % D if not os.path.exists(mu)
                    else '見 memory/mu_matrix_%s_c1.json。' % D))
A('')
A('## 七、預測驗證 %s' % MARK)
if not due:
    A('- **本日無到期預測**：既有預測中沒有 check_date == %s 的條目。' % ymd(D))
else:
    for pred in due:
        res = verifications[pred['id']]
        hits = sum(1 for x in res if x['hit'])
        A('- **%s（檢查日 %s）→ %d/%d 命中**' % (pred['id'], pred['check_date'], hits, len(res)))
        for x in res:
            if x['status'] != 'OK':
                A('  - 情境 %s：%s（%s）' % (x['code'], x['status'], x['threshold']))
                continue
            mark = '✅' if x['hit'] else '❌'
            prev = ('前一日 %.4f%%' % x['prev_val']) if x['prev_val'] is not None else '前一日無資料'
            A('  - 情境 %s %s **%s 合併%s < %.2f%%** → 實測 **%.4f%%**（距離 %.4fpt；%s）'
              % (x['code'], mark, x['deck_zh'], x['metric_zh'], x['th'], x['val'], x['dist'], prev))
    A('- 註：守住型框架的「命中」本質是續航確認而非轉折預測；依 11-29 安慰劑檢驗，命中來自序列自相關。'
      '自 PRED_20261201 起生效的硬性規則：**守住型連續全中時，必須標註本次命中是否已被當日新數據提前部分揭示**。')
A('')
A('## 八、新預測 PRED_%s（檢查日 %s） %s' % (D, ymd(nextday(nextday(D))), MARK))
A('- 守住型框架（條件在 T-1 與 T 雙雙成立 ＋ 近 3 日趨勢同向 ＋ 距離 0.05~0.30pt）；'
  '機率固定取既有回測基礎率（份額型 down 距≥0.05pt＝88.2%、AWR 型 down 距≥0.05pt＝64.9%），'
  '映射為份額型 0.35／AWR 型 0.30，**不做任何上調**。')
A('- **門檻錨定規則（deterministic）**：threshold = ceil2(今日值 + margin)，margin = clamp(2σ_noise, 0.05, 0.30)'
  '（σ_noise＝當日可比牌組單日份額變動標準差，本日 %.4fpt → margin %.2fpt）。'
  '候選條件：近 3 日嚴格下降 ＋ 門檻高於今日與昨日值（條件已成立）＋ 門檻距離今日值落在 0.04~0.30pt。' % (NB['sd'] if NB else 0.0, MARGIN))
if not PICK:
    A('- **本輪無合格候選**（距離與趨勢條件無牌組同時成立），故不建立新預測。')
else:
    for i, c in enumerate(PICK):
        A('- **%s %s 合併%s < %.2f%%**（機率 %.2f，%s）：今日 **%.4f%%**、%s **%.4f%%**、%s **%.4f%%**'
          '（雙日成立，距門檻 %.4fpt）；近 3 日趨勢 down。AWR %.4f%%→%.4f%%、份額 %.4f%%→%.4f%% → 機制＝**%s**。'
          % (chr(65 + i), c['deck_zh'], c['metric_zh'], c['thr'], c['prob'], c['mech'],
             c['v_today'], MD1, c['v_prev'], MD2, c['v_prev2'], c['d_today'],
             c['awr_prev'], c['awr_today'], c['share_prev'], c['share_today'], c['mech']))
    A('- 最大機率：%s。' % maxprob_label(PICK))
if EXCLUDED:
    A('- **被去重／結構規則排除的訊號（依 11-20 教訓明列）**：')
    for i, c in enumerate(EXCLUDED, 1):
        A('  %d. **%s 合併%s < %.2f%%**（今日 %.4f%%、%s %.4f%%，距離 %.4fpt，%s；N=%s）——'
          '本輪與已選條目機制重疊或份額位階較低，排除。'
          % (i, c['deck_zh'], c['metric_zh'], c['thr'], c['v_today'], MD1, c['v_prev'], c['d_today'], c['mech'], format(c['n'], ',')))
A('')

OUT = 'memory/ptcgp_meta_discord_%s.md' % D
if os.path.exists(OUT) and not FORCE:
    print('ABORT: %s 已存在。加 --force 可覆寫（僅限確定要重產該日報告時）。' % OUT)
    sys.exit(3)
open(OUT, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('WROTE %s (%d bytes)' % (OUT, os.path.getsize(OUT)))

# ---------------------------------------------------------------- 8. 寫入預測鏈
shutil.copy(PJ, PJ + '.bak_%s' % D)
shutil.copy(RP, RP + '.bak_%s' % D)

# 8a. 驗證結果回寫 predictions.json
for pred in preds:
    if pred['id'] in verifications:
        res = verifications[pred['id']]
        pred['verification'] = {
            'verified_date': ymd(D),
            'hits': sum(1 for x in res if x['hit']),
            'total': len(res),
            'details': [{'scenario': x['code'], 'threshold': x['threshold'],
                         'actual': round(x['val'], 4) if x['status'] == 'OK' else None,
                         'hit': x['hit'], 'distance_pt': round(x['dist'], 4) if x['status'] == 'OK' else None}
                        for x in res],
        }

# 8b. 新預測條目
NEWID = 'PRED_%s' % D
CHECK = ymd(nextday(nextday(D)))
if PICK:
    setname = 'C1 Day %d' % (34 + len([p for p in preds if p['id'].startswith('PRED_2026')]))
    scenarios = []
    for i, c in enumerate(PICK):
        scenarios.append({
            'scenario': chr(65 + i),
            'probability': c['prob'],
            'threshold': '%s 合併%s < %.2f%%' % (c['deck_zh'], c['metric_zh'], c['thr']),
            'description': ('今日 **%.4f%%**、%s **%.4f%%**、%s **%.4f%%**（雙日成立，距門檻 %.4fpt）。'
                            '近 3 日嚴格下降。機制標籤＝**%s**。'
                            '回測基礎率：%s型守住型 down 距≥0.05pt＝%s。'
                            'N=%s、副牌 %s。'
                            % (c['v_today'], MD1, c['v_prev'], MD2, c['v_prev2'], c['d_today'], c['mech'],
                               '份額' if c['metric'] == 'share' else 'AWR',
                               '88.2%（17/17）' if c['metric'] == 'share' else '64.9%（48/74）',
                               format(c['n'], ','), format(c['decks'], ','))),
        })
    entry = {
        'id': NEWID,
        'date': ymd(D),
        'set': setname,
        'source': 'Limitless TCG fetch %s（合併頁 %d 列 → %d 組；分支 %d 條）' % (ymd(D), len(rows_raw), groups, len(TB[D])),
        'check_date': CHECK,
        'environment_summary': (
            'C1 標準賽制 %d 錦標賽／%s 玩家／%s 對局（較 %s +%d 場／+%d 人／+%d 對局／%+.2f%%）。'
            '全環境加權 AWR %.4f%%（%+.4fpt，雙邊計數 N=%s）。合併頁 %d 列 → %d 組、分支 %d 條，環境連續第%d日無新突襲線。'
            'C1 新舊卡差距 %.4fpt（前一日 %.4fpt）。副牌 %s → %s（%+d）。'
            'K 今日實測 %.4f，份額噪音帶 σ=%.4fpt。'
            % (H[D]['tournaments'], format(H[D]['players'], ','), format(H[D]['matches'], ','), MD1,
               H[D]['tournaments'] - H[D1]['tournaments'], H[D]['players'] - H[D1]['players'],
               H[D]['matches'] - H[D1]['matches'],
               (H[D]['matches'] - H[D1]['matches']) / H[D1]['matches'] * 100,
               E, E - env_awr(D1), format(TOTN[D], ','), len(rows_raw), groups, len(TB[D]), SB,
               GAP, GAP_PREV, format(TOTD[D1], ','), format(TOTD[D], ','), TOTD[D] - TOTD[D1],
               K, NB['sd'] if NB else 0.0)),
        'check_increment_estimate': '（deterministic pipeline 不做人工增量外推；檢查日增量以 Limitless 實際翻版後之同日資料為準。）',
        'noise_band': ('**份額噪音帶 σ=%.4fpt**（可比牌組 N≥200，%s → %s：n=%d，中位 %+.4fpt，最大 %+.4fpt／最小 %+.4fpt）。'
                       % (NB['sd'] if NB else 0.0, MD1, MD0, NB['n'] if NB else 0,
                          NB['med'] if NB else 0, NB['max'] if NB else 0, NB['min'] if NB else 0)),
        'predictions': scenarios,
        'confidence': '中',
        'max_probability': maxprob_label(PICK),
        'notes': ('本條目由 scripts/report_generic.py 以 deterministic 規則產生'
                  '（門檻錨定 thr = ceil2(今日值 + margin)，margin = clamp(2σ_noise, 0.05, 0.30)）。'
                  '與過往人工撰寫的預測相比，門檻數字會有差異，框架（守住型、三條件、不上調）一致。'
                  '檢查日 %s。' % CHECK),
        'excluded_signals': ('；'.join('**%s 合併%s < %.2f%%**（今日 %.4f%%、%s %.4f%%，距離 %.4fpt，%s）'
                          % (c['deck_zh'], c['metric_zh'], c['thr'], c['v_today'], MD1, c['v_prev'], c['d_today'], c['mech'])
                          for c in EXCLUDED) or '（無）'),
        'methodology_change': ('守住型框架延續。機率映射固定為份額型 0.35／AWR 型 0.30，'
                               '對應回測基礎率 88.2%／64.9%，不做任何上調。'
                               '守住型連續全中時必須標註「本次命中是否已被當日新數據提前部分揭示」。'),
        'dedup_note': ('已排除所有在既有 predictions.json 中出現過的 (牌組, 指標) 組合（含排除清單內者）。'),
    }
    preds = [p for p in preds if p['id'] != NEWID]
    preds.append(entry)
    print('predictions.json: %s added (check %s)' % (NEWID, CHECK))
else:
    print('predictions.json: no new prediction (no qualified candidate)')

json.dump(preds, open(PJ, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('predictions.json entries', len(preds))

# 8c. reflections.md
cur = open(RP, encoding='utf-8').read()
add = []
for pred in due:
    res = verifications[pred['id']]
    hits = sum(1 for x in res if x['hit'])
    add.append('\n## %s 正式驗證 %s（檢查日 %s） %s' % (ymd(D), pred['id'], pred['check_date'], MARK))
    add.append('- **%s → %d/%d 命中**' % (pred['id'], hits, len(res)))
    for x in res:
        if x['status'] != 'OK':
            add.append('  - 情境 %s：%s（%s）' % (x['code'], x['status'], x['threshold']))
            continue
        mark = '✅' if x['hit'] else '❌'
        add.append('  - 情境 %s %s **%s 合併%s < %.2f%%** → 實測 **%.4f%%**（距離 %.4fpt）'
                   % (x['code'], mark, x['deck_zh'], x['metric_zh'], x['th'], x['val'], x['dist']))
if PICK:
    add.append('\n## %s 新預測 %s（檢查日 %s） %s' % (ymd(D), NEWID, CHECK, MARK))
    add.append('- 守住型框架，門檻錨定 thr = ceil2(今日值 + margin)，margin = clamp(2σ_noise, 0.05, 0.30)，deterministic 產生。')
    for i, c in enumerate(PICK):
        add.append('- **%s %s 合併%s < %.2f%%**（%.2f，%s；今日 %.4f%%、%s %.4f%%、%s %.4f%%，距門檻 %.4fpt）。'
                   % (chr(65 + i), c['deck_zh'], c['metric_zh'], c['thr'], c['prob'], c['mech'],
                      c['v_today'], MD1, c['v_prev'], MD2, c['v_prev2'], c['d_today']))
    add.append('- 最大機率：%s。' % maxprob_label(PICK))
if add:
    open(RP, 'w', encoding='utf-8').write(cur + '\n' + '\n'.join(add) + '\n')
    print('reflections.md appended (%d lines)' % len(add))

# 8d. 每日筆記
MP = 'memory/%s.md' % ymd(D)
note = ('\n## %s 每日 Meta 分析（deterministic pipeline） %s\n'
        '- 產出腳本：`scripts/meta_fetch_parse.py %s` → `scripts/analysis_generic.py %s` → `scripts/report_generic.py %s`（全程零模型依賴）。\n'
        '- **環境**：%d 錦標賽／%s 玩家／%s 對局（較 %s %+d 場／%+d 人／%+d 對局／%+.2f%%）；'
        '全環境加權 AWR %.4f%%（%+.4fpt，N=%s）；合併頁 %d 列 → %d 組、分支 %d 條（連續第%d日無新突襲線）；'
        '副牌 %s → %s（%+d，只增不減連續第%d日）；噪音帶 σ=%.4fpt、K=%.4f、C1 新舊卡差距 %.4fpt。\n'
        '- **推薦前五（AWR）**：%s。\n'
        '- **到期預測**：%s。\n'
        '- **新預測**：%s。\n'
        % (ymd(D), MARK, D, D, D,
           H[D]['tournaments'], format(H[D]['players'], ','), format(H[D]['matches'], ','), MD1,
           H[D]['tournaments'] - H[D1]['tournaments'], H[D]['players'] - H[D1]['players'],
           H[D]['matches'] - H[D1]['matches'],
           (H[D]['matches'] - H[D1]['matches']) / H[D1]['matches'] * 100,
           E, E - env_awr(D1), format(TOTN[D], ','), len(rows_raw), groups, len(TB[D]), SB,
           format(TOTD[D1], ','), format(TOTD[D], ','), TOTD[D] - TOTD[D1], SD,
           NB['sd'] if NB else 0.0, K, GAP,
           '／'.join('%s %.4f%%' % (zh(r['name']), awr_of(r)) for r in top_awr),
           ('；'.join('%s → %d/%d 命中' % (pid, sum(1 for x in verifications[pid] if x['hit']),
                                     len(verifications[pid])) for pid in verifications) or '無到期預測'),
           ('%s（檢查日 %s）：%s' % (NEWID, CHECK,
                                '；'.join('%s %s 合併%s < %.2f%%' % (s['scenario'], c['deck_zh'], c['metric_zh'], c['thr'])
                                          for s, c in zip(scenarios, PICK)))
            if PICK else '無合格候選，未建立')))
cur = open(MP, encoding='utf-8').read() if os.path.exists(MP) else ('# %s %s\n' % (ymd(D), MARK))
if '每日 Meta 分析（deterministic pipeline）' not in cur:
    open(MP, 'w', encoding='utf-8').write(cur + note)
    print('appended', MP)
else:
    print(MP, 'already has the section (skipped)')
print('DONE')

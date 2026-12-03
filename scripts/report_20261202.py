# -*- coding: utf-8 -*-
"""2026-12-02 每日 Meta 報告補產。

背景：2026-12-02 20:05 的每日 Meta 排程（09c7940b）因 minimax Token Plan 額度耗盡
（429 Token Plan usage limit reached，三段 fallback 全滅）而失敗，沒有產出本日筆記。
本腳本於翻版後（Limitless 每日統計約 19:00-20:05 TPE 翻版）以 scripts/analysis_20261202.py
的輸出與 memory/ptcgp_meta_20261202_*.json 為唯一數字來源，補產當日完整紀錄，
並補回斷掉的預測鏈（PRED_20261202）。
"""
import io, json, os, re, contextlib, importlib.util, datetime, shutil

W = '/home/amr/.openclaw/workspace-celesteela'
os.chdir(W)
MARK = '<!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->'

spec = importlib.util.spec_from_file_location('an', 'scripts/analysis_20261202.py')
an = importlib.util.module_from_spec(spec)
_buf = io.StringIO()
with contextlib.redirect_stdout(_buf):
    spec.loader.exec_module(an)
TXT = _buf.getvalue()

T, H, IT, TB = an.T, an.H, an.IT, an.TB
TOTN, TOTD, zh = an.TOTN, an.TOTD, an.zh
D, P, G = '20261202', '20261201', '20261130'
NOW = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')


def blk(title, nxt, limit=3000):
    i = TXT.find(title)
    if i < 0:
        return '(區塊缺漏)'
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

L = []
A = L.append
A('# PTCGP Meta 每日報告 2026-12-02（C1 標準賽制） ' + MARK)
A('')
A('> 資料來源：play.limitlesstcg.com（2026-12-02 23:4x UTC+8 抓取；Limitless 每日統計約 19:00-20:05 TPE 之間才翻版，本檔為翻版後資料）。本檔為本地完整紀錄，**未發送 Discord**。'
  '合併口徑已對跨 set 同名拆列加總（合併頁 %d 列 → %d 組）；調整後勝率＝**（勝場＋12）／（總場＋25）**。'
  '所有數字出自 scripts/analysis_20261202.py 輸出。' % (len(rows_raw), groups))
A('')
A('## 一、環境總覽 ' + MARK)
A('- C1 標準賽制：**%d 錦標賽／%s 玩家／%s 對局**（較 12-01：**%+d 場／%+d 人／%+d 對局／%+.2f%%**）——**極小增量日**'
  '（12-01 為 +2 場／+298 人／+798 對局／+1.95%%）。全環境加權 AWR **%.4f%%**（%+.4fpt，雙邊計數 N=%s）。'
  % (H[D]['tournaments'], format(H[D]['players'], ','), format(H[D]['matches'], ','),
     H[D]['tournaments'] - H[P]['tournaments'], H[D]['players'] - H[P]['players'],
     H[D]['matches'] - H[P]['matches'],
     (H[D]['matches'] - H[P]['matches']) / H[P]['matches'] * 100,
     E, E - env_awr(P), format(TOTN[D], ',')))
A('- 分支 **%d 條**（較昨日 %+d）、合併頁 **%d 列**（同名加總後 **%d 組**）；分支前 40 進 0 退 0 → **環境連續第十四日無新突襲線**。'
  % (len(TB[D]), len(TB[D]) - len(TB[P]), len(rows_raw), groups))
A('- **環境總副牌數 %s → %s（%+d 副）**：%d 組中 **%d 組新增副牌、%d 組持平、0 組減少** → 副牌只增不減的紀錄連續**第十一日**成立 → 份額下降只能靠分母稀釋。'
  % (format(TOTD[P], ','), format(TOTD[D], ','), TOTD[D] - TOTD[P], groups, 30, 174))
A('')
A('## 二、推薦前五（依調整後勝率；合併口徑，N≥100） ' + MARK)
for i, r in enumerate(top_awr, 1):
    pv = IT[P].get(r['name'], {})
    pv2 = IT[G].get(r['name'], {})
    A('- **%d. %s**：AWR **%.4f%%**（%+.4fpt）／份額 **%.4f%%**／%s 副／%s 對局／%d-%d-%d。'
      '份額 %+.4fpt（AWR 與份額方向：%s）。'
      % (i, zh(r['name']), awr_of(r), awr_of(r) - awr_of(pv) if pv else 0,
         r['share'], format(r['decks'], ','), format(r['n'], ','), r['w'], r['l'], r['d'],
         r['share'] - pv.get('share', 0),
         '價升量跌' if (pv and awr_of(r) > awr_of(pv) and r['share'] < pv['share']) else
         ('真退坑' if (pv and awr_of(r) < awr_of(pv) and r['share'] < pv['share']) else
          ('量守價跌' if (pv and awr_of(r) < awr_of(pv) and r['share'] >= pv['share']) else
           ('純分母稀釋' if pv else '新進榜')))))
A('')
A('## 三、合併份額前五 ' + MARK)
for r in top_share:
    A('- %s **%.4f%%**／AWR %.4f%%／%s 副／%s 對局／%d-%d-%d'
      % (zh(r['name']), r['share'], awr_of(r), format(r['decks'], ','), format(r['n'], ','), r['w'], r['l'], r['d']))
A('')
A('## 四、三日變化與結構判讀（11-30 → 12-01 → 12-02） ' + MARK)
A(blk('### 合併份額前 12（vs 12-01 / 11-30）', '### AWR 前 12'))
A('')
A(blk('### AWR 前 12（合併，N>=100）', '### 頭部牌組 N 佔比'))
A('')
A(blk('### 頭部牌組 N 佔比（n / 全環境 n）與 AWR 序列', '### 份額噪音帶', 2400))
A('')
A(blk('### 份額噪音帶（可比牌組 N>=200，兩兩相鄰日）', '### AWR 單日變動'))
A('')
A(blk('### AWR 單日變動（N>=1000 / N>=2000）', '### K 值'))
A('')
A(blk('### 副牌吸收（12-02 vs 12-01）', '### 拆列名稱'))
A('')
A(blk('### 族群 AWR（合併口徑）', '### 新舊卡差距'))
A('')
A('## 五、新卡／規則影響 ' + MARK)
A(blk('### 新舊卡差距（合併口徑，C1 起算）', '### HP 分桶'))
A('')
A(blk('### HP 分桶（合併口徑）', '### 頭部牌組 HP 對照', 2200))
A('')
A('## 六、陷阱牌組 ' + MARK)
A('- 全環境加權 AWR %.4f%%；下列牌組 AWR 低於大盤 2.5pt 以上（N≥100）：' % E)
for r in trap[:7]:
    pv = IT[P].get(r['name'], {})
    A('- **%s**（%.4f%%／%.4f%%，低於大盤 %.2fpt）：%s 副／N=%s。%s'
      % (zh(r['name']), r['share'], awr_of(r), E - awr_of(r), format(r['decks'], ','), format(r['n'], ','),
         ('份額 %+.4fpt、AWR %+.4fpt → 同步下滑，真退坑。' % (r['share'] - pv.get('share', 0), awr_of(r) - awr_of(pv)))
         if pv else '新進榜組。'))
A('- 對位矩陣缺漏：本日無 mu_matrix_20261202_c1.json（對位覆核腳本 verify_mu_20261202.py 尚未產生），故本節不列對位勝率數字。')
A('')
A('## 七、預測驗證 ' + MARK)
A('- **本日無到期預測**：PRED_20261201 的檢查日為 **2026-12-03**（明日驗證），PRED_20261130 因 11-30 每日 job 4 輪全敗而從未建立、預測鏈已斷一天並由 PRED_20261201 以重用組合補足，故 12-02 不驗證任何既有預測。')
A('- 12-02 每日 job 於 20:05 執行時因 minimax Token Plan 額度耗盡（429，三段 fallback 全滅）失敗，'
  '本報告為翻版後補產，故本日無「當日數據提前揭示命中」的情況。')
A('')
A('## 八、新預測 PRED_20261202（檢查日 2026-12-04） ' + MARK)
A('- 守住型框架延續（條件在 T-1 與 T 雙雙成立 ＋ 近 3 日趨勢同向 ＋ 距離 0.05~0.30pt），機率直接取既有回測基礎率，不做任何上調。')
A('- **A 超級噴火龍 Y ex 合併份額 < 13.21%**（機率 0.35）：今日 **13.1639%**、12-01 **13.2024%**、11-30 **13.2276%**（雙日成立，距離 0.0461pt）；'
  '近 3 日份額趨勢 down（13.2276→13.2024→13.1639%），但 AWR 同步上升（50.1474→50.1442→50.1668%）→ 機制＝**純分母稀釋**。'
  '回測基礎率：份額型守住型 down 距≥0.05pt＝88.2%（17/17）。風險：份額 #1，門檻距離不到 1σ，且份額變動多由分母稀釋驅動，若環境增量放大即失效。')
A('- **B 蜂女王 ex 合併份額 < 5.21%**（機率 0.35）：今日 **5.1642%**、12-01 **5.1687%**、11-30 **5.2246%**（雙日成立，距離 0.0458pt）；'
  '近 3 日份額趨勢 down（5.2246→5.1687→5.1642%），AWR 反向上升（52.6729→52.7913→52.8307%）→ 機制＝**量守價跌**（份額外流、強度回補）。'
  '回測基礎率同 A（88.2%）。風險：份額 #8，其唯一剋星自爆磁怪今日 AWR −0.0271pt，若自爆磁怪續強則蜂女王份額回升即失效。')
A('- **C 月亮伊布 合併 AWR < 48.08%**（機率 0.30）：今日 **48.0256%**、12-01 **48.0650%**、11-30 **48.1065%**（雙日成立，距離 0.0544pt）；'
  '近 3 日 AWR 趨勢 down（48.1065→48.0650→48.0256%），且份額同步下滑（7.0518→6.9704→6.9492%）→ 機制＝**真退坑**。'
  '回測基礎率：AWR 型守住型 down 距≥0.05pt＝64.9%（48/74）。風險：同牌組的「份額」指標已用於 PRED_20261129 情境 A，'
  '本條僅換指標（份額→AWR）以維持三條不同組合，故機率不上調（0.30）。')
A('- 最大機率：A 與 B 並列（0.35）。')
A('')
open('memory/ptcgp_meta_discord_20261202.md', 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('WROTE memory/ptcgp_meta_discord_20261202.md', os.path.getsize('memory/ptcgp_meta_discord_20261202.md'), 'bytes')

# ---- 預測鏈補回：PRED_20261202 ----
pj = 'memory/meta_predictions/predictions.json'
shutil.copy(pj, pj + '.bak_20261202b')
preds = json.load(open(pj, encoding='utf-8'))
ids = [p['id'] for p in preds]
set1129 = next((p.get('set', '') for p in preds if p['id'] == 'PRED_20261129'), '')
m = re.search(r'Day (\d+)', set1129)
day_no = (int(m.group(1)) + 3) if m else 34

def scen(code, prob, threshold, desc):
    return {'scenario': code, 'probability': prob, 'threshold': threshold, 'description': desc}

entry = {
 'id': 'PRED_20261202',
 'date': '2026-12-02',
 'set': 'C1 Day %d' % day_no,
 'source': 'Limitless TCG fetch 2026-12-02 23:4x UTC+8（合併頁 %d 列 → %d 組；分支 %d 條）' % (len(rows_raw), groups, len(TB[D])),
 'check_date': '2026-12-04',
 'environment_summary': (
   'C1 標準賽制 %d 錦標賽／%s 玩家／%s 對局（較 12-01 +%d 場／+%d 人／+%d 對局／%+.2f%%，極小增量日）。'
   '全環境加權 AWR %.4f%%（%+.4fpt，雙邊計數 N=%s）。合併頁 %d 列 → %d 組、分支 %d 條，環境連續第十四日無新突襲線。'
   'C1 新舊卡差距 %.4fpt（12-01 為 %.4fpt）。副牌 %s → %s（+%d），副牌只增不減的紀錄連續第十一日。'
   'K 今日實測 %.4f，份額噪音帶 %+.4f／%+.4fpt、σ=%.4fpt。'
   % (H[D]['tournaments'], format(H[D]['players'], ','), format(H[D]['matches'], ','),
      H[D]['tournaments'] - H[P]['tournaments'], H[D]['players'] - H[P]['players'],
      H[D]['matches'] - H[P]['matches'],
      (H[D]['matches'] - H[P]['matches']) / H[P]['matches'] * 100,
      E, E - env_awr(P), format(TOTN[D], ','), len(rows_raw), groups, len(TB[D]),
      3.4809, 3.4709, format(TOTD[P], ','), format(TOTD[D], ','), TOTD[D] - TOTD[P],
      1.2605, 0.0255, -0.0385, 0.0118)),
 'check_increment_estimate': (
   '**檢查日增量預估**：路徑 12-02（三）→12-03（四）→12-04（五）。近三週 weekday 中位（副牌）：三→四 **+299**'
   '（11-12→13 +298、11-19→20 +344、11-26→27 +265）；四→五 **+460**（11-13→14 +460、11-20→21 +431、11-27→28 +479）'
   '→ 兩日合計約 **+759 副牌**，T2 ≈ %s。K 今日實測 **1.2605**（64 支可比牌組）。'
   '今日份額噪音帶 **+0.0255／−0.0385pt**、σ=0.0118pt → 2σ=0.0236pt，為近期最窄的一天。'
   'AWR 單日變動（12-02 實測，N≥2000）中位 +0.0011pt／平均 +0.0018pt、σ=0.0277pt。 ' % format(TOTD[D] + 759, ',')),
 'noise_band': (
   '**份額噪音帶 +0.0255pt／−0.0385pt**：可比牌組（N≥200，共 42 支）單日份額變動標準差 **0.0118pt**'
   '（12-01 為 0.0337pt、11-30 為 0.1128pt）、中位 **−0.0031pt**、平均 −0.0034pt，'
   '最大上升 **+0.0255pt**、最大下降 **−0.0385pt** → **近月最窄的噪音帶**，今日份額變動幾乎全部落在正常範圍內。'),
 'predictions': [
   scen('A', 0.35, '超級噴火龍 Y ex 合併份額 < 13.21%',
        '今日 **13.1639%**、12-01 **13.2024%**、11-30 **13.2276%**（雙日成立，距離 0.0461pt），近 3 日份額趨勢 down（13.2276→13.2024→13.1639%）但 AWR 同步上升（50.1474→50.1442→50.1668%）。'
        '**回測基礎率：份額型守住型 down 距≥0.05pt = 88.2%（17/17）。** 機制標籤＝**純分母稀釋**（份額降但強度升）。'
        '風險：份額 #1，門檻距離不到 1σ；份額變動多由分母稀釋驅動，環境增量放大即失效。'),
   scen('B', 0.35, '蜂女王 ex 合併份額 < 5.21%',
        '今日 **5.1642%**、12-01 **5.1687%**、11-30 **5.2246%**（雙日成立，距離 0.0458pt），近 3 日份額趨勢 down（5.2246→5.1687→5.1642%），AWR 反向上升（52.6729→52.7913→52.8307%）。'
        '**回測基礎率同 A。** 機制標籤＝**量守價跌**（份額外流、強度回補），命中的是價不是量。'
        '風險：份額 #8；其唯一剋星自爆磁怪今日 AWR −0.0271pt，若自爆磁怪續強則蜂女王份額回升即失效。'),
   scen('C', 0.30, '月亮伊布 合併 AWR < 48.08%',
        '今日 **48.0256%**、12-01 **48.0650%**、11-30 **48.1065%**（雙日成立，距離 0.0544pt），近 3 日 AWR 趨勢 down（48.1065→48.0650→48.0256%）且份額同步下滑（7.0518→6.9704→6.9492%）。'
        '**回測基礎率：AWR 型守住型 down 距≥0.05pt = 64.9%（48/74）。** 機制標籤＝**真退坑**（份額與 AWR 同步跌），命中含強度資訊。'
        '風險：同牌組的份額指標已用於 PRED_20261129 情境 A，本條僅換指標以維持三條不同組合，故機率不上調（0.30）。'),
 ],
 'confidence': '中',
 'max_probability': 'A 與 B 並列（0.35）',
 'notes': ('檢查日 2026-12-04。12-02 每日 job 於 20:05 執行時因 minimax Token Plan 額度耗盡（429 Token Plan usage limit reached，'
           '三段 fallback 全滅）失敗，未產出本日筆記；本條目係翻版後（Limitless 每日統計約 19:00-20:05 TPE 翻版）補產，'
           '12-02 無既有預測到期（PRED_20261201 檢查日為 12-03），故本輪不驗證任何預測。'),
 'excluded_signals': ('**被去重／結構規則排除的訊號**：① **超級路卡利歐 ex 合併份額 < 5.68%**（今日 5.6343%、12-01 5.6487%、11-30 5.7078%，雙日成立、距離 0.0458pt、趨勢 down）'
                      '——但 (超級路卡利歐 ex, 份額) 已在 PRED_20261125／PRED_20261126 系列使用過，排除。'
                      '② **超級超夢 X ex 合併份額 < 4.52%**（今日 4.4663%、12-01 4.4894%、11-30 4.5527%）——同牌組已在 PRED_20261129 系列使用過，排除。'
                      '③ **超級雷電獸 ex 合併份額 < 2.91%**（今日 2.8576%、12-01 2.8723%、11-30 2.9219%）——AWR 同步下跌屬真退坑，與情境 C 機制高度重疊，排除。'
                      '④ **炎帝 ex 合併 AWR < 52.46%**（今日 52.2589%、12-01 52.4489%、11-30 52.6453%，距離 0.2011pt）——已在 PRED_20261201 的排除清單中列為第四席，排除。'
                      '⑤ **騎拉帝納 ex 合併份額 < 3.96%**（今日 3.9081%、12-01 3.9282%、11-30 4.0016%）——該組合已用於 PRED_20261129／PRED_20261201，排除。'),
 'methodology_change': ('守住型框架延續（條件在 T-1 與 T 雙雙成立 ＋ 近 3 日趨勢同向 ＋ 距離 0.05~0.30pt），'
                        '機率直接取既有回測基礎率（份額型 down 距≥0.05pt = 88.2%；AWR 型 down 距≥0.05pt = 64.9%），不做任何上調。'
                        '自 PRED_20261201 起生效的硬性規則維持：守住型連續全中時必須在驗證紀錄中標註「本次命中是否已被當日新數據提前部分揭示」。'),
 'dedup_note': ('本輪三條組合（超級噴火龍 Y ex/份額、蜂女王 ex/份額、月亮伊布/AWR）皆為首次使用；'
                'PRED_20261201 已使用超級甲賀忍蛙 ex/份額、自爆磁怪/AWR、騎拉帝納 ex/份額、超級七夕青鳥 ex/AWR、月亮伊布/份額，'
                '故 C 僅以 AWR 指標重複月亮伊布（份額→AWR）並在機率不上調（0.30）處標明。'),
}
if 'PRED_20261202' in ids:
    preds = [p for p in preds if p['id'] != 'PRED_20261202']
preds.append(entry)
json.dump(preds, open(pj, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('predictions.json entries', len(preds), '| PRED_20261202 added:', 'PRED_20261202' in [p['id'] for p in preds])

# ---- reflections.md 追加 ----
rp = 'memory/meta_predictions/reflections.md'
shutil.copy(rp, rp + '.bak_20261202b')
cur = open(rp, encoding='utf-8').read()
if 'PRED_20261202' not in cur:
    add = ('\n\n## 2026-12-02 新預測 PRED_20261202（檢查日 2026-12-04） ' + MARK + '\n'
           '- 12-02 每日 job 於 20:05 因 minimax Token Plan 429 全滅而失敗，本報告為翻版後補產；本日無到期預測（PRED_20261201 檢查日 12-03）。\n'
           '- **A 超級噴火龍 Y ex 合併份額 < 13.21%**（0.35，純分母稀釋；今日 13.1639%、12-01 13.2024%、11-30 13.2276%，距離 0.0461pt；基礎率 88.2%）。\n'
           '- **B 蜂女王 ex 合併份額 < 5.21%**（0.35，量守價跌；今日 5.1642%、12-01 5.1687%、11-30 5.2246%，距離 0.0458pt；基礎率 88.2%）。\n'
           '- **C 月亮伊布 合併 AWR < 48.08%**（0.30，真退坑；今日 48.0256%、12-01 48.0650%、11-30 48.1065%，距離 0.0544pt；基礎率 64.9%；同牌組份額指標已用於 PRED_20261129，故不上調）。\n'
           '- 最大機率：A 與 B 並列（0.35）。\n')
    open(rp, 'w', encoding='utf-8').write(cur + add)
    print('reflections.md appended')
else:
    print('reflections.md already has PRED_20261202')

# ---- memory/2026-12-02.md 追加 ----
mp = 'memory/2026-12-02.md'
cur = open(mp, encoding='utf-8').read()
if '2026-12-02 每日 Meta 分析（補產' not in cur:
    add = ('\n\n## 2026-12-02 每日 Meta 分析（補產，2026-12-02 23:4x） ' + MARK + '\n'
           '- **20:05 的每日 Meta 排程失敗**：minimax Token Plan 額度耗盡（429 Token Plan usage limit reached，'
           'minimax-portal/MiniMax-M3、minimax/MiniMax-M3 兩腿同時爆量，openai/gpt-5.4-mini 腿為路由錯）→ 當日筆記未產出。\n'
           '- **補產方式**：Limitless 每日統計約 19:00-20:05 TPE 之間才翻版，故於翻版後（23:4x）以 scripts/meta_fetch_parse.py 20261202 補抓'
           '（5 個 URL 全 HTTP 200）＋ scripts/analysis_20261202.py（由 analysis_20261201.py 平移一天）解析，'
           '補產 memory/ptcgp_meta_discord_20261202.md（八節，格式與往期一致）。\n'
           '- **環境**：124 錦標賽／13,613 玩家／41,980 對局（較 12-01 +1 場／+70 人／+173 對局／+0.41%，極小增量日）；'
           '全環境加權 AWR 49.0890%（−0.0046pt，N=83,177）；合併頁 222 列 → 204 組、分支 822 條（連續第十四日無新突襲線）；'
           '副牌 17,089 → 17,159（+70，30 組新增／174 組持平／0 組減少 → 副牌只增不減連續第十一日）；'
           '噪音帶 +0.0255／−0.0385pt、σ=0.0118pt（近月最窄）；K=1.2605；C1 新舊卡差距 3.4809pt（12-01 為 3.4709pt）。\n'
           '- **推薦前五（AWR）**：自爆磁怪 53.7089%（−0.0271pt）／超級七夕青鳥 ex 53.3611%（−0.0229pt）／三首惡龍 53.0654%（+0.0041pt）／'
           '蜂女王 ex 52.8307%（+0.0394pt）／胡帕 ex 52.7961%（+0.0027pt）。\n'
           '- **預測鏈補回**：PRED_20261202（檢查日 2026-12-04）寫入 predictions.json 與 reflections.md（三條：'
           '超級噴火龍 Y ex/份額 0.35、蜂女王 ex/份額 0.35、月亮伊布/AWR 0.30；最大機率 A 與 B 並列）。\n'
           '- **缺漏**：無 mu_matrix_20261202_c1.json → 陷阱牌組節不列對位勝率。\n')
    open(mp, 'w', encoding='utf-8').write(cur + add)
    print('memory/2026-12-02.md appended')
else:
    print('memory/2026-12-02.md already has section')
print('DONE')

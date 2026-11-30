# PTCGP Meta 每日報告 2026-11-27（C1 標準賽制） <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->

> **本檔為補寫**：2026-11-27 的每日 job 因 DNS（`EAI_AGAIN api.minimax.io`）失敗，未產出筆記與報告；原始資料（`memory/ptcgp_meta_20261127_*.json`、`mu_matrix_20261127_c1.json`、`mu_report_20261127.json`）已存在，本檔依同一套腳本補算補寫於 **2026-11-29**。資料來源：play.limitlesstcg.com（2026-11-27 20:05 UTC+8 抓取）。本檔為本地完整紀錄，**未發送 Discord**。合併口徑已對跨 set 同名拆列加總（合併頁 208 列 → 190 組）；調整後勝率＝**（勝場＋12）／（總場＋25）**。對位數字全部取自 `memory/mu_report_20261127.json`。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->

## 一、環境總覽 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- C1 標準賽制：**108 錦標賽／11,824 玩家／35,768 對局**（較 11-26：**+2 場／+178 人／+484 對局／+1.37%**）——小增量日。全環境加權 AWR **49.0434%**（+0.0089pt，雙邊計數 N=70,906）。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- 分支 **771 條**（較 11-26 +4）、合併頁 **208 列**（同名加總後 **190 組**）；合併頁新名稱僅 **1 個噪音名稱**（戟脊龍，N=0、1 副）、**零消失名稱**；分支新增 4 條**全部只有 1～3 副、N ≤ 3**（叉字蝠ex 虛吾伊德 N=3、胡帕ex 禿鷹娜 N=2、戟脊龍 帕路奇亞ex N=0、叉字蝠ex 達克萊伊ex N=0）；分支前 40 **零變動** → **環境連續第十日無新突襲線**。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **環境總副牌數 14,478 → 14,760（+282 副）**：190 組中 **48 組新增副牌、141 組持平、0 組減少**。副牌只增不減的紀錄連續**第七日**成立。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **份額噪音帶 +0.1765pt／−0.0822pt**：可比牌組（N≥200，共 41 支）單日份額變動標準差 **0.0485pt**、中位 **+0.0009pt**，最大上升 **+0.1765pt（胡帕 ex）**、最大下降 **−0.0822pt（月亮伊布）**。吸收者：胡帕ex +36（12.77%）、超級七夕青鳥ex +33（11.70%）、超級噴火龍Yex +26（9.22%）、自爆磁怪 +18、三首惡龍 +18、炎帝ex +17；前六吃掉 148／282＝**52.5%**。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- B4a 頁凍結於 210／15,008／38,924，連續**三十一天**未更新。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->

## 二、推薦前五（依調整後勝率；合併口徑，N≥100） <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **1. 三首惡龍**：AWR **54.3548%**（−0.1700pt，全環境第 1）／份額 **3.0277%**／358 副／1,835 對局／999-801-35。壓自爆磁怪 **67.1%**（N=85）、壓超級噴火龍 Y **57.2%**（N=175）、壓蜂女王 ex **53.4%**（N=73）；輸超級七夕青鳥 ex **57.2%**（N=208）、輸胡帕 ex **59.5%**（N=173）。 **份額七連升但 AWR 自 11-26 高點 54.5249% 首次回落 → 擴張仍在繼續、強度已見頂。** <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **2. 超級七夕青鳥 ex**：AWR **53.6379%**（−0.0701pt，全環境第 2）／份額 **10.4871%**／1,240 副／6,476 對局／3475-2826-175。壓超級路卡利歐 ex **69.1%**（N=281）、壓水君 ex **55.1%**（N=397）；輸胡帕 ex **61.7%**（N=566）、輸超級甲賀忍蛙 ex **54.9%**（N=226）。 **份額三連升、N 佔比 9.1332% 升，擴張四要素仍全成立。** <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **3. 自爆磁怪**：AWR **53.5836%**（+0.0221pt，全環境第 3）／份額 **4.8715%**／576 副／2,905 對局／1558-1290-57。壓蜂女王 ex **90.1%**（N=151）、壓超級甲賀忍蛙 ex **69.0%**（N=100）、壓胡帕 ex **58.4%**（N=272）；對三首惡龍只有 **32.6%**（N=98）。 **AWR 止跌微升、份額五連升，但其最大剋星三首惡龍正在擴張。** <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **4. 胡帕 ex**：AWR **53.4083%**（+0.0065pt，全環境第 4）／份額 **8.6773%**／1,026 副／5,403 對局／2887-2396-120。壓超級七夕青鳥 ex **61.7%**（N=566）、壓三首惡龍 **59.5%**（N=173）、壓水君 ex **54.7%**（N=285）；**唯一大剋星蜂女王 ex 75.0%**（N=292）。 **份額八連升且是全環境最大上升者（+0.1765pt），但最大剋星蜂女王 ex 正在退坑。** <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **5. 炎帝 ex**：AWR **53.3602%**（+0.9650pt，全環境第 5）／份額 **1.2009%**／142 副／719 對局／385-318-16。 **份額四連升（+0.1276pt 全環境第二大上升），且 AWR 大漲 +0.9650pt 為全環境最大反彈。** <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->

> 第 6～10 名：蜂女王 ex **52.6882%**（−0.1140pt，N=2,951）、咚咚鼠 ex **51.6867%**（+0.1454pt，N=805）、超級蒂安希 ex 51.1521%（N=409）、水君 ex **50.9916%**（−0.0615pt，N=4,160）、超級路卡利歐 ex 49.9364%（N=3,119）、超級甲賀忍蛙 ex **43.7307%**（−0.0081pt，N=3,213）、超級超夢 X ex 48.1705%（N=2,790）、古劍豹 ex 46.6413%（N=764）。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->

## 三、合併份額前五 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- 超級噴火龍 Y ex **13.2104%**／50.2734%／1,562 副／7,472 對局（Δshare +0.0213pt） <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- 超級七夕青鳥 ex **10.4871%**／53.6379%／1,240 副／6,476 對局（Δshare +0.1230pt） <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- 胡帕 ex **8.6773%**／53.4083%／1,026 副／5,403 對局（Δshare +0.1765pt） <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- 月亮伊布 **7.6286%**／48.2135%／902 副／4,453 對局（Δshare −0.0822pt） <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- 水君 ex **7.3917%**／50.9916%／874 副／4,160 對局（Δshare −0.0615pt） <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->

## 四、三日變化與結構判讀（11-25 → 11-26 → 11-27） <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **胡帕 ex：份額八連升＋當日全環境最大上升者**（份額 8.4466→8.5008→**8.6773%**；AWR 53.3320→53.4017→**53.4083%**；N 佔比 7.4198→7.4878→**7.6199%**）。副牌 +36（吸收濃度 12.77%）。**且其唯一大剋星蜂女王 ex 份額三連降 → 依 11-24 判準「剋星退坑 → AWR 有上行空間」的條件成立。** <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **三首惡龍：份額七連升但 AWR 首次回落**（份額 2.8682→2.9195→**3.0277%**；AWR 54.2874→54.5249→**54.3548%**；N 佔比 2.4276→2.4921→**2.5879%**）。副牌 +18（吸收濃度 6.38%）。 **擴張仍在繼續，但強度自高點回落 → 第一階段（份額擴張）尚未結束、第二階段（強度見頂）已出現訊號。** <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **炎帝 ex：份額與 AWR 雙升**（份額 0.9648→1.0733→**1.2009%**；AWR 53.0000→52.3952→**53.3602%（+0.9650pt 全環境最大反彈）**；N 佔比 0.8379→0.9194→**1.0140%**）。副牌 +17（吸收濃度 6.03%）。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **超級七夕青鳥 ex：份額三連升**（份額 10.3061→10.3641→**10.4871%**；AWR 53.6390→53.7080→**53.6379%**；N 佔比 9.0343→9.1221→**9.1332%**）。副牌 +33（吸收濃度 11.70%）。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **水君 ex：退坑三要素成立**（份額 7.5257→7.4532→**7.3917%（三連降）**；AWR 51.0556→51.0189→**50.9916%**；N 佔比 5.9685→5.9279→**5.8669%** 跌）。副牌 +6（吸收濃度 2.13%）。對位：輸蜂女王 ex **68.7%**（N=211）、輸超級七夕青鳥 ex **55.1%**（N=397）。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **超級甲賀忍蛙 ex：退坑持續**（份額 6.1135→6.0450→**6.0047%（十連降）**；AWR 43.8188→43.7383→**43.7307%**；N 佔比 4.5959→4.5539→**4.5314%** 跌）。副牌 +6（吸收濃度 2.13%）。對位：輸蜂女王 ex **79.6%**（N=103）、輸自爆磁怪 **69.0%**（N=100）、輸超級雷電獸 ex **71.1%**（N=97）、輸水君 ex **68.3%**（N=167）。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **咚咚鼠 ex：份額七連升**（份額 1.3157→1.3739→**1.4039%**；AWR 51.3123→51.5413→**51.6867%（+0.1454pt）**；N 佔比 1.0739→1.1238→**1.1353%**）。副牌 +6。**但對自爆磁怪只有 13.5%（N=37）→ 低品質擴張。** <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **月亮伊布：份額三連降、AWR 持平**（份額 7.8064→7.7108→**7.6286%**；AWR 48.2836→48.1879→**48.2135%**；N 佔比 6.4158→6.3554→**6.2801%** 跌）。副牌 +4。 **純份額外流型。** <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **環境連續第十日無新突襲線**：合併頁 1 個噪音新名稱（戟脊龍 N=0）、零消失；分支新增 4 條全部 ≤3 副；分支前 40 零變動。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->

## 五、新卡／規則影響 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- 含 C1 新卡 **45.9747%／46.8632%**（N=25,750）vs 不含新卡 **78.8574%／50.2866%**（N=45,156），差距 **3.4234pt**（11-26 為 3.4163）→ **差距連續擴大**。含新卡份額續跌（46.1365→**45.9747%**）、AWR 續跌（46.8650→**46.8632%**）。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- HP 分桶：130–160HP **50.53%**（份額 46.28%）＞ 170–200HP 49.03%（38.22%）＞ 210+HP 47.81%（21.58%）＞ ≤120HP **46.98%**（16.87%）。**厚度稅連續第二十天成立**；240HP 超級快龍 ex **35.3191%**、240HP 超級班基拉斯 ex 43.1973% 是極端值。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- 族群 AWR 排行（11-27）：龍／惡系 **51.2910%**（32.67%）、火／超能系 49.1525%（22.45%）、電系 **49.7732%**（14.61%）、其他 48.4676%（10.52%）、格鬥／草／鋼系 47.6959%（11.79%）、超能系 **47.9567%**（8.41%）、水系 **47.3227%**（20.27%）、一般／妖精系 **44.3058%**（2.36%）、火箭隊系 **40.4192%**（0.66%）、飛行系 **39.0492%**（1.09%）。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- 今日無規則變更。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->

## 六、陷阱牌組 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **超級甲賀忍蛙 ex**（6.0047%／43.7307%，低於大盤 5.31pt）：十連降。輸蜂女王 ex **79.6%**（N=103）、輸自爆磁怪 **69.0%**（N=100）、輸超級雷電獸 ex **71.1%**（N=97）、輸水君 ex **68.3%**（N=167）、輸胡帕 ex **56.0%**（N=184）；唯一贏局是壓超級七夕青鳥 ex **54.9%**（N=226）。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **咚咚鼠 ex**（1.4039%／51.6867%）：**對自爆磁怪只有 13.5%（N=37）** → 對位陷阱；壓蜂女王 ex 78.8%（N=33）、壓胡帕 ex 65.7%（N=73）。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **古劍豹 ex**（1.3786%／46.6413%，低於大盤 2.40pt）：輸超級七夕青鳥 ex **72.7%**（N=110）、輸蜂女王 ex **69.7%**（N=33）、輸胡帕 ex **55.0%**（N=69）；壓水君 ex **59.6%**（N=42）、壓自爆磁怪 **56.5%**（N=39）。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **超級快龍 ex**（0.9049%／**35.3191%**，低於大盤 13.72pt，240HP）：**全環境最差**。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **超級超夢 X ex**（4.7700%／48.1705%，低於大盤 0.87pt）：輸超級七夕青鳥 ex **63.7%**（N=215）、輸胡帕 ex **52.3%**（N=191）；壓蜂女王 ex **69.3%**（N=101）。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **超級盔甲鳥 ex**（0.9811%／43.3164%）、**超級班基拉斯 ex**（1.6238%／43.1973%，240HP）、**皮卡丘 ex**（2.4442%／44.4285%，120HP）、**長耳兔**（1.3955%／46.8005%）、**超級蜥蜴王 ex**（2.5626%／49.5370%）、**超級火焰雞 ex**（0.9388%／45.4733%）、**雷伊布 ex**（37.5887%）、**超級耿鬼 ex**（37.4269%）、**超級大比鳥 ex**（38.0682%）、**超級沙奈朵 ex**（39.1608%）、**火箭隊慢朝 ex／鬃岩狼人 ex**（39.1813%）、**索爾迦雷歐ex**（35.8025%）、**愛管侍ex**（37.6471%）。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->

## 七、預測驗證 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- 本日為**補寫**，PRED_20261125（原定 11-27 檢查）的正式驗證已於 2026-11-29 一併完成（見 `memory/ptcgp_meta_discord_20261129.md` 第七節：PRED_20261125 → 1/3）。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->

## 八、新預測 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- 本日**未建立新預測**（每日 job 於抓取後失敗）。下一輪預測 PRED_20261126 的檢查日為 2026-11-28，同樣因 11-28 job 中斷而逾期，已於 2026-11-29 補驗（→ 1/3）。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->

## 九、流程紀錄 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- 本檔於 **2026-11-29** 補寫；使用的腳本：`scripts/daycard_20261129.py`、`scripts/groups_20261129.py`、`scripts/summary_20261129.py`（皆為合併口徑、跨日可比）；原始資料 `memory/ptcgp_meta_20261127_std{,_comb}.json`、`memory/mu_report_20261127.json`。對位數字直接取自 `mu_report_20261127.json`，未手寫。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->

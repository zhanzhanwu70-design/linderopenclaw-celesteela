# PTCGP Meta 每日報告 2026-11-28（C1 標準賽制） <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->

> **本檔為補寫**：2026-11-28 的每日 job（09c7940b）雖回 ok，但流程中斷未寫出筆記與報告；原始資料（`memory/ptcgp_meta_20261128_*.json`、`mu_matrix_20261128_c1.json`、`mu_report_20261128.json`）已存在，本檔依同一套腳本補算補寫於 **2026-11-29**。資料來源：play.limitlesstcg.com（2026-11-28 20:05 UTC+8 抓取）。本檔為本地完整紀錄，**未發送 Discord**。合併口徑已對跨 set 同名拆列加總（合併頁 213 列 → 195 組）；調整後勝率＝**（勝場＋12）／（總場＋25）**。對位數字全部取自 `memory/mu_report_20261128.json`。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->

## 一、環境總覽 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- C1 標準賽制：**113 錦標賽／12,525 玩家／38,232 對局**（較 11-27：**+5 場／+701 人／+2,464 對局／+6.89%**）——**大增量日**（11-27 為 +484／+282）。全環境加權 AWR **49.0448%**（+0.0014pt，雙邊計數 N=75,773）。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- 分支 **785 條**（較 11-27 +14）、合併頁 **213 列**（同名加總後 **195 組**）；合併頁**新名稱 5 個全部是噪音**（太陽伊布ex N=6、露奈雅拉ex N=4、吼鯨王 N=3、風妖精ex N=3、大劍鬼 N=2，全部只有 1 副）、**零消失名稱**；分支前 40 **進 1 退 1**（進：三首惡龍 超級勾魂眼ex；退：雷公ex 巴布土撥）→ **環境連續第十一日無新突襲線**。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **環境總副牌數 14,760 → 15,666（+906 副）**：195 組中 **70 組新增副牌、120 組持平、0 組減少**。副牌只增不減的紀錄連續**第八日**成立。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **份額噪音帶 +0.4039pt／−0.3312pt（近月最大噪音帶）**：可比牌組（N≥200，共 42 支）單日份額變動標準差 **0.1184pt**（11-27 為 0.0485pt）、中位 **−0.0163pt**，最大上升 **+0.4039pt（炎帝 ex）**、最大下降 **−0.3312pt（月亮伊布）**。吸收者：胡帕ex +102（11.26%）、超級七夕青鳥ex +100（11.04%）、超級噴火龍Yex +94（10.38%）、炎帝ex +59（6.51%）、自爆磁怪 +49（5.41%）；前五吃掉 404／906＝**44.6%**。 **大增量日 → 份額變動被稀釋放大，所有門檻距離在這天不可直接套用。** <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- B4a 頁凍結於 210／15,008／38,924，連續**三十二天**未更新。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->

## 二、推薦前五（依調整後勝率；合併口徑，N≥100） <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **1. 三首惡龍**：AWR **53.7921%**（−0.5627pt，全環境第 1）／份額 **3.2255%**／404 副／2,111 對局／1137-932-42。壓自爆磁怪 **67.1%**（N=85）、壓超級噴火龍 Y **57.2%**（N=175）、壓蜂女王 ex **53.4%**（N=73）；輸超級七夕青鳥 ex **57.2%**（N=208）、輸胡帕 ex **59.5%**（N=173）。 **份額八連升（+0.1978pt）但 AWR 單日重挫 −0.5627pt，是全環境最大跌幅 → 「份額擴張、強度見頂」在今日正式成立。** <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **2. 自爆磁怪**：AWR **53.3984%**（−0.1853pt，全環境第 2）／份額 **4.9900%**／625 副／3,153 對局／1685-1409-59。壓蜂女王 ex **90.1%**（N=151）、壓超級甲賀忍蛙 ex **69.0%**（N=100）、壓胡帕 ex **58.4%**（N=272）；對三首惡龍只有 **32.6%**（N=98）。 **AWR 續跌但幅度小於三首惡龍，份額反而升到近月高點 → 典型的「剋星退坑、收割方受益」訊號。** <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **3. 超級七夕青鳥 ex**：AWR **53.3730%**（−0.2649pt，全環境第 3）／份額 **10.6986%**／1,340 副／7,031 對局／3754-3085-192。壓超級路卡利歐 ex **69.1%**（N=281）、壓水君 ex **55.1%**（N=397）；輸胡帕 ex **61.7%**（N=566）、輸超級甲賀忍蛙 ex **54.9%**（N=226）。 **份額大漲 +0.2115pt 但 AWR 大跌 −0.2649pt → 「份額型擴張」與「強度」脫鉤。** <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **4. 炎帝 ex**：AWR **53.1725%**（−0.1877pt，全環境第 4）／份額 **1.6048%**／201 副／1,094 對局／583-485-26。 **份額單日暴增 +0.4039pt（全環境最大上升），但 AWR 同步 −0.1877pt → 低品質擴張。** <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **5. 胡帕 ex**：AWR **52.9196%**（−0.4887pt，全環境第 5）／份額 **9.0060%**／1,128 副／5,969 對局／3160-2683-126。壓超級七夕青鳥 ex **61.7%**（N=566）、壓三首惡龍 **59.5%**（N=173）、壓水君 ex **54.7%**（N=285）；**唯一大剋星蜂女王 ex 75.0%**（N=292）。 **份額單日 +0.3287pt 但 AWR −0.4887pt（全環境第二大跌幅）→ 擴張與降級同時發生。** <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->

> 第 6～10 名：蜂女王 ex **52.7718%**（+0.0836pt，N=3,204）、咚咚鼠 ex **51.3426%**（−0.3441pt，N=906）、超級蒂安希 ex 51.1983%（N=434）、水君 ex **51.1076%**（+0.1160pt，N=4,399）、密勒頓 ex 51.0230%（N=734）、超級雷電獸 ex 50.4567%（N=1,836）、超級噴火龍 Y ex 50.2882%（N=7,955）、超級路卡利歐 ex 50.2556%（N=3,300）、長耳兔 46.9314%（N=806）、古劍豹 ex 46.0187%（N=829）。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->

## 三、合併份額前五 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- 超級噴火龍 Y ex **13.2216%**／50.2882%／1,656 副／7,955 對局（Δshare +0.0112pt） <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- 超級七夕青鳥 ex **10.6986%**／53.3730%／1,340 副／7,031 對局（Δshare +0.2115pt） <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- 胡帕 ex **9.0060%**／52.9196%／1,128 副／5,969 對局（Δshare +0.3287pt） <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- 月亮伊布 **7.2974%**／48.1824%／914 副／4,514 對局（Δshare **−0.3312pt**） <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- 水君 ex **7.2894%**／51.1076%／913 副／4,399 對局（Δshare −0.1023pt） <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->

## 四、三日變化與結構判讀（11-26 → 11-27 → 11-28） <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **三首惡龍：份額八連升但 AWR 單日重挫（擴張見頂訊號）**（份額 2.9195→3.0277→**3.2255%**；AWR 54.5249→54.3548→**53.7921%**；N 佔比 2.4921→2.5879→**2.7860%**）。副牌 +46（吸收濃度 5.08%）。 **AWR −0.5627pt 是全環境最大單日跌幅，而份額創近月新高 → 兩者反向。** <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **自爆磁怪：份額升至近月高點、強度同步下滑**（份額 4.7914→4.8715→**4.9900%**；AWR 53.5615→53.5836→**53.3984%**；N 佔比 4.0992→4.0970→**4.1611%**）。副牌 +49（吸收濃度 5.41%）。 **其最大剋星三首惡龍今日 AWR 重挫 → 「剋星退坑 → 收割方受益」訊號成立。** <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **超級七夕青鳥 ex：份額 +0.2115pt、AWR −0.2649pt**（份額 10.3641→10.4871→**10.6986%**；AWR 53.7080→53.6379→**53.3730%**；N 佔比 9.1221→9.1332→**9.2790%**）。副牌 +100（吸收濃度 11.04%）。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **胡帕 ex：份額 +0.3287pt、AWR −0.4887pt（擴張與降級同時發生）**（份額 8.5008→8.6773→**9.0060%**；AWR 53.4017→53.4083→**52.9196%**；N 佔比 7.4878→7.6199→**7.8775%**）。副牌 +102（吸收濃度 11.26%）。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **炎帝 ex：份額單日 +0.4039pt 為全環境最大上升**（份額 1.0733→1.2009→**1.6048%**；AWR 52.3952→53.3602→**53.1725%**；N 佔比 0.9194→1.0140→**1.4438%**）。副牌 +59（吸收濃度 6.51%）。 **但 AWR 同步下跌 → 低品質擴張，需分支拆解確認是否為 Charizard 殼。** <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **月亮伊布：份額單日 −0.3312pt 為全環境最大跌幅**（份額 7.7108→7.6286→**7.2974%**；AWR 48.1879→48.2135→**48.1824%**；N 佔比 6.3554→6.2801→**5.9573%** 跌）。副牌 +4。 **AWR 完全持平 → 純份額外流，不是強度崩壞。** <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **水君 ex：退坑四要素成立**（份額 7.4532→7.3917→**7.2894%（四連降）**；N 佔比 5.9279→5.8669→**5.8055%** 跌；AWR 51.0189→50.9916→**51.1076%（+0.1160pt 回升）**）。副牌 +39（吸收濃度 4.30%）。 **AWR 反而回升 → 退坑是份額層面的，不是強度崩壞。** <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **咚咚鼠 ex：份額續升但 AWR −0.3441pt**（份額 1.3739→1.4039→**1.4850%**；AWR 51.5413→51.6867→**51.3426%**；N 佔比 1.1238→1.1353→**1.1957%**）。副牌 +20（吸收濃度 3.08%）。 **對自爆磁怪僅 13.5%（N=37）→ 低品質擴張。** <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **古劍豹 ex：份額續升但 AWR −0.6226pt**（份額 1.3567→1.3786→**1.4132%**；AWR 46.6754→46.6413→**46.0187%**）。副牌 +14。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **超級甲賀忍蛙 ex：退坑持續**（份額 6.0450→6.0047→**5.8603%（十一連降）**；AWR 43.7383→43.7307→**43.8763%（+0.1456pt 回補）**；N 佔比 4.5539→4.5314→**4.4066%** 跌）。副牌 +24（吸收濃度 2.65%）。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **環境連續第十一日無新突襲線**：合併頁 5 個新名稱全部 1 副且 N ≤ 6；分支前 40 進 1 退 1。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->

## 五、新卡／規則影響 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- 含 C1 新卡 **45.1742%／46.8411%**（N=26,883）vs 不含新卡 **79.9052%／50.2566%**（N=48,890），差距 **3.4155pt**（11-27 為 3.4234、11-26 為 3.4163）→ 差距持平偏縮。含新卡份額續跌（45.9747→**45.1742%**）、AWR 續跌（46.8632→**46.8411%**）。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- HP 分桶：130–160HP **50.44%**（份額 47.23%）＞ 170–200HP 49.05%（38.02%）＞ 210+HP 47.85%（21.44%）＞ ≤120HP **47.00%**（16.50%）。**厚度稅連續第二十一天成立**；240HP 超級快龍 ex **35.5828%**、240HP 超級班基拉斯 ex 42.6596% 是極端值。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- 族群 AWR 排行（11-28）：龍／惡系 **51.0343%**（33.29%）、火／超能系 49.2699%（22.75%）、電系 **49.7978%**（14.62%）、其他 48.4669%（10.68%）、格鬥／草／鋼系 47.8602%（11.60%）、水系 **47.4223%**（20.04%）、超能系 **47.8191%**（8.10%）、一般／妖精系 **44.4195%**（2.31%）、火箭隊系 **40.7625%**（0.64%）、飛行系 **38.7687%**（1.05%）。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- 今日無規則變更。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->

## 六、陷阱牌組 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **超級甲賀忍蛙 ex**（5.8603%／43.8763%，低於大盤 5.17pt）：十一連降。輸蜂女王 ex **79.6%**（N=103）、輸自爆磁怪 **69.0%**（N=100）、輸超級雷電獸 ex **71.1%**（N=97）、輸水君 ex **68.3%**（N=167）；唯一贏局是壓超級七夕青鳥 ex **54.9%**（N=226）。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **咚咚鼠 ex**（1.4850%／51.3426%）：**對自爆磁怪只有 13.5%（N=37）** → 對位陷阱；壓蜂女王 ex 78.8%（N=33）、壓胡帕 ex 65.7%（N=73）。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **古劍豹 ex**（1.4132%／46.0187%，低於大盤 3.03pt）：輸超級七夕青鳥 ex **72.7%**（N=110）、輸蜂女王 ex **69.7%**（N=33）、輸胡帕 ex **55.0%**（N=69）；壓水君 ex **59.6%**（N=42）。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **超級快龍 ex**（0.8782%／**35.5828%**，低於大盤 13.46pt，240HP）：**全環境最差（N≥300 內）**。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **超級超夢 X ex**（4.6148%／48.1070%，低於大盤 0.94pt）：輸超級七夕青鳥 ex **63.7%**（N=215）、輸胡帕 ex **52.3%**（N=191）。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- **沙暴龍 ex**（33.3333%）、**索爾迦雷歐ex**（36.0465%）、**洛托姆ex**（36.5854%）、**超級耿鬼 ex**（37.4269%）、**愛管侍ex**（37.6471%）、**超級大比鳥 ex**（38.0682%）、**雷伊布ex**（38.3648%）、**超級沙奈朵ex**（38.8704%）、**超級勾魂眼ex**（38.9831%）、**超級盔甲鳥 ex**（43.6597%）、**超級班基拉斯 ex**（42.6596%，240HP）、**皮卡丘 ex**（44.4053%，120HP）、**長耳兔**（46.9314%）、**超級蜥蜴王 ex**（49.4589%）。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->

## 七、預測驗證 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- 本日為**補寫**。PRED_20261126（原定 11-28 檢查）的正式驗證已於 2026-11-29 補做（見 `memory/ptcgp_meta_discord_20261129.md` 第七節：PRED_20261126 → 1/3）。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->

## 八、新預測 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- 本日**未建立新預測**（每日 job 流程中斷）。下一輪預測為 PRED_20261129（檢查日 2026-12-01），已於 2026-11-29 建立。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->

## 九、流程紀錄 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->
- 本檔於 **2026-11-29** 補寫；使用的腳本：`scripts/daycard_20261129.py`、`scripts/groups_20261129.py`、`scripts/summary_20261129.py`；原始資料 `memory/ptcgp_meta_20261128_std{,_comb}.json`、`memory/mu_report_20261128.json`。對位數字直接取自 `mu_report_20261128.json`，未手寫。 <!-- project: github.com/zhanzhanwu70-design/linderopenclaw-celesteela -->

# Kwok's Science Lab

國中理化互動教學網站，透過 GitHub Pages 發布：<https://cwkuo99.github.io/test/>

## 網站地圖

| 檔案 | 主題 | localStorage 鍵或前綴 |
| --- | --- | --- |
| `index.html` | 首頁與教學頁入口 | — |
| `atomic.html` | 原子模型演進 | — |
| `color_lab.html` | 光與顏色實驗室 | `colorlab-` |
| `equation_balancer.html` | 化學反應式平衡 | — |
| `exam_review_g8.html` | 八年級自然段考複習 | `sci8-` |
| `game_periodtable.html` | 週期表神射手 | `periodic_game_scores`（舊鍵） |
| `game_rain.html` | 元素雨 | `element_rain_`（現用鍵：`element_rain_local_scores`） |
| `game_shoot.html` | 週期表射擊訓練 | — |
| `heat_book.html` | 第五章溫度與熱課本統整 | `heatbook-` |
| `heat_lab.html` | 第五章溫度與熱探究 | `heatlab-` |
| `heat_power.html` | 火力與燒杯水當量 | `heatpow-` |
| `mass_vs_weight.html` | 質量與重量 | — |
| `matter_hub.html` | 第六章物質的基本結構學習站 | `matterhub-` |
| `matter_lab.html` | 第六章物質的基本結構互動 | `matterlab-` |
| `atom_history.html` | 6-3 原子的證據（科學史實驗） | `atomhist-` |
| `mole_hub.html` | 粒子觀與莫耳 | — |
| `optics_lab.html` | 光的探究實驗室 | `optics-`、`optlab-` |
| `optics_lens_3d.html` | 凸透鏡成像 2D／3D | — |
| `redox_activity.html` | 氧化還原互動教學 | — |
| `sound_lab.html` | 聲音模擬實驗室 | `soundlab-` |
| `top_loading_balance.html` | 上皿天平互動實驗 | — |
| `volume_and_density.html` | 密度與體積探究 | — |
| `students/` | 學生作品頁 | `sciUltraS`（舊鍵） |

完整 localStorage 登記與內容規範以 [CLAUDE.md](CLAUDE.md) 為準。

## 本機預覽

網站是純靜態 HTML，不需安裝套件或打包。在 repo 根目錄執行：

```sh
python3 -m http.server 8000
```

接著開啟 <http://localhost:8000/>。使用 CDN 的頁面需要網路連線。

## 維護工具

檢查首頁連結、儲存鍵前綴、教師版標記、viewport、重複 id，以及可辨識的 JavaScript 語法：

```sh
python3 scripts/check.py
```

commit 前應為 **0 個 ERROR**；WARN 需要人工判斷。localStorage 靜態掃描可辨認字串常數、簡單前綴組合和方括號存取，並比對 CLAUDE.md 的前綴登記表（沒登記或頁面不符都是 ERROR）；經 helper function 或更複雜運算形成的鍵會列為 WARN，要人工核對。標記檢查能抓到殘留標記，抓不到沒有標記的教師內容。

從 repo 外的教師版產生學生版：

```sh
python3 scripts/build_student.py <教師版.html> <學生版.html>
```

教師內容要先依 [CLAUDE.md](CLAUDE.md) 加標記；未加標記的內容無法由腳本辨認。

## 發佈流程

依 [CLAUDE.md](CLAUDE.md) 的規範檢視變更；版面至少檢查 390px 和 1280px，並確認瀏覽器 console 沒有錯誤。推送前同步 main：

```sh
git fetch origin main
git merge-base --is-ancestor origin/main HEAD && echo "已包含 main，不必 rebase" || git rebase origin/main
```

分支裡有 merge commit 時不要 rebase，改用 `git merge origin/main`（詳見 [CLAUDE.md](CLAUDE.md)）。

合併到 main 後，GitHub Pages 通常約一分鐘更新。

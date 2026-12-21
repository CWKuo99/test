# Kwok's Science Lab

國中理化互動教學網站，以 GitHub Pages 發布。

網站網址：<https://cwkuo99.github.io/test/>

## 從哪裡開始

- `index.html`：網站首頁與教學頁入口。新增網頁時，也要在首頁加入對應卡片。
- 根目錄的 `*.html`：各主題的獨立教學或互動頁面。
- `students/`：學生作品頁。公開前請確認沒有學生個資或未經同意的署名。
- `scripts/check.py`：檢查首頁連結、localStorage 前綴、教師版標記、viewport、重複 id 和 JavaScript 語法。
- `scripts/build_student.py`：從 repo 外的教師版產生可公開的學生版。
- `CLAUDE.md`：完整的內容安全、程式慣例與交付規範；修改頁面前請先讀。

網站是純靜態檔案，不需要安裝套件或打包。樣式和程式目前直接寫在各 HTML 頁面中。

## 本機預覽

在 repo 根目錄啟動 Python 靜態伺服器：

```sh
python3 -m http.server 8000
```

接著開啟 <http://localhost:8000/>。使用 CDN 的頁面需要網路連線。

## 日常維護流程

1. 先確認要修改的頁面，以及改動會不會影響首頁連結、共用資料或其他互動。
2. 公開 repo 只放學生版內容。教師版、答案、學生個資和未授權素材不可加入。
3. 新增或修改 localStorage 時，使用 `CLAUDE.md` 登記表以外的專屬前綴，並讓儲存失敗時頁面仍可使用。
4. 新增頁面時，在 `index.html` 加上入口卡片。
5. 依 `CLAUDE.md` 執行網站檢查，並檢視手機與桌面版面。
6. 一個 commit 聚焦一項變更，訊息使用「頁面：做了什麼」格式。

## 相關指引

本 README 是快速入口。若與 `CLAUDE.md` 的詳細規範有出入，以 repo 維護規範為準。

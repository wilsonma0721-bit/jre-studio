# JRE 研習室

[研習室](https://jre-wilson.pages.dev/)　·　[模擬題與範文](https://jre-wilson.pages.dev/#cases)　·　[時事研習](https://jre-wilson.pages.dev/#fresh)　·　[全年公報庫](https://jre-wilson.pages.dev/press/)　·　[政策文件備份](archive/README.md)　·　[自動更新紀錄](https://github.com/wilsonma0721-bit/jre-studio/actions/workflows/refresh.yml)

香港聯合招聘考試的非官方個人研習工具。八週課程以房屋、照顧、減廢、交通、青年就業、旅遊、融資和數碼共融為題。每週練習讀表、核對來源、撰寫中英文答卷和重寫。模考重新配搭練習題，兩題共用 180 分鐘。字數、提示及自評均供研習，未經官方評分或認可。正式要求以[公務員事務局說明](https://www.csb.gov.hk/tc_chi/recruit/exammat/353.html)為準。

## 找題、續寫和查資料

手機底欄可前往「本週」「時事」「題庫」「覆盤」，其餘工具放在「更多」。按首頁的週次可選另一個議題。寫作時切到「對照」可分別捲動題目和答卷。桌面版可直接跳至英文資料 A、B、C。最近編輯的草稿可從首頁或「覆盤」開啟。草稿與進度只存在目前瀏覽器，換裝置或換網址前請下載學習備份。

按放大鏡、⌘K 或 Ctrl+K 可搜尋週課、模擬題和時事索引。搜尋結果底部可帶着關鍵詞前往全年公報庫，在庫內勾選「包括正文」搜尋全文。研習室的題庫、週課、語言與寫作模式可透過網址重開，分享網址不會附上個人答案。公報庫的搜尋網址會包含查詢詞。

## 六套獨立模擬題

[題庫](https://jre-wilson.pages.dev/#cases)另有六份英文個案和六題中文政策論述。每題有判斷題、取材示例、改句、完整範文、逐段批註和變式題。可從[暴雨預警個案](https://jre-wilson.pages.dev/#cases/1/en/task)開始，寫完再看拆題及範文。中文題的資料卡可自行展開，附公報或審計署原文及備份。模擬機構和英文數據均屬虛構。答卷及筆記存在目前的瀏覽器，請在「覆盤」備份或在題內匯出 Markdown。

題目收錄在 [data/cases.json](data/cases.json)，進入題庫時才讀取。這組題目固定保留，獨立於每日時事更新。請保持現有題目順序，以免個人草稿與題目錯配。發布前會驗證中英文試題、範文及引文對應的公報編號或審計報告頁碼。

## 每週三小時，怎樣用新資料？

在「時事」選一項材料，把本週查證時段內的 15 分鐘分成三段。先找原文數字及限制，再用中文回應不同意見，最後用四五句英文寫給主管。按「我的時事筆記」回看，也可以下載 Markdown。原來八週的教材會固定保留，方便對照新舊政策。時事題按標題及議題選配，相關材料和自擬練習需自行核實，沒有自動判卷。

## 自動更新與保存

- 主倉庫已合併原來的公報庫及其提交歷史。[公報資料夾](press/公報/)按年、月分開，有配對時在同一份 Markdown 上中文下英文。找不到官方對照時只列實有語言。從 2026 年起收錄，詳見[公報說明](press/使用說明.md)。
- [GitHub Actions](.github/workflows/refresh.yml) 按香港時間每日約 06:17、18:17 核對即日、前一日和缺漏日期，接着讀取新一年度施政報告、附篇、預算案演辭、審計署報告章節、立法會質詢和十組 RSS。排程可延遲。時事頁顯示最近 94 日公報及持續累積的政策索引。異常時保留舊檔，見[來源狀態](current/sources.json)及[需重試文件](archive/retry.json)。
- [文件清單](current/manifest.json)按去除頁碼的網址去重。優先保存新文件，網頁及 PDF 依網址分批重查，週期分別為 14、120 天。網頁轉純文字，PDF 依頁抽取，部分文字層不足者另附原檔。圖表、圖像、附件及修訂須查原件。僅作非商業研習，各文件均列明來源。參閱[施政報告](https://www.policyaddress.gov.hk/2026/tc/notices.html)、[財政預算案](https://www.budget.gov.hk/2026/chi/important.html)及[審計署](https://www.aud.gov.hk/chi/notices/notices.htm)告示。
- [立法會](https://www.legco.gov.hk/tc/general/disclaimer.html)、[政府一站通](https://www.gov.hk/tc/about/copyright.htm)等的個人研習副本由私人備份庫另行處理，香港時間約 07:21、19:21 核對同一清單，網站不發布這些副本。媒體資料保留[研習摘要](updates/special.json)及來源。
- 推送至 main 或排程完成後會自動發佈 [GitHub Pages](https://wilsonma0721-bit.github.io/jre-studio/)。[Cloudflare Pages](updates/cloudflare.mjs) 從已發佈版本自動更新，採用短期快取。若來源暫時不可用，改讀上次用 Wrangler 上傳的靜態副本。部分變更需等待快取更新。可比對 [Cloudflare 版本](https://jre-wilson.pages.dev/version.json) 與 [GitHub 版本](https://wilsonma0721-bit.github.io/jre-studio/version.json)。網站只發佈閱讀所需的資料及月度全文，不會部署任何私人筆記。
- 若需手動重建 Cloudflare 備用副本，可在已登入 Wrangler 的終端依次執行 `python3 updates/stage.py`、`cp updates/cloudflare.mjs _site/_worker.js`、`wrangler pages deploy _site --project-name jre-wilson --branch main`。日常更新無須在電腦執行這些步驟。

## 使用及保存

- 無須註冊。瀏覽器在本機儲存草稿、進度、詞卡、筆記及收藏。沒有帳戶同步。GitHub Pages 和 Cloudflare 是不同網域。要轉移記錄，可在原網站「覆盤」下載學習備份，再到新網站「覆盤」還原。還原會取代新網站的進度。外部連結和 GitHub Pages 由相應網站提供。
- 可在公報檢索頁匯出語料，再在研習室載入 JSONL。匯入的正文只在當前分頁使用，按公報編號略過重複記錄。
- 全文搜尋首次使用時讀取整份選讀庫。用流動數據時可先按標題搜尋。
- 透過本機 HTTP 靜態伺服器亦可測試。於專案目錄執行 `python3 -m http.server 8080 --bind 127.0.0.1`，瀏覽 `http://127.0.0.1:8080/`。

## 資料來源與範圍

政策索引於 2027 年 1 月 1 日整理，涵蓋 [2026 年施政報告](https://www.policyaddress.gov.hk/2026/tc/policy.html)、[附篇](https://www.policyaddress.gov.hk/2026/tc/supplement.html)、[2026–27 財政預算案演辭](https://www.budget.gov.hk/2026/chi/speech.html)、[審計署](https://www.aud.gov.hk/chi/pubpr_arpt/subj.htm)的主題索引、[政府一站通](https://www.gov.hk/tc/residents/government/publication/consultation/archives.htm)的部分諮詢項目，以及各課專題資料。索引一項可對應一組段落、一頁或一個來源。標籤由關鍵詞初選。課程逐項連回政府部門、立法會、統計及媒體原文。報章只提供摘要和連結，部分原文可能設閱讀限制。收錄日期後的變更請核實原頁。

公報資料來自香港特別行政區政府新聞處經 [DATA.GOV.HK](https://data.gov.hk/tc-data/dataset/hk-isd-gnmis-gnmis) 提供的中英新聞公報 RSS 及歷史存檔。香港特區政府及有關機構為原資料的知識產權擁有人。請參閱[資料使用條款](https://data.gov.hk/tc/terms-and-conditions)。本庫將 2026 年其中 989 份雙語稿按官方連結配對，轉為純文字並加上研習標籤。附件、表格及修訂以原文為準。研習題、案例改寫及解題建議均獨立編寫。英文模擬城市、統計及政策提議均為虛構。

## 怎樣辨認更新成功

每輪先由一台 GitHub 執行機核對立法會質詢及十組 RSS，資料不全才由另一台重試。立法會質詢接口若沒有送出完整憑證鏈，客戶端可使用[香港郵政簽發的中繼憑證](https://www1.ecert.gov.hk/root/ecert_ssl_ca_3-17.crt)，仍須由系統信任的根憑證驗證。

來源暫時無法讀取會在「時事 → 查看更新與備份」與 GitHub Actions 摘要中提示，並保留上次完整核對時間。採集、發布、兩站驗證分開顯示。每次執行檢查所有已收錄的公報與備份校驗值、月份快取和練習引用。完整性檢查失敗會停止發布。發布後會讀取兩個網址的版本號、公報統計及時事索引，等待短暫快取更新。如驗證過後兩站仍不一致，驗證工作會報錯。

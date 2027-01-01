# JRE 研習室

[開啟研習室](https://wilsonma0721-bit.github.io/jre-studio/) · [香港政府新聞公報檢索](https://wilsonma0721-bit.github.io/jre-studio/press/)

香港聯合招聘考試的非官方個人研習工具。八週課程以房屋、照顧、減廢、交通、青年就業、旅遊、融資和數碼共融為題。每週練習讀表、核對來源、撰寫中英文答卷和重寫。模考重新配搭練習題，兩題共用 180 分鐘。字數、提示及自評均供研習，未經官方評分或認可。正式要求以[公務員事務局說明](https://www.csb.gov.hk/tc_chi/recruit/exammat/353.html)為準。

## 使用及保存

- 無須註冊。瀏覽器在本機儲存草稿、進度、詞卡、筆記及收藏。沒有帳戶同步。清除網站資料前可在「覆盤」下載備份。外部連結和 GitHub Pages 由相應網站提供。
- 可在公報檢索頁匯出語料，再在研習室載入 JSONL。匯入的正文只在當前分頁使用，按公報編號略過重複記錄。
- 全文搜尋首次使用時讀取整份選讀庫。用流動數據時可先按標題搜尋。
- 透過本機 HTTP 靜態伺服器亦可測試。於專案目錄執行 `python3 -m http.server 8080 --bind 127.0.0.1`，瀏覽 `http://127.0.0.1:8080/`。

## 資料來源與範圍

政策索引於 2027 年 1 月 1 日整理，涵蓋 [2026 年施政報告](https://www.policyaddress.gov.hk/2026/tc/policy.html)、[附篇](https://www.policyaddress.gov.hk/2026/tc/supplement.html)、[2026–27 財政預算案演辭](https://www.budget.gov.hk/2026/chi/speech.html)、[審計署](https://www.aud.gov.hk/chi/pubpr_arpt/subj.htm)的主題索引、[政府一站通](https://www.gov.hk/tc/residents/government/publication/consultation/archives.htm)的部分諮詢項目，以及各課專題資料。索引一項可對應一組段落、一頁或一個來源。標籤由關鍵詞初選。課程逐項連回政府部門、立法會、統計及媒體原文。報章只提供摘要和連結，部分原文可能設閱讀限制。收錄日期後的變更請核實原頁。

公報資料來自香港特別行政區政府新聞處經 [DATA.GOV.HK](https://data.gov.hk/tc-data/dataset/hk-isd-gnmis-gnmis) 提供的中英新聞公報 RSS 及歷史存檔。香港特區政府及有關機構為原資料的知識產權擁有人。請參閱[資料使用條款](https://data.gov.hk/tc/terms-and-conditions)。本庫將 2026 年其中 989 份雙語稿按官方連結配對，轉為純文字並加上研習標籤。附件、表格及修訂以原文為準。研習題、案例改寫及解題建議均獨立編寫。英文模擬城市、統計及政策提議均為虛構。

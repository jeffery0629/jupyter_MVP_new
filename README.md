# AI 系統架構設計｜Windows 學生版 v1.2.5

## [下載模組一至四學生整合包（ZIP）](https://github.com/jeffery0629/jupyter_MVP_new/releases/download/aisaclass-v1.2.5/aisaclass-student-windows-v1.2.5.zip)

只要下載這一份 ZIP。內含四份學生講義（共 192 頁）、七堂課參考課程表、課前準備通知和 aisaclass 實作包。請確認檔名與上方版本一致。

1. 下載 `aisaclass-student-windows-v1.2.5.zip`。請略過 GitHub 另外提供的 Source code。
2. 對 ZIP 按右鍵，選「全部解壓縮」，解壓到新的空資料夾，例如 `C:\AI\v125`。保留原資料夾和已完成的作業。
3. 打開 `aisaclass`，雙擊 **`00_學生從這裡開始.html`**。確認頁首顯示 **v1.2.5** 與「模組四 45 頁」，依網頁圖解準備環境。需要看講義時，開啟「學生講義」資料夾。
4. 模組一至三共用同一份環境。模組四由講師示範，正式內容在第 1～25 頁，補充選讀在第 26～45 頁，不用另外安裝 Git、實作或交件。

全課 21 小時，共七堂。課表和練習分鐘數供參考，實際進度依講師現場安排。電影網站使用虛構資料與固定示範回覆，無須電影或付費 API 金鑰。

**已經有練習紀錄的同學**請保留原本的 `workspace`，將新版解壓至另一個位置。若已有模組二作品，先請講師核對版本，確認同一份 `aisaclass` 下的 `workspace/PromptLab` 能開啟分享作品，再選 3 建立獨立 `ContextLab`。舊副本缺少新工具時，保留完整原作，請講師協助換版。依[模組三操作說明](modules/M03/START_HERE.md)整合兩份作品，再交換驗收。原有副本不會自動被覆蓋。

### 第 4、6 堂實作時間更正

**已下載 v1.2.5 的同學可以繼續使用原檔。** ZIP 內的學生首頁和模組二「來源對照.md」仍列有舊時間。請以各模組講義和[學生課程表第 7、9 頁](https://github.com/jeffery0629/jupyter_MVP_new/blob/aisaclass-v1.2.5/學生講義/21小時_七堂課_學生課程表.pdf)為準。下表頁碼依各模組分冊，實際進度依講師安排。

| 堂次 | 學生操作（每堂共 48 分鐘） | 講師示範，學生只需觀察 |
| --- | --- | --- |
| 第 4 堂・模組二 | **第 32 頁**修改並驗證分享功能 **18 分鐘**。第 39～46 頁 Todo 單元中，學生操作 30 分鐘。 | **第 35 頁**連續分享三次，觀察兩部、一部、零部的結果。 |
| 第 6 堂・模組三 | 第 30 頁開站 3 分鐘、**第 37 頁**分格修改匯出功能 **17 分鐘**、第 38 頁重建 5 分鐘、第 41 頁核對 CSV 3 分鐘、第 43 頁整合互驗 20 分鐘。 | **第 40 頁**觀察零筆時不下載，清空搜尋後提示消失。 |

## 第一至六堂的課前準備

1. 先確認 Windows 64 位元電腦有安裝權限，能上網、登入個人 GitHub 並接收驗證碼。用檔案總管找到三個檔案同層的 `aisaclass`，內含 `ready.cmd`、`setup.cmd` 和 `classroom.cmd`。建議路徑為 `C:\AI\v125\aisaclass`。
2. 打開 [第一次使用.html](第一次使用.html)。雙擊 `ready.cmd`。若缺少 Python，依[第 3 頁安裝圖解](modules/M01/第一次使用.html#python)安裝 Python 3.12（64 位元），勾選 Add python.exe to PATH，完成後再次檢查。
3. Python 檢查通過後，若提示安裝共用環境，雙擊一次 `setup.cmd`，保留視窗。[第 4 頁安裝圖解](modules/M01/第一次使用.html#jupyter)說明如何辨識安裝狀態。課堂核心已就緒就略過安裝。
4. 等套件下載時，[安裝 VS Code 並登入 GitHub](modules/M01/第一次使用.html#vscode)。選「Continue with GitHub」，在瀏覽器授權後回到 VS Code，確認已登入自己的帳號。
5. 安裝完成後重新執行 `ready.cmd`，確認 Python 3.12（64 位元）、8008 可用，且看到「課堂 JupyterLab 與核心已就緒」。前三個模組共用此環境，模組四只需觀看講師示範，無須啟動 Activate.ps1。Node.js 用於部分前端測試，缺少時記錄略過的項目。

遇到問題請在課前保留第一則錯誤與步驟，向講師求助。請勿傳送密碼、驗證碼、金鑰或私人資料。未就緒者同桌輪流操作已備妥的電腦，各自保管帳號與成果，記錄實際來源，課後再補。休息時間不加練習。

## 模組一的操作與驗收

建議每堂講解與示範 112 分鐘、學生實作 48 分鐘、休息 20 分鐘。第 2 至 5 頁保留講師安裝圖解與示範。第 5 頁說明如何核對環境狀態。學生用 VS Code 與 GitHub Copilot Free，講師用 Claude Code。開檔、等候 AI、填表及排錯均計入操作時間。其他時間看示範或口頭判讀。離開前記得儲存進度。

- 第 6 頁說明如何從根目錄開啟 `classroom.cmd`，按 1、Enter 建立或沿用 `workspace\MovieLab`。儲存舊工作後重開選單，按 V、Enter、1、Enter。核對完整路徑和來源後，只信任當前練習副本。遇到「受限模式」可按該標記再次核對，詳見[安裝排錯](modules/M01/安裝異常排除.md)。在 movie 找到 `server/static/render.js`，再到 Copilot 選 Ask 送出「請只回答 OK」。
- 第 9 頁到 `workspace\MovieLab` 雙擊 `start.cmd`，看到 8008 三張電影卡。AI 未連線仍可開站，先手動查證並如實記錄。第 18 頁保存 SDLC 需求與驗收答案，第 29 頁保存 3/10 的進度 JSON。
- 第 30 頁介紹如何載入 JSON、核對已存進度（參考進度 3/10），並從根目錄 `classroom.cmd` 選 5 開啟兩本練習。第 58 頁用第 18 頁的答案完成交接，確認 10/10，下載 MD 和 JSON。
- 原有工作副本的操作頁不會自動更新。請保留完整個人工作區，依[新版 M01 導覽](modules/M01/第一次使用.html)查閱各頁的操作方式。在自己的 `workspace` 動手，根目錄的六本原稿及 `modules` 範本保持原樣。每次切換專案前先存檔。

[課前準備通知 PDF](學生講義/課前準備通知.pdf)　[講義與練習指南](00_學生從這裡開始.html#lab)

## 模組與練習區對照

| 參考堂次 | 選項與練習區 | 操作與成果 |
|---|---|---|
| 1、2 | 1　workspace/MovieLab | 兩堂學生操作各 48 分鐘。讀電影網站與 SDLC、MVC，練習 JupyterLab 除錯、單行修改、測試與還原。 |
| 3、4 | 2　workspace/PromptLab | 自寫兩輪提示，核准後在 movie 完成分享。第 32 頁修改與驗證共 18 分鐘，第 35 頁看講師示範連續分享。Todo 使用獨立的 workspace/Todo（第 39～46 頁）。Todo 共 75 分鐘，含講師 45 分鐘、學生 30 分鐘。兩堂學生操作各 48 分鐘，合計 96 分鐘。 |
| 5、6 | 3　workspace/ContextLab | 兩堂各操作 48 分鐘。學生用 Copilot Free 的 Ask 查證和取得片段，講師以 Claude Code 示範。第 37 頁操作 17 分鐘，先執行 `備份.cmd`，用 `四格修改助手.html` 開發匯出。第 38 頁核對與重建。第 40 頁看講師示範零筆情境，第 41 頁自己在 8031 核對搜尋結果與 CSV，第 43 頁在 8040 整合互驗。 |
| 7 | 全程講師示範 | 講解與示範 160 分鐘、休息 20 分鐘。學生不用操作、安裝 Git、登入或交件。 |

模組四使用 [45 頁整合講義](學生講義/M04_代理系統設計.pdf)。三小時內由講師依現場進度選講第 1～25 頁，無須逐頁講完。第 4 頁由講師複製 Claw Code 並核對版本 `a81f5b14`，第 13 頁起以獨立的 AgentLab 對照兩種分工。第 20、21 頁示範交件與驗收，第 22 頁重現並修正配對錯誤。原有的電影專案保持原樣。

[示範導覽](modules/M04/第一次使用.html)　[直接瀏覽講義對應的原始碼](https://github.com/ultraworkers/claw-code/blob/a81f5b14b64e9a94a1e86cb1ebdc49bb59e7063f/rust/crates/runtime/src/conversation.rs#L576)　[補充教材第 26～45 頁](學生講義/M04_代理系統設計.pdf#page=26)

第 26～45 頁補充架構圖、Claw Code 原始碼和異常案例，與正式內容共用頁碼。選單 4 的 `workspace/AgentLab` 供講師示範，學生無須操作或繳交作業。

電影網站僅在自己的電腦上執行。各副本的 `start.cmd` 依序使用 8008、8010、8031。每次看清網址再測試，各埠的收藏清單不共用。關閉網站請在該終端機按 Ctrl+C。JupyterLab 先存檔再從 File 選 Shut Down。

### 先分開開發，再整合

- 每個模組只在自己的 `workspace` 副本工作。再選同一模組會沿用作業。請勿直接修改根目錄的六本原稿或 `modules` 範本。
- 分享與匯出都改各自的 `movie/notebooks/05_接成服務.ipynb` 來源格。把 `server/static` 當成建置產物，單改它會在重建時被覆蓋。
- 依各模組操作頁檢查範圍，人工審閱後重建，再按各自的 `check.cmd`。按規格改動對應的格次，不執行 Notebook 05。模組二先請 Copilot Ask 分段回覆，再用三格修改助手。模組三請先貼入同伴核對過的規則，再用四格修改助手。在 movie 內可用 `..\py.cmd build_modules.py` 重建，`..\py.cmd build_modules.py --check` 只核對。從練習區呼叫 Python 請使用 `.\py.cmd`。
- 整合時回到課程根目錄，在 PowerShell 執行以下兩行。預覽差異，審查後再輸入 YES。

```powershell
.\classroom.cmd merge --preview
.\classroom.cmd merge
```

整合會讀取本機兩份核對通過的作品，以第 05 本的原始版本逐格比對。若同一段程式有衝突，先保存兩份作品，依訊息比較及修正，再各自重建和測試。若已有不同的整合成果，先按 Ctrl+C 停止舊站，將舊 Final_Movie 更名保存。選單第 7 項也能執行整合。

成功後依序執行 `workspace\Final_Movie\check.cmd`、`start.cmd`，開啟 [整合網站](http://127.0.0.1:8040/)。只收藏《雨天練習曲》，再搜尋「星際」。分享原文應只有「雨天練習曲」五個字，不含書名號、編號或標題。CSV 應只有《星際郵差》8.2。在 `workspace/ContextLab/整合驗收.html` 選本人 8040，貼分享文字、讀本輪 CSV，再測零筆、提示清除及移除收藏。交換核對，將結果貼回 `student/SESSION.md`。若使用離線參考頁，個人作品維持未驗。

## 保留第一至六堂的作業

學生作品在 `workspace/`，不會自動提交到 Git。交作業時另存練習與紀錄，請勿交付 .env、.venv 或個人帳號資料。學期中保留相同課程版本。重練請先完整備份並更名原練習資料夾，再由選單建立新副本。若選單提示範本或原稿已變動，請保留現有資料夾，在新位置完整解壓縮同一版 ZIP。先核對版本再請講師協助移轉個人作業，勿搬動 .venv。

[維護四個模組](docs/classroom.md) · [學生操作與復原指南](docs/student-guide.md)

## 其他下載方式

熟悉 Git 的同學可在空資料夾開啟終端機，執行下方指令取得相同版本。已下載 ZIP 的同學可略過這一步。

```powershell
git clone --depth 1 --branch aisaclass-v1.2.5 https://github.com/jeffery0629/jupyter_MVP_new.git aisaclass
```

[查閱歷次發布的教材](https://github.com/jeffery0629/jupyter_MVP_new/releases)

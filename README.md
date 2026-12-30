# AI 軟體工程實作課程｜Windows 學生版 v1.2.0

## [下載四個模組的學生整合包（ZIP）](https://github.com/jeffery0629/jupyter_MVP_new/releases/download/aisaclass-v1.2.0/aisaclass-student-windows-M01-48.zip)

只要下載這一個檔案。內含 4 份正式講義、七堂課課表、課前準備通知、課後選讀與課程程式。檔名中的 `M01-48` 對應第一堂安裝圖解，整包可用到第七堂。

1. 在下載資料夾找到 `aisaclass-student-windows-M01-48.zip`。請下載上方連結的檔案，不用另抓 GitHub 自動產生的 Source code。
2. 按右鍵選「全部解壓縮」，建議解壓到空的 `C:\AI`。若該處已有課程資料，請改用另一個空資料夾。
3. 開啟解壓後的 `aisaclass` 資料夾，雙擊 **`00_學生從這裡開始.html`**，用瀏覽器開啟。PDF 全部放在「學生講義」資料夾。
4. 課前依圖安裝 Python 3.12（64 位元）、JupyterLab 與 VS Code，使用自己的 GitHub 帳號。課前完成後，依講師說明進入各堂。第七堂全程看講師示範，無須安裝 Git、操作或交件。

全課 21 小時，共七堂。電影網站使用虛構資料與固定示範回覆，無須電影或付費 API 金鑰。

**已經有練習紀錄的同學**請保留原本的 `workspace`，將新版解壓至另一個位置。若已有模組二作品，先請講師核對版本，確認同一份 `aisaclass` 下的 `workspace/PromptLab` 能開啟分享作品，再選 3 建立獨立 `ContextLab`。舊副本缺少新工具時，保留完整原作，請講師協助換版。對照[模組三學生時段](modules/M03/START_HERE.md)。第六堂第 43 頁在 02:35 開始示範，02:40 個人整合，02:55 交換驗收。原有副本不會自動被覆蓋。

## 第一至六堂的課前準備

1. 先確認 Windows 64 位元電腦有安裝權限，能上網、登入個人 GitHub 並接收驗證碼。用檔案總管找到三個檔案同層的 `aisaclass`，內含 `ready.cmd`、`setup.cmd` 和 `classroom.cmd`。建議路徑為 `C:\AI\aisaclass`。
2. 打開 [第一次使用.html](第一次使用.html)。雙擊 `ready.cmd`。若缺少 Python，依[第 3 頁安裝圖解](modules/M01/第一次使用.html#python)安裝 Python 3.12（64 位元），勾選 Add python.exe to PATH，完成後再次檢查。
3. Python 檢查通過後，若提示安裝共用環境，雙擊一次 `setup.cmd`，保留視窗。[第 4 頁安裝圖解](modules/M01/第一次使用.html#jupyter)說明如何辨識安裝狀態。課堂核心已就緒就略過安裝。
4. 等套件下載時，[安裝 VS Code 並登入 GitHub](modules/M01/第一次使用.html#vscode)。選「Continue with GitHub」，在瀏覽器授權後回到 VS Code，確認已登入自己的帳號。
5. 安裝完成後重新執行 `ready.cmd`，確認 Python 3.12（64 位元）、8008 可用，且看到「課堂 JupyterLab 與核心已就緒」。前三個模組及第四個模組的課後選讀共用此環境，無須啟動 Activate.ps1。Node.js 用於部分前端測試，缺少時記錄略過的項目。

遇到問題請在課前保留第一則錯誤與步驟，向講師求助。請勿傳送密碼、驗證碼、金鑰或私人資料。未就緒者同桌輪流操作已備妥的電腦，各自保管帳號與成果，記錄實際來源，課後再補。休息時間不加練習。

## 第一、二堂只在指定時間操作

每堂講解與示範 112 分鐘、學生實作 48 分鐘、休息 20 分鐘。第 2 至 5 頁保留講師安裝圖解與示範。第 5 頁 00:44 才開始核對狀態。學生用 VS Code 與 GitHub Copilot Free，講師用 Claude Code。開檔、等候 AI、填表及排錯均計入操作時間。其他時間看示範或口頭判讀。時間到就停，保留待補項目。

- 第一堂第 6 頁從根目錄開啟 `classroom.cmd`，按 1、Enter 建立或沿用 `workspace\MovieLab`。儲存舊工作後重開選單，按 V、Enter、1、Enter。在 `movie` 找到 `server/static/render.js`，再到 Copilot 選 Ask 送出「請只回答 OK」。
- 第 9 頁到 `workspace\MovieLab` 雙擊 `start.cmd`，看到 8008 三張電影卡。AI 未連線仍可開站，先手動查證並如實記錄。第 18 頁保存 SDLC 需求與驗收答案，第 29 頁保存 3/10 的進度 JSON。
- 第二堂第 30 頁 00:06 開始載入這份 JSON、核對 3/10，並從根目錄 `classroom.cmd` 選 5 開啟兩本練習。第 58 頁用第 18 頁的答案完成交接，確認 10/10，下載 MD 和 JSON。
- 原有工作副本的操作頁不會自動更新。請保留完整個人工作區，依[新版 M01 導覽](modules/M01/第一次使用.html)核對全部 58 頁時段。在自己的 `workspace` 動手，根目錄的六本原稿及 `modules` 範本保持原樣。每次切換專案前先存檔。

[課前準備通知 PDF](學生講義/課前準備通知.pdf)　[七堂課時段與學生講義](00_學生從這裡開始.html#lab)

## 每堂課從這裡開始

| 堂次 | 選項與練習區 | 操作與成果 |
|---|---|---|
| 1、2 | 1　workspace/MovieLab | 兩堂學生操作各 48 分鐘。第一堂讀電影網站與 SDLC、MVC，第二堂練習 JupyterLab 除錯、單行修改、測試與還原。 |
| 3、4 | 2　workspace/PromptLab | 自寫兩輪提示，核准後在 movie 完成分享。第 39 頁看示範，第 40 頁切到 workspace/Todo。Todo 共 75 分鐘，含講師 45 分鐘、學生 30 分鐘。兩堂學生操作各 48 分鐘，合計 96 分鐘。 |
| 5、6 | 3　workspace/ContextLab | 兩堂各操作 48 分鐘。學生用 Copilot Free 的 Ask 查證和取得片段，講師以 Claude Code 示範。第 37 頁先執行 `備份.cmd`，用 `四格修改助手.html` 開發匯出。第 38 頁核對與重建，第 40、41 頁驗零筆和搜尋 CSV，第 43 頁整合。 |
| 7 | 全程講師示範 | 講解與示範 160 分鐘、休息 20 分鐘。學生不用操作、安裝 Git、登入或交件。 |

第七堂用 [25 頁正式講義](學生講義/M04_代理系統設計.pdf)。第 4 頁由講師複製 Claw Code 並核對版本 `a81f5b14`，第 13 頁起以獨立的 AgentLab 對照兩種分工。第 20、21 頁依序示範交件與驗收，第 22 頁重現並修正配對錯誤。第六堂的電影專案保持原樣。

[示範導覽](modules/M04/第一次使用.html)　[直接瀏覽講義對應的原始碼](https://github.com/ultraworkers/claw-code/blob/a81f5b14b64e9a94a1e86cb1ebdc49bb59e7063f/rust/crates/runtime/src/conversation.rs#L576)　[課後選讀 41 頁](學生講義/課後補充_代理系統設計41頁.pdf)

41 頁版保留早期課程的頁碼與時段，只供課後參考。選單 4 的 `workspace/AgentLab` 供講師示範及自願複習，學生沒有必做練習。

電影網站僅在自己的電腦上執行。各副本的 `start.cmd` 依序使用 8008、8010、8031。每次看清網址再測試，各埠的收藏清單不共用。關閉網站請在該終端機按 Ctrl+C。JupyterLab 先存檔再從 File 選 Shut Down。

### 先分開開發，再整合

- 每個模組只在自己的 `workspace` 副本工作。再選同一模組會沿用作業。請勿直接修改根目錄的六本原稿或 `modules` 範本。
- 分享與匯出都改各自的 `movie/notebooks/05_接成服務.ipynb` 來源格。把 `server/static` 當成建置產物，單改它會在重建時被覆蓋。
- 依各模組操作頁檢查範圍，人工審閱後重建，再按各自的 `check.cmd`。在 movie 內可用 `..\py.cmd build_modules.py` 重建，`..\py.cmd build_modules.py --check` 只核對。從練習區呼叫 Python 請使用 `.\py.cmd`。
- 第六堂回到課程根目錄，在 PowerShell 執行以下兩行。預覽差異，審查後再輸入 YES。

```powershell
.\classroom.cmd merge --preview
.\classroom.cmd merge
```

整合會讀取本機兩份核對通過的作品，以第 05 本的原始版本逐格比對。若同一段程式有衝突，先保存兩份作品，依訊息比較及修正，再各自重建和測試。若已有不同的整合成果，先按 Ctrl+C 停止舊站，將舊 Final_Movie 更名保存。選單第 7 項也能執行整合。

成功後依序執行 `workspace\Final_Movie\check.cmd`、`start.cmd`，開啟 [整合網站](http://127.0.0.1:8040/)。只收藏《雨天練習曲》，再搜尋「星際」。分享應為《雨天練習曲》，CSV 應只有《星際郵差》8.2。在 `workspace/ContextLab/整合驗收.html` 選本人 8040，貼分享文字、讀本輪 CSV，再測零筆、提示清除及移除收藏。交換核對，將結果貼回 `student/SESSION.md`。若使用離線參考頁，個人作品維持未驗。

## 保留第一至六堂的作業

學生作品在 `workspace/`，不會自動提交到 Git。交作業時另存練習與紀錄，請勿交付 .env、.venv 或個人帳號資料。學期中保留相同課程版本。重練請先完整備份並更名原練習資料夾，再由選單建立新副本。若選單提示範本或原稿已變動，先保存個人作業再向講師確認版本。

[維護四個模組](docs/classroom.md) · [電影網站的進階操作](docs/student-guide.md)


## 已習慣 Git 的使用者

取得同一版原始碼與講義時，可在空的上層目錄執行下列命令。已有 ZIP 的學生無須再次下載。

```powershell
git clone --branch aisaclass-v1.2.0 --depth 1 https://github.com/jeffery0629/jupyter_MVP_new.git aisaclass
```

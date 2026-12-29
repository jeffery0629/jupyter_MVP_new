# AI 軟體工程實作課程

使用一份課程專案，從讀懂電影網站，到自己開發分享與 CSV 匯出，最後把兩份作品整合成一個網站。共 21 小時，分七堂課。Windows 使用 Python 3.12 64 位元、VS Code 與 GitHub Copilot。電影 demo 使用虛構資料與固定聊天回應，無須電影或付費 API 金鑰。

## [下載 Windows 學生整合包 v1.1.0](https://github.com/jeffery0629/jupyter_MVP_new/releases/download/aisaclass-v1.1.0/aisaclass-student-windows.zip)

學生只需要下載上方一個 ZIP，內含四個模組的課程程式、學生講義、課後補充及七堂課課表。請選「全部解壓縮」，開啟 `aisaclass` 內的 `00_學生從這裡開始.html`。已解壓者不需要再下載或執行 Git。

**已經有練習紀錄的同學**請保留原本的 `workspace`，將新版解壓至另一個位置。可以繼續使用舊的作品，對照新版[第六堂時間表](modules/M03/START_HERE.md)。第 43 頁在 02:40 開始示範，02:45 個人整合，02:55 交換驗收。原有副本不會自動被覆蓋。

## 首次上課

1. 打開解壓後的資料夾，直到看見 `classroom.cmd`、`ready.cmd`、`setup.cmd` 在同一層。路徑建議 `C:\AI\aisaclass`。
2. 雙擊 [第一次使用.html](第一次使用.html)。執行 `ready.cmd`，若缺 Python，先依圖完成安裝。第一次顯示未安裝 JupyterLab 是預期情形。
3. 執行 `setup.cmd`，下載套件至根目錄的 `.venv` 並註冊課堂核心。安裝完成後再跑 `ready.cmd`。四個模組共用此環境，無須啟動 Activate.ps1 或另外下載實作包。Node.js 用於部分前端測試，缺少時須記錄跳過的項目。
4. 執行 `classroom.cmd`，選 1～4。它會開啟該模組的操作頁和練習資料夾。VS Code 只開啟當前練習的資料夾。存好舊工作後，可在選單按 V 並輸入模組編號或 todo，沿用同一視窗。Copilot 對話需要網路、GitHub 登入及可用額度。課程不會代為登入。

只需課程原始碼的開發者，也可使用 `git clone --branch aisaclass-v1.1.0 --depth 1 https://github.com/jeffery0629/jupyter_MVP_new.git aisaclass`。含全套 PDF 的學生包請用頁首連結。

## 每堂課從這裡開始

| 堂次 | 選項與練習區 | 操作與成果 |
|---|---|---|
| 1、2 | 1　workspace/MovieLab | start.cmd 開電影網站，start-notebooks.cmd 開兩本練習筆記。完成 SDLC、MVC、AI 讀碼與驗證。 |
| 3、4 | 2　workspace/PromptLab | 在 movie 開發分享。第 39 頁改開獨立的 workspace/Todo，從空白完成個人系統。 |
| 5、6 | 3　workspace/ContextLab | 在另一份 movie 開發匯出、檢查 CSV、重現異常。第 43 頁進行整合。 |
| 7 | 4　workspace/AgentLab | AI 只開 B，保留 A、驗收工具及重播教材，留下實作方式與測試結果。 |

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

整合會讀取本機兩份核對通過的作品，以第 05 本的原始版本逐格比對。若同一段程式有衝突，先保存兩份作品，依訊息比較及修正，再各自重建和測試。若已有不同的整合成果，先將舊 Final_Movie 更名保存。選單第 7 項也能執行整合。

成功後依序執行 `workspace\Final_Movie\check.cmd`、`start.cmd`，開啟 [整合網站](http://127.0.0.1:8040/)。只收藏《雨天練習曲》，再搜尋「星際」。分享應為《雨天練習曲》，CSV 應只有《星際郵差》8.2。再測零筆、提示清除及移除收藏。若使用離線備援，請標明是範例驗收。

## 保留作業

學生作品在 `workspace/`，不會自動提交到 Git。交作業時另存練習與紀錄，請勿交付 .env、.venv 或個人帳號資料。學期中保留相同課程版本。重練請先完整備份並更名原練習資料夾，再由選單建立新副本。若選單提示範本或原稿已變動，先保存個人作業再向講師確認版本。

[維護四個模組](docs/classroom.md) · [電影網站的進階操作](docs/student-guide.md)


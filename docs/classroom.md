# 課程版本維護與驗收

學生以根目錄的「第一次使用.html」操作。原有電影專案的六份 Notebook 仍為產生檔的維護來源。Git 只保存一份電影程式與 modules 下的教學素材。本機工作區、虛擬環境、金鑰及個人紀錄都不納入發放版。教材範本是安裝材料，請勿在 modules 內直接上課或寫作業。

## 版本約束

- tools/classroom/movie.json 只允許打包的 48 個電影檔案。原 README 與 .gitignore 已在 tools/classroom/movie_docs 保存，讓電影副本的起始檢查一致。程式只複製清單中的檔案，排除本機環境與私人資料。
- modules/M01～M04 依序對應 MovieLab、PromptLab、ContextLab、AgentLab。教材清單是 tools/classroom/materials.json。修改教材後，先 git add 模組檔，再執行 `python -B tools/classroom/index_modules.py`，將更新的清單一併提交。清單用於偵測意外差異，無法替代可信發布來源。
- 若要改動原始電影教材，需重新審查 M01 起點檢查、M02/M03 的核對檔與整合邏輯。不可只放寬基線。M04 評分依原始位元組比對，保留其 .gitattributes。
- 新練習區以暫存資料夾完成後更名。既有練習區一律保留，不在切換模組時更新。發布新一期請用獨立目錄，以免混用兩期進度。
- `requirements-dev.txt` 引入課堂與網站相依套件，並提供原有 Notebook 驗證所需的 nbformat、nbclient。setup.cmd 只管理此專案的 .venv 與其內的 kernel，不做全域安裝。

## 發放檢查

在 Windows 的全新目錄，以本機 Git 倉庫或已核准的 GitHub 版本 clone 後執行。以下指令不開啟教學視窗。

```powershell
$env:CLASSROOM_HEADLESS='1'
.\setup.cmd
.\ready.cmd
.\classroom.cmd prepare all
.\workspace\MovieLab\check.cmd
.\workspace\PromptLab\py.cmd .\workspace\PromptLab\核對修改.py --start
.\workspace\ContextLab\py.cmd .\workspace\ContextLab\核對修改.py --start
.\workspace\AgentLab\py.cmd .\workspace\AgentLab\check.py --stage initial
.\.venv\Scripts\python.exe build_modules.py --check
.\.venv\Scripts\python.exe -m unittest discover -s tests
.\.venv\Scripts\python.exe tools/verify_notebooks.py --output .lesson-runs
Remove-Item Env:CLASSROOM_HEADLESS
```

各工作區的 py.cmd 會沿用當前目錄，執行相對路徑前先確認所在位置。課堂示範和重播應分開記錄。整合前分別通過兩個模組的範圍核對與重建檢查，整合後以真正的網站執行兩種功能。原有測試不能代替人工核對分享及 CSV。第 4 模組重播可以驗證工具，但不代表學生曾使用線上多代理服務。


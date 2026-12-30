# 第 26 頁　先核對一組看得見的請求與回覆

由講師示範，學生課後可選做。在檔案總管開啟有 `lab.py` 的 `ContextLab`，網址列輸入 `powershell`，按 Enter，執行下列命令。

```powershell
.\py.cmd lab.py 910001 --trace
```

1. 確認目前目錄有 `lab.py`、`movie_server.py`、`movies.json` 與 `expected.json`。確認位於 `workspace\ContextLab` 且同層有 `py.cmd`。
2. 在[雙向紀錄](trace.txt)找 `initialize`、`notifications/initialized`、`tools/list` 與 `tools/call`。同次連線的請求與回覆用外層 `id` 配對，通知不要求回覆。
3. 在 `tools/call` 找請求 `id`、工具名稱與 `movie_id`。取回同一連線對應的回覆，核對 `sources`、電影編號，再對照[本版基準](../expected.json)。
4. 這份命令的用戶端是 [lab.py](../lab.py)，它會啟動[教學伺服器](../movie_server.py)，透過本機標準輸入與輸出交換訊息。工具使用[虛構快照](../movies.json)。網站、Claude Code 與 Copilot 均不參與此連線。

課堂只示範這條本機通訊，不註冊外掛、不調整權限、不啟用遠端服務。`student/skills/check-sources/SKILL.md` 由人閱讀與試做。如要問 AI，僅貼此教學工具的非敏感訊息，寫下何者為實際回覆、何者為 AI 解說。Python 顯示 PASS 無法證明編輯器已接上 MCP，也不能用來推斷技能會自動啟用。

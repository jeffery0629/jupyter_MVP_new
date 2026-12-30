# AgentLab　同一份規格，兩種交付方式

模組四共三小時，全程由講師示範。學生無須操作、安裝 Git、登入帳號或繳交作業。打開[模組四 45 頁整合講義](../../學生講義/M04_代理系統設計.pdf)，第 1～25 頁由講師視進度選講，第 26～45 頁可依主題查閱。

## 講師示範導覽

- 第 4 頁　講師從 GitHub 複製 Claw Code，核對版本 `a81f5b14`，在 VS Code 搜尋 `run_turn`。[瀏覽講義版本的原始碼](https://github.com/ultraworkers/claw-code/blob/a81f5b14b64e9a94a1e86cb1ebdc49bb59e7063f/rust/crates/runtime/src/conversation.rs#L576)或查看[講師使用的 Git 指令](第一次使用.html#source)。
- 第 13～19 頁　講師在 AgentLab 說明已提供的 A 與用來分工的 B。從 Claude Code 的委派紀錄辨認兩筆呼叫，再對照過去的 Copilot 操作畫面。
- 第 20、21 頁　講師先核對程式和測試兩份交件，再用固定六案比較 A 與 B。六案全過只能證明這次測試通過，實際分工仍要看委派證據。
- 第 22～25 頁　講師在獨立的 drill 演練資料夾重現回報順序錯誤，說明維護、交付與四模組的關係。

## 補充閱讀

[第 26～45 頁](../../學生講義/M04_代理系統設計.pdf#page=26) 可依問題選讀。第 26～32 頁說明代理架構、專案指引與工具設計。第 33～39 頁說明任務拆解、記憶與權限。第 40～45 頁討論協作、背景工作與異常追查。

## 講師示範步驟（供查閱）

[示範操作指引](第一次使用.html#sec0)提供詳細步驟，學生看投影即可。

從 `aisaclass` 執行 `.\classroom.cmd 4`。新開 PowerShell 並留在 `workspace\AgentLab` 目錄。先執行 `.\py.cmd check.py --stage initial`，核對 A 2/2、B 0/2。若 B 已有交件，先保留原檔。只用 VS Code 開啟 B，AI 的操作範圍限於 B。規格中的 `python` 在 AgentLab 內對應 `.\py.cmd`，進入 A、B 或 drill 後改用 `..\py.cmd`。

1. 先執行 `.\py.cmd check.py --stage complete`。缺件、未知變更或檔案比對不符時請停止，查明並補齊後再檢查。
2. 僅在比對通過且本人已讀完兩份程式、確認操作範圍後，執行一次 `.\py.cmd check.py --stage complete --save first`，保存首版。
3. 確認保存成功再執行 `.\py.cmd verify.py`。只有已審查且同意執行兩組程式時，才輸入 `YES`。報告在 `results`。
4. 沒有可用模型或沒有完整交件，可審查 A 與 Replay 後執行 `.\py.cmd verify.py --replay` 觀看教學樣本。這不代表實際委派成功，也不會驗證 B。

`課堂紀錄.csv` 僅供講師示範或個人選用，無須繳交。

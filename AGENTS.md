# AI 系統架構設計　課堂專案規則

## 練習範圍

- 確認完整工作路徑。課程根目錄的 notebooks/00–05、modules 範本和產出檔保持原樣。只讀取使用者提供的練習資料，不讀取私密檔案、不連外。
- AI 預設只讀。請先確認課堂任務、允許的檔案與格次。若無法讀取資料，說明缺少什麼。未經本人明確同意，不執行指令、不改檔、不跨工作區。
- 學生使用 VS Code 與 GitHub Copilot Free。講師用 Claude Code 示範。電影網站用 demo，只有三部虛構電影與固定聊天回覆，不需要金鑰。
- MovieLab/movie 僅供閱讀。會議練習位於相鄰的 meeting 資料夾，須單獨打開。只有核准時才可修改 duration.py 第 2 行的比較符號，測試檔保持原樣。

## 分享與匯出

1. 僅在 PromptLab/movie 或 ContextLab/movie 內使用自己的 notebooks/05_接成服務.ipynb。格號從 1 起算，包含說明格。不要執行整本筆記、選核心、改格次、改儲存格 id 或修改輸出與 metadata。
2. PromptLab 分享只改第 27、33、35 格。若需補相鄰說明，只能在第 26、32、34 格。ContextLab 匯出只改第 33、35 格及說明第 32、34 格。第 31 格只讀。AI 按助手提示提供新增片段，由學生檢視、備份與套用。
3. 不改網站產出檔、測試、建置工具、說明文件或其他模組。movieapp/、server/ 等由 %%writefile 來源格重建。請勿擴大修改範圍。
4. 由人在該副本的 movie 目錄依講義逐行驗證。核對修改範圍、重建、核對產出、執行測試，遇到錯誤立刻停止。未做的步驟記為「未驗」。

```powershell
..\py.cmd ..\核對修改.py
..\py.cmd build_modules.py
..\py.cmd ..\核對修改.py --after
..\py.cmd build_modules.py --check
..\py.cmd -m unittest discover -s tests
```

通過後仍要開啟網站做瀏覽器驗收。模組二用 8010，模組三用 8031，最終整合用 8040。各副本使用同一份課程環境，請勿重新安裝依賴套件。

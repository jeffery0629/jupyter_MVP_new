# PowerShell 入門

第 1 堂放映第 8 頁只看講師示範，課後可自行試做。這三行只查詢本機狀態。若學校電腦限制終端機，先看講師操作，繼續用 ready.cmd。

1. 在檔案總管開啟 `aisaclass\workspace\MovieLab`。確認看得到 `start.cmd` 及 `movie` 子資料夾。若目前在 movie，按 Alt + ↑ 上一層。
2. 點上方網址列，輸入 powershell，按 Enter。在新視窗逐行輸入下方指令。
3. 核對所在資料夾、是否找到課程用的 Python 和版本。測到 False 時請先停下，不需要重新安裝系統 Python。

第一行查目前位置，最後一層應該是 MovieLab。

~~~powershell
Get-Location
~~~

待 setup.cmd 完成後，第二行應顯示 True。

~~~powershell
Test-Path ..\..\.venv\Scripts\python.exe
~~~

第三行使用位於課程根目錄的共用 Python，版本應為 3.12.x。

~~~powershell
.\py.cmd --version
~~~

- 若目前在 meeting 或 movie，請回到檔案總管的 MovieLab 開新視窗。
- 若第二行仍顯示 False，先確認 setup.cmd 是否完成，回到 [安裝圖解](第一次使用.html#jupyter) 找第一項待辦。
- 即使版本相符，仍需用 ready.cmd 驗證 JupyterLab 與核心，再用實際筆記核對執行。
- 下個模組在課程根目錄執行 classroom.cmd 選 2，開啟 workspace/PromptLab。共用根目錄的 .venv，保留這次的檔案與筆記。

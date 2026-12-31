# 電影專案查證單

授課基準為 aisaclass 的 demo 範例。下列行號和儲存格編號只供定位。版本不同時優先搜尋檔名、函式和寫入指令。儲存格從 1 起算，包含 Markdown。這份摘錄可用來核對資料與修改位置，程式與下載仍要另行驗收。

## 專案規則摘錄

以下四條摘自 [movie/AGENTS.md](../movie/AGENTS.md) 的「分享與匯出」。先確認授權範圍，再用 Notebook 05 的程式核對分工。

1. 僅在 PromptLab/movie 或 ContextLab/movie 內使用自己的 notebooks/05_接成服務.ipynb。格號從 1 起算，包含說明格。不要執行整本筆記、選核心、改格次、改儲存格 id 或修改輸出與 metadata。
2. PromptLab 分享只改第 27、33、35 格。若需補相鄰說明，只能在第 26、32、34 格。ContextLab 匯出只改第 33、35 格及說明第 32、34 格。第 31 格只讀。AI 按助手提示提供新增片段，由學生檢視、備份與套用。
3. 不改網站產出檔、測試、建置工具、說明文件或其他模組。movieapp/、server/ 等由 %%writefile 來源格重建。請勿擴大修改範圍。
4. 由人在該副本的 movie 目錄依講義逐行驗證。核對修改範圍、重建、核對產出、執行測試，遇到錯誤立刻停止。未做的步驟記為「未驗」。

第 13 頁截圖中的第 25、39 格是舊版對話的建議，不能當作本輪授權。只列格號不算完成。請在 Notebook 05 核對三條 `%%writefile`，再從每格找一個現有函式，說明檔案負責什麼。

- 第 31 格的 `visibleMovies()` 已能取得依搜尋與排序條件產生的片單。只查證這段邏輯，匯出直接重用它。
- 第 33 格可以用 `addToWatchlist(movie)` 定位動作程式。取得核准後在它之前新增下載函式，保留原有收藏動作。
- 第 35 格以 `renderMovieArea(visible)` 定位畫面程式。取得核准後在這裡新增按鈕、綁定點擊事件及控制提示。

## 第 13、15 頁　從網站回到 Notebook

先搜尋 `visibleMovies()` 定位檔名，再找 `%%writefile` 核實寫入來源。讀[相依函式和證據界線](CONTEXT.md)。在 Notebook 05 尋找第 31、33 格的前端檔案和第 18、20 格的後端檔案。練習一各選一個，寫下整條寫入路徑及其責任。下表也列出相依檔案，方便回查。

|來源|格次|儲存格 id|寫入目標|
|---|---:|---|---|
|03_資料整合.ipynb|12|39e508cb|`%%writefile ../movieapp/merge.py`|
|04_Gemini對話.ipynb|9|13697e7d|`%%writefile ../movieapp/gemini.py`|
|05_接成服務.ipynb|17|d6a2a09a|`%%writefile ../server/cinema/payloads.py`|
|05_接成服務.ipynb|18|d0edf917|`%%writefile ../server/cinema/views.py`|
|05_接成服務.ipynb|20|8b79d70a|`%%writefile ../server/cinema/urls.py`|
|05_接成服務.ipynb|22|ae9abfed|`%%writefile ../server/config/urls.py`|
|05_接成服務.ipynb|25|b1b8e23e|`%%writefile ../server/static/index.html`|
|05_接成服務.ipynb|29|ec583f3a|`%%writefile ../server/static/state.js`|
|05_接成服務.ipynb|31|4fed4536|`%%writefile ../server/static/data.js`|
|05_接成服務.ipynb|33|5aec07c0|`%%writefile ../server/static/actions.js`|
|05_接成服務.ipynb|35|339852f7|`%%writefile ../server/static/render.js`|

## 程式節錄

### server/static/data.js　第 107–123 行

```
function mergedMovies() {
  const merged = new Map();
  for (const cinema of CINEMAS) {
    for (const movie of state.cinemas[cinema.key].movies) {
      const id = movie.meta && movie.meta.id;
      const key = id != null ? `tmdb:${id}` : `title:${movie.title}`;
      const existing = merged.get(key);
      if (existing) {
        if (!existing.sources.includes(movie.source)) existing.sources.push(movie.source);
        existing.titles[movie.source] = movie.title;
      } else {
        merged.set(key, { ...movie, sources: [movie.source], titles: { [movie.source]: movie.title } });
      }
    }
  }
  return Array.from(merged.values());
}
```

### server/static/data.js　第 185–188 行

```
/** 目前畫面上實際看得到的電影 —— 聊天的 prompt 也是拿這一份。 */
function visibleMovies() {
  return searchMovies(applyFilters(mergedMovies(), state.filters), state.search);
}
```

### server/static/state.js　第 75–78 行

```
  watchlist: loadWatchlist(),
  recent: [],
  selected: null,
  chat: { messages: [], sending: false, sessionId: newSessionId() },
```

### server/static/actions.js　第 76–86 行

```
  try {
    const response = await fetch(`${API}/chat/`, {
      method: "POST",
      headers: jsonHeaders(),
      body: JSON.stringify({
        movies: visibleMovies().slice(0, 200),
        genres: state.genres,
        messages: [{ role: "user", content: message }],
        session_id: state.chat.sessionId,
      }),
    });
```

### server/cinema/payloads.py　第 36–38 行

```
    movies = body.get("movies", [])
    if not isinstance(movies, list) or len(movies) > 200:
        return None, "movies 必須是最多 200 筆的陣列"
```

### movieapp/gemini.py　第 28–28 行

```
MAX_MOVIES_IN_PROMPT = 60
```

### movieapp/gemini.py　第 52–54 行

```
    lines = []
    for index, movie in enumerate(movies[:MAX_MOVIES_IN_PROMPT], 1):
        meta = movie.get("meta") or {}
```

### server/cinema/urls.py　第 9–19 行

```

urlpatterns = [
    path("movies/", views.movies, name="movies"),
    path("showtimes/", views.showtimes, name="showtimes"),
    path("miramar/", views.miramar, name="miramar"),
    path("tmdb/search/", views.tmdb_search, name="tmdb-search"),
    path("tmdb/genres/", views.tmdb_genres, name="tmdb-genres"),
    path("chat/", views.chat, name="chat"),
    path("keys/", views.keys, name="keys"),
    path("time/", views.server_time, name="server-time"),
]
```

## 第 34、42 頁　兩部電影的排序驗收

搜尋「星際」只剩一部片，可以確認範圍，卻看不出順序是否正確。以下使用同一批虛構 demo 電影。已確認的是前端顯示順序。未來實作匯出後，才可把 CSV 的資料列與點擊當下的畫面比對。

1. 保留《雨天練習曲》的收藏，清空搜尋和原有篩選。類型只選「劇情」，評分不設門檻，關閉其他排序。
2. 將評分切換為由低到高，再切為由高到低。沒有網站時，依下表核對交接摘要。
3. 核對兩輪是否都保留這兩部電影，以及片序是否對調。收藏應維持原狀。只有片數正確仍可能排錯。

|評分方向|第 1 部|第 2 部|
|---|---|---|
|由低到高（asc）|《雨天練習曲》6.8 分|《午後的書店》7.6 分|
|由高到低（desc）|《午後的書店》7.6 分|《雨天練習曲》6.8 分|

電影類型和評分來自電影專案的 movieapp/demo.py。劇情類型編號是 18。教具的 movies.json 只存編號、片名和來源，查詢指令無法提供評分。聊天送出的 200 筆上限與 CSV 未決規格分開核對。

### server/static/data.js　第 138–183 行

~~~javascript
function applyFilters(movies, filters) {
  const kept = movies.filter((movie) => {
    const meta = movie.meta;
    if (filters.adult === "true" && !(meta && meta.adult)) return false;
    if (filters.adult === "false" && meta && meta.adult) return false;
    if (filters.genreId && !((meta && meta.genre_ids) || []).includes(filters.genreId)) return false;
    if (filters.popularity.threshold != null
        && ((meta && meta.popularity) ?? 0) < filters.popularity.threshold) return false;
    if (filters.voteAverage.threshold != null
        && ((meta && meta.vote_average) ?? 0) < filters.voteAverage.threshold) return false;
    if (filters.releaseDate.threshold != null) {
      const month = releaseMonth(meta && meta.release_date);
      if (month == null || month < filters.releaseDate.threshold) return false;
    }
    return true;
  });

  // 三個排序鍵一次只會有一個生效
  const active = SORT_KEYS.find((key) => filters[key].mode !== "off");
  if (!active) return kept;

  const field = active === "releaseDate" ? "release_date"
    : active === "voteAverage" ? "vote_average" : "popularity";
  const direction = filters[active].mode === "asc" ? 1 : -1;

  return [...kept].sort((a, b) => {
    const left = a.meta && a.meta[field];
    const right = b.meta && b.meta[field];
    // 沒有值的一律沉到最後，不管是升冪還是降冪
    const invalid = (value) => value == null || value === "" || (field === "release_date" && !Number.isFinite(Date.parse(value)));
    if (invalid(left) && invalid(right)) return 0;
    if (invalid(left)) return 1;
    if (invalid(right)) return -1;
    return typeof left === "number"
      ? (left - right) * direction
      : (Date.parse(left) - Date.parse(right)) * direction;
  });
}

function searchMovies(movies, keyword) {
  const query = keyword.trim().toLowerCase();
  if (!query) return movies;
  return movies.filter((movie) =>
    movie.title.toLowerCase().includes(query)
    || ((movie.meta && movie.meta.title) || "").toLowerCase().includes(query));
}
~~~

從 visibleMovies() 由內往外讀。mergedMovies() 合併影城來源，applyFilters() 先篩選再依目前啟用的欄位排序，searchMovies() 以片名篩掉不符合的電影並保留其餘順序。以上程式以 notebooks/05_接成服務.ipynb 第 31 格為維護來源。

## 關於片單

本機快照節錄自課程 demo 首頁的整合結果，只保留 id、title 和 sources 三個欄位。課程網站本身以 meta.id 取電影編號。showtimes 代表秀泰，miramar 代表美麗華。課堂測試故障由 --missing 在記憶體模擬。

|編號|片名|秀泰原始欄位 titles.showtimes|美麗華欄位 titles.miramar|
|---|---|---|---|
|910001|星際郵差|星際郵差|星際 郵差|
|910002|午後的書店|午後的書店|無|
|910003|雨天練習曲|無|雨天練習曲|

以上為整合完成後的 titles 欄位，與爬取時的原始字串可能不同。查詢時先辨識使用者要匯出的集合。第 34 頁由講師核對電影題的規劃與驗收條件。欄位、筆數及空片單行為要向需求負責人確認。

## 第 7、20 頁　LIVE 組裝欄位

以下是 movieapp/gemini.py 的 ask() 節錄，只列出組成對話的欄位，略去選擇模型與送出請求的程式。網站的 demo 模式會先走固定回覆流程。

~~~python
payload_base = {"input": message}
if system:
    payload_base["system_instruction"] = system
if session_id and session_id in _INTERACTION_IDS:
    payload_base["previous_interaction_id"] = _INTERACTION_IDS[session_id]
~~~

system_instruction 來自 build_system_prompt() 整理的角色與片單。只有當本機已有對應的互動識別碼時，請求才帶有 previous_interaction_id。這裡沒有加入 ContextLab 的 MCP 工具，課堂的查詢程式獨立運作。


第 20 頁從[問答紀錄](request.txt)核對同一部電影的首輪與續問。完整匿名化教學資料見 [request.json](request.json)，欄位解說見[上下文組裝](CONTEXT.md)。[MCP 查詢](TOOL_CASES.md)的比較見第 21 頁。

## 第 42 頁　電影匯出的三項片序驗收

|檢查目的|畫面操作|核准後應比對的結果|
|---|---|---|
|確認範圍|收藏《雨天練習曲》後搜尋「星際」|只列《星際郵差》。不因另一部片已收藏就把它加進來。|
|確認升冪|清空搜尋，只選劇情，評分由低到高|《雨天練習曲》6.8 分在前，《午後的書店》7.6 分在後。|
|確認降冪|只把評分方向改成由高到低|兩部片仍在，順序與前一列對調。|

比對起點為 Notebook 05 的第 31 格。比對點擊當下的 visibleMovies() 結果，並向下追查 applyFilters()。第 34 頁的需求還缺欄位、列數和空片單行為，先向決策者確認。確認[獨立核准單](../匯出核准單.md)所列範圍後，只修改第 33、35 格和第 32、34 格的說明。查閱第 31 格即可。講師在第 40 頁示範零筆與恢復，在第 42 頁示範兩個排序方向。第 43 頁請在自己的 8040 網站驗證零筆與恢復。課堂另補問下載失敗的處理。下一個模組改用工具事件，詳見[第 42 頁交接表](HANDOFF.md)。

## 從維護來源找到觸發點

起始版 `render.js` 的 `render()` 依序合併、篩選和排序、搜尋，取得 `visible` 後傳給 `renderMovieArea(visible)`。第 31 格 `data.js` 的 `visibleMovies()` 可以在每次點擊時重做相同計算。兩條路徑產生相同資料，不能說畫面原先就直接呼叫 `visibleMovies()`。

|格號（含說明格）|用途|本輪處置|
|---|---|---|
|31|`data.js` 定義 `visibleMovies()`|只查證|
|32、33|說明及 `actions.js` 取值、序列化、下載|核准後編輯|
|34、35|說明及 `render.js` 綁定操作|核准後編輯|

手動核對 [Notebook 05](../movie/notebooks/05_接成服務.ipynb) 的 `%%writefile` 行。檔案內系統既有的開發環境文字僅作來源保存。操作請查閱 [啟動與操作指引](../START_HERE.md)。

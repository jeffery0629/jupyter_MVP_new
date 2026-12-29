// 在 Node 中執行起始版函式。只模擬輸入框、儲存空間及 fetch，不碰瀏覽器使用者資料。
const {readFileSync} = require("node:fs");
const {join} = require("node:path");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const fixture = JSON.parse(readFileSync(0, "utf8"));
const source = ["state.js","data.js","actions.js"].map(
  name => readFileSync(join(__dirname,"..","movie","server","static",name),"utf8")
).join("\n");
const saved = new Map();
function page() {
  const box = {
    fixture, assert, console,
    document: {cookie:"", getElementById: () => ({})},
    render(){}, scheduleRender(){}, noteMissingKey(){return false},
    localStorage:{getItem:k=>saved.get(k), setItem:(k,v)=>saved.set(k,v)},
    fetch: async (url, opts) => {
      assert.equal(url,"/api/chat/");
      assert.equal(opts.method,"POST");
      box.sent=JSON.parse(opts.body);
      return {json:async()=>({reply:"stub"})};
    }
  };
  vm.createContext(box);
  vm.runInContext(source,box);
  return js=>vm.runInContext(js,box);
}
async function verify(){
  const run = page();
  run("for (const c of CINEMAS) state.cinemas[c.key].movies = fixture.sources[c.key];");
  run('assert.equal(mergedMovies().length,3);assert.equal(mergedMovies()[0].sources.join(","),"showtimes,miramar");');
  run('assert.equal(mergedMovies()[0].meta.id,910001);addToWatchlist(mergedMovies()[2]); addToWatchlist(mergedMovies()[2]);');
  run('assert.equal(state.watchlist.length,1);selectMovie(mergedMovies()[0]); assert.equal(state.recent.length,1);');
  run('assert.equal(state.watchlist[0].title,"雨天練習曲"); state.search="星際"; state.filters.genreId=16;');
  await run('sendChat(fixture.question)');
  run('assert.equal(sent.movies.length,1);assert.equal(sent.movies[0].title,"星際郵差");assert.equal(sent.messages[0].content,fixture.question);');
  const recommendation = run("sent");
  const next = page();
  next('assert.equal(state.recent.length,0);assert.equal(state.watchlist[0].title,"雨天練習曲");');
  next('state.cinemas.showtimes.movies=fixture.large;assert.equal(visibleMovies().length,201);');
  await next('sendChat(fixture.question)');
  next('assert.equal(sent.movies.length,200);assert.equal(sent.movies[60].title,"測試片061");assert.equal(sent.movies[199].title,"測試片200");');
  const sliced=next("sent");
  // 請求識別碼來自此測試產生的暫時值，改為固定字串以便重做。
  sliced.session_id="lab-size";recommendation.session_id="lab-chat";
  process.stdout.write(JSON.stringify({recommendation,sliced}));
}
verify().catch(error=>{console.error(error);process.exitCode=1;});

"""不需連網或啟動伺服器。Django 測試客戶端與 Node 共用同一份示範資料。"""
from pathlib import Path
from unittest.mock import patch
import json, os, re, shutil, subprocess, sys

HERE = Path(__file__).resolve().parent
MOVIE = HERE.parent / "movie"
sys.path[:0] = [str(MOVIE / "server"), str(MOVIE)]
os.environ.update(DJANGO_SETTINGS_MODULE="config.settings", MOVIEAPP_MODE="demo",
                  TMDB_READ_ACCESS_TOKEN="", GEMINI_API_KEY="")
if (MOVIE/".env").exists():
    from hashlib import sha256
    if sha256((MOVIE/".env").read_bytes().replace(b"\r\n",b"\n")).hexdigest() != "15ae6cbd83ab53df0c2900c4a4531622eb6bae71ea9f9f2388978c2233d967cb":
        sys.exit("請使用無私人設定的乾淨電影副本。")
if not __debug__:
    sys.exit("請關閉 Python 最佳化模式，以啟用測試斷言。")
import django
django.setup()
from django.test import Client
from movieapp import demo, gemini
import logging
logging.getLogger("django.request").setLevel(logging.CRITICAL)
c = Client(HTTP_HOST="127.0.0.1", enforce_csrf_checks=True)
c.get("/").close()
question = "請推薦一部電影，說明理由。"
def post(body, code=200):
    res = c.post("/api/chat/", body, content_type="application/json",
                 HTTP_X_CSRFTOKEN=c.cookies["csrftoken"].value)
    assert res.status_code == code, (code,res.status_code)
    return res.json()

def main():
    assert c.get("/api/keys/").json()["mode"] == "demo"
    raw = len(demo.showtimes_payload()["payload"]["programs"]) + len(demo.miramar_payload()["movies"])
    assert raw == 5
    endpoint = "/api/tmdb/search/"
    sources, ids = {}, {}
    for key in ("showtimes","miramar"):
        names = c.get(f"/api/{key}/").json()["movies"]
        sources[key] = []
        for title in names:
            meta = c.get(endpoint, {"query":title,"language":"zh-TW"}).json()["results"][0]
            ids.setdefault(meta["id"],[]).append(key)
            sources[key].append(dict(title=title,meta=meta,source=key))
    assert sum(map(len,sources.values())) == 4
    assert ids == {910001:["showtimes","miramar"],910002:["showtimes"],910003:["miramar"]}
    print("資料整合　5 個影城原名 → 4 次本機片名查詢 → 3 個電影 ID。910001 同時有秀泰與美麗華。")
    valid = c.get(endpoint, {"query":"星際郵差"})
    missing = c.get(endpoint)
    empty = c.get(endpoint, {"query":"劇場版"})
    assert valid.status_code == 200 and valid.json()["results"][0]["id"] == 910001
    assert empty.status_code == 200 and empty.json()["results"] == []
    assert missing.status_code == 400 and missing.json()["error"] == "缺少 query 參數"
    print("查詢　有效片名 200 與 910001。無相符片名 200 與空陣列。缺 query 時 400。")
    large = [{"title":f"測試片{i:03d}", "meta":{"id":800000+i},"source":"showtimes"}
             for i in range(1,202)]
    simple = {"messages":[{"role":"user","content":question}]}
    node = shutil.which("node")
    if node:
        js = subprocess.run([node, str(HERE/"frontend.cjs")],
                            input=json.dumps(dict(sources=sources,large=large,question=question)),
                            text=True,capture_output=True,encoding="utf-8",timeout=20)
        if js.returncode:
            sys.exit(js.stderr or "前端執行失敗")
        output = json.loads(js.stdout)
        visible, sliced = output["recommendation"], output["sliced"]
        print("前端狀態　Node 執行實際前端函式。篩選後送出《星際郵差》，重建頁面狀態後待看仍是《雨天練習曲》，最近瀏覽歸零。")
        print("筆數上限　Node 執行 sendChat。模擬 201 筆可見電影，實際送出前 200 筆。")
    else:
        print("跳過　未偵測到 Node.js。前端未執行，以下用 Python 建立 1 筆及 200 筆的測試請求。")
        visible = dict(simple, movies=[sources["showtimes"][0]])
        sliced = dict(simple,movies=large[:200])
    reply = post(visible)["reply"]
    assert "未呼叫 AI" in reply and "星際郵差" in reply and "雨天練習曲" not in reply
    print("回覆　Django 回傳含《星際郵差》的示範文字，未呼叫 AI。")
    star = valid.json()["results"][0]
    assert star["vote_count"] == 120 and "runtime" not in star
    print("欄位　星際郵差的 vote_count 為 120，這筆資料未提供片長。")
    with patch.object(gemini, "ask", wraps=gemini.ask) as called:
        accepted = post(sliced)["reply"]
        system = called.call_args.kwargs["system"]
        assert "測試片061" == sliced["movies"][60]["title"]
        assert len(re.findall(r"^\d+\.",system,re.M)) == 60
        assert "測試片060" in system and "測試片061" not in system
        assert "60 部電影" in accepted and "未呼叫 AI" in accepted
        invalid = post(dict(simple,movies=large), 400)
        assert "200" in invalid["error"] and called.call_count == 1
    print("筆數上限　送 200 筆時，第 61 部在請求內，提示只列 1 至 60 部。直接送 201 筆收到 400。")
    bad_reply = "我推薦《雨天練習曲》，電影 ID 為 910003。"
    pair = sources["showtimes"]
    assert [m["meta"]["id"] for m in pair] == [910001,910002]
    with patch.object(gemini, "ask", return_value=(bad_reply,None)) as fake:
        answer = post(dict(simple,movies=pair))["reply"]
        assert answer == bad_reply and "910001" not in fake.call_args.kwargs["system"]
    print("回覆驗證　替換回覆的離線測試。候選 910001、910002，回覆卻選 910003。現況仍收到 200，這筆推薦應判不合格。")
    print("驗收通過。這次只測試電影示範程式，未檢查 AI 服務、真實資料或瀏覽器操作。")

if __name__ == "__main__":
    with patch("requests.sessions.Session.request",side_effect=RuntimeError("本測試不對外送出 API 請求")):
        main()

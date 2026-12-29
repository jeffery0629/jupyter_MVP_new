"""第 20 頁。讀取已擷取的兩輪請求與模擬回覆，無須網路、網站或金鑰。"""
import json
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent / "evidence" / "request.json"


def replay(path=DATA):
    record = json.loads(path.read_text(encoding="utf-8"))
    if len(record["turns"]) != 2:
        raise ValueError("示範紀錄需要首輪與續問兩筆資料。")
    first, second = record["turns"]
    print("第 20 頁　離線重播｜網站程式組裝請求，模型回覆為模擬")
    print("收藏", "、".join(record["watchlist"]), "　搜尋", record["search"])
    first_session = first["browser_post"]["session_id"]
    for turn, label in [(first, "首輪"), (second, "續問")]:
        post = turn["browser_post"]
        req = turn["model_request"]
        reply = turn["mock_response"]
        titles = [movie["title"] for movie in post["movies"]]
        if post["session_id"] != first_session or len(post["messages"]) != 1:
            raise ValueError("請核對瀏覽器送出的對話識別碼和當輪訊息。")
        if req["input"] != post["messages"][0]["content"] or titles != ["星際郵差"]:
            raise ValueError("請核對當輪問題及可見電影。")
        system = req["system_instruction"]
        if not all(x in system for x in ["星際郵差", "秀泰影城", "美麗華影城"]) or "雨天練習曲" in system:
            raise ValueError("請核對系統提示中的影片與影城。")
        if turn is first and "previous_interaction_id" in req:
            raise ValueError("本例的首輪不帶前次識別碼。")
        if turn is second and req.get("previous_interaction_id") != first["mock_response"]["id"]:
            raise ValueError("這次續問沒有接到首輪的識別碼。")
        answer = "".join(
            part["text"] for step in reply["steps"] if step["type"] == "model_output"
            for part in step["content"] if part["type"] == "text"
        ).strip()
        if answer != turn["website_reply"]:
            raise ValueError("取出的文字和網站顯示的回答不一致。")
        print("\n" + label + "　POST /api/chat/　" + "、".join(post.keys()))
        print("  可見電影", "、".join(titles), "　session_id", post["session_id"])
        print("  input", req["input"])
        print("  previous_interaction_id", req.get("previous_interaction_id", "省略"))
        if turn is first:
            print("  system_instruction")
            for line in system.splitlines():
                print("   ", line)
        elif system == first["model_request"]["system_instruction"]:
            print("  system_instruction　與首輪相同，測試時間固定。")
        print("  模擬回覆 id", reply["id"])
        print("  網站 reply", answer)
    print("\n核對結果　提示列出兩個影城。上映日期無法用來推算今晚的場次。")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        replay()
    except (OSError, ValueError, KeyError, TypeError, IndexError) as error:
        print("無法重播。請核對 evidence/request.json 或直接閱讀 evidence/request.txt。")
        print(error)
        sys.exit(1)

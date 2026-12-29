"""在本機用 Python 測試 MCP 工具。不會開啟網站、修改電影、存取金鑰或呼叫模型。"""
import argparse
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
VERSION = "2025-11-25"


def run(mid, missing, trace):
    cmd = [sys.executable, "-I", str(HERE / "movie_server.py")]
    if missing:
        cmd.append("--missing")
    with subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          text=True, encoding="utf-8") as child:
        def rpc(method, params, number=None):
            req = {"jsonrpc": "2.0", "method": method, "params": params}
            if number is not None:
                req["id"] = number
            raw = json.dumps(req, ensure_ascii=False)
            if trace:
                print("C > S", raw)
            print(raw, file=child.stdin, flush=True)
            if number is None:
                return
            reply = child.stdout.readline()
            if not reply:
                raise RuntimeError("伺服器沒有回覆，請檢查 movies.json。")
            if trace:
                print("S > C", reply.strip())
            msg = json.loads(reply)
            if msg.get("jsonrpc") != "2.0" or msg.get("id") != number or "error" in msg:
                raise RuntimeError("訊息驗證失敗 " + str(msg.get("error")))
            return msg["result"]
        try:
            init = rpc("initialize", {"protocolVersion": VERSION, "capabilities": {},
                       "clientInfo": {"name": "course-client", "version": "1.0.0"}}, 1)
            if init["protocolVersion"] != VERSION or "tools" not in init["capabilities"]:
                raise RuntimeError("版本或能力不符，停止呼叫。")
            rpc("notifications/initialized", {})
            names = [t["name"] for t in rpc("tools/list", {}, 2)["tools"]]
            if names != ["lookup_movie"]:
                raise RuntimeError("工具清單與預期不符。")
            result = rpc("tools/call", {"name": names[0], "arguments": {"movie_id": mid}}, 3)
            data = json.loads(result["content"][0]["text"])
        finally:
            child.stdin.close()
            try:
                child.wait(timeout=3)
            except subprocess.TimeoutExpired:
                child.kill()
    if result["isError"]:
        print("STOP", mid, data["error"])
        return 2
    if data["id"] != mid:
        raise RuntimeError("編號不符，請勿推論。")
    print("教學故障案例" if missing else "本機虛構快照", mid, data["title"], " / ".join(data["sources"]))
    expected = json.loads((HERE / "expected.json").read_text(encoding="utf-8"))[str(mid)]
    actual = data["sources"]
    if sorted(actual) != sorted(expected):
        print("FAIL", "缺少", sorted(set(expected) - set(actual)), "多出", sorted(set(actual) - set(expected)),
              "重複", len(actual) != len(set(actual)))
        return 1
    print("PASS", len(actual), "個影城來源符合預期")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("movie_id", type=int)
    p.add_argument("--missing", action="store_true", help="刻意移除 910001 的美麗華來源，只影響這次工作階段")
    p.add_argument("--trace", action="store_true", help="顯示雙向 JSON-RPC 訊息")
    a = p.parse_args()
    if a.movie_id < 1:
        p.error("編號必須是正整數")
    try:
        sys.exit(run(a.movie_id, a.missing, a.trace))
    except (RuntimeError, ValueError, OSError, KeyError, IndexError, TypeError) as error:
        print("STOP", error)
        sys.exit(2)

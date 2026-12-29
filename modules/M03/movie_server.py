"""電影課程的唯讀 MCP stdio 教學子集。資料檔固定，不連網站或模型。"""
import json
import sys
from pathlib import Path

VERSION = "2025-11-25"
TOOL = {
    "name": "lookup_movie",
    "description": "以整數電影編號查詢本機虛構電影快照，回傳片名與影城代號。",
    "inputSchema": {
        "type": "object",
        "properties": {"movie_id": {"type": "integer", "minimum": 1}},
        "required": ["movie_id"],
        "additionalProperties": False,
    },
    "annotations": {"readOnlyHint": True, "openWorldHint": False},
}


def encode(result):
    return json.dumps(result, ensure_ascii=False, separators=(",", ":"))


def respond(data, failed=False):
    return {"content": [{"type": "text", "text": encode(data)}], "isError": failed}


def run():
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    missing = sys.argv[1:] == ["--missing"]
    if sys.argv[1:] and not missing:
        raise SystemExit("Only --missing is supported")
    rows = json.loads(Path(__file__).with_name("movies.json").read_text(encoding="utf-8"))
    state = "new"
    for line in sys.stdin:
        rid = None
        try:
            req = json.loads(line)
            if not isinstance(req, dict) or req.get("jsonrpc") != "2.0" or type(req.get("method")) is not str:
                raise ValueError(-32600, "Invalid Request")
            name, arg = req["method"], req.get("params", {})
            if "id" not in req:
                if name == "notifications/initialized" and state == "handshake":
                    state = "ready"
                continue
            rid = req["id"]
            if type(rid) not in (str, int):
                rid = None
                raise ValueError(-32600, "Invalid Request")
            if not isinstance(arg, dict):
                raise ValueError(-32602, "Invalid params")
            if name == "ping":
                result = {}
            elif name == "initialize" and state == "new":
                if not all(x in arg for x in ("protocolVersion","capabilities","clientInfo")):
                    raise ValueError(-32602, "Incomplete initialize request")
                result = {"protocolVersion": VERSION, "capabilities": {"tools": {}},
                          "serverInfo": {"name": "class-movies", "version": "1.0.0"}}
                state = "handshake"
            elif state != "ready":
                raise ValueError(-32002, "Initialize the session first")
            elif name == "tools/list":
                result = {"tools": [TOOL]}
            elif name == "tools/call":
                if arg.get("name") != TOOL["name"]:
                    raise ValueError(-32602, "Unknown tool")
                args = arg.get("arguments")
                if not isinstance(args, dict) or set(args) != {"movie_id"} or type(args["movie_id"]) is not int or args["movie_id"] < 1:
                    raise ValueError(-32602, "Expected one positive integer movie_id")
                film = next((m for m in rows if m["id"] == args["movie_id"]), None)
                if film is None:
                    result = respond({"error": "NOT_FOUND", "movie_id": args["movie_id"]}, True)
                else:
                    if missing and film["id"] == 910001:
                        film = dict(film, sources=["showtimes"])
                    result = respond(film)
            else:
                raise ValueError(-32601, "Method not found")
            out = {"jsonrpc": "2.0", "id": rid, "result": result}
        except json.JSONDecodeError:
            out = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
        except ValueError as exc:
            code, text = exc.args
            out = {"jsonrpc": "2.0", "id": rid, "error": {"code": code, "message": text}}
        print(encode(out), flush=True)


if __name__ == "__main__":
    run()

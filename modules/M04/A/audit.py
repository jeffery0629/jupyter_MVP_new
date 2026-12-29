import json
import sys


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1:
        raise SystemExit("usage: python audit.py <case.jsonl>")

    requests = set()
    results = {}

    with open(args[0], "r", encoding="utf-8") as source:
        for line in source:
            record = json.loads(line)
            if record.get("type") != "message":
                continue
            message = record.get("message", {})
            for block in message.get("blocks", []):
                block_type = block.get("type")
                if block_type == "tool_use":
                    requests.add(block["id"])
                elif block_type == "tool_result":
                    results[block["tool_use_id"]] = block["is_error"]

    missing = sorted(request_id for request_id in requests if request_id not in results)
    errors = sorted(request_id for request_id, is_error in results.items()
                    if request_id in requests and is_error is True)
    print(json.dumps({"missing": missing, "errors": errors}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

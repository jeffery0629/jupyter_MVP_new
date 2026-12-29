import json
import sys


def audit(path):
    requests = set()
    results = {}

    with open(path, "r", encoding="utf-8") as source:
        for line in source:
            if not line.strip():
                continue
            record = json.loads(line)
            if record.get("type") != "message":
                continue
            message = record.get("message", {})
            for block in message.get("blocks", []):
                block_type = block.get("type")
                if block_type == "tool_use":
                    requests.add(block["id"])
                elif block_type == "tool_result":
                    results[block["tool_use_id"]] = block.get("is_error") is True

    return {
        "missing": sorted(requests - results.keys()),
        "errors": sorted(tool_id for tool_id in results if results[tool_id]),
    }


def main():
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} case.jsonl", file=sys.stderr)
        return 2

    print(json.dumps(audit(sys.argv[1]), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

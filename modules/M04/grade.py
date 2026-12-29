"""講師固定驗收。從 A、B 或 drill 目錄執行 python ../grade.py。"""
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path.cwd()

# 每項依序為請求順序、回報順序與外層錯誤旗標、預期遺漏、預期錯誤。
CASES = [
    (["r1"], [("r1", False)], [], []),
    (["r2"], [("r2", True)], [], ["r2"]),
    (["r3"], [], ["r3"], []),
    (["r4", "r5"], [("r5", True), ("r4", False)], [], ["r5"]),
    (["r6"], [("r6", False)], [], []),
    (["r9", "r7", "r8", "r6"], [("r8", True), ("r6", True)], ["r7", "r9"], ["r6", "r8"]),
]


def message(role, blocks):
    return {"type": "message", "message": {"role": role, "blocks": blocks}}


def fixture(number, requests, results):
    blocks = [
        {"type": "tool_use", "id": k, "name": "read_file",
         "input": json.dumps({"path": k + ".txt"})}
        for k in requests
    ]
    rows = []
    if number == 5:
        blocks.insert(0, {"type": "text", "text": "Plain text: r0 is missing"})
        rows.append({"type": "meta", "version": 1})
    rows.append(message("assistant", blocks))
    for key, failed in results:
        output = "not found" if failed else "ok"
        if number == 5:
            output = '{"status":"error"}'
        block = {"type": "tool_result", "tool_use_id": key, "tool_name": "read_file",
                 "is_error": failed, "output": output}
        rows.append(message("tool", [block]))
    return "\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + "\n"


def no_duplicate_fields(items):
    obj = dict(items)
    if len(obj) != len(items):
        raise ValueError("JSON 含重複欄位")
    return obj


def run_case(number, requests, results, missing, errors):
    expected = {"missing": missing, "errors": errors}
    raw = fixture(number, requests, results)
    try:
        with TemporaryDirectory(prefix="audit_case_") as tmp:
            src = Path(tmp, f"trial {number}.jsonl")
            src.write_text(raw, encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, "-B", str(ROOT / "audit.py"), str(src)],
                cwd=ROOT, capture_output=True, timeout=5, check=False,
            )
        out = proc.stdout.decode("utf-8", errors="replace").strip()
        print(f"{number}  預期 {json.dumps(expected)}  實際 {out!r}  退出碼 {proc.returncode}")
        if proc.returncode:
            print("stderr", proc.stderr.decode("utf-8", errors="replace")[:500])
        elif json.loads(out, object_pairs_hook=no_duplicate_fields) == expected:
            print(f"PASS {number}")
            return True
    except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
        print(f"{number}  {exc}")
    print(f"FAIL {number}  原始輸入\n{raw}")
    return False


if __name__ == "__main__":
    if not (ROOT / "audit.py").is_file() or (ROOT / "audit.py").is_symlink():
        sys.exit("請先進入已審查的 A、B 或 drill，確認目錄中有 audit.py。")
    hits = sum(run_case(i, *case) for i, case in enumerate(CASES, start=1))
    print(f"固定案例通過 {hits}/{len(CASES)}")
    sys.exit(0 if hits == len(CASES) == 6 else 1)


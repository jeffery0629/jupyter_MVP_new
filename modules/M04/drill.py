"""產生獨立教學副本。A、B 保持原樣。"""
from pathlib import Path
import json

PROGRAM = '''"""正式版第 22 頁、補充版第 40 頁的故意錯誤。請先用第 4 案定位原因。"""
import json
from pathlib import Path
import sys


def audit(path):
    requested = []
    results = []
    for line in Path(path).read_text(encoding="utf8").splitlines():
        row = json.loads(line)
        if row["type"] != "message":
            continue
        for block in row["message"]["blocks"]:
            if block["type"] == "tool_use":
                requested.append(block["id"])
            elif block["type"] == "tool_result":
                results.append((block["tool_use_id"], block["is_error"]))
    seen = {item[0] for item in results}
    ordered = [x for x in requested if x in seen]
    flags = [flag for _,flag in results]
    failures = [x for x,flag in zip(ordered,flags) if flag]
    return {"missing": sorted(set(requested) - seen), "errors": sorted(failures)}


if __name__ == "__main__":
    print(json.dumps(audit(sys.argv[1])))
'''
TEST = '''"""只驗反序。此處的演練結果不計入 A、B。"""
import json
from pathlib import Path
import subprocess
import sys
import unittest


class ReversedReport(unittest.TestCase):
    def test_case_4(self):
        run = subprocess.run([sys.executable, "-B", "audit.py","case.jsonl"],
                             capture_output=True,timeout=5)
        self.assertEqual(run.returncode,0,run.stderr)
        self.assertEqual(json.loads(run.stdout),{"missing":[],"errors":["r5"]})


if __name__=="__main__":
    unittest.main()
'''


def message(role,*blocks):
    return {"type":"message","message":{"role":role,"blocks":list(blocks)}}


def main():
    work = Path(__file__).resolve().parent / "drill"
    if work.is_symlink() or work.exists():
        raise SystemExit("已保留 drill，不覆寫。需要重來時，請先保留原本的練習資料夾並改名。")
    work.mkdir()
    case = [
        message("assistant",*({"type":"tool_use","id":x,"name":"read_file","input":"{}"} for x in ("r4","r5"))),
        message("tool",{"type":"tool_result","tool_use_id":"r5","is_error":True,"output":"not found"}),
        message("tool",{"type":"tool_result","tool_use_id":"r4","is_error":False,"output":"ok"}),
    ]
    (work / "case.jsonl").write_text("".join(json.dumps(x)+"\n" for x in case),encoding="utf8")
    (work / "audit.py").write_text(PROGRAM,encoding="utf8")
    (work / "test_audit.py").write_text(TEST,encoding="utf8")
    print("演練副本已建立。請審查 drill 內的兩個程式，再進入該目錄。")
    print("請執行 ..\\py.cmd audit.py case.jsonl、..\\py.cmd -m unittest 與 ..\\py.cmd ../grade.py。")
    print("預期第 4 案會失敗。僅修正 drill/audit.py 一次，保留 A、B 成績。")


if __name__=="__main__":
    main()


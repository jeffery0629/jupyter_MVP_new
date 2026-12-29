"""AgentLab 課堂檢查。在根目錄比對檔案，不執行交件。"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import sys

ROOT = Path(__file__).resolve().parent
READ = ("SPEC.md","case.jsonl")
SUBMIT = ("audit.py","test_audit.py")


def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def linked(f):
    return f.is_symlink() or (f.exists() and bool(
        getattr(f.lstat(), "st_file_attributes", 0)
        & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)))


def plain(f):
    return not linked(f) and f.is_file()


def folder(f):
    return not linked(f) and f.is_dir()


def inspect_work(name, mode, expected, issues):
    path = ROOT / name
    if not folder(path):
        issues.append(f"{name} 目錄不存在或是連結")
        return []
    for rel in READ:
        f = path / rel
        if not plain(f) or digest(f) != expected[rel]:
            issues.append(f"{name}/{rel} 已變動、遺失或是連結")
    received = []
    for item in path.iterdir():
        rel = item.name
        if rel in READ:
            continue
        if rel in SUBMIT:
            if not plain(item) or not item.stat().st_size or not item.read_bytes().strip():
                issues.append(f"{name}/{rel} 不是一般檔案或空白")
            else:
                received.append(rel)
            continue
        if rel == "__pycache__" and folder(item):
            for pyc in item.iterdir():
                if not plain(pyc) or not re.fullmatch(r"(?:test_)?audit\.[\w.-]+\.pyc",pyc.name):
                    issues.append(f"{name}/{rel}/{pyc.name} 需查明來源")
            continue
        issues.append(f"{name}/{rel} 需查明來源")
    print(f"{name}  現有交件 {len(received)}/2", *sorted(received))
    if mode=="initial" and received:
        issues.append(f"{name} 已有交件。請保留檔案，人工審查後再進行完成版驗收。")
    if mode=="complete" and set(received) != set(SUBMIT):
        issues.append(f"{name} 未交齊兩個非空白檔案")
    return received


def check(mode):
    ref = json.loads((ROOT / "baseline.json").read_text(encoding="utf-8"))
    issues = []
    for name in ("A","B"):
        inspect_work(name,"complete" if name=="A" else mode,ref,issues)
    for rel in SUBMIT:
        f=ROOT/"A"/rel
        if not plain(f) or digest(f)!=ref["A/"+rel]:
            issues.append("A 的單代理交件已變動，請與原始 modules/M04/A 核對。")
    f = ROOT / "grade.py"
    if not plain(f) or digest(f) != ref["grade.py"]:
        issues.append("根目錄 grade.py 已變動、遺漏或是連結")
    for s in issues:
        print("待查",s)
    if not issues:
        print("檔案比對通過。兩區的規格、案例與外部評分程式均符合基準。")
        print("請另核對工具紀錄、實際權限、兩份程式內容及測試結果。")
    return issues


def snapshot(label,issues):
    base = ROOT / "snapshots"
    if linked(base) or (base.exists() and not base.is_dir()):
        raise SystemExit("快照位置異常，停止寫入。")
    base.mkdir(exist_ok=True)
    dest = base / label
    if linked(dest) or dest.exists():
        raise SystemExit(f"已保留 snapshots/{label}，不覆寫。只做比對時請省略 --save 及名稱。")
    if label == "fix" and not (folder(base / "first") and plain(base / "first" / "evidence.json")):
        raise SystemExit("請先保留首版，再保存一次返工。")
    dest.mkdir()
    summary = {"stage":label,"issues":issues,"files":{}}
    for name in ("A","B"):
        p = ROOT / name
        if not folder(p):
            continue
        (dest / name).mkdir()
        for rel in (*READ,*SUBMIT):
            src = p / rel
            if plain(src):
                target = dest/name/rel
                shutil.copyfile(src,target)
                summary["files"][f"{name}/{rel}"] = digest(target)
    if plain(ROOT / "grade.py"):
        shutil.copyfile(ROOT / "grade.py",dest / "grade.py")
        summary["files"]["grade.py"] = digest(dest / "grade.py")
    if label == "fix":
        first = json.loads((base/"first"/"evidence.json").read_text(encoding="utf8"))
        all_names = sorted(set(first["files"]) | set(summary["files"]))
        changes = [k for k in all_names if first["files"].get(k) != summary["files"].get(k)]
        summary["changed_from_first"] = changes
        print("與首版不同",", ".join(changes) or "無")
    (dest/"evidence.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf8")
    print(f"已保存 snapshots/{label}。缺件與非預期檔案列入 evidence.json，額外檔案請另查。")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage",choices=["initial","complete","auto"],default="auto")
    ap.add_argument("--save",choices=["first","fix"])
    args = ap.parse_args()
    if args.save and args.stage != "complete":
        ap.error("--save 僅與 --stage complete 一起使用")
    issues = check(args.stage)
    if args.save:
        snapshot(args.save,issues)
    return int(bool(issues))


if __name__=="__main__":
    try:
        sys.exit(main())
    except (OSError,ValueError,KeyError) as exc:
        sys.exit(f"檔案狀態異常，請保留現況，和原始 modules/M04 的範本比對。{exc}")


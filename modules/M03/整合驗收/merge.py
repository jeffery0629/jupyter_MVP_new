"""把經核對的兩份學生作品，合成另一份可重建、可啟動的 Django 專案。"""
import argparse
import importlib.util
import json
import re
import shutil
import subprocess
import sys
import tempfile
from difflib import SequenceMatcher, unified_diff
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
WORK = ROOT / "workspace"
FINAL = WORK / "Final_Movie" / "movie"
FILE = "notebooks/05_接成服務.ipynb"
LABS = {2: "PromptLab", 3: "ContextLab"}
TARGETS = {27: "styles.css", 33: "actions.js", 35: "render.js"}


def local(path):
    """來源和目的地均限於課程路徑本身，避免連結指到其他作品。"""
    if not path.is_relative_to(ROOT) or path.resolve() != path:
        raise ValueError(f"路徑不在預定位置或含有連結。請核對 {path}")
    return path


def source(book, n):
    return "".join(book["cells"][n - 1]["source"]).replace("\r\n", "\n")


def validate_lab(number):
    # 核對工具只從發放的 modules 載入，不執行學生工作區的 Python。
    check = local(ROOT / "modules" / f"M0{number}" / "核對修改.py")
    spec = importlib.util.spec_from_file_location(f"check_m{number}", check)
    checker = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checker)
    project = local(WORK / LABS[number] / "movie")
    if not project.is_dir():
        raise ValueError(f"還沒有 {LABS[number]} 的作品。先從 classroom.cmd 開啟模組 {number}。")
    checker.ROOT = project
    notebook = local(project / FILE)
    if notebook.stat().st_size > 5_000_000:
        raise ValueError(f"模組 {number} 的 Notebook 05 過大，請檢查執行輸出。")
    # 核對及整合使用同一份快照。排除 .env、暫存資料及所有非課堂檔案。
    files = {name: local(project / name).read_text(encoding="utf-8-sig")
             for name in [*checker.EXPECTED, FILE]}
    checker.read_text = files.__getitem__
    if checker.verify("after"):
        raise ValueError(f"模組 {number} 尚未符合修改範圍，或未重建。請回到該模組核對後再試。")
    return checker, files, json.loads(files[FILE])


def baseline(check):
    book = json.loads(local(ROOT / FILE).read_text(encoding="utf-8-sig"))
    if check.packed({k: v for k, v in book.items() if k != "cells"}) != check.BOOK_SHA:
        raise ValueError("專案根目錄的 Notebook 05 版本不同，請先比對保留的原版。")
    for n, (cell, (meta, body)) in enumerate(zip(book["cells"], check.CELL_SHA, strict=True), 1):
        if (check.packed({k: v for k, v in cell.items() if k != "source"}) != meta
                or check.digest(source(book, n)) != body):
            raise ValueError(f"原版 Notebook 05 第 {n} 格有異動。請先備份，核對版本後再整合。")
    return book


def combine(name, base, copies):
    if name.endswith(".js"):
        # 僅比對本課片段採用的行首具名宣告。保留原有非重疊合併與瀏覽器驗收。
        decl = re.compile(r"^(?:(?:async\s+)?function|const|let|var)\s+([$\w]+)\b", re.M)
        existing = set(decl.findall(base))
        a, b = (set(decl.findall(text)) - existing for text in copies)
        collision = a & b
        if collision:
            raise ValueError(f"{name} 兩份新增程式有同名宣告　{'、'.join(sorted(collision))}。"
                             "請分別為分享與匯出命名，連同呼叫處一併修正，重建後再預覽。")
    original = base.splitlines(keepends=True)
    edits = []
    for module, changed in enumerate(copies, 2):
        new = changed.splitlines(keepends=True)
        matcher = SequenceMatcher(None, original, new, autojunk=False)
        for tag, begin, end, start, stop in matcher.get_opcodes():
            if tag != "equal":
                edits.append((begin, end, module, new[start:stop]))
    # 從原稿尾端往前套用，行號不會因上方增刪而偏移。
    boundary = len(original) + 1
    for begin, end, module, replacement in sorted(edits, reverse=True):
        if end >= boundary:
            raise ValueError(f"{name} 原稿第 {boundary + 1} 行附近改動重疊或緊鄰。"
                             "請對照兩份 Notebook 的事件、函式與插入位置，分開修改後各自重建。")
        original[begin:end] = replacement
        boundary = begin
        print(f"  M0{module}  {name}  原稿第 {begin + 1} 行附近，移除 {end-begin} 行，加入 {len(replacement)} 行")
    return "".join(original)


def integrate(base, share, export, preview):
    for n, name in TARGETS.items():
        text = source(base, n)
        candidates = [source(book, n) for book in (share, export)]
        result = combine(name, text, candidates)
        if preview:
            print("".join(unified_diff(text.splitlines(True), result.splitlines(True),
                                       "原稿/" + name, "整合/" + name, n=2)))
        base["cells"][n-1]["source"] = result.splitlines(keepends=True)
        # 說明格同時修改時保留兩人的脈絡，不將說明文字視作原始碼衝突。
        old, a, b = (source(book, n-1) for book in (base, share, export))
        note = b if a == old else a
        if a != old and b != old and a != b:
            note = "#### 模組二的分享說明\n\n" + a.rstrip() + "\n\n#### 模組三的匯出說明\n\n" + b
        base["cells"][n-2]["source"] = note.splitlines(keepends=True)
    return json.dumps(base, ensure_ascii=False, indent=1) + "\n"


def produce(files, book):
    local(FINAL)
    if not shutil.which("node"):
        print("未找到 Node.js，略過 JavaScript 語法檢查。開啟 8040 後按 Ctrl+F5 確認三張卡與兩個按鈕，空白時按 F12 查看 Console。")
    with tempfile.TemporaryDirectory(prefix=".merge-", dir=WORK) as tmp:
        dest = Path(tmp) / "movie"
        for name, content in files.items():
            target = local(dest / name)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(book if name == FILE else content, encoding="utf-8", newline="\n")
        # build_modules.py 已由模組二的固定指紋核對。只重建 %%writefile，不執行 Notebook。
        for args in ([], ["--check"]):
            run = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", "build_modules.py", *args],
                                 cwd=dest, encoding="utf-8", capture_output=True, check=False)
            if run.returncode:
                raise ValueError(f"重建檢查失敗。\n{run.stdout}\n{run.stderr}")
            if args:
                print(run.stdout.strip())
        node = shutil.which("node")
        if node:
            for js in ("actions.js", "render.js"):
                subprocess.run([node, "--check", "server/static/" + js], cwd=dest, check=True)
            print("actions.js 與 render.js 通過語法檢查。")
        if FINAL.exists():
            if all(local(FINAL / k).is_file() and (FINAL / k).read_bytes() == (dest / k).read_bytes()
                   for k in files):
                print("已有同一份整合成果。未再寫入。")
                return
            raise ValueError("已有不同的整合成果。先關閉 8040 網站，將 workspace/Final_Movie "
                             "另改為保留名稱，再執行整合。")
        FINAL.parent.mkdir(exist_ok=True)
        dest.rename(FINAL)
        print("整合完成。已另存到", FINAL)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--preview", action="store_true", help="只列出合併的程式差異，不寫入")
    group.add_argument("--yes", action="store_true", help="已審閱兩份來源，直接建立新作品")
    args = parser.parse_args()
    check, files, share = validate_lab(2)
    _, _, export = validate_lab(3)
    book = integrate(baseline(check), share, export, args.preview)
    if args.preview:
        print("預覽結束，尚未寫入。")
        return
    if not args.yes and input("已檢查這兩份自己的作品，輸入 YES 建立整合版，或按 Enter 取消 > ").strip().upper() != "YES":
        raise ValueError("已取消，未建立新作品。")
    produce(files, book)
    print("請開啟 workspace/Final_Movie，依序執行 check.cmd 與 start.cmd。")
    print("到 http://127.0.0.1:8040/ 測試分享、CSV、零筆及提示清除。合併成功仍需驗收功能。")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, IndexError, KeyError, TypeError, AttributeError,
            EOFError, subprocess.CalledProcessError) as exc:
        sys.exit(f"停止整合。{exc}")


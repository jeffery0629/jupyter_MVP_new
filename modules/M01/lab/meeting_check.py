"""只核對這份練習。遇到額外改動時不執行陌生程式，也不覆寫學生作品。"""
from hashlib import sha256
from pathlib import Path
import ast
import re
import stat
import subprocess
import sys
import tempfile

BASE = Path(__file__).resolve().parents[1] / "meeting"
ORIGINAL = "def fits(minutes):\n    return minutes < 30\n"
FIXED = "def fits(minutes):\n    return minutes <= 30\n"
CHECKS = {
    "test_duration.py": "f7bf4cad046f42e041b83368d766f69b01abdb5033d0b389b3f3e6ec6f7fb78f",
}


class PreserveWork(Exception):
    pass


def allowed_file(path):
    info = path.lstat()
    return (stat.S_ISREG(info.st_mode) and info.st_nlink == 1
            and not path.is_symlink() and not path.is_junction()
            and info.st_size <= 16384)


def guard(source):
    # 兩行程式限定英數與必要符號，接受等價的空格、縮排與換行。
    # 不接收額外內容，即使它不改變 AST（如分號、編碼註解、空語句）。
    if not re.fullmatch(r"def[ \t]+fits[ \t]*\([ \t]*minutes[ \t]*\)[ \t]*:[ \t]*\n"
                        r"[ \t]+return[ \t]+minutes[ \t]*<=?[ \t]*30[ \t]*\n*", source):
        raise PreserveWork(
            "變更超出練習範圍。本題只在第 2 行加一個等號，保留 30，請勿加註解或其他行。\n"
            "即使結果相同，檢查和自動還原都會保留範圍外的修改。\n"
            "先在 meeting 以外另存自己的版本。回到這份 duration.py，對照下方兩行手動回復原文。\n"
            + ORIGINAL + "按 Ctrl+S 後再開 test-change.cmd。看到 2/3 通過就是起點，再依第 50 頁重試。"
        )
    try:
        tree = ast.dump(ast.parse(source))
    except (SyntaxError, ValueError) as exc:
        raise PreserveWork("程式格式有誤，請核對縮排與比較符號。") from exc
    if tree == ast.dump(ast.parse(FIXED)):
        return True
    if tree == ast.dump(ast.parse(ORIGINAL)):
        return False
    raise PreserveWork("本題只能調整小於或小於等於的判斷。")


def read_exercise():
    if not BASE.is_dir() or BASE.is_symlink() or BASE.is_junction():
        raise PreserveWork("請檢查 meeting 資料夾位置。")
    expected = set(CHECKS) | {"duration.py"}
    items = {p.name for p in BASE.iterdir()}
    if not expected.issubset(items):
        raise PreserveWork("meeting 缺少指定檔案，請檢查資料夾或檔名。")
    for name in items - expected:
        item = BASE / name
        if item.is_symlink() or item.is_junction():
            raise PreserveWork("資料夾內有連結，請改用 workspace/MovieLab 內的練習副本。")
        if name in {"__pycache__", ".vscode", ".claude"} and item.is_dir():
            # 不開啟、不載入、不複製工具的設定資料夾。測試只執行兩個已核對的檔案。
            continue
        if item.suffix.lower() in {".txt", ".md"} and item.is_file():
            continue  # 允許同目錄筆記，不開啟、不執行、不覆寫。
        raise PreserveWork("meeting 有額外檔案。保留原作業，請講師協助比對 modules/M01/meeting 原始練習。")
    pristine = {}
    for name, digest in CHECKS.items():
        file = BASE / name
        if not allowed_file(file):
            raise PreserveWork(f"請核對 {name} 的檔案類型。")
        text = file.read_text("utf-8-sig").encode("utf-8")
        if sha256(text).hexdigest() != digest:
            raise PreserveWork(f"{name} 有變更。本題只改 duration.py 第 2 行。")
        pristine[name] = text
    target = BASE / "duration.py"
    if not allowed_file(target):
        raise PreserveWork("請核對 duration.py 的檔案類型。")
    before = target.read_bytes()
    source = before.decode("utf-8-sig").replace("\r\n", "\n")
    return target, before, source, guard(source), pristine["test_duration.py"]


def run_cases(code, test):
    # 僅執行核對成功的副本，不從專案或使用者環境匯入其他檔案。
    with tempfile.TemporaryDirectory(prefix="meeting-check-") as work:
        folder = Path(work)
        (folder / "duration.py").write_bytes(code.encode("utf-8"))
        (folder / "test_duration.py").write_bytes(test)
        result = subprocess.run(
            [sys.executable, "-B", "-E", "-S", "-X", "utf8", "test_duration.py"],
            cwd=work, capture_output=True, encoding="utf-8", timeout=10
        )
    if result.stderr or result.returncode != int(not guard(code)):
        raise PreserveWork("無法完成練習測試，請老師協助確認 Python 版本。")
    print(result.stdout, end="")
    return result.returncode


def main(action):
    path, before, source, fixed, test = read_exercise()
    line = source.splitlines()[1].strip()
    if action == "restore":
        if fixed:
            print("還原前請先保存測試結果。")
            try:
                if input("輸入 Y 再按 Enter 還原，其他鍵取消  ").strip().upper() != "Y":
                    print("已取消。保留本次修改。")
                    return 3
            except (EOFError, KeyboardInterrupt):
                print("\n已取消。保留本次修改。")
                return 3
            if read_exercise()[1] != before:
                raise PreserveWork("確認期間檔案有變動，請重新檢查。")
            # 僅還原比較運算子，保留學生的行尾、縮排、空白及 UTF-8 BOM。
            with path.open("r+b") as f:
                if f.read() != before:
                    raise PreserveWork("程式在檢查時有其他修改，請先確認內容。")
                f.seek(0)
                f.write(before.replace(b"<=", b"<", 1))
                f.truncate()
            print("已還原 duration.py 第 2 行。")
        else:
            print("duration.py 已是原始判斷。")
        _, _, source, fixed, test = read_exercise()
        if fixed:
            raise PreserveWork("檔案仍有等號，請核對目前的資料夾。")
        print("   " + source.splitlines()[1].strip())
        run_cases(source, test)
        print("已回到起點。30 分鐘再次失敗。")
        return 0
    if action != "test":
        return 2
    if fixed:
        print("duration.py 第 2 行的差異")
        print("-   return minutes < 30")
        print("+   " + line)
    else:
        print("duration.py 仍使用小於。")
    if source.rstrip("\n") != (FIXED if fixed else ORIGINAL).rstrip("\n"):
        print("格式有差異，空白不影響本次測試。")
    return run_cases(source, test)


if __name__ == "__main__":
    try:
        if sys.version_info[:2] != (3, 12):
            raise PreserveWork("需要 Python 3.12。")
        status = main(sys.argv[1] if len(sys.argv) == 2 else "")
    except (OSError, UnicodeError, subprocess.SubprocessError, PreserveWork) as ex:
        print(ex if isinstance(ex, PreserveWork) else "請檢查檔案、權限和 Python 環境。")
        print("已停止操作。保留自己的副本，若仍無法排除請老師協助。")
        status = 2
    sys.exit(status)

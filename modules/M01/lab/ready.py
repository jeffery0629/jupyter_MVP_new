"""課前只讀檢查。只核對實作包及常用安裝位置，不讀個人設定，不查登入或額度。"""
from hashlib import sha256
import json
import os
from pathlib import Path
import socket
import sys

LAB = Path(__file__).resolve().parent
ROOT = LAB.parent
VENV = ROOT.parents[1] / ".venv"
PYTHON = VENV / "Scripts/python.exe"


def app_present():
    for name, folder in (("LOCALAPPDATA", "Programs/Microsoft VS Code"),
                         ("ProgramFiles", "Microsoft VS Code"),
                         ("ProgramW6432", "Microsoft VS Code"),
                         ("ProgramFiles(x86)", "Microsoft VS Code")):
        home = os.environ.get(name)
        if home and (Path(home) / folder / "Code.exe").is_file():
            return True
    return False


def safe_file(path):
    """只讀本副本的普通檔案。"""
    if not path.is_file() or not (path.resolve().is_relative_to(ROOT) or path.resolve().is_relative_to(VENV)):
        return False
    return not path.is_symlink()


def practice_ok():
    for name in ("第一次驗證.ipynb", "評分篩選.ipynb"):
        file = ROOT / "practice" / name
        if not safe_file(file):
            return False
        data = json.loads(file.read_text(encoding="utf-8-sig"))
        if data["nbformat"] != 4 or not any(c.get("cell_type") == "code" for c in data["cells"]):
            return False
    return True


def meeting_ok():
    folder = ROOT / "meeting"
    if not folder.is_dir() or folder.is_junction() or folder.is_symlink():
        return False
    refs = {
        "test_duration.py": "f7bf4cad046f42e041b83368d766f69b01abdb5033d0b389b3f3e6ec6f7fb78f",
    }
    for name, digest in refs.items():
        p = folder / name
        if not safe_file(p) or sha256(p.read_text("utf-8-sig").encode("utf-8")).hexdigest() != digest:
            return False
    return safe_file(folder / "duration.py")


def movie_ok():
    refs = json.loads((LAB / "baseline.json").read_text("utf-8-sig"))
    if len(refs) != 48:
        return False
    for name, digest in refs.items():
        path = ROOT / "movie" / name
        if not safe_file(path) or sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != digest:
            return False
    return True


def port_ok():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as test:
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            test.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        test.bind(("127.0.0.1", 8008))
    return True


def classroom_ok():
    kernel = VENV / "share/jupyter/kernels/python3/kernel.json"
    if not all(safe_file(p) for p in (PYTHON, kernel)):
        return False
    if Path(json.loads(kernel.read_text("utf-8"))["argv"][0]) != PYTHON:
        return False
    site = VENV / "Lib/site-packages"
    names = ("jupyterlab", "ipykernel", "pandas", "django", "nbformat", "requests", "psutil")
    return all(safe_file(site / n / "__init__.py") for n in names)


def confirm(check):
    try:
        return bool(check())
    except (OSError, ValueError, TypeError, IndexError, KeyError, RecursionError, AttributeError):
        return False


def result(ok, yes, no):
    print(("[通過] " + yes) if ok else ("[待辦] " + no))


def main():
    print("MovieLab   課前環境檢查")
    machine = os.environ.get("PROCESSOR_ARCHITEW6432") or os.environ.get("PROCESSOR_ARCHITECTURE", "")
    win = sys.platform == "win32" and machine.upper() == "AMD64"
    py = sys.version_info[:2] == (3, 12) and sys.maxsize >= 2**32
    result(win, "Windows x64", "請向講師借用 Windows x64 電腦")
    result(py, "Python 3.12（64 位元）", "第 3 頁安裝 Python 3.12（64 位元）")
    if confirm(app_present):
        print("[通過] 找到 VS Code 編輯器")
    else:
        print("[手動] 開始功能表找 Visual Studio Code，沒裝看第 5 頁")
    print("[手動] 第 5 頁登入 Copilot，第 6 頁用 Ask 送出「請只回答 OK」，第 10 頁再讀程式。")
    meeting = confirm(meeting_ok)
    books = confirm(practice_ok)
    project = confirm(movie_ok)
    port = confirm(port_ok)
    env = confirm(classroom_ok)
    result(meeting, "meeting 程式及測試檔齊全", "meeting 檔案缺少或測試設定有變動")
    result(books, "practice 兩本筆記可讀取", "practice 練習筆記缺少或無法讀取")
    result(project, "電影專案 48 個原始檔一致", "電影原始檔有差異，請保留現有副本")
    result(port, "電影網站可使用 8008", "8008 暫不可用，請先看網站是否已開")
    result(env, "課堂 JupyterLab 與核心已就緒", "課堂 JupyterLab 尚未就緒")
    print()
    if not (win and py):
        print("下一步  確認電腦及 Python 版本後再檢查。")
    elif not (meeting and books and project):
        print("下一步  請保留自己的作業，再請講師協助比對原始副本。")
    elif not env:
        print("下一步  第 4 頁按兩下 setup.cmd 安裝課堂環境。")
    elif not port:
        print("下一步  若未開啟網站，第 9 頁請講師協助。")
    else:
        print("下一步  第 6 頁確認收到回覆並開啟 movie，第 9 頁按兩下 start.cmd。")
    return 0 if all((win, py, meeting, books, project, port, env)) else 1


if __name__ == "__main__":
    raise SystemExit(main())

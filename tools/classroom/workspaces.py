"""Build missing lab copies from versioned inputs. Never refresh student files in place."""
import hashlib
import json
import os
from pathlib import Path
import tempfile
import time
from environment import ROOT

LABS = {"1": "MovieLab", "2": "PromptLab", "3": "ContextLab", "4": "AgentLab"}
WORK = ROOT / "workspace"
HERE = Path(__file__).resolve().parent


def ensure_folder(path, create=False):
    if path.is_symlink() or path.is_junction() or path.resolve() != path:
        raise ValueError(f"資料夾必須在原專案內，且不能是捷徑或連結：{path}")
    if create:
        path.mkdir(exist_ok=True)
    if not path.is_dir():
        raise ValueError(f"找不到資料夾：{path}")


def stamp(data):
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def source_file(path):
    if path != path.resolve() or not path.is_file():
        raise ValueError(f"找不到來源或來源是連結：{path}")
    return path.read_bytes()


def movie_files():
    special = {".gitignore": HERE / "movie_docs/gitignore.txt",
               "README.md": HERE / "movie_docs/README.md"}
    spec = json.loads((HERE / "movie.json").read_text(encoding="utf-8"))
    for key, rec in spec.items():
        if Path(key).is_absolute() or ".." in Path(key).parts or key==".env":
            raise ValueError("電影檔案清單不正確。")
        data = source_file(special.get(key, ROOT / key)).replace(b"\r\n", b"\n")
        if stamp(data) != rec["sha256"]:
            raise ValueError(f"共用來源 {key} 已改動，請保留作品並改用原始版本建立新練習。")
        if rec["eol"] == "crlf":
            data = data.replace(b"\n", b"\r\n")
        yield "movie/" + key, data


def materials(n):
    table = json.loads((HERE / "materials.json").read_text(encoding="utf-8"))[n]
    for key, digest in table.items():
        if Path(key).is_absolute() or ".." in Path(key).parts:
            raise ValueError("模組清單不正確。")
        data = source_file(ROOT / "modules" / f"M0{n}" / key)
        if stamp(data) != digest:
            raise ValueError(f"範本 {key} 已改動，請先核對課程版本。")
        yield key, data
    if n != "4":
        yield from movie_files()


def shortcuts(target, n):
    files = {"py.cmd": r"""@echo off
setlocal
chcp 65001 >nul
set "PYTHONHOME="
set "PYTHONPATH="
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
set "PYTHONNOUSERSITE=1"
set "MOVIEAPP_MODE=demo"
set "TMDB_READ_ACCESS_TOKEN="
set "GEMINI_API_KEY="
if not exist "%~dp0..\..\.venv\Scripts\python.exe" (
  echo Run setup.cmd in the course root first.
  exit /b 2
)
"%~dp0..\..\.venv\Scripts\python.exe" -X utf8 -B %*
exit /b %errorlevel%
"""}
    if n in ("2", "3", "final"):
        for verb in ("start", "check"):
            files[verb+".cmd"] = rf"""@echo off
setlocal
call "%~dp0..\..\classroom.cmd" {verb} {n}
set "rc=%errorlevel%"
if not defined CLASSROOM_HEADLESS pause
exit /b %rc%
"""
    for key, text in files.items():
        path = target / key
        if not path.exists():
            with path.open("x", encoding="ascii", newline="\r\n") as f:
                f.write(text)


def publish_lab(staged, target):
    """Retry only a short-lived Windows lock on the final rename."""
    for delay in (0.2, 0.5, 1.0, None):
        if os.path.lexists(target):
            raise ValueError(f"{target.name} 已在其他視窗建立。請重新選擇模組，確認原作品。")
        try:
            staged.rename(target)
            return
        except OSError as exc:
            if getattr(exc, "winerror", None) not in (5, 32, 33):
                raise
            if delay is None:
                raise ValueError(
                    f"建立 {target.name} 時存取被拒，已重試 3 次。"
                    "請關閉占用該資料夾的視窗，重開 classroom.cmd 再選一次模組。"
                    "若仍失敗，保留 workspace，請講師協助。"
                ) from exc
            time.sleep(delay)


def workspace(n):
    ensure_folder(WORK, create=True)
    path = WORK / LABS[n]
    if n == "2":
        ensure_folder(WORK / "Todo", create=True)
    if path.exists():
        ensure_folder(path)
        required = ["第一次使用.html", "py.cmd", ".course.json"]
        if n != "4":
            required += ["movie/build_modules.py", "movie/notebooks/05_接成服務.ipynb"]
        if any(not (path / f).is_file() for f in required):
            raise ValueError(f"現有 {path.name} 不完整。先將資料夾另取新名保存，再重開模組。")
        if n != "4":
            ensure_folder(path / "movie")
        print("沿用原作品，不覆蓋。", path)
        return path
    # A locked staging file can also prevent cleanup. Keep the actionable error.
    with tempfile.TemporaryDirectory(prefix=".init-", dir=WORK, ignore_cleanup_errors=True) as tmp:
        new = Path(tmp) / LABS[n]
        for key, content in materials(n):
            file = new / key
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_bytes(content)
        shortcuts(new, n)
        (new / ".course.json").write_text(json.dumps({"module":n,"lab":LABS[n]}), encoding="utf-8")
        publish_lab(new, path)
    print("已建立獨立練習區。", path)
    return path


def final_path():
    path = WORK / "Final_Movie"
    for folder in (WORK, path, path / "movie"):
        ensure_folder(folder)
    if not (path / "movie/build_modules.py").is_file():
        raise ValueError("請先完成整合。")
    return path


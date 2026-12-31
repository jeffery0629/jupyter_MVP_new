"""課程入口。所有路徑均依照程式位置解析，從任意目錄呼叫皆可。"""
import argparse
import unicodedata
import os
import subprocess
import sys
from pathlib import Path
import shutil
from environment import ROOT, PYTHON, PORTS, ready, install, free, kernel_ok, inspect_env
from workspaces import WORK, LABS, workspace, ensure_folder, final_path, shortcuts

DEMO = dict(os.environ, MOVIEAPP_MODE="demo", PYTHONUTF8="1",
            TMDB_READ_ACCESS_TOKEN="", GEMINI_API_KEY="",
            PYTHONDONTWRITEBYTECODE="1", PYTHONNOUSERSITE="1")
DEMO.pop("PYTHONPATH", None)
DEMO.pop("PYTHONHOME", None)


def execute(folder, *args):
    return subprocess.run([PYTHON, "-B", "-X", "utf8", *args],
                          cwd=folder, env=DEMO, check=True).returncode


def require():
    if not inspect_env() or not kernel_ok():
        raise ValueError("請先執行專案根目錄的 setup.cmd，確認共用環境就緒。")


def website(n, action):
    require()
    lab = final_path() if n == "final" else workspace(n)
    movie = lab / "movie"
    if n == "1":
        if action == "start":
            return execute(lab, "-I", "lab/launch.py", "start")
        execute(lab, "-I", "lab/intact.py")
        execute(movie, "build_modules.py", "--check")
        return execute(lab, "-I", "lab/verify.py")
    if action == "check" and n != "final":
        execute(movie, "../核對修改.py", "--after")
    execute(movie, "build_modules.py", "--check")
    if action == "check":
        print("接著執行既有測試。通過後仍需開啟網站人工核對分享或匯出。")
        return execute(movie, "-m", "unittest", "discover", "-s", "tests")
    port = PORTS[n]
    if not free(port):
        raise ValueError(f"{port} 已占用。請確認舊視窗，若要重啟請在舊視窗按 Ctrl+C。")
    print(f"{lab.name}  http://127.0.0.1:{port}/   停止請按 Ctrl+C")
    return execute(movie, "server/manage.py", "runserver", f"127.0.0.1:{port}", "--noreload")


def merge(preview, yes):
    require()
    for lab in ("PromptLab", "ContextLab"):
        if not (WORK / lab / "movie").is_dir():
            raise ValueError("請先在模組二和三各自實作並重建電影網站。")
        ensure_folder(WORK / lab / "movie")
    args = ["--preview"] if preview else (["--yes"] if yes else [])
    # Invoke only the versioned course tool, never a script discovered in student input.
    script = ROOT / "modules/M03/整合驗收/merge.py"
    execute(ROOT, script, *args)
    if not preview and (WORK / "Final_Movie/movie").is_dir():
        output = final_path()
        shortcuts(output, "final")
        print("請先用 workspace\\Final_Movie\\check.cmd 檢查，然後執行 start.cmd。")
        print("整合網站 http://127.0.0.1:8040/，請確認分享讀取收藏、匯出讀取畫面。")
    return 0


def summary():
    for name in [*LABS.values(), "Todo", "Final_Movie"]:
        p = WORK / name
        msg = "尚未建立"
        if p.is_dir():
            msg = "已建立"
            if name == "Todo":
                files = ("index.html","styles.css","model.js","view.js","controller.js")
                msg = f"已找到 {sum((p / f).is_file() for f in files)} / 5 個檔案"
            elif name in ("PromptLab", "ContextLab", "Final_Movie"):
                nb = Path("notebooks/05_接成服務.ipynb")
                if (p / "movie" / nb).is_file():
                    edited = (p / "movie" / nb).read_bytes() != (ROOT / nb).read_bytes()
                    msg = "第 05 本已有異動" if edited else "第 05 本仍與原版相同"
        print(f"{name:14} {msg}")
    print("此處只報告檔案狀態。驗收結果請看各模組的實作紀錄。")
    return 0


def code(target, no_open):
    if target in ("2", "3", "1", "4"):
        path = workspace(target) / ("B" if target=="4" else "movie")
    elif target=="todo":
        workspace("2")
        path = WORK / "Todo"
    elif target=="final":
        path = final_path() / "movie"
    else:
        raise ValueError("請選 1、2、3、4、todo 或 final。")
    ensure_folder(path)
    print("VS Code 工作資料夾", path)
    if no_open or os.environ.get("CLASSROOM_HEADLESS"):
        return 0
    installs = [Path(os.environ[key]) / rel / "Microsoft VS Code/Code.exe"
                for key, rel in (("LOCALAPPDATA","Programs"),("ProgramFiles",""))
                if os.environ.get(key)]
    command = shutil.which("code.cmd")
    if command:
        installs.append(Path(command).resolve().parents[1] / "Code.exe")
    for exe in installs:
        if exe.is_file():
            subprocess.Popen([exe, "--reuse-window", str(path)], cwd=path)
            return 0
    raise ValueError("找不到 VS Code，請從開始功能表開啟，再用「檔案 → 開啟資料夾」選擇上方路徑。")


def read_choice(prompt, choices):
    while True:
        try:
            raw = input(prompt)
        except EOFError:
            return "0"
        choice = unicodedata.normalize("NFKC", raw).strip().lower()
        if choice in choices:
            return choice
        print("看不到這個選項。請輸入 " + "、".join(choices) + "，再按 Enter。")


def menu():
    print("""
  AI 系統架構設計  ｜  21 小時
  1  MovieLab    軟體工程與電影網站
  2  PromptLab   分享待看清單與獨立 Todo
  3  ContextLab  匯出 CSV 與情境驗收
  4  AgentLab    分工、驗收與重播
  5  JupyterLab  模組一練習筆記
  6  電影網站    選擇副本
  7  整合成果    合併自己的分享與匯出
  8  進度        檢查練習資料夾
  9  環境        檢查 Python 與工具
  V  VS Code     在同一視窗開啟指定練習
  0  離開
""")
    a = read_choice("選擇項目再按 Enter > ", [*"123456789", "v", "0"])
    if a == "v":
        target = read_choice("先儲存工作。輸入 1、2、3、4、todo、final 或 0 離開 > ",
                             [*LABS, "todo", "final", "0"])
        return ["0"] if target == "0" else ["code", target]
    if a == "6":
        target = read_choice("輸入 1、2、3、final 或 0 離開 > ", ["1","2","3","final","0"])
        return ["0"] if target == "0" else ["start", target]
    return [{"5":"notebooks", "7":"merge", "8":"status", "9":"ready"}.get(a,a)]


def main(argv):
    if not argv:
        argv = menu()
    parser = argparse.ArgumentParser(description="課程管理與操作")
    parser.add_argument("action", choices=[*LABS, "0", "setup","ready","status","merge",
                                          "start","check","notebooks","prepare","code"])
    parser.add_argument("target", nargs="?", choices=[*LABS, "all", "final", "todo"])
    parser.add_argument("--no-open", action="store_true")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--preview", action="store_true")
    group.add_argument("--yes", action="store_true")
    opts = parser.parse_args(argv)
    act, dest = opts.action, opts.target
    if os.environ.get("CLASSROOM_HEADLESS"):
        DEMO.update(MOVIELAB_HEADLESS="1", MOVIELAB_NO_BROWSER="1")
    if act == "0":
        return 0
    if act in ("ready", "setup", "status"):
        return {"ready":ready, "setup":install, "status":summary}[act]()
    if act == "code":
        return code(dest, opts.no_open)
    if act == "merge":
        return merge(opts.preview, opts.yes)
    if act == "notebooks":
        require()
        return execute(workspace("1"), "-I", "lab/launch.py", "notebooks")
    if act in ("start", "check"):
        if dest not in PORTS:
            parser.error("請指定電影版本 1、2、3 或 final。")
        return website(dest, act)
    if act in LABS:
        dest = act
    if dest not in (*LABS, "all"):
        parser.error("請選擇 1、2、3、4 或 all。")
    for n in (LABS if dest=="all" else (dest,)):
        loc = workspace(n)
        print("課程導覽", loc / "第一次使用.html")
        print("VS Code 工作資料夾", loc / ("B" if n=="4" else "movie"))
        if n=="1":
            print("儲存目前工作。重新開啟 classroom.cmd，輸入 V 按 Enter，再輸入 1 按 Enter。")
            print("展開 server → static → render.js，再用 Ask 試問「請只回答 OK」。")
            print("第 9 頁從 MovieLab 執行 start.cmd。若只看到 movie 內的檔案，請往上一層。")
        if n=="2":
            print("第 39 頁起使用", WORK / "Todo")
        if act in LABS and os.name=="nt" and not opts.no_open and not os.environ.get("CLASSROOM_HEADLESS"):
            os.startfile(str(loc / "第一次使用.html"))
            os.startfile(str(loc))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except subprocess.CalledProcessError as e:
        print("步驟未完成，請查看上方的具體訊息。原有作業已保留。", file=sys.stderr)
        sys.exit(e.returncode or 1)
    except (OSError, ValueError, EOFError) as e:
        print(f"無法繼續：{e}", file=sys.stderr)
        if str(e).startswith(("共用來源", "範本 ", "找不到來源")):
            print("先保留整份舊資料夾。將同版 ZIP 全部解壓縮到新位置，重做環境檢查與安裝。", file=sys.stderr)
            print("在新資料夾用 classroom.cmd 建立練習。已有作品時請講師比對副本，勿覆蓋 workspace 或搬移 .venv。", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n已停止。")
        sys.exit(130)


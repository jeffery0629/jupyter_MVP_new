"""MovieLab 課堂啟動器。教學筆記與電影示範網站分開操作。"""
from pathlib import Path
import json, os, subprocess, sys

ROOT = Path(__file__).resolve().parents[1]
MOVIE = ROOT / "movie"
BOOKS = ROOT / "practice"
EXERCISE = BOOKS / "第一次驗證.ipynb"
SCORES = BOOKS / "評分篩選.ipynb"
HOST, PORT = "127.0.0.1", 8008
URL = f"http://{HOST}:{PORT}/"
LAB = ROOT / "lab"
VENV = ROOT.parents[1] / ".venv"
PYTHON = VENV / "Scripts" / "python.exe"
os.chdir(ROOT)
os.environ.update(PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1", PYTHONNOUSERSITE="1",
                  MOVIEAPP_MODE="demo", TMDB_READ_ACCESS_TOKEN="", GEMINI_API_KEY="",
                  IPYTHONDIR=str(VENV/"ipython"), JUPYTER_CONFIG_DIR=str(VENV/"jupyter-config"),
                  JUPYTER_DATA_DIR=str(VENV/"jupyter-data"), JUPYTER_RUNTIME_DIR=str(VENV/"jupyter-runtime"),
                  JUPYTER_PATH=str(VENV/"share/jupyter"), JUPYTER_PREFER_ENV_PATH="1",
                  JUPYTERLAB_SETTINGS_DIR=str(VENV/"lab-settings"), JUPYTERLAB_WORKSPACES_DIR=str(VENV/"lab-workspaces"),
                  JUPYTERLAB_DIR=str(VENV/"share/jupyter/lab"),
                  NO_PROXY="localhost,127.0.0.1,::1", PIP_DISABLE_PIP_VERSION_CHECK="1")
for name in ["PYTHONPATH","PYTHONHOME","JUPYTER_CONFIG_PATH","JUPYTER_TOKEN","JUPYTER_TOKEN_FILE","MOVIEAPP_PORT"]:
    os.environ.pop(name, None)
py = [str(PYTHON), "-I", "-B", "-X", "utf8"]

class HelpNeeded(Exception):
    pass

def say(s):
    print(s, flush=True)

def notebooks():
    """只開啟獨立的練習資料夾，電影網站另由 start.cmd 啟動。"""
    from jupyter_client.kernelspec import KernelSpecManager
    spec = KernelSpecManager().get_kernel_spec("python3")
    if Path(spec.argv[0]).resolve() != PYTHON.resolve():
        raise HelpNeeded("Python 核心與課堂環境不同。請重新執行 setup.cmd。")
    if not EXERCISE.is_file() or not SCORES.is_file():
        raise HelpNeeded("請核對 workspace/MovieLab/practice 裡的兩本練習筆記。請先備份進度，再請講師協助比對原始副本。")
    options=[
             "--ServerApp.ip=127.0.0.1","--ServerApp.port_retries=20",
             "--ServerApp.root_dir="+str(BOOKS), "--ServerApp.log_level=30"]
    port=int(os.environ.get("MOVIELAB_JUPYTER_PORT","8888"))
    if not 1024<=port<=65535 or port==8008:
        raise HelpNeeded("請使用 8888 開啟 JupyterLab，8008 留給電影示範網站。")
    options += ["--ServerApp.port="+str(port)]
    headless = os.environ.get("MOVIELAB_HEADLESS")=="1"
    if headless:
        options.append("--no-browser")
    else:
        from jupyter_server.serverapp import list_running_servers
        import webbrowser, urllib.parse
        for s in list_running_servers():
            if (Path(s.get("root_dir","")).resolve()==BOOKS and
                urllib.parse.urlsplit(s.get("url","")).hostname=="127.0.0.1"):
                opened=webbrowser.open(s["url"]+"lab?"+urllib.parse.urlencode({"token":s.get("token","")}))
                if not opened:
                    raise HelpNeeded("瀏覽器沒有開啟。請檢查預設瀏覽器後再試，勿分享登入連結。")
                say("已重新開啟這份 JupyterLab，請回到瀏覽器。")
                return
        options.append("--ServerApp.open_browser=True")
    say("正在啟動 JupyterLab。請保留這個視窗。")
    say("若 1 分鐘後仍未出現分頁，可再次按兩下 start-notebooks.cmd。")
    say("按兩下「第一次驗證.ipynb」，選擇 Python 3 (ipykernel)。")
    say("下課前請先存檔，再從 File 選擇 Shut Down。\n")
    status=subprocess.call(py+["-m","jupyterlab",*options], cwd=BOOKS)
    if status:
        raise HelpNeeded("JupyterLab 未正常結束。請讓老師協助檢查啟動視窗。")

def start():
    os.environ["DJANGO_SETTINGS_MODULE"]="config.settings"
    import socket
    import threading
    from urllib.request import build_opener, ProxyHandler

    print("MovieLab   本機示範\n", flush=True)
    sys.path[:0] = [str(MOVIE), str(MOVIE / "server")]
    try:
        from django.core.servers.basehttp import ThreadedWSGIServer, WSGIRequestHandler
        from config.wsgi import application
    except ImportError as exc:
        raise HelpNeeded("找不到網站套件。請再按兩下 setup.cmd，安裝完成後重試。") from exc

    class DemoServer(ThreadedWSGIServer):
        # Windows 不能讓新程式重複綁定已經有其他服務使用的連接埠。
        def server_bind(self):
            if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
                self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            super().server_bind()

    class QuietHandler(WSGIRequestHandler):
        def log_message(self, *args):
            pass

    try:
        server = DemoServer((HOST, PORT), QuietHandler, allow_reuse_address=False)
    except OSError as exc:
        busy = exc.errno == 10048 or getattr(exc, "winerror", None) == 10048
        if not busy:
            with socket.socket() as probe:
                probe.settimeout(0.4)
                busy = probe.connect_ex((HOST, PORT)) == 0
        if busy:
            raise HelpNeeded(
                "8008 已被使用。\n"
                "若已確認是自己啟動的 MovieLab，請回到 http://127.0.0.1:8008/ 。\n"
                "若找不到已開啟的網站，請找講師協助，不要關閉不認識的程式。"
            ) from exc
        raise HelpNeeded(
            "無法使用本機連接埠 8008。請確認網站是否已經啟動，或請講師協助檢查。"
        ) from exc

    with server:
        server.set_app(application)
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            # 僅在自己的伺服器成功回傳示範模式與首頁後，才打開瀏覽器。
            local = build_opener(ProxyHandler({}))
            try:
                with local.open(URL + "api/keys/", timeout=8) as response:
                    if json.load(response).get("mode") != "demo":
                        raise HelpNeeded("網站未進入示範模式。請讓講師協助檢查。")
                with local.open(URL, timeout=8) as response:
                    if response.status != 200 or not response.read():
                        raise HelpNeeded("無法載入電影首頁。請讓講師協助檢查。")
            except (OSError, ValueError) as exc:
                raise HelpNeeded("無法載入電影網站。請重新開啟 start.cmd，若仍失敗請找講師。") from exc

            print("電影網站已啟動。")
            print(URL)
            print("\n請保留這個視窗。停止網站請在此視窗按 Ctrl+C。", flush=True)
            if os.environ.get("MOVIELAB_NO_BROWSER") != "1" and os.environ.get("MOVIELAB_HEADLESS") != "1":
                try:
                    os.startfile(URL)
                except OSError:
                    print("\n無法自動開啟瀏覽器。請將上方網址貼到瀏覽器的網址列。", flush=True)
            while worker.is_alive():
                worker.join(timeout=0.5)
        finally:
            server.shutdown()


if __name__ == "__main__":
    try:
        if not (MOVIE/"server/manage.py").is_file():
            raise HelpNeeded("請在課程根目錄執行 classroom.cmd 1，再開啟 workspace/MovieLab。")
        if not PYTHON.is_file() or Path(sys.executable).resolve() != PYTHON.resolve():
            raise HelpNeeded("請先回到課程根目錄執行 setup.cmd，再由 MovieLab 的 .cmd 檔操作。")
        if sys.argv[1:] == ["notebooks"]:
            os.environ["PATH"] = str(PYTHON.parent) + os.pathsep + os.environ["PATH"]
            os.environ["VIRTUAL_ENV"] = str(VENV)
            notebooks()
        elif sys.argv[1:] == ["start"]:
            start()
        else:
            raise HelpNeeded("請從 MovieLab 資料夾開啟 setup.cmd、start-notebooks.cmd 或 start.cmd。")
    except HelpNeeded as exc:
        print("\n" + str(exc))
        sys.exit(1)
    except PermissionError:
        print("無法寫入檔案。請檢查工作目錄的寫入權限。")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n已停止。")
        sys.exit(0 if sys.argv[1:] == ["start"] else 1)
    except Exception as exc:
        print(f"執行中斷（{type(exc).__name__}）。請讓講師協助檢查。")
        sys.exit(1)

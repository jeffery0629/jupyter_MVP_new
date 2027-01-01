"""模組一講師用入口。沿用原專案的 Django 應用程式，只提供本機固定資料。"""
from pathlib import Path
import http.client
import json
import os
import socket
import sys
import threading
import time

ROOT = Path(__file__).resolve().parents[1]
HOST = '127.0.0.1'
OPTIONS = {'1': ('movie', 8008, '無分享功能'), '2': ('movie-complete', 8009, '含分享功能')}
HEADLESS = os.environ.get('MOVIELAB_HEADLESS') == '1' or os.environ.get('CLASSROOM_HEADLESS') == '1'


def read_local(port, path):
    """檢查本機的指定服務。不跟隨重新導向，不使用代理。"""
    conn = http.client.HTTPConnection(HOST, port, timeout=3)
    try:
        conn.request('GET', path)
        response = conn.getresponse()
        if response.status != 200:
            raise ValueError('無法檢查網站版本')
        return response.read(1_000_000)
    finally:
        conn.close()


def matches(port, project):
    if json.loads(read_local(port, '/api/keys/')).get('mode') != 'demo':
        return False
    for name in ('render.js', 'actions.js', 'state.js', 'styles.css'):
        original = (project/'server'/'static'/name).read_bytes().replace(b'\r\n', b'\n')
        if read_local(port, '/assets/'+name).replace(b'\r\n', b'\n') != original:
            return False
    for route, expected in [('showtimes', ['星際郵差','午後的書店']), ('miramar',['星際 郵差','雨天練習曲'])]:
        if json.loads(read_local(port, '/api/'+route+'/')).get('movies') != expected:
            return False
    return True


def browser(url):
    print(url, flush=True)
    if not HEADLESS and os.environ.get("MOVIELAB_NO_BROWSER") != "1":
        try:
            os.startfile(url)
        except OSError:
            print("請將上方網址複製到瀏覽器開啟。", flush=True)


def start(choice):
    relative, port, label = OPTIONS[choice]
    project = ROOT/relative
    url = f'http://{HOST}:{port}/'
    print(f'電影推薦系統　{label}　{port}', flush=True)
    if not (project/'server'/'manage.py').is_file():
        print('找不到 ' + relative + '。請先完整解壓縮，保留兩份程式和 launcher 資料夾。')
        return 1
    sys.path[:0] = [str(project), str(project/'server')]
    os.environ.update(DJANGO_SETTINGS_MODULE="config.settings", MOVIEAPP_MODE="demo",
                      TMDB_READ_ACCESS_TOKEN="", GEMINI_API_KEY="", NO_PROXY="127.0.0.1,localhost")
    from django.core.servers.basehttp import ThreadedWSGIServer, WSGIRequestHandler
    from django.views.decorators.csrf import ensure_csrf_cookie
    from django.views.decorators.http import require_GET
    from django.http import HttpResponse, JsonResponse
    from movieapp import config
    # 本機展示不允許設定金鑰，亦不必建立空白 .env。只改本行程，原檔維持原樣。
    config.ensure_env_file = config.env_path
    from config.wsgi import application
    from cinema import views

    @require_GET
    @ensure_csrf_cookie
    def titled_index(request):
        page = (project/'server'/'static'/'index.html').read_text(encoding='utf-8')
        return HttpResponse(page.replace('<title>', f'<title>{label} {port} ｜ ', 1), content_type='text/html; charset=utf-8')

    @require_GET
    def demo_keys(request):
        return JsonResponse({'keys':{'tmdb':False,'gemini':False},'mode':'demo'})

    # 讓兩個瀏覽器分頁容易辨識，並停用網頁寫入金鑰的操作。
    views.index = titled_index
    views.keys = demo_keys

    class LocalServer(ThreadedWSGIServer):
        def server_bind(self):
            if hasattr(socket,'SO_EXCLUSIVEADDRUSE'):
                self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            super().server_bind()

    class QuietHandler(WSGIRequestHandler):
        def log_message(self,*args):
            pass

    try:
        server=LocalServer((HOST,port),QuietHandler,allow_reuse_address=False)
    except OSError:
        try:
            if matches(port,project):
                print('已確認相同版本正在本機執行，直接使用原本的服務。請保留原本的啟動視窗。')
                browser(url)
                return 0
        except (OSError, ValueError, http.client.HTTPException, AttributeError):
            pass
        print(f'{port} 已占用或無法啟用。請確認是自己的服務再按 Ctrl+C 停止，其他網站請保留。')
        return 2
    with server:
        server.set_app(application)
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        try:
            if not matches(port,project) or '電影推薦系統'.encode() not in read_local(port,'/'):
                print('版本核對未通過，請確認兩份程式都來自同一個講師包。')
                return 3
            print('網站已啟動。請保留這個視窗。下課後在這裡按 Ctrl+C 停止。')
            browser(url)
            # 無介面驗收時可限定存活秒數。一般雙擊持續服務到使用者關閉。
            seconds=int(os.environ.get("MOVIELAB_SMOKE_SECONDS","0")) if HEADLESS else 0
            deadline=time.monotonic()+seconds
            while thread.is_alive():
                if seconds>0 and time.monotonic()>=deadline:
                    break
                thread.join(timeout=.3)
        finally:
            server.shutdown()
            thread.join(timeout=2)
    return 0


if __name__=='__main__':
    try:
        if len(sys.argv)!=2 or sys.argv[1] not in OPTIONS:
            raise SystemExit('請雙擊 01 或 02 啟動檔。')
        raise SystemExit(start(sys.argv[1]))
    except KeyboardInterrupt:
        print('已停止。')
    except ImportError as exc:
        print('找不到網站套件。請先執行 aisaclass 的 setup.cmd 或本資料夾的 00 檔。')
        print(str(exc))
        sys.exit(4)
    except Exception as exc:
        print(f'網站啟動中斷，請保留這個視窗。{type(exc).__name__}　{exc}')
        sys.exit(5)

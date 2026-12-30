"""共用的 Windows 教室環境，一次安裝，續課不連線。"""
from pathlib import Path
import json
import os
import shutil
import socket
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
ENV = ROOT / ".venv"
PYTHON = ENV / "Scripts/python.exe"
KERNEL = ENV / "share/jupyter/kernels/python3/kernel.json"
PORTS = {"1": 8008, "2": 8010, "3": 8031, "final": 8040}


def inspect_env():
    if not PYTHON.is_file():
        return False
    # Check the actual interpreter, not a potentially stale marker file.
    probe = """
import sys
from pathlib import Path
from importlib.metadata import version
assert sys.version_info[:2]==(3,12) and sys.maxsize>2**32
assert sys.prefix!=sys.base_prefix and Path(sys.prefix).samefile('.venv')
for f in ('requirements.txt','requirements-classroom.txt','requirements-dev.txt'):
    for line in Path(f).read_text(encoding='utf-8-sig').splitlines():
        if '==' in line and not line.lstrip().startswith('#'):
            name, wanted=line.strip().split('==')
            assert version(name)==wanted
"""
    return subprocess.run([PYTHON, "-I", "-B", "-c", probe], cwd=ROOT,
                          capture_output=True).returncode == 0


def kernel_ok():
    try:
        args = json.loads(KERNEL.read_text(encoding="utf-8"))["argv"]
        return Path(args[0]).is_absolute() and Path(args[0]).samefile(PYTHON)
    except (OSError, ValueError, KeyError, TypeError, IndexError):
        return False


def free(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        try:
            if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
                sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            sock.bind(("127.0.0.1", port))
            return True
        except OSError:
            return False


def ready():
    print("✓ Python 3.12（64 位元）", sys.executable)
    for name, cmd, purpose in (("Git", "git", "使用 ZIP 時可略過"),
                               ("VS Code", "code", "先從開始功能表找 Visual Studio Code，若未安裝請看第 5 頁"),
                               ("Node.js", "node", "沒有 Node.js 會略過部分前端測試")):
        path = shutil.which(cmd)
        print(("✓ " if path else "○ ") + name, path or ("找不到指令。" + purpose))
    print("第 6 頁　先選 1 建立練習，再重開 classroom.cmd 選 V、1 開專案。")
    for k, p in PORTS.items():
        print(f"  {p}  {'整合' if k=='final' else '模組'+k}　" +
              ("可用" if free(p) else "已使用，請核對舊網站視窗"))
    if inspect_env() and kernel_ok():
        print("✓ 課堂 JupyterLab 與核心已就緒。")
        print("  第 6 頁　Copilot 需另行確認。看到 render.js 後在 Ask 試問「請只回答 OK」。")
        print(r"  第 9 頁　網站需另外啟動。雙擊 workspace\MovieLab\start.cmd，看見三張電影卡。")
        print("未連上 AI 仍能閱讀程式與開站。其他模組請執行 classroom.cmd 選課。")
        return 0
    print("下一步：請在專案根目錄執行 setup.cmd，完成後再按 ready.cmd。")
    print("若安裝視窗正在下載，請勿重複啟動。保留視窗，先做第 5 頁安裝 VS Code。")
    return 1


def install():
    if ENV.is_symlink() or ENV.is_junction():
        raise ValueError(".venv 指向其他位置。請使用本專案自己的虛擬環境。")
    if not PYTHON.is_file():
        if ENV.exists() and any(ENV.iterdir()):
            raise ValueError("既有 .venv 不是可用的 Windows 環境。請先更名保存，再重試。")
        print("[1/3] 建立一份共用 .venv。")
        subprocess.run([sys.executable, "-I", "-B", "-m", "venv", ENV], check=True)
    py = [PYTHON, "-I", "-B", "-X", "utf8"]
    if subprocess.run(py + ["-c", "import sys; from pathlib import Path; "
                              "sys.exit(not (sys.version_info[:2]==(3,12) and sys.maxsize>2**32 "
                              "and sys.prefix!=sys.base_prefix and Path(sys.prefix).samefile('.venv')))"],
                      cwd=ROOT).returncode:
        raise ValueError("共用環境版本有誤。請先更名保存 .venv，以 Python 3.12 x64 重試。")
    if not inspect_env():
        print("[2/3] 安裝 JupyterLab、網站和驗收工具。下載時保留此視窗，先做第 5 頁安裝 VS Code。")
        # requirements-dev includes the classroom dependencies, nbformat and nbclient.
        subprocess.run(py + ["-m", "pip", "install", "--require-virtualenv",
                             "--no-input", "--disable-pip-version-check", "--only-binary=:all:",
                             "-r", "requirements-dev.txt"], cwd=ROOT, check=True)
    else:
        print("[2/3] 共用套件版本已符合，略過下載。")
    print("[3/3] 檢查套件與課堂核心。")
    subprocess.run(py + ["-c", "import jupyterlab,ipykernel,django,requests,pandas,psutil,nbformat,nbclient"],
                   check=True, cwd=ROOT)
    if not kernel_ok():
        env = dict(os.environ, IPYTHONDIR=str(ENV / "ipython"),
                   JUPYTER_CONFIG_DIR=str(ENV / "jupyter-config"))
        subprocess.run(py + ["-m", "ipykernel", "install", "--sys-prefix", "--name", "python3",
                             "--display-name", "Python 3 (ipykernel)"], check=True, env=env)
    if not (inspect_env() and kernel_ok()):
        raise ValueError("環境核對未通過。請執行 ready.cmd 檢查。")
    print("安裝完成。課堂 JupyterLab 與核心已就緒。後續四個模組共用這份環境。")
    print("請執行 classroom.cmd 選擇模組，也可直接在 PowerShell 執行 .\\classroom.cmd 1。")
    return 0


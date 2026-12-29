"""教材維護者才需要執行。只索引目前已納入 Git 的模組教材。"""
from pathlib import Path
import json
import subprocess
from environment import ROOT
from workspaces import stamp, source_file


def index():
    raw = subprocess.check_output(["git", "ls-files", "-z", "--", "modules"], cwd=ROOT)
    files = {str(i):{} for i in range(1,5)}
    for path in sorted(raw.decode("utf-8").split("\x00")):
        if not path:
            continue
        _, lab, name = path.split("/",2)
        if Path(name).name.startswith(".env") or Path(name).suffix.lower() in (".zip",".pyc"):
            raise ValueError(path)
        files[str(int(lab[1:]))][name] = stamp(source_file(ROOT / path))
    assert all("第一次使用.html" in v for v in files.values())
    Path(__file__).with_name("materials.json").write_text(
        json.dumps(files, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print("已索引模組", [len(v) for v in files.values()])


if __name__ == "__main__":
    index()

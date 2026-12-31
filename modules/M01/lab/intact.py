"""逐一核對原始副本。比對共用起始範本，允許 Git 換行差異。"""
from pathlib import Path
from hashlib import sha256
import json, sys

here = Path(__file__).resolve().parent
movie = here.parent / "movie"
original = json.loads((here/"baseline.json").read_text(encoding="utf8"))
current = {}
for path in movie.rglob("*"):
    if not path.is_file() or "__pycache__" in path.parts or path.suffix == ".pyc":
        continue
    key = path.relative_to(movie).as_posix()
    if key not in original and (key == ".vscode/settings.json" or
                                (key.startswith("notebooks/.ipynb_checkpoints/") and
                                 key.endswith("-checkpoint.ipynb"))):
        print("略過編輯器的本機設定或筆記暫存", key)
        continue
    # app 啟動時 Django 會建立固定的空白 .env。只容許此版本，絕不印出內容。
    if key == ".env" and sha256(path.read_bytes().replace(b"\r\n",b"\n")).hexdigest() == "15ae6cbd83ab53df0c2900c4a4531622eb6bae71ea9f9f2388978c2233d967cb":
        continue
    if key not in original:
        current[key] = None
    else:
        current[key] = sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
errors = 0
for key in sorted(set(current) | set(original)):
    if key not in current:
        print("缺少", key)
    elif key not in original:
        print("新增", key)
    elif current[key] != original[key]:
        print("變更", key)
    else:
        continue
    errors += 1
if errors:
    print("保留差異供核對。請先備份練習，再由講師協助比對原始檔案，避免覆寫自己的進度。")
    sys.exit(1)
print(f"核對完成。電影起始版 {len(current)} 個檔案均與課程原稿相同。")

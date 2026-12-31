"""ContextLab 的 Notebook 05 備份與復原。只使用 Python 標準函式庫。"""
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT / '備份紀錄'
NOTEBOOK = ROOT / 'movie' / 'notebooks' / '05_接成服務.ipynb'


def plain(path):
    # 檢查每一層，避免經由連結誤寫到其他練習副本。
    if not path.is_relative_to(ROOT):
        raise ValueError('檔案不在這份練習副本內。')
    for p in [path, *path.parents]:
        if p == ROOT:
            break
        if p.is_symlink() or p.is_junction() or p.resolve() != p:
            raise ValueError('路徑中有捷徑或連結，請改用這份 ContextLab 內的實體檔案。')
    return path


def check_lab():
    tag = plain(ROOT / '.course.json')
    if ROOT.name != 'ContextLab' or not tag.is_file() or json.loads(tag.read_text('utf-8-sig')) != {'module':'3','lab':'ContextLab'}:
        raise ValueError('請在 aisaclass 執行 classroom.cmd 3，再從 workspace\\ContextLab 開啟本工具。')
    if not plain(NOTEBOOK).parent.is_dir():
        raise ValueError('找不到 movie\\notebooks，請先確認所在副本。')
    plain(ARCHIVE).mkdir(exist_ok=True)


def validate(data):
    try:
        cells = json.loads(data.decode('utf-8-sig'))['cells']
        if not isinstance(cells, list) or len(cells) != 57:
            raise ValueError
        for index, name in [(31,'data'),(33,'actions'),(35,'render')]:
            source = ''.join(cells[index-1]['source'])
            if source.partition('\n')[0].split() != ['%%writefile','../server/static/' + name + '.js']:
                raise ValueError
    except (TypeError, KeyError, IndexError, ValueError, UnicodeError):
        raise ValueError('Notebook 05 已無法解析或格次不合。先保留目前檔案，再選擇本輪開始前的備份。') from None


def stamp(data):
    return hashlib.sha256(data).hexdigest()


def save(data, label):
    # 每次建立獨立資料夾，不覆蓋同名備份。保留原始位元組，故障稿也能完整保存。
    prefix = label + '_' + datetime.now().strftime('%Y%m%d_%H%M%S_%f') + '_'
    slot = Path(tempfile.mkdtemp(prefix=prefix, dir=ARCHIVE))
    (slot/NOTEBOOK.name).write_bytes(data)
    (slot/'sha256.txt').write_text(stamp(data),encoding='ascii')
    if read_slot(slot) != data:
        raise ValueError('備份讀回結果不符。原檔未被替換。')
    return slot


def read_slot(slot):
    data = plain(slot/NOTEBOOK.name).read_bytes()
    if stamp(data) != plain(slot/'sha256.txt').read_text('ascii').strip():
        raise ValueError('這份備份存檔後又被修改過，請另選一份。')
    return data


def backup():
    if not NOTEBOOK.is_file():
        raise ValueError('找不到 Notebook 05，請先檢查檔名或改用復原工具。')
    data = NOTEBOOK.read_bytes()
    validate(data)
    slot = save(data,'備份')
    print('備份完成，請記下本輪資料夾名稱。')
    print(slot)
    print('已確認能讀回備份。是否符合課堂起點，仍需用 --start 核對。')


def next_check():
    print(r'若選的是本輪乾淨備份，請在 movie 內執行 ..\py.cmd ..\核對修改.py --start。')
    print('若提示「來源符合，僅網站產生檔不同步」，按核對提示確認差異後重建，再核對起點。')
    print('若有其他差異或要保留的修改，停下來先另存作品，詳見「備份與復原.md」。')


def restore():
    slots = sorted(ARCHIVE.glob('備份_*'), key=lambda p:p.name, reverse=True)
    if not slots:
        raise ValueError('尚無本工具建立的備份。先保留故障稿，請講師協助找回同版本的乾淨來源。')
    print('選擇本次修改開始前的備份。最新一份排在最上面。')
    for i,slot in enumerate(slots,1):
        print(f'{i}　{slot.name}')
    which = input('輸入備份編號，或直接按 Enter 取消 > ').strip()
    if not which.isdecimal() or not 1 <= int(which) <= len(slots):
        print('已取消。未替換任何檔案。')
        return
    slot = slots[int(which)-1]
    data = read_slot(slot)
    validate(data)
    previous = NOTEBOOK.read_bytes() if NOTEBOOK.exists() else None
    if previous == data:
        print('目前檔案與所選備份完全相同，無須替換。')
        next_check()
        return
    print('選定的備份　',slot.name)
    print('將復原至　',NOTEBOOK)
    print('請停止 AI 編輯，關閉 Notebook 分頁，避免稍後存回舊內容。')
    if previous is not None:
        print('原有檔案會先保存至「備份紀錄」中的「復原前」資料夾。')
    if input('確定只替換以上檔案時，輸入大寫 YES 後按 Enter > ').strip() != 'YES':
        print('已取消。未替換任何檔案。')
        return
    if previous is not None:
        saved = save(previous,'復原前')
        print('原檔已另存於　',saved)
    with tempfile.NamedTemporaryFile(dir=NOTEBOOK.parent,prefix='.m03-',delete=False) as f:
        temp = Path(f.name)
        f.write(data)
    try:
        if temp.read_bytes() != data:
            raise ValueError('暫存檔比對失敗，已停止。')
        current = NOTEBOOK.read_bytes() if plain(NOTEBOOK).exists() else None
        if current != previous:
            raise ValueError('檔案在確認期間已變動，已停止。請先關閉編輯器中的檔案再試。')
        os.replace(temp, NOTEBOOK)
    finally:
        temp.unlink(missing_ok=True)
    print('Notebook 05 已復原。其他檔案及網站產出未變動。')
    next_check()


if __name__ == '__main__':
    try:
        check_lab()
        if sys.argv[1:] == ['backup']:
            backup()
        elif sys.argv[1:] == ['restore']:
            restore()
        else:
            raise ValueError('請雙擊 備份.cmd 或 復原.cmd。')
    except (OSError, ValueError, EOFError, KeyboardInterrupt) as exc:
        print('已停止。', exc or '操作已取消。')
        sys.exit(1)

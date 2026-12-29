"""把兩份已核准的 Notebook 05 變更寫入新的離線網頁。使用 Python 標準函式庫。"""
from pathlib import Path
from difflib import SequenceMatcher
import argparse
import json
import re
import sys

HERE = Path(__file__).resolve().parent
STARTER = HERE / "整合起點.json"
FILES = {27: "styles.css", 33: "actions.js", 35: "render.js"}

def sources(path):
    if not path.is_file() or path.suffix.lower() != '.ipynb':
        raise ValueError('請選擇專案內的 Notebook 05。找不到 '+str(path))
    if path.stat().st_size > 5000000:
        raise ValueError('筆記過大，請確認已選第 05 本且沒有額外大量輸出。')
    cells = json.loads(path.read_text(encoding='utf-8-sig'))["cells"]
    out={}
    for n, filename in FILES.items():
        cell=cells[n-1]
        lines=''.join(cell['source']).replace('\r\n','\n').splitlines(keepends=True)
        if cell["cell_type"]!='code' or lines[0].strip()!='%%writefile ../server/static/'+filename:
            raise ValueError(f'第 {n} 格不是 {filename}。請用原課堂版，不要增刪來源格。')
        out[filename]=''.join(lines[1:])
    return out

def merge(base, courses, name):
    lines=base.splitlines(keepends=True)
    edits=[]
    for number,course in enumerate(courses,2):
        new=course[name].splitlines(keepends=True)
        for action,i,j,k,z in SequenceMatcher(None,lines,new,autojunk=False).get_opcodes():
            if action!='equal':edits.append((i,j,new[k:z],number))
    end=len(lines)+1
    for i,j,delta,number in sorted(edits,reverse=True):
        if j>=end:raise ValueError(f'{name} 第 {i+1} 行附近兩份修改相鄰或重疊，請先人工核對。')
        lines[i:j]=delta
        print(f'模組{number}  {name}  原稿第 {i+1} 行附近，增減 {len(delta)-(j-i):+d} 行')
        end=i
    return ''.join(lines)

def choose(default,question):
    if default and default.is_file():
        print(question,default)
        return default
    return Path(input(question+'，請輸入或拖入完整檔案路徑：').strip().strip('"').strip("'"))

def run():
    parser=argparse.ArgumentParser()
    parser.add_argument('--share',type=Path)
    parser.add_argument('--export',type=Path)
    args=parser.parse_args()
    local=HERE.parent/'movie'/'notebooks'/'05_接成服務.ipynb'
    other=HERE.parents[1]/'PromptLab'/'movie'/'notebooks'/'05_接成服務.ipynb' if len(HERE.parents)>1 else None
    a=choose(args.share if args.share else other,'模組二分享版 Notebook 05')
    b=choose(args.export if args.export else local,'模組三匯出版 Notebook 05')
    first,second=sources(a),sources(b)
    base=json.loads(STARTER.read_text(encoding='utf8'))
    for d,num in [(first,2),(second,3)]:
        for f in ('actions.js','render.js'):
            if d[f]==base[f]:
                raise ValueError(f'模組 {num} 的 {f} 沒有變更。先做完自己的功能並存檔，或使用參考頁。')
    if second['styles.css']!=base['styles.css']:
        raise ValueError("匯出版變更了範圍外的樣式，請檢查第 27 格。")
    print('只讀取 27、33、35 格。其他來源格的變更不會帶入整合網頁。')
    host=base['template']
    for name in FILES.values():
        val=merge(base[name],[first,second],name)
        if re.search(r'</(?:script|style)\b',val,re.I):
            raise ValueError('來源有內嵌標籤結束符，請人工檢查。')
        host=host.replace('@@@'+name+'@@@',val)
    if input('已核對這兩份來源，且同意建立新的本機網頁，請輸入 YES：').strip().upper()!='YES':
        raise ValueError('未建立檔案。')
    output=HERE/'自己的整合結果.html'
    if output.exists():
        raise ValueError('已有自己的整合結果.html。請將上次的結果另存檔名，再重做。')
    with output.open('x',encoding='utf8') as fh:fh.write(host)
    print("已建立", output)
    print("請開啟頁面，實測分享、匯出與空清單。成功合併文字仍須在畫面驗收。")
if __name__=='__main__':
    try:run()
    except (ValueError,IndexError,KeyError,OSError,EOFError,TypeError) as err:
        sys.exit("停止整合。"+str(err))

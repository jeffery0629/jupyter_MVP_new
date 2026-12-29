"""AgentLab 第七堂。僅在人工完成審查後，由學員執行。"""
from pathlib import Path
from datetime import datetime
import argparse, json, os, re, subprocess, sys
import check

ROOT = Path(__file__).resolve().parent
def pristine(which,ref):
    problems=[]
    check.inspect_work(which,"complete",ref,problems)
    if which in ("A","Replay"):
        for f in check.SUBMIT:
            p=ROOT/which/f
            if not check.plain(p) or check.digest(p)!=ref[which+"/"+f]: problems.append(str(p)+" 已變更")
    if problems:
        raise SystemExit("\n".join(problems))

def main():
    arg=argparse.ArgumentParser()
    arg.add_argument('--replay',action='store_true')
    opt=arg.parse_args()
    ref=json.loads((ROOT/"baseline.json").read_text(encoding="utf8"))
    folders=["A","Replay" if opt.replay else "B"]
    print("本次使用", "先前的雙代理樣本。只重播測試，不計為本人委派。" if opt.replay else "B 內的本次交件。")
    for d in folders:pristine(d,ref)
    if not check.plain(ROOT/"grade.py") or check.digest(ROOT/"grade.py")!=ref["grade.py"]:
        raise SystemExit("grade.py 已變更，請和原始 modules/M04/grade.py 核對。")
    if not opt.replay:
        snap=ROOT/"snapshots"/"first"/"evidence.json"
        if not check.plain(snap):raise SystemExit("請先在根目錄執行 .\\py.cmd check.py --stage complete --save first")
        data=json.loads(snap.read_text(encoding="utf8"))
        if data["issues"]:raise SystemExit("首版有待查項目，請保留紀錄。如需跟課，使用 .\\py.cmd verify.py --replay")
        for d in folders:
            for f in check.SUBMIT:
                if check.digest(ROOT/d/f)!=data["files"].get(d+'/'+f):
                    raise SystemExit("檔案與封存的首版不同。請核對原交件，勿將返工當成首版。")
    if input("這會執行兩組 Python 程式。確認已讀過兩檔、沒有額外操作且同意執行，請輸入 YES 後按 Enter：").strip().upper()!="YES":
        raise SystemExit("已停止，未執行交件。")
    logdir=ROOT/"results"
    if check.linked(logdir):raise SystemExit("請使用未連結的 results 目錄。")
    logdir.mkdir(exist_ok=True)
    report=logdir/(datetime.now().strftime("%Y%m%d-%H%M%S-%f")+'-'+folders[-1]+'.txt')
    passed=True
    with report.open("x",encoding="utf-8-sig") as output:
        def record(msg):
            print(msg)
            print(msg,file=output,flush=True)
        record("AgentLab 第 7 堂。"+("教學樣本重播，未執行 B。" if opt.replay else "A 為教學基準。B 為本次交件，另查委派方式。"))
        for d in folders:
            for i,cmd in enumerate([["audit.py","case.jsonl"],["-m","unittest"],["../grade.py"]]):
                record(f"\n{d} > python "+' '.join(cmd))
                try:
                    p=subprocess.run([sys.executable,"-B","-X","utf8",*cmd],cwd=ROOT/d,
                        env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1","PYTHONIOENCODING":"utf-8"},timeout=65,
                        capture_output=True,encoding='utf-8',errors="replace",stdin=subprocess.DEVNULL)
                    record(p.stdout+p.stderr+f"退出碼 {p.returncode}")
                    ok=p.returncode==0
                    if i==0:ok=ok and json.loads(p.stdout)=={"missing":["r3"],"errors":["r2"]}
                    if i==1:ok=ok and bool(re.search(r"Ran [1-9]\d* tests?\b",p.stderr))
                    if i==2:ok=ok and '固定案例通過 6/6' in p.stdout
                    passed=passed and ok
                except (ValueError,OSError,subprocess.TimeoutExpired) as err:
                    record("未通過，請檢查輸出與時間。"+str(err))
                    passed=False
        record("兩組輸出與測試均通過，另核對分工和權限。" if passed else "有待查或未通過的結果，先保留首版與報告。")
    print("記錄位置",report)
    return int(not passed)

if __name__=="__main__":
    sys.exit(main())

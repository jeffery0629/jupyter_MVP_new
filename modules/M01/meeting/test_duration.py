"""會議時間不可超過 30 分鐘。執行 python -B test_duration.py。"""
from duration import fits


def run():
    failures = 0
    for minutes, expected in [(29, True), (30, True), (31, False)]:
        actual = fits(minutes)
        passed = actual is expected
        if not passed:
            failures += 1
        result = "通過" if passed else "失敗"
        print(f"{minutes} 分鐘    預期 {expected!s:5}    實際 {actual!s:5}    {result}")
    print(f"通過 {3 - failures} / 3 筆")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(run())

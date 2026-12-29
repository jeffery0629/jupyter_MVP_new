"""第 35 頁的離線對照。只重現課程提示選片與列出片名的部分。"""
MAX_MOVIES_IN_PROMPT = 60
TARGET = "星際郵差"


def title_lines(movies):
    """對應 movieapp/gemini.py 的 build_system_prompt()，測資只有 title。"""
    return [
        f"{number}. {movie['title']}"
        for number, movie in enumerate(movies[:MAX_MOVIES_IN_PROMPT], 1)
    ]


def examples():
    movies = [{"title": f"電影 {i:03}"} for i in range(1, 61)] + [{"title": TARGET}]
    return [movies, [movies[-1], *movies[:-1]]]


def main():
    before, after = examples()
    assert sorted(m["title"] for m in before) == sorted(m["title"] for m in after)
    print("離線示範｜相同 61 部虛構電影，只移動《星際郵差》的位置。")
    for items in [before, after]:
        position = next(i for i, movie in enumerate(items, 1) if movie["title"] == TARGET)
        selected = title_lines(items)
        hit = any(TARGET in row for row in selected)
        result = "有《星際郵差》" if hit else "沒有《星際郵差》"
        print(f"排在第 {position} 筆｜輸入 {len(items)} 部｜提示列出 {len(selected)} 部｜{result}")
        print(f"首筆 {selected[0]}　末筆 {selected[-1]}")
    print("這裡只檢查本輪提示中的片名，沒有向模型發送請求。")


if __name__ == "__main__":
    main()

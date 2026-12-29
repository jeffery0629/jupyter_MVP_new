"""第 23、35 頁選用示範。只讀三份固定紀錄，不啟動網站、MCP 服務或模型。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(name):
    return (ROOT / name).read_text(encoding='utf-8-sig')


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def read_trace():
    rows = [s for s in read('evidence/trace.txt').splitlines()
            if s.startswith(('C > S ', 'S > C '))]
    require(len(rows) == 7, '本例應有七則 JSON-RPC 訊息。')
    messages = [json.loads(s[6:]) for s in rows]
    require(all(m['jsonrpc'] == '2.0' for m in messages), '訊息格式不符。')
    require([s[:1] for s in rows] == list('CSCCSCS'), '請求與回覆的方向有異。')
    require([m.get('id') for m in messages] == [1, 1, None, 2, 2, 3, 3],
            '同一次連線中，無法按 id 配對本例的三組請求與回覆。')
    require('id' not in messages[2] and messages[2]['method'] == 'notifications/initialized',
            '初始化通知不應有 id。')
    call, reply = messages[-2:]
    require(call['method'] == 'tools/call' and call['params']['name'] == 'lookup_movie',
            '第六則應為 lookup_movie 的請求。')
    require(call['params']['arguments']['movie_id'] == 910001, '本例只核對電影 910001。')
    require('error' not in reply and reply['result']['isError'] is False, '工具已回報錯誤。')
    detail = json.loads(reply['result']['content'][0]['text'])
    return call, reply, detail


def assess(call, reply, detail, expected):
    """先查通訊，再核對電影，最後才有依據比較來源。"""
    if reply.get('id') != call['id']:
        return '無法判定這筆回覆對應哪個請求。'
    if detail.get('id') != call['params']['arguments']['movie_id']:
        return '無法確認回傳的電影就是本次查詢的電影。'
    if 'sources' not in detail:
        return '無法驗收影城來源，不能據此認定某家影城缺漏。'
    actual = detail['sources']
    require(isinstance(actual, list) and sorted(actual) == sorted(expected),
            '影城來源有缺漏、多出或重複，請回查原始紀錄。')
    return '通過'


def check_requests(expected):
    """只比對本包人工核過的片單，不從任意文字推論有無場次。"""
    first, second = json.loads(read('evidence/request.json'))['turns']
    a, b = first['model_request'], second['model_request']
    ident = first['mock_response']['id']
    require(first['browser_post']['session_id'] == second['browser_post']['session_id']
            == 'course-case-16', '兩輪應屬同一個網站對話。')
    require(set(a) == {'input', 'model', 'system_instruction'}
            and set(b) == set(a) | {'previous_interaction_id'}
            and b['previous_interaction_id'] == ident == 'mock-01', '請檢查前一輪回覆 ID。')
    require((a['input'], b['input']) == ('這部片在哪些影城上映？', '那今晚幾點有場次？'),
            '課堂的兩個問題已改變。')
    # 完整比對已核過的提示。即使多出一行資訊，也暫停判讀。
    fixture = (
        '你是電影推薦助手，請用繁體中文回答。目前時間：2026年07月01日 10:30:00。\n'
        '以下是目前頁面顯示的電影資料，請依據這些資料回答使用者的問題（例如推薦、比較、說明）。資料裡沒有的電影不要編造。\n'
        '1. 星際郵差（片名: 星際郵差，上映日期: 2026-07-01，評分: 8.2，類型: 動畫、科幻，'
        '上映影城: 秀泰影城、美麗華影城，簡介: 一位郵差與機器人合作，把一封信送到遙遠的星球。這是虛構的教學電影。）'
    )
    require(a['system_instruction'] == b['system_instruction'] == fixture,
            '網站提示與課堂紀錄有異，是否包含場次請重新查證。')
    for turn in (first, second):
        movie, = turn['browser_post']['movies']
        require(movie['meta']['id'] == 910001 and movie['title'] == '星際郵差'
                and sorted(movie['sources']) == sorted(expected), '網站片單或影城來源已改變。')
    require(first['website_reply'] == '《星際郵差》在秀泰影城和美麗華影城上映。',
            '首輪模擬回答已改變，請確認它提供哪些資訊。')


def main():
    call, reply, detail = read_trace()
    expected = json.loads(read('expected.json'))['910001']
    require(sorted(expected) == ['miramar', 'showtimes'], '本例的影城基準已異動。')
    require(assess(call, reply, detail, expected) == '通過', '回覆無法配對或缺必要欄位。')
    print('第 23 頁｜同次連線的七則訊息包含三組請求與回覆，以及一則通知。')
    print(f"外層 id={reply['id']} 配對工具回覆，內層 id={detail['id']} 確認電影。")
    print('來源與基準相符　' + ' / '.join(detail['sources']))
    for title in ('外層 id', '內層 id', 'sources'):
        outer, inner = reply.copy(), detail.copy()
        if title == '外層 id':
            del outer['id']
        elif title == '內層 id':
            del inner['id']
        else:
            del inner['sources']
        print('模擬遮住' + title + '　' + assess(call, outer, inner, expected))
    check_requests(expected)
    print('第 35 頁｜網站兩輪都列《星際郵差》，續問以 mock-01 接續首輪。')
    print('首問有秀泰、美麗華的依據。續問缺當日場次表，無法確認今晚開演時間。')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, IndexError, TypeError, AttributeError) as exc:
        print('停止核對　', exc)
        raise SystemExit(1)

#!/usr/bin/env python3
"""記事に書く細部を、使い捨てのプロファイルの headless Chrome で確かめる。
 1. DevToolsActivePort の中身の行数と、/json の項目の名前
 2. suppress_origin を付けない websocket 接続が通るか
 3. Page.enable のあと、id の無い通知がどれだけ届くか（メソッド名ごとの数）
 4. 存在しないメソッドを送ったときの返事の形
 5. Runtime.evaluate の returnByValue・awaitPromise の有無で、返る値がどう変わるか
結果は verify_details.json に置く。ポート番号は記録しない。"""
import collections, json, os, shutil, subprocess, tempfile, time, urllib.request
import websocket

HERE = os.path.dirname(os.path.abspath(__file__))
URL = 'https://proto.exbridge.jp/ktenken/'
out = {'date': time.strftime('%Y-%m-%d %H:%M:%S %Z')}
prof = tempfile.mkdtemp(prefix='cdp-measure-')
proc = subprocess.Popen(['google-chrome', '--headless=new', '--no-sandbox', '--hide-scrollbars', f'--user-data-dir={prof}',
                         '--remote-debugging-port=0', 'about:blank'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    t0 = time.time()
    f = os.path.join(prof, 'DevToolsActivePort')
    while not os.path.exists(f) and time.time() - t0 < 10:
        time.sleep(0.05)
    out['port_file_wait_sec'] = round(time.time() - t0, 2)
    lines = open(f).read().split('\n')
    out['port_file_lines'] = len(lines)
    out['port_file_line1_is_number'] = lines[0].isdigit()
    out['port_file_line2_head'] = lines[1][:18] if len(lines) > 1 else None
    port = lines[0]
    tabs = json.load(urllib.request.urlopen(f'http://127.0.0.1:{port}/json'))
    out['json_types'] = [t['type'] for t in tabs]
    out['json_keys'] = sorted(tabs[0].keys())
    wsurl = [t for t in tabs if t['type'] == 'page'][0]['webSocketDebuggerUrl']
    out['ws_url_shape'] = wsurl.replace(port, '<port>').rsplit('/', 1)[0] + '/<id>'

    try:
        w2 = websocket.create_connection(wsurl, timeout=10)
        out['without_suppress_origin'] = 'つながった'
        w2.close()
    except Exception as e:
        out['without_suppress_origin'] = f'{type(e).__name__}: {str(e)[:200]}'.replace(port, '<port>')

    ws = websocket.create_connection(wsurl, timeout=60, suppress_origin=True)
    n = [0]
    events = collections.Counter()

    def raw(m, **p):
        n[0] += 1
        ws.send(json.dumps({'id': n[0], 'method': m, 'params': p}))
        while True:
            r = json.loads(ws.recv())
            if r.get('id') == n[0]:
                return r
            events[r.get('method', '?')] += 1

    out['unknown_method_reply'] = raw('Page.noSuchMethod')
    out['page_enable_reply'] = raw('Page.enable')
    out['navigate_reply_keys'] = sorted(raw('Page.navigate', url=URL).get('result', {}).keys())
    t = time.time()
    while time.time() - t < 40:
        if raw('Runtime.evaluate', expression="document.readyState==='complete'", returnByValue=True).get('result', {}).get('result', {}).get('value'):
            break
        time.sleep(0.3)
    out['load_wait_sec'] = round(time.time() - t, 2)
    out['events_skipped_during_load'] = dict(events)

    ex = "[...document.querySelectorAll('a')].slice(0,2).map(a=>a.textContent.trim())"
    out['eval_array_returnByValue'] = raw('Runtime.evaluate', expression=ex, returnByValue=True)['result']['result']
    r = raw('Runtime.evaluate', expression=ex)['result']['result']
    out['eval_array_plain_keys'] = sorted(r.keys())
    out['eval_array_plain_has_value'] = 'value' in r
    pr = "new Promise(r=>setTimeout(()=>r(document.title),300))"
    out['eval_promise_awaitPromise'] = raw('Runtime.evaluate', expression=pr, returnByValue=True, awaitPromise=True)['result']['result']
    r = raw('Runtime.evaluate', expression=pr, returnByValue=True)['result']['result']
    out['eval_promise_plain'] = {k: r.get(k) for k in ('type', 'subtype', 'className', 'value')}
    out['eval_throw_reply_keys'] = sorted(raw('Runtime.evaluate', expression="nai.nai", returnByValue=True)['result'].keys())
    ws.close()
finally:
    proc.terminate()
    time.sleep(0.5)
    shutil.rmtree(prof, ignore_errors=True)
json.dump(out, open(os.path.join(HERE, 'verify_details.json'), 'w'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))

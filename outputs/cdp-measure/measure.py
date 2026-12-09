#!/usr/bin/env python3
"""headless Chrome の --window-size と、CDP の Emulation.setDeviceMetricsOverride で、
同じページの幅がどう変わるかを測る。使い捨てのプロファイルだけを使い、終わったら止めて消す。
  /usr/bin/python3 measure.py [URL]
結果は同じフォルダの result.json と *.png に置く。"""
import base64, json, os, shutil, struct, subprocess, sys, tempfile, time, urllib.request
import websocket

HERE = os.path.dirname(os.path.abspath(__file__))
URL = sys.argv[1] if len(sys.argv) > 1 else 'https://proto.exbridge.jp/ktenken/'
PROBE = ("JSON.stringify({innerWidth:window.innerWidth,innerHeight:window.innerHeight,outerWidth:window.outerWidth,"
         "clientWidth:document.documentElement.clientWidth,scrollWidth:document.documentElement.scrollWidth,"
         "scrollHeight:document.documentElement.scrollHeight,dpr:window.devicePixelRatio,screenWidth:screen.width,"
         "mq600:matchMedia('(max-width:600px)').matches,mq390:matchMedia('(max-width:390px)').matches,"
         "bodyWidth:Math.round(document.body.getBoundingClientRect().width)})")


def png_size(path):
    with open(path, 'rb') as f:
        head = f.read(24)
    return list(struct.unpack('>II', head[16:24]))


def chrome_version():
    return subprocess.run(['google-chrome', '--version'], capture_output=True, text=True).stdout.strip()


def cli_screenshot(name, headless_flag):
    """(a) --screenshot と --window-size=390,844 だけで撮る。"""
    prof = tempfile.mkdtemp(prefix='cdp-measure-')
    out = os.path.join(HERE, name)
    if os.path.exists(out):
        os.remove(out)
    try:
        r = subprocess.run(['google-chrome', headless_flag, '--no-sandbox', '--hide-scrollbars', f'--user-data-dir={prof}',
                            '--window-size=390,844', f'--screenshot={out}', URL],
                           capture_output=True, text=True, timeout=90)
        return {'args': f'{headless_flag} --window-size=390,844 --screenshot', 'exit': r.returncode,
                'png': png_size(out) if os.path.exists(out) else None}
    finally:
        shutil.rmtree(prof, ignore_errors=True)


def cdp_session(name, headless_flag, override):
    """--window-size=390,844 で起動して CDP でつなぐ。override が None なら、何も上書きせずに幅を読むだけ。"""
    prof = tempfile.mkdtemp(prefix='cdp-measure-')
    proc = subprocess.Popen(['google-chrome', headless_flag, '--no-sandbox', '--hide-scrollbars', f'--user-data-dir={prof}',
                             '--remote-debugging-port=0', '--window-size=390,844', 'about:blank'],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        port = None
        for _ in range(100):
            f = os.path.join(prof, 'DevToolsActivePort')
            if os.path.exists(f):
                port = open(f).read().split()[0]
                break
            time.sleep(0.1)
        tabs = json.load(urllib.request.urlopen(f'http://127.0.0.1:{port}/json'))
        ws = websocket.create_connection([t for t in tabs if t['type'] == 'page'][0]['webSocketDebuggerUrl'],
                                         timeout=60, suppress_origin=True)
        n = [0]

        def cmd(m, **p):
            n[0] += 1
            ws.send(json.dumps({'id': n[0], 'method': m, 'params': p}))
            while True:
                r = json.loads(ws.recv())
                if r.get('id') == n[0]:
                    if 'error' in r:
                        raise SystemExit(f'{m}: {r["error"]}')
                    return r.get('result', {})

        def js(e):
            return cmd('Runtime.evaluate', expression=e, returnByValue=True, awaitPromise=True).get('result', {}).get('value')

        if override:
            cmd('Emulation.setDeviceMetricsOverride', **override)
        cmd('Page.enable')
        cmd('Page.navigate', url=URL)
        time.sleep(0.4)
        t = time.time()
        while time.time() - t < 40 and not js("document.readyState==='complete'"):
            time.sleep(0.3)
        time.sleep(1.0)
        res = {'args': f'{headless_flag} --window-size=390,844 + CDP', 'override': override, 'page': json.loads(js(PROBE))}
        for suffix, full in (('view', False), ('full', True)):
            d = cmd('Page.captureScreenshot', format='png', captureBeyondViewport=full)
            p = os.path.join(HERE, f'{name}_{suffix}.png')
            open(p, 'wb').write(base64.b64decode(d['data']))
            res[f'png_{suffix}'] = png_size(p)
        ws.close()
        return res
    finally:
        proc.terminate()
        time.sleep(0.5)
        shutil.rmtree(prof, ignore_errors=True)


MOBILE = dict(width=390, height=844, deviceScaleFactor=2, mobile=True)
result = {'date': time.strftime('%Y-%m-%d %H:%M:%S %Z'), 'chrome': chrome_version(),
          'websocket_client': websocket.__version__, 'url': URL, 'runs': {}}
result['runs']['a_cli_new'] = cli_screenshot('a_cli_new.png', '--headless=new')
result['runs']['a_cli_plain'] = cli_screenshot('a_cli_plain.png', '--headless')
result['runs']['a_cdp_read_only_new'] = cdp_session('a_cdp_read_only_new', '--headless=new', None)
result['runs']['b_cdp_override_new'] = cdp_session('b_cdp_override_new', '--headless=new', MOBILE)
json.dump(result, open(os.path.join(HERE, 'result.json'), 'w'), ensure_ascii=False, indent=1)
print(json.dumps(result, ensure_ascii=False, indent=1))

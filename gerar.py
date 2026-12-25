"""Desenha constancia.jpg (1290x2796) com os dias de treino e de jogo.
Uso: python3 gerar.py entrada.json
entrada.json: {"logs": ["AAAA-MM-DD", ...], "games": ["AAAA-MM-DD", ...], "hoje": "AAAA-MM-DD" (opcional)}
So datas: nenhum outro dado entra aqui, porque a pasta e publica."""
import sys, json, re, base64, datetime as D, io, shutil, pathlib
P = pathlib.Path(__file__).parent
E = json.load(open(sys.argv[1]))
dt = lambda s: D.date.fromisoformat(s)
# sem "hoje" no arquivo, usa a data em Pernambuco
E.setdefault('hoje', D.datetime.now(D.timezone(D.timedelta(hours=-3))).date().isoformat())
for k in ('logs', 'games'):
    assert all(re.fullmatch(r'\d{4}-\d\d-\d\d', x) for x in E[k]), k + ' deve ter so datas'
logs, games, T = set(E['logs']), set(E['games']), dt(E['hoje'])
todos = sorted(x for x in logs | games if x <= E['hoje']); ini = dt(todos[0]) if todos else T
# 365 pontos a partir do primeiro registro (ou de hoje, se ainda nao ha nenhum)
dias = [ini + D.timedelta(i) for i in range(365)]
marks = [0 if d > T else 1 if d.isoformat() in logs else 2 if d.isoformat() in games else 0 for d in dias]
d = dict(marks=marks, today=(T - ini).days)
from playwright.sync_api import sync_playwright
b = lambda x: 'data:font/woff2;base64,' + base64.b64encode((P / x).read_bytes()).decode()
css = '@font-face{font-family:Archivo;font-style:italic;font-weight:800;font-stretch:125%;src:url(' + b('archivo-latin-standard-italic.woff2') + ')}' + ''.join('@font-face{font-family:Geist;font-weight:%d;src:url(%s)}' % (w, b(f'geist-latin-{w}-normal.woff2')) for w in (600, 700, 800))
with sync_playwright() as p:
    exe = shutil.which('google-chrome') or shutil.which('chromium')
    B = p.chromium.launch(**({'executable_path': exe} if exe else {})); pg = B.new_page(); pg.set_content('<style>' + css + '</style>')
    pg.add_script_tag(content=(P / 'plate.js').read_text() + ';window.PLATE=PLATE')
    u = pg.evaluate("async d=>{await Promise.all([600,700,800].map(w=>document.fonts.load(w+' 20px Geist')));const b=await PLATE.pontos(d,'marinho');return await new Promise(r=>{const f=new FileReader();f.onload=()=>r(f.result);f.readAsDataURL(b)})}", d); B.close()
from PIL import Image
im = Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB'); assert im.size == (1290, 2796)
im.save(P / 'constancia.jpg', quality=93, subsampling=0); print('ok, inicio', ini, 'dias ativos', sum(m > 0 for m in marks), 'hoje e o ponto', d['today'] + 1)

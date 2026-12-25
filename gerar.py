"""Desenha constancia.jpg (1290x2796) com os dias de treino e de jogo.
Uso: python3 gerar.py entrada.json
entrada.json: {"logs": ["AAAA-MM-DD", ...], "games": ["AAAA-MM-DD", ...], "gym": [1,3,5,6], "fute": [2,4], "hoje": "AAAA-MM-DD"}
gym e fute: dias da semana com treino e com futevolei, 0 = domingo. So datas: nenhum outro dado entra aqui, porque a pasta e publica."""
import sys, json, re, base64, calendar, datetime as D, io, shutil, pathlib
P = pathlib.Path(__file__).parent
E = json.load(open(sys.argv[1]))
dt = lambda s: D.date.fromisoformat(s)
for k in ('logs', 'games'):
    assert all(re.fullmatch(r'\d{4}-\d\d-\d\d', x) for x in E[k]), k + ' deve ter so datas'
logs, games, gym, fute, T = set(E['logs']), set(E['games']), set(E['gym']), set(E['fute']), dt(E['hoje'])
wd = lambda d: (d.weekday() + 1) % 7
todos = sorted(logs | games); ini = dt(todos[0]) if todos else T
n = calendar.monthrange(T.year, T.month)[1]; dias = [D.date(T.year, T.month, i) for i in range(1, n + 1)]
marks = [1 if d.isoformat() in logs else 2 if d.isoformat() in games else 0 for d in dias]
plan = [0 if d < ini else 1 if wd(d) in gym else 2 if wd(d) in fute else 0 for d in dias]
def seguidas():
    seg = T - D.timedelta(T.weekday()); c = 0
    for w in range(52):
        a = seg - D.timedelta(7 * w); k = sum((a + D.timedelta(i)).isoformat() in logs for i in range(7))
        if gym and k >= len(gym): c += 1
        elif w: break
    return c
s = seguidas(); g, f = len(gym), len(fute)
d = dict(month='Janeiro Fevereiro Março Abril Maio Junho Julho Agosto Setembro Outubro Novembro Dezembro'.split()[T.month - 1], first=dias[0].weekday(), now=True, future=False, n=n, marks=marks, plan=plan, today=T.day,
         active=sum(m > 0 for m in marks), goal=sum(1 for m, p in zip(marks, plan) if m or p),
         l2=(f'{s} semana completa' if s == 1 else f'{s} semanas completas seguidas') if s else f'{g} treinos e {f} jogos por semana', l3=f'até {T.day:02d}/{T.month:02d}')
from playwright.sync_api import sync_playwright
b = lambda x: 'data:font/woff2;base64,' + base64.b64encode((P / x).read_bytes()).decode()
css = '@font-face{font-family:Archivo;font-style:italic;font-weight:800;font-stretch:125%;src:url(' + b('archivo-latin-standard-italic.woff2') + ')}' + ''.join('@font-face{font-family:Geist;font-weight:%d;src:url(%s)}' % (w, b(f'geist-latin-{w}-normal.woff2')) for w in (600, 700, 800))
with sync_playwright() as p:
    exe = shutil.which('google-chrome') or shutil.which('chromium')
    B = p.chromium.launch(**({'executable_path': exe} if exe else {})); pg = B.new_page(); pg.set_content('<style>' + css + '</style>')
    pg.add_script_tag(content=(P / 'plate.js').read_text() + ';window.PLATE=PLATE')
    u = pg.evaluate("async d=>{await Promise.all([600,700,800].map(w=>document.fonts.load(w+' 20px Geist')));const b=await PLATE.wall(d,'marinho');return await new Promise(r=>{const f=new FileReader();f.onload=()=>r(f.result);f.readAsDataURL(b)})}", d); B.close()
from PIL import Image
im = Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB'); assert im.size == (1290, 2796)
im.save(P / 'constancia.jpg', quality=93, subsampling=0); print('ok', d['month'], d['active'], '/', d['goal'], d['l2'])

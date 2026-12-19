"""Arma el plan para programar en TikTok Studio (con Claude in Chrome) lo que dejó `tiktok-espejo.py` en ~/Desktop/tiktok.

    python3 tiktok-plan.py <carpeta>

`<carpeta>` es una copia de los mp4 con guiones bajos en vez de espacios («12-21_19.00_mejor-2026-12-18.mp4»; `file_upload`
sólo acepta archivos del scratchpad de la sesión, y hasta 10 MB: si pasan, `-c:v copy -c:a aac -b:a 80k`). Deja ahí
`plan.json` (archivo, fecha, hora y texto de cada uno, con la huella del texto) y un `jsN.js` por vídeo, sacado de la
plantilla `tiktok-programar.js`: comprueba la huella del texto ya escrito, pone fecha y hora, «Contenido generado por IA»
y pulsa «Programar» sólo si todo cuadra. La receta paso a paso está en la memoria proyecto-tiktok."""
import json, re, html, sys, os
from datetime import date
d = sys.argv[1]
AQUI = os.path.dirname(os.path.abspath(__file__))
h = open(os.path.expanduser('~/Desktop/tiktok/textos.html'), encoding='utf-8').read()
arts = re.findall(r'data-k="([^"]+)"(.*?)</article>', h, re.S)
vids = sorted(f for f in os.listdir(d) if f.endswith('.mp4'))
meses = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']
largos = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
hoy = date.today()
plan = []
for k, body in arts:
    t = html.unescape(re.search(r'<textarea hidden id="k\d+">(.*?)</textarea>', body, re.S).group(1))
    arch = [v for v in vids if re.match(r'\d\d-\d\d_\d\d\.\d\d_' + re.escape(k) + r'\.mp4$', v)][0]
    mes, dia, hora, mi = re.match(r'(\d\d)-(\d\d)_(\d\d)\.(\d\d)_', arch).groups()
    s = re.sub(r'\s', '', t); u = s.encode('utf-16-le'); hh = 0
    for i in range(0, len(u), 2):
        hh = (hh * 31 + int.from_bytes(u[i:i + 2], 'little')) % 1000000007
    plan.append(dict(archivo=arch, clave=k, dia=str(int(dia)), mes=meses[int(mes) - 1], fecha=f'{int(dia)} {meses[int(mes) - 1]} {hoy.year + (int(mes) < hoy.month)}', mesLargo=largos[int(mes) - 1],
                     hora=hora, min=mi, hm=f'{hora}:{mi}', h=hh, n=len(u) // 2, texto=t))
json.dump(plan, open(f'{d}/plan.json', 'w'), ensure_ascii=False, indent=1)
tpl = open(os.path.join(AQUI, 'tiktok-programar.js'), encoding='utf-8').read()
for i, p in enumerate(plan, 1):
    A = dict(h=p['h'], dia=p['dia'], hora=p['hora'], min=p['min'], fecha=p['fecha'], hm=p['hm'], mesLargo=p['mesLargo'], nombre=p['archivo'][:-4])
    js = re.sub(r'const A=\{.*?\};', lambda _: 'const A=' + json.dumps(A, ensure_ascii=False) + ';', tpl, count=1)
    open(f'{d}/js{i}.js', 'w', encoding='utf-8').write(js)
    print(i, p['archivo'], p['fecha'], p['hm'], p['h'], p['n'], os.path.getsize(f"{d}/{p['archivo']}"))

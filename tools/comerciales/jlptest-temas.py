#!/usr/bin/env python3
"""Dos series de reels diarios para el IG/FB de jlptest, después del JLPT (4-dic-2026).

Adrián se va del 7 al 17-dic y la cuenta regresiva acaba el 6 (día del examen): «agreguemos más videos diarios,
1 o 2 de otras temáticas que funcionen para reel». Lo que da «me gusta» en la cuenta son los reels de nivel
principiante, así que las dos series van de N5-N4:

- «¿Cuál es la diferencia?» (14:00 MX): un par que confunde a los principiantes (に/で, 見る/見える…). Las dos
  opciones, cada una con su frase de ejemplo (con furigana) y su traducción; la voz japonesa lee los ejemplos y
  la narradora explica la diferencia en una o dos frases; resumen «guárdalo para repasar» y la tarjeta de jlptest.
  Sale de lo ya escrito en jlptest: los «no confundir con» de las fichas de gramática
  (jlptest/data/dist/gramatica_fichas.json, `contrastes`) y los pares del banco de vocabulario.
- «Kanji con historia» (20:00 MX, el hueco de la cuenta regresiva): un kanji con origen documentado. El dibujo
  se va convirtiendo en el kanji, sus lecturas, dos palabras del banco con la voz japonesa, y el cierre. Cada
  origen lleva su fuente (`fuentes`); si sólo hay mnemotecnia, la narradora lo dice así.

  python3 tools/comerciales/jlptest-temas.py                 # escribe los guiones en temas/<serie>-NN.json
  python3 tools/comerciales/jlptest-temas.py --render        # y arma los mp4 que falten en temas/mp4/
  python3 tools/comerciales/jlptest-temas.py --hoja <clave> <png>   # hoja de cuadros de un mp4, para revisarlo

El armado lo hace comercial.py (voz Aoede en español y ja-JP-Neural2-B leyendo el kana, sin LeIA, fuente
normal); las escenas propias son `lamina` y las dibuja dibujar() de este mismo archivo (`laminas` en el guion).
Cada guion lleva su `pie` (el texto de la publicación) y su `fecha`/`hora`. TODO el texto está escrito a mano
aquí, nada con la API de Claude (regla de Adrián para jlptest); el español se escribe desde el japonés.
"""
import json, math, os, re, subprocess, sys
from datetime import date, timedelta

AQUI = os.path.dirname(os.path.abspath(__file__))
SAL = os.path.join(AQUI, 'temas')
MP4 = os.path.join(SAL, 'mp4')
PRIMERO = date(2026, 12, 7)       # el primer día de las dos series
JA = {'voz': 'ja-JP-Neural2-B', 'idioma': 'ja-JP'}
GOTICA = os.path.expanduser('~/Documents/jlptest/fuentes/ipaexg.ttf')
MINCHO = os.path.expanduser('~/Documents/jlptest/fuentes/ipaexm.ttf')
AVENIR = '/System/Library/Fonts/Avenir Next.ttc'
PY = os.path.expanduser('~/Documents/code challenge/.venv/bin/python')

# la piel Nocturne de jlptest (src/app/globals.css)
P = {'fondo': '#161826', 'tarjeta': '#232532', 'tarjeta_off': '#1c1e2b', 'tinta': '#e9e9ed', 'tinta2': '#b2b6ca',
     'tinta3': '#9397ab', 'tinta4': '#75798c', 'acento': '#9184d9', 'acento300': '#d2cefd', 'n5': '#b5abfc',
     'rojo': '#e2445c', 'rojo_claro': '#f4a3b0', 'linea': '#3a3c4a'}
COLORES = {'fondo': P['fondo'], 'acento': P['acento'], 'texto': '#ffffff', 'tenue': '#8a8aa0'}
SERIES = {
    'diferencias': {'hora': '14:00', 'titulo': '¿Cuál es la diferencia?'},
    'kanji': {'hora': '20:00', 'titulo': 'Kanji con historia'},
}

# ------------------------------------------------------------------------------------------------ contenido
# Los ejemplos van con furigana así: 猫[ねこ]が 部屋[へや]{に} います。 (kanji[lectura]; {…} va resaltado con el color de
# la opción; los espacios son sólo dónde se puede partir el renglón y no se dibujan). La voz japonesa lee el kana
# que sale de ahí (`voz` lo cambia si hiciera falta).
DIFERENCIAS = [
    {
        'clave': 'diferencias-01', 'nivel': 'N5', 'tema': 'Partículas',
        'fuente': 'jlptest, fichas de gramática n5-ni y n5-de («no confundir con»)',
        'gancho': {'linea1': 'Las dos se traducen «en»', 'linea2': 'pero no son lo mismo',
                   'voz': 'Las dos se traducen como «en», pero no son lo mismo.'},
        'a': {'forma': 'に', 'regla': 'Dónde está algo', 'nota': 'con いる y ある',
              'ej': '猫[ねこ]が 部屋[へや]{に} います。', 'es': 'El gato está en el cuarto.',
              'explica': 'marca dónde está algo. Va con iru y aru.'},
        'b': {'forma': 'で', 'regla': 'Dónde pasa una acción', 'nota': 'dormir, comer, estudiar…',
              'ej': '猫[ねこ]が 部屋[へや]{で} 寝[ね]て います。', 'es': 'El gato está durmiendo en el cuarto.',
              'explica': 'marca dónde pasa una acción: dormir, comer, estudiar.'},
        # el resumen, a dos voces: la japonesa dice la partícula
        'resumen': [{'texto': 'Si sólo está ahí:', 'despues': 0.15}, {'texto': 'に。', **JA, 'despues': 0.4},
                    {'texto': 'si hace algo:', 'despues': 0.15}, {'texto': 'で。', **JA, 'despues': 0.5},
                    {'texto': 'Guárdalo para repasar.'}],
        'final': 'Más gramática en jota ele pe test punto org.',
        'pie': ('¿に o で? Las dos se traducen «en», pero no son lo mismo.\n\n'
                'に dice dónde está algo (va con いる y ある):\n猫(ねこ)が部屋(へや)にいます。 El gato está en el cuarto.\n\n'
                'で dice dónde pasa una acción:\n猫(ねこ)が部屋(へや)で寝(ね)ています。 El gato está durmiendo en el cuarto.\n\n'
                'Guárdalo para repasar. Las fichas de に y で, con sus otros usos y más ejemplos, en jlptest.org\n\n'
                '#JLPT #N5 #japonés #日本語 #nihongo #gramática #jlptest'),
    },
]

KANJI = [
    {
        'clave': 'kanji-01', 'kanji': '木', 'nivel': 'N5', 'clase': 'pictograma (象形)',
        'kun': 'き', 'on': 'モク・ボク', 'significado': 'árbol, madera',
        'dibujo': 'arbol',
        'fuentes': ['Shuowen Jiezi (説文解字), entrada 木: «从屮，下象其根» (arriba, el tronco y las ramas; abajo, sus raíces), citado en ja.wiktionary.org/wiki/木 (字源)',
                    'en.wiktionary.org/wiki/木, Glyph origin: «Pictogram (象形) – a tree: branches on top, roots on the bottom»',
                    'ja.wiktionary.org/wiki/林 y /森 (字源): 会意, 「木」×2 y 「木」×3'],
        # el origen: frases sueltas para que el dibujo se mueva con ellas (ramas, raíces, se simplifica)
        'origen': [{'texto': 'Este dibujo es un árbol:', 'despues': 0.2}, {'texto': 'arriba, las ramas,', 'despues': 0.15},
                   {'texto': 'y abajo, las raíces.', 'despues': 0.4},
                   {'texto': 'Con los siglos se simplificó, y quedó así.'}],
        'pregunta': '¿Qué kanji salió de este dibujo?',
        'palabras': [{'id': 1052, 'jp': '木[き]', 'es': 'árbol'}, {'id': 102723, 'jp': '木曜日[もくようび]', 'es': 'jueves'}],
        'palabras_voz': [{'texto': 'Significa árbol, y se lee:', 'despues': 0.25}, {'texto': 'き。', **JA, 'despues': 0.5},
                         {'texto': 'En compuestos se lee moku, como en jueves:', 'despues': 0.25},
                         {'texto': 'もくようび。', **JA}],
        'remate': {'titulo': 'Y con más árboles…',
                   'kanji': [['木', 'き', 'árbol'], ['林', 'はやし', 'arboleda'], ['森', 'もり', 'bosque']],
                   'voz': [{'texto': 'Dos árboles:', 'despues': 0.15}, {'texto': 'はやし。', **JA, 'despues': 0.3},
                           {'texto': 'arboleda.', 'despues': 0.35}, {'texto': 'Tres:', 'despues': 0.15},
                           {'texto': 'もり。', **JA, 'despues': 0.3}, {'texto': 'bosque.'}]},
        'final': 'Guárdalo para repasar. Hay más en jota ele pe test punto org.',
        'pie': ('Kanji con historia: 木 (き, モク), árbol.\n\n'
                'Empezó como el dibujo de un árbol, con las ramas arriba y las raíces abajo. Las dos rayas de abajo del kanji son esas raíces.\n\n'
                '木(き): árbol\n木曜日(もくようび): jueves\n\n'
                'Y con más árboles: 林(はやし), arboleda; 森(もり), bosque.\n\n'
                'Guárdalo para repasar. Los kanji del N5 al N1, con sus lecturas y palabras, en jlptest.org\n\n'
                'Origen: el Shuowen Jiezi (説文解字) y Wikcionario.\n\n'
                '#JLPT #N5 #kanji #japonés #日本語 #nihongo #jlptest'),
    },
]


KANJI_RE = r'([\u3400-\u9fff々〆ヶ]+)'   # la base de un furigana: sólo kanji (の de 木の下 no entra)


def kana(s):
    """El kana para la voz: 猫[ねこ]が 部屋[へや]{に} います。 → ねこがへやにいます。"""
    s = re.sub(KANJI_RE + r'\[([^\]]+)\]', r'\2', s)
    return re.sub(r'[\s{}]', '', s)


def marca(lema, pie):
    return {'nombre': 'jlptest', 'punto': '#d7263d', 'lema': lema, 'sitio': 'jlptest.org', 'pie': pie}


def guion_diferencia(d, n):
    a, b = d['a'], d['b']
    escenas = [
        {'lamina': 'dif-gancho', 'voz': d['gancho']['voz']},
        {'lamina': 'dif', 'activo': 'a', 'voces': [{'texto': a.get('voz') or kana(a['ej']), **JA, 'despues': 0.3},
                                                   {'texto': a['forma'] + '。', **JA, 'despues': 0.1}, {'texto': a['explica']}]},
        {'lamina': 'dif', 'activo': 'b', 'voces': [{'texto': b.get('voz') or kana(b['ej']), **JA, 'despues': 0.3},
                                                   {'texto': b['forma'] + '。', **JA, 'despues': 0.1}, {'texto': b['explica']}]},
        {'lamina': 'dif', 'activo': 'ambos', 'voces': d['resumen']},
        {'final': True, 'voz': d['final']},
    ]
    return {'serie': 'diferencias', 'par': {k: d[k] for k in ('nivel', 'tema', 'gancho', 'a', 'b')},
            'marca': marca('Prepara el JLPT', 'Gramática del N5 al N1, gratis'), 'escenas': escenas}


def guion_kanji(k, n):
    escenas = [
        {'lamina': 'kanji-origen', 'voces': k['origen']},
        {'lamina': 'kanji-palabras', 'voces': k['palabras_voz']},
        {'lamina': 'kanji-remate', 'voces': k['remate']['voz']},
        {'final': True, 'voz': k['final']},
    ]
    datos = {c: k[c] for c in ('kanji', 'nivel', 'kun', 'on', 'significado', 'dibujo', 'pregunta', 'palabras', 'remate')}
    return {'serie': 'kanji', 'kanji': datos, 'marca': marca('Guárdalo para repasar', 'Kanji del N5 al N1, gratis'), 'escenas': escenas}


def guiones():
    os.makedirs(MP4, exist_ok=True)
    indice = []
    for serie, lista, hacer in (('diferencias', DIFERENCIAS, guion_diferencia), ('kanji', KANJI, guion_kanji)):
        for n, item in enumerate(lista):
            g = hacer(item, n)
            fecha = PRIMERO + timedelta(days=n)
            g.update({'salida': os.path.join(MP4, item['clave'] + '.mp4'), 'voz': 'es-US-Chirp3-HD-Aoede', 'idioma': 'es-US',
                      'bpm': 88, 'colores': COLORES, 'laminas': os.path.abspath(__file__), 'recortar': True, 'fecha': fecha.isoformat(),
                      'hora': SERIES[serie]['hora'], 'nivel': item['nivel'], 'pie': item['pie']})
            if item.get('fuentes'):
                g['fuentes'] = item['fuentes']
            if item.get('fuente'):
                g['fuente_contenido'] = item['fuente']
            json.dump(g, open(os.path.join(SAL, item['clave'] + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            indice.append({'archivo': item['clave'] + '.mp4', 'serie': serie, 'nivel': item['nivel'], 'fecha': fecha.isoformat(),
                           'hora': SERIES[serie]['hora'], 'pie': item['pie']})
    json.dump(indice, open(os.path.join(SAL, 'indice.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'{len(indice)} guiones en {SAL}')


def render(solo=None):
    for f in sorted(os.listdir(SAL)):
        if not f.endswith('.json') or f == 'indice.json' or (solo and f[:-5] not in solo):
            continue
        mp4 = os.path.join(MP4, f[:-5] + '.mp4')
        if os.path.exists(mp4) and not solo:
            continue
        subprocess.run([PY, os.path.join(AQUI, 'comercial.py'), os.path.join(SAL, f)], check=True)


def hoja(clave, png, paso=1.0, ancho=270):
    """Una hoja de cuadros del mp4 (uno cada `paso` s) para revisar que todo quepa y se lea."""
    from PIL import Image, ImageDraw, ImageFont
    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe(); mp4 = os.path.join(MP4, clave + '.mp4')
    dur = float(re.search(r'Duration: (\d+):(\d+):([\d.]+)', subprocess.run([ff, '-i', mp4], capture_output=True, text=True).stderr).group(3))
    alto = round(ancho * 1920 / 1080); cuadros = []
    t = 0.4
    while t < dur:
        crudo = subprocess.run([ff, '-loglevel', 'error', '-ss', f'{t:.2f}', '-i', mp4, '-frames:v', '1', '-vf', f'scale={ancho}:{alto}',
                                '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        if len(crudo) >= ancho * alto * 3:
            cuadros.append((t, Image.frombytes('RGB', (ancho, alto), crudo[:ancho * alto * 3])))
        t += paso
    cols = 8; filas = (len(cuadros) + cols - 1) // cols
    im = Image.new('RGB', (cols * (ancho + 8), filas * (alto + 34)), (40, 40, 40)); d = ImageDraw.Draw(im)
    fn = ImageFont.truetype(AVENIR, 22, index=0)
    for i, (t, c) in enumerate(cuadros):
        x, y = (i % cols) * (ancho + 8), (i // cols) * (alto + 34)
        im.paste(c, (x, y + 30)); d.text((x + 4, y + 3), f'{t:.1f} s', font=fn, fill=(255, 255, 255))
    im.save(png); print(png, f'{dur:.1f} s, {len(cuadros)} cuadros')


# ------------------------------------------------------------------------------------------------ dibujo
# (Lo llama comercial.py con el Python de ttcode: dibujar(e, g, f, dur, voz_dur, W, H) para cada cuadro.)
_F = {}


def _fuente(ruta, tam, idx=0):
    from PIL import ImageFont
    k = (ruta, tam, idx)
    if k not in _F:
        _F[k] = ImageFont.truetype(ruta, tam, index=idx)
    return _F[k]


def av(peso, tam):
    return _fuente(AVENIR, tam, {'heavy': 8, 'bold': 0, 'demi': 2, 'medium': 5, 'regular': 7}[peso])


def rgb(h, a=None):
    h = h.lstrip('#'); c = tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    return c if a is None else c + (round(255 * a),)


def mezcla(c1, c2, k):
    c1, c2 = rgb(c1) if isinstance(c1, str) else c1, rgb(c2) if isinstance(c2, str) else c2
    return tuple(round(c1[i] + (c2[i] - c1[i]) * k) for i in range(3))


def suave(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def cjk(ch):
    return ord(ch) > 0x2E7F


def tramos(s):
    """El texto en tramos latinos y japoneses, para dibujar cada uno con su fuente (Avenir no trae kana)."""
    out = []
    for ch in s:
        j = cjk(ch)
        if out and out[-1][1] == j:
            out[-1][0] += ch
        else:
            out.append([ch, j])
    return out


def mixto(d, xy, s, peso, tam, fill, ancho='l'):
    """Texto mezclado (latino y japonés) sobre la línea base y; `ancho` l/m/r: dónde va x."""
    fl, fj = av(peso, tam), _fuente(GOTICA, round(tam * 0.92))
    partes = [(t, fj if j else fl) for t, j in tramos(s)]
    w = sum(d.textlength(t, font=f) for t, f in partes)
    x = xy[0] - {'l': 0, 'm': w / 2, 'r': w}[ancho]
    for t, f in partes:
        d.text((x, xy[1]), t, font=f, fill=fill, anchor='ls'); x += d.textlength(t, font=f)
    return w


def partir(d, s, f, ancho):
    """Por palabras, en renglones parejos (dos como mucho)."""
    if d.textlength(s, font=f) <= ancho:
        return [s]
    p = s.split(' ')
    k = min(range(1, len(p)), key=lambda k: max(d.textlength(' '.join(p[:k]), font=f), d.textlength(' '.join(p[k:]), font=f)))
    return [' '.join(p[:k]), ' '.join(p[k:])]


def fichas_ruby(s):
    """猫[ねこ]が 部屋[へや]{に} います。 → [(base, ruby|None, resaltado, corte_antes)]"""
    out = []; resalta = False; corte = False; i = 0
    while i < len(s):
        ch = s[i]
        if ch == '{':
            resalta = True; i += 1; continue
        if ch == '}':
            resalta = False; i += 1; continue
        if ch == ' ':
            corte = True; i += 1; continue
        m = re.match(KANJI_RE + r'\[([^\]]+)\]', s[i:])
        if m:
            out.append((m.group(1), m.group(2), resalta, corte)); i += m.end()
        else:
            out.append((ch, None, resalta, corte)); i += 1
        corte = False
    return out


def frase_ruby(d, cx, y, s, tam, color, color_res, ancho_max=900, fuente=GOTICA):
    """Una frase japonesa con furigana, centrada en cx, con la línea base del renglón en y. Si no cabe, parte por
    los espacios del texto en dos renglones. Devuelve la y del último renglón."""
    fb, fr = _fuente(fuente, tam), _fuente(GOTICA, round(tam * 0.42))
    fichas = fichas_ruby(s)
    def ancho(f_):
        return sum(max(d.textlength(b, font=fb), d.textlength(r, font=fr) if r else 0) for b, r, _, _ in f_)
    renglones = [fichas]
    if ancho(fichas) > ancho_max:
        cortes = [i for i, x in enumerate(fichas) if x[3]]
        if cortes:
            k = min(cortes, key=lambda k: max(ancho(fichas[:k]), ancho(fichas[k:])))
            renglones = [fichas[:k], fichas[k:]]
    for n, ren in enumerate(renglones):
        yy = y + n * round(tam * 1.75)
        x = cx - ancho(ren) / 2
        for b, r, res, _ in ren:
            wb = d.textlength(b, font=fb); w = max(wb, d.textlength(r, font=fr) if r else 0)
            col = color_res if res else color
            d.text((x + (w - wb) / 2, yy), b, font=fb, fill=col, anchor='ls')
            if r:
                d.text((x + w / 2, yy - tam * 0.93), r, font=fr, fill=mezcla(col, P['fondo'], 0.15) if not res else col, anchor='ms')
            if res:
                d.rounded_rectangle([x + 2, yy + tam * 0.16, x + w - 2, yy + tam * 0.16 + 8], 4, fill=col)
            x += w
    return y + (len(renglones) - 1) * round(tam * 1.75)


def cabecera(d, W, titulo, nivel, color=None, icono=False):
    """La línea de arriba: el nombre de la serie y la chapa del nivel (debajo de la barra de Instagram)."""
    y = 236
    f = av('bold', 50); wt = mixto(d, (0, -100), titulo, 'bold', 50, (0, 0, 0))   # sólo para medir
    wn = d.textlength(nivel, font=av('bold', 38)) + 40
    extra = 70 if icono else 0
    x0 = (W - (wt + 28 + wn + extra)) / 2
    if icono:   # el marcador de «guardar» de Instagram
        bx, by = x0 + 6, y - 48
        d.polygon([(bx, by), (bx + 40, by), (bx + 40, by + 54), (bx + 20, by + 38), (bx, by + 54)], fill=rgb(color or P['acento300']))
        x0 += extra
    mixto(d, (x0, y), titulo, 'bold', 50, rgb(color or P['tinta']))
    cx = x0 + wt + 28
    d.rounded_rectangle([cx, y - 44, cx + wn, y + 10], 27, outline=rgb(P['acento']), width=3)
    d.text((cx + wn / 2, y - 17), nivel, font=av('bold', 38), fill=rgb(P['n5']), anchor='mm')


# -------------------------------------------------------- «¿Cuál es la diferencia?»
COL_A, COL_B = P['n5'], P['rojo_claro']       # las dos opciones: el morado claro de jlptest y el rojo de marca aclarado
FONDO_A, FONDO_B = P['acento'], P['rojo']


def chapa(d, x, y, lado, forma, fondo, tam=None):
    d.rounded_rectangle([x, y, x + lado, y + lado], round(lado * 0.22), fill=rgb(fondo))
    f = _fuente(GOTICA, tam or round(lado * 0.72))
    d.text((x + lado / 2, y + lado / 2 + lado * 0.02), forma, font=f, fill=rgb(P['fondo']), anchor='mm')


def lam_dif_gancho(e, g, W, H):
    from PIL import Image, ImageDraw
    p = g['par']; im = Image.new('RGB', (W, H), rgb(P['fondo'])); d = ImageDraw.Draw(im)
    cabecera(d, W, p.get('tema', 'Japonés'), p['nivel'])
    d.text((W / 2, 470), '¿Cuál es la', font=av('heavy', 92), fill=rgb(P['tinta']), anchor='ms')
    d.text((W / 2, 580), 'diferencia?', font=av('heavy', 92), fill=rgb(P['tinta']), anchor='ms')
    lado = 330; y = 680
    chapa(d, 120, y, lado, p['a']['forma'], FONDO_A); chapa(d, W - 120 - lado, y, lado, p['b']['forma'], FONDO_B)
    d.text((W / 2, y + lado / 2), 'o', font=av('demi', 80), fill=rgb(P['tinta3']), anchor='mm')
    mixto(d, (W / 2, 1190), p['gancho']['linea1'], 'demi', 58, rgb(P['tinta2']), 'm')
    mixto(d, (W / 2, 1270), p['gancho']['linea2'], 'demi', 58, rgb(P['acento300']), 'm')
    return im


def tarjeta_dif(d, W, y0, op, fondo, color, modo):
    """Una opción: la chapa con la partícula, la regla, la frase con furigana y su traducción.
    modo: 'activa' (con borde), 'llena' (sin borde), 'oculta' (sólo la chapa y la tarjeta apagada)."""
    x0, x1, alto = 60, W - 60, 560
    d.rounded_rectangle([x0, y0, x1, y0 + alto], 36, fill=rgb(P['tarjeta'] if modo != 'oculta' else P['tarjeta_off']),
                        outline=rgb(fondo) if modo == 'activa' else None, width=5)
    lado = 150
    chapa(d, x0 + 44, y0 + 44, lado, op['forma'], fondo if modo != 'oculta' else P['linea'])
    if modo == 'oculta':
        d.text(((x0 + x1) / 2 + 80, y0 + alto / 2), '?', font=av('heavy', 120), fill=rgb(P['linea']), anchor='mm')
        return
    tx = x0 + 44 + lado + 36
    mixto(d, (tx, y0 + 112), op['regla'], 'bold', 56, rgb(color))
    mixto(d, (tx, y0 + 176), op['nota'], 'medium', 42, rgb(P['tinta3']))
    yb = frase_ruby(d, W / 2, y0 + 345, op['ej'], 74, rgb(P['tinta']), rgb(color), ancho_max=W - 200)
    f = av('medium', 46); y = yb + 92
    for linea in partir(d, op['es'], f, W - 220):
        d.text((W / 2, y), linea, font=f, fill=rgb(P['tinta2']), anchor='ms'); y += 58


def lam_dif(e, g, W, H):
    from PIL import Image, ImageDraw
    p = g['par']; act = e['activo']
    im = Image.new('RGB', (W, H), rgb(P['fondo'])); d = ImageDraw.Draw(im)
    if act == 'ambos':
        cabecera(d, W, 'Guárdalo para repasar', p['nivel'], color=P['acento300'], icono=True)
    else:
        cabecera(d, W, '¿Cuál es la diferencia?', p['nivel'])
    modo_a = 'activa' if act == 'a' else 'llena'
    modo_b = 'activa' if act == 'b' else ('oculta' if act == 'a' else 'llena')
    if act == 'ambos':
        modo_a = modo_b = 'llena'
    tarjeta_dif(d, W, 300, p['a'], FONDO_A, COL_A, modo_a)
    tarjeta_dif(d, W, 890, p['b'], FONDO_B, COL_B, modo_b)
    return im


# -------------------------------------------------------- «Kanji con historia»
# Los dibujos, en coordenadas de 0 a 1 dentro de su caja. Cada trazo es una línea de 4 puntos; el pictograma y el
# kanji tienen los mismos trazos en el mismo orden, así que uno se convierte en el otro moviendo los puntos.
# `parte` dice de qué es cada trazo (para resaltarlo cuando la narradora lo nombra y colorearlo al final).
DIBUJOS = {
    'arbol': {
        'trazos': [   # (parte, pictograma, kanji)
            ('tronco', [(0.5, 0.07), (0.5, 0.36), (0.5, 0.66), (0.5, 0.96)], [(0.5, 0.05), (0.5, 0.36), (0.5, 0.66), (0.5, 0.97)]),
            ('ramas', [(0.5, 0.44), (0.39, 0.32), (0.27, 0.21), (0.15, 0.11)], [(0.5, 0.31), (0.37, 0.31), (0.23, 0.31), (0.10, 0.31)]),
            ('ramas', [(0.5, 0.44), (0.61, 0.32), (0.73, 0.21), (0.85, 0.11)], [(0.5, 0.31), (0.63, 0.31), (0.77, 0.31), (0.90, 0.31)]),
            ('raices', [(0.5, 0.68), (0.41, 0.77), (0.30, 0.87), (0.18, 0.96)], [(0.485, 0.34), (0.40, 0.48), (0.27, 0.64), (0.08, 0.81)]),
            ('raices', [(0.5, 0.68), (0.59, 0.77), (0.70, 0.87), (0.82, 0.96)], [(0.515, 0.34), (0.61, 0.48), (0.74, 0.64), (0.93, 0.80)]),
        ],
        'suelo': 0.66,
        # las hojas: círculos (x, y, radio, color) alrededor de las puntas de las ramas y de la copa
        'hojas': [(0.15, 0.10, 0.085, '#4c9a5c'), (0.24, 0.05, 0.07, '#5fae6e'), (0.08, 0.17, 0.06, '#5fae6e'), (0.25, 0.15, 0.06, '#7cc489'),
                  (0.85, 0.10, 0.085, '#4c9a5c'), (0.76, 0.05, 0.07, '#5fae6e'), (0.92, 0.17, 0.06, '#5fae6e'), (0.75, 0.15, 0.06, '#7cc489'),
                  (0.5, 0.04, 0.09, '#4c9a5c'), (0.42, 0.09, 0.065, '#7cc489'), (0.58, 0.09, 0.065, '#5fae6e')],
        'colores': {'tronco': '#9a7454', 'ramas': '#9a7454', 'raices': '#b98b5e'},
        'final': {'tronco': '#e9e9ed', 'ramas': '#8fd19a', 'raices': '#e0a96d'},
        'rotulos': {'ramas': ('ramas', 'arriba'), 'raices': ('raíces', 'abajo')},
    },
}


def catmull(pts, n=10):
    """Una curva suave que pasa por los puntos (para que los trazos no salgan en quebrada)."""
    if len(pts) < 3:
        return pts
    ps = [pts[0]] + list(pts) + [pts[-1]]; out = []
    for i in range(1, len(ps) - 2):
        p0, p1, p2, p3 = ps[i - 1], ps[i], ps[i + 1], ps[i + 2]
        for k in range(n):
            t = k / n; t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    out.append(pts[-1]); return out


def linea(d, pts, ancho, color):
    pts = catmull(pts)
    d.line(pts, fill=color, width=round(ancho), joint='curve')
    r = ancho / 2
    for x, y in (pts[0], pts[-1]):
        d.ellipse([x - r, y - r, x + r, y + r], fill=color)


def tiempos(e, f, dur):
    """El segundo de la voz (arranca 0.15 s después que la escena) y dónde empieza y acaba cada frase."""
    return f * dur - 0.15, e.get('_tiempos') or []


def entra(v, t0, largo=0.35):
    return suave((v - t0) / largo)


CAJA = (220, 540, 640)   # x, y, lado de la caja del dibujo en el vertical


def lam_kanji_origen(e, g, f, dur, W, H):
    from PIL import Image, ImageDraw
    k = g['kanji']; dib = DIBUJOS[k['dibujo']]
    v, ts = tiempos(e, f, dur)
    t_ramas, t_raices, t_simpl = (ts[1][0], ts[2][0], ts[3][0]) if len(ts) >= 4 else (1, 2, 3)
    a_pict = entra(v, t_simpl, 0.5)                                       # dibujo de colores → líneas
    largo = max(1.3, min(1.8, dur - 1.25 - t_simpl - 0.45))               # líneas → kanji, y luego ~1 s quieto
    m = suave((v - t_simpl - 0.45) / largo)
    im = Image.new('RGB', (W, H), rgb(P['fondo'])); d = ImageDraw.Draw(im)
    cabecera(d, W, 'Kanji con historia', k['nivel'])
    # el dibujo, a 3x para que los bordes salgan suaves
    S = 3; bx, by, lado = CAJA; zona = (0, 380, W, 1300)
    capa = Image.new('RGBA', ((zona[2] - zona[0]) * S, (zona[3] - zona[1]) * S), (0, 0, 0, 0)); dc = ImageDraw.Draw(capa)
    def pt(x, y):
        return ((bx + x * lado - zona[0]) * S, (by + y * lado - zona[1]) * S)
    fondo = rgb(P['fondo'])
    # 1) el dibujo de colores: tierra, raíces, tronco, ramas, hojas (se apaga al simplificarse)
    if a_pict < 1:
        vis = 1 - a_pict
        def col(h, extra=0.0):   # el color, apagado según vis, y más vivo si la narradora nombra esa parte
            c = mezcla(h, '#ffffff', extra)
            return mezcla(fondo, c, vis)
        brillo = {'ramas': 0.35 * entra(v, t_ramas) * (1 - entra(v, t_raices)), 'raices': 0.35 * entra(v, t_raices) * (1 - entra(v, t_simpl)), 'tronco': 0}
        ys = dib['suelo']
        x0, y0 = pt(0.02, ys); x1, y1 = pt(0.98, 1.02)
        dc.rounded_rectangle([x0, y0, x1, y1], 30 * S, fill=col('#2a2230'))
        dc.line([pt(0.0, ys), pt(1.0, ys)], fill=col('#6b5a4a'), width=6 * S)
        anchos = {'tronco': 46, 'ramas': 30, 'raices': 26}
        for parte, pic, _ in sorted(dib['trazos'], key=lambda t: t[0] != 'raices'):
            linea(dc, [pt(*p) for p in pic], anchos[parte] * S, col(dib['colores'][parte], brillo[parte]))
        for x, y, r, h in dib['hojas']:
            cx, cy = pt(x, y); rr = r * lado * S
            dc.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=col(h, brillo['ramas']))
    # 2) las líneas del pictograma, que se convierten en el kanji
    if a_pict > 0:
        for parte, pic, kan in dib['trazos']:
            pts = [pt(p[0] + (q[0] - p[0]) * m, p[1] + (q[1] - p[1]) * m) for p, q in zip(pic, kan)]
            c = mezcla('#ffffff', dib['final'][parte], m)
            linea(dc, pts, (30 + 14 * m) * S, mezcla(fondo, c, a_pict))
    # 3) los rótulos: «ramas» arriba y «raíces» abajo, con una raya fina a la punta de cada trazo (siguen al dibujo)
    for parte, (texto, lado_r) in dib['rotulos'].items():
        a = entra(v, t_ramas if parte == 'ramas' else t_raices)
        if a <= 0:
            continue
        c = mezcla(fondo, mezcla('#ffffff', dib['final'][parte], max(m, 0.6)), a)
        ty = (by - 70) if lado_r == 'arriba' else (by + lado + 95)
        for _, pic, kan in [t for t in dib['trazos'] if t[0] == parte]:
            p, q = pic[-1], kan[-1]
            px, py = pt(p[0] + (q[0] - p[0]) * m, p[1] + (q[1] - p[1]) * m)
            sx = W / 2 + (-70 if px < W / 2 * S else 70)
            sy = ty + (12 if lado_r == 'arriba' else -50)
            dc.line([((sx - zona[0]) * S, (sy - zona[1]) * S), (px, py)], fill=c, width=4 * S)
        dc.text(((W / 2 - zona[0]) * S, (ty - zona[1]) * S), texto, font=av('bold', 54 * S), fill=c, anchor='ms')
    capa = capa.resize((zona[2] - zona[0], zona[3] - zona[1]), Image.LANCZOS)
    im.paste(capa, (zona[0], zona[1]), capa)
    # la pregunta, debajo, hasta que empieza a simplificarse
    a = 1 - entra(v, t_simpl, 0.5)
    if a > 0:
        fq = av('bold', 56)
        y = 1390
        for ln in partir(d, k['pregunta'], fq, W - 160):
            d.text((W / 2, y), ln, font=fq, fill=mezcla(fondo, P['tinta'], a), anchor='ms'); y += 74
    return im


def lam_kanji_palabras(e, g, f, dur, W, H):
    from PIL import Image, ImageDraw
    k = g['kanji']; v, ts = tiempos(e, f, dur)
    activa = 1 if len(ts) >= 3 and v >= ts[2][0] - 0.2 else 0
    clave = ('_img', activa)
    if e.get('_cache', {}).get(clave):
        return e['_cache'][clave].copy()
    im = Image.new('RGB', (W, H), rgb(P['fondo'])); d = ImageDraw.Draw(im)
    cabecera(d, W, 'Kanji con historia', k['nivel'])
    # el kanji y sus lecturas
    d.text((300, 500), k['kanji'], font=_fuente(MINCHO, 330), fill=rgb(P['tinta']), anchor='mm')
    x = 520
    for y, et, lect in ((420, '訓', k['kun']), (540, '音', k['on'])):
        d.rounded_rectangle([x, y - 44, x + 76, y + 32], 16, fill=rgb(P['acento']))
        d.text((x + 38, y - 6), et, font=_fuente(GOTICA, 52), fill=rgb(P['fondo']), anchor='mm')
        d.text((x + 100, y + 14), lect, font=_fuente(GOTICA, 66), fill=rgb(P['tinta']), anchor='ls')
    d.text((x, 660), k['significado'], font=av('demi', 54), fill=rgb(P['acento300']), anchor='ls')
    # las dos palabras
    for i, p in enumerate(k['palabras']):
        y0 = 800 + i * 270; act = i == activa
        d.rounded_rectangle([60, y0, W - 60, y0 + 230], 32, fill=rgb(P['tarjeta'] if act else P['tarjeta_off']),
                            outline=rgb(P['acento']) if act else None, width=5)
        base = re.sub(r'\[.*?\]', '', p['jp']); fb = _fuente(GOTICA, 96)
        wb = max(d.textlength(base, font=fb), 200)
        frase_ruby(d, 120 + wb / 2, y0 + 160, p['jp'], 96, rgb(P['tinta'] if act else P['tinta3']), rgb(P['tinta']))
        d.text((max(560, 160 + wb), y0 + 145), p['es'], font=av('demi', 60), fill=rgb(P['acento300'] if act else P['tinta4']), anchor='ls')
    e.setdefault('_cache', {})[clave] = im
    return im.copy()


def lam_kanji_remate(e, g, f, dur, W, H):
    from PIL import Image, ImageDraw
    k = g['kanji']; r = k['remate']; v, ts = tiempos(e, f, dur)
    t1 = ts[0][0] if ts else 0; t2 = ts[3][0] if len(ts) >= 4 else 1
    im = Image.new('RGB', (W, H), rgb(P['fondo'])); d = ImageDraw.Draw(im)
    cabecera(d, W, 'Kanji con historia', k['nivel'])
    d.text((W / 2, 460), r['titulo'], font=av('demi', 60), fill=rgb(P['tinta2']), anchor='ms')
    fondo = rgb(P['fondo'])
    for i, (kj, lect, es) in enumerate(r['kanji']):
        a = 1 if i == 0 else entra(v, t1 if i == 1 else t2, 0.4)
        if a <= 0:
            continue
        cx = 205 + i * 335; cy = 760
        brillo = 0.55 if i == 0 else 1
        d.text((cx, cy), kj, font=_fuente(MINCHO, 230), fill=mezcla(fondo, mezcla(P['fondo'], P['tinta'], brillo), a), anchor='mm')
        d.text((cx, 990), lect, font=_fuente(GOTICA, 58), fill=mezcla(fondo, P['tinta2'], a), anchor='ms')
        d.text((cx, 1075), es, font=av('demi', 52), fill=mezcla(fondo, P['acento300'], a), anchor='ms')
        cuenta = ['1', '2', '3'][i]
        d.text((cx, 1170), '木 × ' + cuenta, font=_fuente(GOTICA, 40), fill=mezcla(fondo, P['tinta4'], a), anchor='ms')
    return im


def dibujar(e, g, f, dur, voz_dur, W, H):
    t = e['lamina']
    if t in ('dif-gancho', 'dif'):   # fijas: se dibujan una vez
        if '_img' not in e:
            e['_img'] = (lam_dif_gancho if t == 'dif-gancho' else lam_dif)(e, g, W, H)
        return e['_img'].copy()
    if t == 'kanji-origen':
        return lam_kanji_origen(e, g, f, dur, W, H)
    if t == 'kanji-palabras':
        return lam_kanji_palabras(e, g, f, dur, W, H)
    if t == 'kanji-remate':
        return lam_kanji_remate(e, g, f, dur, W, H)
    raise SystemExit(f'lámina desconocida: {t}')


if __name__ == '__main__':
    if '--hoja' in sys.argv:
        i = sys.argv.index('--hoja'); hoja(sys.argv[i + 1], sys.argv[i + 2])
        sys.exit()
    guiones()
    if '--render' in sys.argv:
        solo = [a for a in sys.argv[1:] if not a.startswith('--')]
        render(solo or None)

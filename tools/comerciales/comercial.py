#!/usr/bin/env python3
"""Comerciales y vídeos con narración para las apps de Ayotl (26/27-oct-2026).

Adrián: «generar algunos comerciales de cada app con audio», uno por semana; y el 27-oct, vídeos para
YouTube (Shorts y largos para el canal) e Instagram/Facebook con las partidas de los juegos. Cada vídeo son
escenas con una frase en pantalla y narración con voz neuronal de Google (Chirp 3 HD), sobre una música
suave que baja cuando habla la voz (o el sonido del juego); al final, la tarjeta de la marca. Cada escena
dura lo que su voz, más un respiro (o `dur`, si es más).

  python3 tools/comerciales/comercial.py tools/comerciales/jlptest.json

El guion es un JSON:
- `salida`, `voz`, `idioma`, `colores`, `marca`, `escenas`; opcionales `formato` («vertical», 1080x1920, o
  «horizontal», 1920x1080), `bpm`, `musica` ({archivo, desde, volumen, agacha?}: el sonido de un vídeo; `agacha`,
  cuánto baja mientras habla la voz, 0.62 si no se dice: con 0.4 se siguen oyendo los blips de «Algoritmos en
  pixel») y `fuente` («pixel»: todo el texto en Press Start 2P; va en los guiones de los juegos, no en jlptest ni
  Mercadito).
- Una escena: `texto` (arriba) y su voz, que es `voz` (una frase con la voz del guion) o `voces` (una lista
  de {texto, voz?, idioma?, despues?}: varias frases seguidas, p. ej. el narrador en español y la palabra
  en japonés), o ninguna (sin narración; entonces dura `dur`). Lo que se ve:
  - `imagen` o `video` (+ `desde`, `recorte` [x, y, an, al], `ancho`, `pixel`, `radio`): la pantalla en
    una tarjeta debajo del texto;
  - `completo: true` con `video`: el vídeo llena el cuadro y el texto va abajo, en una franja;
  - `arriba: true` con `video` (horizontal): el juego arriba, centrado y sin nada encima (`ancho`, 1280 por
    omisión: un juego de 320x180 a 4x), el cuadro de diálogo debajo y, si el guion trae `marcador`, a los lados
    los equipos con sus soldados (la partida larga de War Zone, 9-nov-2026; ver marcador()); en vertical, lo mismo
    con un juego vertical (PanPam!, 720x1456: el cuadro de diálogo, pegado abajo en ABAJO_JUEGO);
  - `palabra: {jp, lectura, es, num?}`: la tarjeta de una palabra en japonés (fuente IPAex de jlptest);
  - `cuenta: {numero, arriba, abajo}`: el número en grande (la cuenta regresiva al JLPT), con una línea
    arriba y otra abajo;
  - `final: true`: la tarjeta de la marca;
  - `lamina: <tipo>`: la dibuja otro módulo, el `.py` que diga `laminas` en el guion (su `dibujar()`; las series
    «¿Cuál es la diferencia?» y «Kanji con historia» de jlptest-temas.py). Con `voces`, `e['_tiempos']` trae dónde
    empieza y acaba cada frase, para que la lámina se mueva con lo que se dice.
  `capitulo` en una escena la apunta en `<salida>.capitulos.json` (minuto y título) para la descripción.
  `continua: true` en una escena: sigue el mismo vídeo que la anterior, así que entra sin cruce (la partida
  entera del «mejor del día», partida en tramos por lo que dice LeIA). `"acercamiento": false` en el guion
  quita el acercamiento lento de la pantalla: entre tramos seguidos se notaría el salto, y a escala entera
  el pixel art no se emborrona.
- `presentadora` ({nombre, caras}: la carpeta con <nombre en minúsculas>-<cara>.png de 64x64): mientras habla
  sale un cuadro de diálogo de RPG de 16 bits con su retrato, la cara de la escena (`cara`: normal, feliz,
  sorpresa, enojo, triste, pensando, guino) y lo que dice escribiéndose al ritmo de la voz (`dice`, si lo que
  se lee no es lo que se pronuncia: «jota ele pe test» se lee jlptest). Adrián, 27-oct: como los canales de
  gameplays con avatar. Adrián, 1-nov: si se queda callada más de 3 s, el cuadro se oculta; en una pausa más
  corta se queda con el texto completo (también en el tramo sin voz que sigue, si es `continua`). Adrián, 30-oct:
  si el juego llena la pantalla (escenas `completo` en vertical) el cuadro va pegado abajo, de ABAJO a ABAJO + 320,
  y no a media pantalla, donde tapa la partida; más abajo ya no, que lo tapan el título y los botones de YouTube.
La clave de Google (GOOGLE_TTS_KEY, la de la cuenta de prueba que vence el 25-ene-2027) se lee de
jlptest/.env.local y va en una cabecera desde un archivo temporal: nunca se imprime. Necesita el Python de
ttcode (pillow, numpy, imageio-ffmpeg). Las llamadas van con curl (el Python del sistema no trae certificados).
"""
import base64, hashlib, json, os, re, subprocess, sys, tempfile, time
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import imageio_ffmpeg

W, H, FPS = 1080, 1920, 30          # el formato lo cambia main() si el guion es horizontal
SR = 48000
FUNDIDO = 0.35          # cruce entre escenas (s)
RESPIRO = 0.55          # silencio después de cada frase (s)
CALLADA = 3.0           # tras tantos segundos sin voz, el cuadro de diálogo se oculta
# el cuadro de diálogo alto a la derecha de un juego vertical en horizontal (`vertical: true`, la partida larga de ZANEI):
# x0, y0, x1, y1; el juego mide VERTICAL_ANCHO x 1080 en medio (720x1280 escalado)
VERTICAL_ANCHO = 608
LADO = (1292, 250, 1892, 1044)
ABAJO = 1270            # en vertical, dónde empieza el cuadro de diálogo de una escena `completo` (deja libres 330 px abajo)
# en vertical, el cuadro de una escena `arriba` (la partida larga de PanPam!, 18-dic-2026: el juego vertical a 720x1456 arriba,
# sin nada encima, y LeIA debajo, pegada abajo): x0, y0, x1, y1
ABAJO_JUEGO = (40, 1488, 1040, 1806)
AVENIR = '/System/Library/Fonts/Avenir Next.ttc'
JAPONESA = os.path.expanduser('~/Documents/jlptest/fuentes/ipaexg.ttf')
PIXEL = os.path.expanduser('~/Documents/daily challenge/src/fonts/PressStart2P-Regular.ttf')   # la del diálogo
FF = imageio_ffmpeg.get_ffmpeg_exe()
CACHE = os.path.expanduser('~/Documents/ayotl-voces')   # lo ya narrado, por huella (texto, voz, idioma)
TODO_PIXEL = False      # `"fuente": "pixel"` en el guion: todo el texto en Press Start 2P (los vídeos de los juegos)
MISAKI = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fuentes', 'Misaki.ttf')   # 8x8 japonesa (美咲ゴシック第2)
JAPONES = False         # `"fuente": "pixel-ja"`: lo que lleve kana o kanji va en Misaki (la pixel japonesa); lo latino, en Press Start 2P
# `"fuente": "pixel-ja12"` (9-nov-2026): en vez de Misaki, PixelMplus12 (12x12, kanji de 11, licencia M+): los kanji de 7x7
# de Misaki se vuelven manchas (飛距離, 一騎打ち, 胸壁), y la esposa de Adrián ya no los leía en los juegos (6-nov; ver
# feedback-japones-legible); va en múltiplos de 12, donde sus píxeles caen enteros
PIXELMPLUS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fuentes', 'PixelMplus12-Regular.ttf')
JAPONES_12 = False
# `"fuente": "pixel-k8x12"` (18-dic-2026, la partida larga de PanPam!): el japonés en k8x12 (8x12, kanji de 7x11, de Num Kadoma,
# libre; fuentes/LICENSE-k8x12.txt), la letra japonesa de los juegos pixel desde el 6-nov (feedback-japones-legible); va al
# 1.5 del tamaño pedido en múltiplos de 12 (pedir 24 da 36: el kanji, a 3x), donde sus píxeles caen enteros
K8X12 = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fuentes', 'k8x12.ttf')
JAPONES_K8 = False
LAMINAS = None          # el módulo de las escenas `lamina` (`laminas` en el guion)


def pixel(tam, texto=''):
    """La fuente pixel para `texto`: Press Start 2P, o Misaki si el guion es japonés y el texto lleva kana o kanji
    (Misaki mide 8 el carácter ancho y 4 el latino: con el mismo tamaño las dos casan en la rejilla)."""
    ja = JAPONES and any(ord(ch) > 0x2E7F for ch in texto)
    if ja and JAPONES_K8:   # k8x12, a 1.5 del tamaño latino (mide 8 de ancho por 12 de alto: a 2x se quedaba chica junto a la latina)
        return ImageFont.truetype(K8X12, max(12, round(tam * 1.5 / 12) * 12))
    if ja and JAPONES_12:   # PixelMplus12, un poco más grande que la latina (su kana es más delgada)
        return ImageFont.truetype(PIXELMPLUS, max(12, round(tam * 1.15 / 12) * 12))
    if ja:   # los kanji de Misaki son 7x7 y los kana más chicos: un tercio más grande para que se lea como la latina
        tam = max(16, int(tam * 4 / 3 / 8 + 0.5) * 8)
    return ImageFont.truetype(MISAKI if ja else PIXEL, tam)


def fuente(peso, tam, texto=''):
    """La fuente del texto: Avenir con su peso o, en los vídeos de los juegos, Press Start 2P (un solo peso).
    Adrián, 27-oct-2026: en los vídeos de los juegos todo en fuente pixel, que estaban mezcladas; jlptest y
    Mercadito siguen con la normal. La pixel es cuadrada (cada letra avanza lo que mide de alto), así que
    va a 0,62 del tamaño pedido y en múltiplos de 8 px, donde sus píxeles caen enteros y no se emborrona."""
    if TODO_PIXEL:
        return pixel(max(16, int(tam * 0.62 / 8 + 0.5) * 8), texto)
    idx = {'heavy': 8, 'bold': 0, 'demi': 2, 'medium': 5, 'regular': 7}[peso]
    return ImageFont.truetype(AVENIR, tam, index=idx)


ACENTOS = {'Á': 'A', 'É': 'E', 'Í': 'I', 'Ó': 'O', 'Ú': 'U'}


def pintar(d, xy, s, font, fill, anchor='la'):
    """d.text, pero en modo pixel las mayúsculas con acento se pintan como la mayúscula entera y el acento
    encima: Press Start 2P las encoge para que quepan con el acento en sus 8 px, y «VACÍO» se leía «VACíO»."""
    if JAPONES and font.path == MISAKI:
        s = s.replace('·', '・')   # Misaki no trae el punto medio latino; el japonés es del mismo ancho
    if not TODO_PIXEL or not any(ch in ACENTOS for ch in s):
        d.text(xy, s, font=font, fill=fill, anchor=anchor); return
    base = ''.join(ACENTOS.get(ch, ch) for ch in s)
    d.text(xy, base, font=font, fill=fill, anchor=anchor)
    u = font.size / 8; w = d.textlength(base, font=font)
    x0 = xy[0] - {'l': 0, 'm': w / 2, 'r': w}[anchor[0]]
    top = xy[1] - {'a': 0, 't': 0, 'm': font.size / 2, 's': font.size, 'b': font.size, 'd': font.size}[anchor[1]]
    for i, ch in enumerate(s):
        if ch in ACENTOS:   # un acento agudo de dos píxeles en diagonal, sobre la letra (las mayúsculas llenan 7 de 8)
            cx = x0 + d.textlength(base[:i], font=font)
            d.rectangle([cx + 4 * u, top - 3 * u, cx + 5 * u - 1, top - 2 * u - 1], fill=fill)
            d.rectangle([cx + 3 * u, top - 2 * u, cx + 4 * u - 1, top - u - 1], fill=fill)


def color(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def marcador(im, m, t, x0, ancho, alto, c):
    """Los lados del juego en una escena `arriba` (la partida larga de War Zone, 9-nov-2026): cada equipo con su
    nombre, la vida que le queda y sus soldados, vivos en su color (con su vida en una barrita) o caídos, en gris y
    tachados; el que tira lleva una flecha. El primero y el tercero a la izquierda, el segundo y el cuarto a la derecha,
    como las barras del juego. `m` (lo arma quien hace el guion): {equipos: [{nombre, color}], soldados: [[nombres]],
    hp0, fuera, gana, estados: [{t, hp: [[vida de cada soldado]], activo: [equipo, soldado] | null, gana: equipo | null}]};
    `t` es el segundo del vídeo del juego. Con `tipo: 'naciones'` es el marcador de Kazan (marcador_naciones)."""
    import bisect
    if m.get('tipo') == 'naciones':
        return marcador_naciones(im, m, t, x0, ancho, alto, c)
    if m.get('tipo') == 'zanei':
        return marcador_zanei(im, m, t, x0, ancho, alto, c)
    if m.get('tipo') == 'panpam':
        return marcador_panpam(im, m, t, x0, ancho, alto, c)
    if '_ts' not in m:
        m['_ts'] = [s['t'] for s in m['estados']]
    est = m['estados'][max(0, bisect.bisect_right(m['_ts'], t + 1e-6) - 1)]
    d = ImageDraw.Draw(im)
    N = len(m['equipos']); filas = (N + 1) // 2; bloque = alto // filas
    gris, apagado = (112, 112, 124), (58, 58, 70)
    for e, q in enumerate(m['equipos']):
        izq = e % 2 == 0
        px = 0 if izq else x0 + ancho; py = (e // 2) * bloque
        lx, rx = px + 24, px + x0 - 24     # el panel mide lo que sobra a cada lado del juego
        hp = est['hp'][e]; vivos = sum(1 for v in hp if v > 0)
        col = tuple(q['color']) if vivos else gris
        y = py + 30
        pintar(d, (lx, y), q['nombre'], pixel(24, q['nombre']), col)
        if est.get('gana') == e:
            pintar(d, (rx, y + 4), m['gana'], pixel(16, m['gana']), color(c['acento']), 'ra')
        elif vivos:
            s = str(sum(hp)); pintar(d, (rx, y + 4), s, pixel(16, s), col, 'ra')
        # la vida del equipo, como la barra del juego; sin nadie en pie, en su lugar FUERA (a la derecha del nombre no
        # cabe junto a AMARILLO)
        y += 44
        if not vivos:
            pintar(d, (lx, y - 2), m['fuera'], pixel(16, m['fuera']), (226, 84, 84))
        else:
            d.rectangle([lx, y, rx, y + 13], fill=(0, 0, 0), outline=apagado, width=2)
        llena = round((rx - lx - 6) * sum(hp) / max(1, m['hp0'] * len(hp)))
        if llena > 0:
            d.rectangle([lx + 3, y + 3, lx + 3 + llena, y + 10], fill=col)
        # los soldados
        y += 36
        paso = min(52, (py + bloque - 16 - y) // max(1, len(hp)))
        for k, nombre in enumerate(m['soldados'][e]):
            vivo = hp[k] > 0; yk = y + k * paso
            if est.get('activo') == [e, k] and vivo:   # el que tira
                d.polygon([(px + 6, yk), (px + 6, yk + 14), (px + 15, yk + 7)], fill=(255, 255, 255))
            if vivo:
                d.rectangle([lx, yk, lx + 14, yk + 14], fill=tuple(q['color']))
            else:
                d.rectangle([lx, yk, lx + 14, yk + 14], outline=gris, width=2)
            fn = pixel(16, nombre); w = d.textlength(nombre, font=fn)
            if lx + 24 + w > rx + 16:   # un nombre que no cabe va más chico
                fn = pixel(8, nombre); w = d.textlength(nombre, font=fn)
            pintar(d, (lx + 24, yk), nombre, fn, (236, 236, 240) if vivo else gris)
            if vivo:   # su vida, en una barrita debajo del nombre
                d.rectangle([lx + 24, yk + 22, lx + 24 + round((rx - lx - 24) * min(1, hp[k] / m['hp0'])), yk + 25], fill=tuple(q['color']))
            else:   # tachado
                d.rectangle([lx + 20, yk + 7, lx + 28 + w, yk + 9], fill=gris)


def marcador_naciones(im, m, t, x0, ancho, alto, c):
    """Los lados del juego en la partida larga de Kazan (15-nov-2026): cada nación con su color y su nombre, y mientras
    vive, sus puntos (en una barra, contra el máximo de la partida), sus tropas y sus edificios; SIN BASE si la lava se
    la tragó, y GANA al final. La que cayó va en gris y tachada, con cuándo cayó y por quién (o por la lava). Las pares
    a la izquierda y las nones a la derecha. `m`: {tipo: 'naciones', naciones: [{nombre, color}], rotulos: {tropas,
    edificios, sin_base, gana}, pmax, estados: [{t, n: [{v: vive, sb: sin base, p: puntos, tr: tropas, ed: edificios,
    gana?, nota?: [renglones de la caída]}]}]}; `t` es el segundo del vídeo del juego."""
    import bisect
    if '_ts' not in m:
        m['_ts'] = [s['t'] for s in m['estados']]
    ie = max(0, bisect.bisect_right(m['_ts'], t + 1e-6) - 1); est = m['estados'][ie]
    # el marcador sólo cambia cuando cambia el estado (cada 2 s de juego): los dos paneles ya pintados se guardan y se
    # pegan en los cuadros siguientes (pintarlos cuesta 40 ms por cuadro, y el vídeo tiene 13 000)
    if m.get('_pintado') == (ie, x0, ancho, alto):
        im.paste(m['_izq'], (0, 0)); im.paste(m['_der'], (x0 + ancho + 4, 0)); return
    d = ImageDraw.Draw(im)
    N = len(m['naciones']); filas = (N + 1) // 2; bloque = alto // filas
    gris, apagado, claro, rojo, naranja = (112, 112, 124), (58, 58, 70), (214, 214, 224), (226, 84, 84), (242, 160, 61)
    rot = m['rotulos']; paso = min(48, (bloque - 36) // 4)
    for e, q in enumerate(m['naciones']):
        px = 0 if e % 2 == 0 else x0 + ancho; py = (e // 2) * bloque
        lx, rx = px + 24, px + x0 - 24     # el panel mide lo que sobra a cada lado del juego
        s = est['n'][e]; vivo = s['v']
        col = tuple(q['color']) if vivo else gris
        y = py + max(14, (bloque - 36 - 3 * paso) // 2)
        fn = pixel(24, q['nombre'])
        if vivo:
            d.rectangle([lx, y + 2, lx + 19, y + 21], fill=col)
        else:
            d.rectangle([lx, y + 2, lx + 19, y + 21], outline=gris, width=2)
        pintar(d, (lx + 32, y + (24 - fn.size) // 2), q['nombre'], fn, col)
        if not vivo:   # tachada (en japonés no: la raya sobre un kanji solo, 黄 o 青, lo deja ilegible; va en gris y con CAYÓ debajo)
            if not any(ord(ch) > 0x2E7F for ch in q['nombre']):
                d.rectangle([lx + 28, y + 11, lx + 36 + d.textlength(q['nombre'], font=fn), y + 13], fill=gris)
            y += paso
            for k, linea in enumerate(s.get('nota') or []):
                pintar(d, (lx, y), linea, pixel(16, linea), rojo if k == 0 else gris); y += paso - 8
            continue
        # los puntos: el número a la derecha y una barra contra el máximo de la partida
        y += paso
        pts = str(s['p']); fp = pixel(16, pts); wp = d.textlength(pts, font=fp)
        pintar(d, (rx, y), pts, fp, col, 'ra')
        bx = rx - wp - 12
        d.rectangle([lx, y + 1, bx, y + 14], fill=(0, 0, 0), outline=apagado, width=2)
        llena = round((bx - lx - 6) * min(1, s['p'] / max(1, m.get('pmax', 1))))
        if llena > 0:
            d.rectangle([lx + 3, y + 4, lx + 3 + llena, y + 11], fill=col)
        # tropas y edificios
        y += paso - 6
        a, b = f"{rot['tropas']} {s['tr']}", f"{rot['edificios']} {s['ed']}"
        pintar(d, (lx, y), a, pixel(16, a), claro); pintar(d, (rx, y), b, pixel(16, b), claro, 'ra')
        y += paso - 8
        if s.get('gana'):
            pintar(d, (lx, y), rot['gana'], pixel(16, rot['gana']), color(c['acento']))
        elif s['sb']:
            pintar(d, (lx, y), rot['sin_base'], pixel(16, rot['sin_base']), naranja)
    m['_izq'] = im.crop((0, 0, x0 - 4, alto)); m['_der'] = im.crop((x0 + ancho + 4, 0, im.size[0], alto)); m['_pintado'] = (ie, x0, ancho, alto)


def marcador_zanei(im, m, t, x0, ancho, alto, c):
    """Los lados de la partida larga de ZANEI (21-nov-2026), un juego vertical en medio: a la izquierda, por qué nivel
    del acto va (los hechos con sus puntos, el que se juega resaltado), los puntos, las naves (y cuántas se perdieron),
    las bombas, el arma con su potencia y, si hay, el jefe con su vida; a la derecha, arriba del cuadro de LeIA, el
    título. `m`: {tipo: 'zanei', modo, logo, niveles: [{nombre, jefe}], armas: {clave: [nombre, color]}, rotulos:
    {puntos, naves, perdidas, bombas, arma, jefe}, estados: [{t, k, p, nv, b, a, pot, perd, pn: [puntos de cada nivel
    hecho], j: [nombre, vida %] | null}]}; `t` es el segundo del vídeo del juego. Lo latino en Press Start 2P y lo
    japonés en PixelMplus12, como el diálogo."""
    import bisect
    if '_ts' not in m:
        m['_ts'] = [s['t'] for s in m['estados']]
    ie = max(0, bisect.bisect_right(m['_ts'], t + 1e-6) - 1); est = m['estados'][ie]
    if m.get('_pintado') == (ie, x0, ancho, alto):   # sólo cambia con el estado (cada cuarto de segundo)
        im.paste(m['_izq'], (0, 0)); im.paste(m['_der'], (x0 + ancho + 4, 0)); return
    d = ImageDraw.Draw(im)
    acento, tenue, blanco, gris = color(c['acento']), color(c['tenue']), (236, 236, 240), (84, 92, 108)
    naranja, rojo, verde = (255, 209, 102), (255, 95, 162), (125, 255, 176)
    L, R = 40, x0 - 40
    rot = m['rotulos']
    # cabecera: el modo
    pintar(d, (L, 44), m['modo'], pixel(24, m['modo']), acento)
    d.rectangle([L, 86, R, 89], fill=color(c['borde']))
    # los niveles del acto
    y = 112
    for i, nv in enumerate(m['niveles']):
        hecho, actual = i < est['k'] or est.get('fin'), i == est['k'] and not est.get('fin')
        col = acento if actual else blanco if hecho else gris
        if actual:
            d.polygon([(L, y + 2), (L, y + 22), (L + 12, y + 12)], fill=acento)
        nombre = f"{i + 1} {nv['nombre']}"
        pintar(d, (L + 24, y), nombre, pixel(24, nombre), col)
        if hecho and i < len(est['pn']):
            s = str(est['pn'][i]); pintar(d, (R, y + 4), s, pixel(16, s), verde, 'ra')
        jefe = nv['jefe']
        pintar(d, (L + 24, y + 38), jefe, pixel(16, jefe), tenue if (hecho or actual) else gris)
        y += 84
    d.rectangle([L, y + 2, R, y + 5], fill=color(c['borde']))
    # los puntos
    y += 30
    pintar(d, (L, y), rot['puntos'], pixel(16, rot['puntos']), tenue)
    s = str(est['p']); pintar(d, (L, y + 32), s, pixel(40, s), blanco)
    # las naves (como en el marcador del juego: triángulos blancos) y cuántas se perdieron
    y += 106
    pintar(d, (L, y), rot['naves'], pixel(16, rot['naves']), tenue)
    s = f"{rot['perdidas']} {est['perd']}"; pintar(d, (R, y), s, pixel(16, s), rojo if est['perd'] else tenue, 'ra')
    for k in range(est['nv']):
        cx = L + 16 + k * 40; yy = y + 34
        d.line([(cx, yy), (cx - 14, yy + 26), (cx, yy + 19), (cx + 14, yy + 26), (cx, yy)], fill=blanco, width=3)
    # las bombas (rombos naranjas)
    y += 86
    pintar(d, (L, y), rot['bombas'], pixel(16, rot['bombas']), tenue)
    for k in range(est['b']):
        cx = L + 14 + k * 40; yy = y + 46
        d.polygon([(cx, yy - 13), (cx + 12, yy), (cx, yy + 13), (cx - 12, yy)], outline=naranja, width=3)
    # el arma y la potencia
    y += 86
    pintar(d, (L, y), rot['arma'], pixel(16, rot['arma']), tenue)
    nombre, col = m['armas'][est['a']]; col = color(col)
    pintar(d, (L, y + 34), nombre, pixel(24, nombre), col)
    for k in range(4):   # P1-P4
        bx = R - (3 - k) * 30 - 22
        if k < est['pot']:
            d.rectangle([bx, y + 36, bx + 22, y + 56], fill=col)
        else:
            d.rectangle([bx, y + 36, bx + 22, y + 56], outline=gris, width=2)
    # el jefe
    y += 96
    if est.get('j'):
        nombre, vida = est['j']
        pintar(d, (L, y), rot['jefe'], pixel(16, rot['jefe']), tenue)
        pintar(d, (L, y + 32), nombre, pixel(24, nombre), rojo)
        d.rectangle([L, y + 74, R, y + 92], outline=rojo, width=2)
        llena = round((R - L - 8) * max(0, min(100, vida)) / 100)
        if llena > 0:
            d.rectangle([L + 4, y + 78, L + 4 + llena, y + 88], fill=rojo)
    # a la derecha, arriba: el icono, ZANEI y 天使の残影
    xd = x0 + ancho + 4
    if m.get('logo'):
        if '_logo' not in m:
            m['_logo'] = Image.open(m['logo']).convert('RGB').resize((176, 176), Image.LANCZOS)
        im.paste(m['_logo'], (xd + 36, 30))
    pintar(d, (xd + 240, 66), 'ZANEI', pixel(48, 'ZANEI'), blanco)
    d.text((xd + 242, 140), '天使の残影', font=ImageFont.truetype(PIXELMPLUS, 36), fill=acento)
    m['_izq'] = im.crop((0, 0, x0 - 4, alto)); m['_der'] = im.crop((xd, 0, im.size[0], 232)); m['_pintado'] = (ie, x0, ancho, alto)


def marcador_panpam(im, m, t, x0, ancho, alto, c):
    """Los lados de la partida larga de PanPam! (18-dic-2026), un juego vertical arriba en un vídeo vertical: a la izquierda la
    cadena de los diez panes, con cuántos se han hecho de cada uno (los que aún no salen, en sombra; el más grande, resaltado);
    a la derecha el logo y la cuenta: panes soltados, fusiones, el combo más alto, quién carga el pan y el tiempo de partida.
    `m`: {tipo: 'panpam', piezas: [10 png], logo, rotulos: {cadena, soltados, fusiones, combo, carga, tiempo}, nombres: {kawaii,
    cool}, colores: {kawaii, cool}, estados: [{t, hechos: [10 cuentas], max, sol, fus, cmb, tit, seg}]}; `t`, el segundo del
    vídeo del juego. Sólo se vuelve a pintar cuando cambia el estado (cada medio segundo)."""
    import bisect
    if '_ts' not in m:
        m['_ts'] = [s['t'] for s in m['estados']]
    ie = max(0, bisect.bisect_right(m['_ts'], t + 1e-6) - 1); est = m['estados'][ie]
    xd = x0 + ancho + 4
    if m.get('_pintado') == (ie, x0, ancho, alto):
        im.paste(m['_izq'], (0, 0)); im.paste(m['_der'], (xd, 0)); return
    d = ImageDraw.Draw(im)
    acento, tenue, blanco, sombra = color(c['acento']), color(c['tenue']), (255, 241, 220), (58, 31, 56)
    if '_piezas' not in m:   # los dibujos del juego, a 72 px; y su sombra (los que aún no salen)
        m['_piezas'] = []
        for ruta in m['piezas']:
            p = Image.open(ruta).convert('RGBA'); p = p.resize((72, 72), Image.LANCZOS if p.size[0] > 72 else Image.NEAREST)
            s = Image.new('RGBA', p.size, (*sombra, 255)); s.putalpha(p.getchannel('A'))
            m['_piezas'].append((p, s))
        lg = Image.open(m['logo']).convert('RGBA'); k = (x0 - 24) / lg.size[0]
        m['_logo'] = lg.resize((round(lg.size[0] * k), round(lg.size[1] * k)), Image.LANCZOS)
    rot = m['rotulos']
    # la izquierda: la cadena
    pintar(d, (x0 // 2, 34), rot['cadena'], pixel(24, rot['cadena']), acento, 'ma')
    y0, paso = 92, (alto - 92 - 16) // 10
    for i, (p, s) in enumerate(m['_piezas']):
        y = y0 + i * paso; nivel = i + 1; salio = est['max'] >= nivel
        if salio and nivel == est['max']:   # el más grande hasta ahora
            d.rectangle([8, y - 6, x0 - 10, y + 84], outline=acento, width=4)
        im.paste(p if salio else s, (18, y + 3), p if salio else s)
        n = est['hechos'][i]
        if salio and nivel > 1 and n:
            txt = f'x{n}'; fn = pixel(24 if len(txt) <= 3 else 16, txt)
            pintar(d, (x0 - 18, y + 30), txt, fn, blanco, 'rm')
    # la derecha: el logo y la cuenta
    im.paste(m['_logo'], (xd + 12, 24), m['_logo'])
    y = 40 + m['_logo'].size[1] + 40
    filas = [(rot['soltados'], str(est['sol']), blanco), (rot['fusiones'], str(est['fus']), blanco), (rot['combo'], f"x{est['cmb']}" if est['cmb'] else '-', acento),
             (rot['carga'], m['nombres'].get(est['tit'], ''), color(m['colores'].get(est['tit'], c['texto']))), (rot['tiempo'], f"{est['seg'] // 60}:{est['seg'] % 60:02d}", blanco)]
    for rotulo, valor, col in filas:
        pintar(d, (xd + 14, y), rotulo, pixel(16, rotulo), tenue)
        pintar(d, (xd + 14, y + 30), valor, pixel(32, valor), col)
        y += 110
    m['_izq'] = im.crop((0, 0, x0 - 4, alto)); m['_der'] = im.crop((xd, 0, im.size[0], alto)); m['_pintado'] = (ie, x0, ancho, alto)


def horizontal():
    return W > H


# ---------------------------------------------------------------- voz
def clave():
    ruta = os.path.expanduser('~/Documents/jlptest/.env.local')
    for linea in open(ruta, encoding='utf-8'):
        if linea.startswith('GOOGLE_TTS_KEY='):
            return linea.split('=', 1)[1].strip().strip('"\'')
    sys.exit('falta GOOGLE_TTS_KEY en jlptest/.env.local')


def narrar(texto, voz, idioma, cabecera):
    """Audio de una frase (mono, SR). Se guarda por huella: volver a armar un vídeo no vuelve a pagarla."""
    os.makedirs(CACHE, exist_ok=True)
    huella = hashlib.sha1(f'{voz}|{idioma}|{texto}'.encode()).hexdigest()[:20]
    mp3 = os.path.join(CACHE, huella + '.mp3')
    if not os.path.exists(mp3):
        cuerpo = json.dumps({'input': {'text': texto}, 'voice': {'languageCode': idioma, 'name': voz},
                             'audioConfig': {'audioEncoding': 'MP3', 'sampleRateHertz': 24000}})
        # con tope de tiempo y tres intentos: si la Mac se duerme a media llamada, curl se queda colgado (31-oct)
        for intento in range(3):
            r = subprocess.run(['curl', '-sS', '--max-time', '60', 'https://texttospeech.googleapis.com/v1/text:synthesize',
                                '-H', '@' + cabecera, '-H', 'Content-Type: application/json', '-d', cuerpo],
                               capture_output=True, text=True)
            d = json.loads(r.stdout or '{}')
            if r.stdout:   # Google contestó (con audio o con su error): no se reintenta
                break
            time.sleep(5)
        if 'audioContent' not in d:
            sys.exit('Google no devolvió audio: ' + (json.dumps(d)[:200] if d else r.stderr.strip()[:200]))
        open(mp3, 'wb').write(base64.b64decode(d['audioContent']))
    crudo = subprocess.run([FF, '-loglevel', 'error', '-i', mp3, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'],
                           capture_output=True, check=True).stdout
    return np.frombuffer(crudo, dtype=np.int16).astype(np.float32) / 32768


def recortar(a, umbral=0.01, antes=0.06, despues=0.15):
    """Quita el silencio de los bordes de una frase (Google deja 0.3-0.7 s delante de cada una): con `"recortar": true`
    en el guion, para los reels cortos de frases sueltas (jlptest-temas.py, 4-dic-2026)."""
    idx = np.nonzero(np.abs(a) > umbral)[0]
    if not len(idx):
        return a
    return a[max(0, idx[0] - int(antes * SR)):min(len(a), idx[-1] + int(despues * SR))]


def voz_de(e, g, cab):
    """La voz de una escena: una frase, varias seguidas (con su silencio `despues`), o nada."""
    rec = recortar if g.get('recortar') else (lambda a: a)
    if e.get('voces'):
        partes = []; e['_tiempos'] = []; t = 0.0   # dónde empieza y acaba cada frase (s, desde que arranca la voz): las láminas se sincronizan con ellas
        for v in e['voces']:
            a = rec(narrar(v['texto'], v.get('voz', g['voz']), v.get('idioma', g['idioma']), cab))
            partes.append(a); e['_tiempos'].append((t, t + len(a) / SR)); t += len(a) / SR + int(v.get('despues', 0.35) * SR) / SR
            partes.append(np.zeros(int(v.get('despues', 0.35) * SR), dtype=np.float32))
        return np.concatenate(partes[:-1])
    if e.get('voz'):
        return rec(narrar(e['voz'], g['voz'], g['idioma'], cab))
    return np.zeros(0, dtype=np.float32)


# ---------------------------------------------------------------- música
def musica(dur, bpm=92):
    """Un colchón suave en do mayor (I–V–vi–IV): acordes largos y un arpegio de pulsos."""
    n = int(dur * SR); t = np.arange(n) / SR; m = np.zeros(n, dtype=np.float32)
    acordes = [[261.63, 329.63, 392.0], [196.0, 246.94, 293.66], [220.0, 261.63, 329.63], [174.61, 220.0, 261.63]]
    compas = 4 * 60 / bpm
    for k in range(int(dur / compas) + 1):
        a = acordes[k % 4]; t0 = k * compas; i0 = int(t0 * SR); i1 = min(n, int((t0 + compas) * SR))
        if i0 >= n:
            break
        tt = t[i0:i1] - t0
        env = np.minimum(1, tt / 0.8) * np.minimum(1, (compas - tt) / 0.6)
        for f in a:
            m[i0:i1] += 0.05 * env * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * f * 1.003 * tt))
        for p in range(8):   # arpegio en corcheas, una octava arriba
            j0 = int((t0 + p * compas / 8) * SR); k_ = int(0.5 * SR)
            if j0 + k_ > n:
                break
            f = a[p % 3] * 2; ttt = np.arange(k_) / SR
            m[j0:j0 + k_] += 0.035 * np.exp(-ttt * 7) * np.sin(2 * np.pi * f * ttt)
    fade = int(1.2 * SR)
    m[:fade] *= np.linspace(0, 1, fade); m[-fade:] *= np.linspace(1, 0, fade)
    return m


# ---------------------------------------------------------------- dibujo
def partir(d, texto, f, ancho):
    # en líneas parejas: con el mismo número de líneas, la que deje el renglón más largo más corto
    lineas = []
    for parrafo in texto.split('\n'):
        p = parrafo.split(' ')
        if d.textlength(parrafo, font=f) <= ancho or len(p) < 2:
            lineas.append(parrafo); continue
        mejor = min(range(1, len(p)), key=lambda k: max(d.textlength(' '.join(p[:k]), font=f), d.textlength(' '.join(p[k:]), font=f)))
        lineas += [' '.join(p[:mejor]), ' '.join(p[mejor:])]
    return lineas


class Clip:
    """Un trozo de vídeo como pantalla: desde `desde` s, recortado a `recorte` [x, y, an, al] y escalado a
    `ancho` x `alto` (o a la proporción del recorte). Los cuadros se leen en orden con ffmpeg (el bucle
    principal pide siempre hacia adelante); si el trozo se acaba, se queda en el último, o con `hasta`
    vuelve a `desde` (en bucle: el reel de un día de DC trae ~8 s de partida y luego su tarjeta)."""
    def __init__(self, ruta, desde, recorte, ancho, dur, pixel=False, alto=None, hasta=None):
        if not recorte:   # el vídeo entero
            sonda = subprocess.run([FF, '-i', ruta], capture_output=True, text=True).stderr
            import re
            an, al = map(int, re.search(r'Video:.*?(\d{2,5})x(\d{2,5})', sonda).groups()); recorte = [0, 0, an, al]
        x, y, an, al = recorte
        self.ancho, self.alto = ancho, alto or round(al * ancho / an / 2) * 2
        self.filtro = f'crop={an}:{al}:{x}:{y},scale={self.ancho}:{self.alto}:flags={"neighbor" if pixel else "lanczos"},fps={FPS}'   # pixel: sin suavizar
        self.ruta, self.desde, self.largo = ruta, desde, (hasta - desde if hasta else dur + 0.5)
        self.bucle = bool(hasta)
        self.abrir()
        self.n, self.ultimo = -1, None
        self.cuadro(0)
        if self.ultimo is None:   # `desde` cae después del final (la ficha del acto dura más que la partida): el último cuadro, quieto
            self.cerrar()
            crudo = subprocess.run([FF, '-loglevel', 'error', '-sseof', '-1', '-i', ruta, '-vf', self.filtro, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                                   capture_output=True).stdout
            tam = self.ancho * self.alto * 3
            if len(crudo) < tam:
                sys.exit(f'{ruta}: no hay cuadros desde el segundo {desde}')
            fin = len(crudo) // tam * tam
            self.ultimo = Image.frombytes('RGB', (self.ancho, self.alto), crudo[fin - tam:fin]); self.n = 1 << 60   # ya no se lee más

    def abrir(self):
        self.p = subprocess.Popen([FF, '-loglevel', 'error', '-ss', str(self.desde), '-t', f'{self.largo:.2f}', '-i', self.ruta,
                                   '-vf', self.filtro, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)   # se corta a media lectura

    def cerrar(self):
        """Mata el ffmpeg del clip y suelta su tubería. No basta con dejar de usarlo: subprocess guarda en _active los
        procesos que no han terminado, con la tubería abierta, y el ffmpeg se queda bloqueado escribiendo hasta que acaba
        todo el armado. A ~95 MB cada uno, las 174 escenas del largo de ZANEI llenaron la RAM, el swap (16 GB) y el disco,
        y la Mac se reinició sola (23-nov-2026; el 21 se había quedado en 497 MB libres por lo mismo)."""
        self.p.kill(); self.p.wait(); self.p.stdout.close()

    def cuadro(self, k):
        while self.n < k:
            b = self.p.stdout.read(self.ancho * self.alto * 3)
            if len(b) < self.ancho * self.alto * 3:
                if not self.bucle:
                    break
                self.cerrar(); self.abrir(); continue   # otra vuelta desde `desde`
            self.ultimo = Image.frombytes('RGB', (self.ancho, self.alto), b); self.n += 1
        return self.ultimo


class Escena:
    def __init__(self, e, g, dur, voz_dur=0, eco=None):
        self.e, self.g, self.dur, self.voz_dur = e, g, dur, voz_dur
        self.eco = eco   # (escena anterior, lo que duró su voz, lo que duró ella): su cuadro sigue un rato en este tramo sin voz
        self.fondo = color(g['colores']['fondo'])
        self.fija = None   # el cuadro, si no cambia (la tarjeta de una palabra)
        if e.get('final') or e.get('palabra') or e.get('cuenta') or e.get('lamina'):
            return
        if e.get('completo'):   # el vídeo llena el cuadro
            self.clip = Clip(e['video'], e.get('desde', 0), e.get('recorte'), W, dur, e.get('pixel', False), alto=H, hasta=e.get('hasta'))
            return
        if e.get('arriba'):   # el juego arriba y el cuadro de diálogo debajo, sin taparlo
            self.clip = Clip(e['video'], e.get('desde', 0), e.get('recorte'), e.get('ancho', 1280), dur, e.get('pixel', False), hasta=e.get('hasta'))
            return
        if e.get('vertical'):   # un juego vertical (ZANEI) a toda la altura, en medio; el diálogo y el marcador a los lados
            self.clip = Clip(e['video'], e.get('desde', 0), e.get('recorte'), e.get('ancho', VERTICAL_ANCHO), dur, e.get('pixel', False), alto=H, hasta=e.get('hasta'))
            return
        # ancho de la pantalla: en vertical, 700 para una de teléfono, para que el pie y los botones de
        # Instagram no la tapen; las de juego, apaisadas, caben más anchas
        self.ancho = e.get('ancho', 700 if not horizontal() else 1400)
        if e.get('video'):
            self.clip = Clip(e['video'], e.get('desde', 0), e.get('recorte'), self.ancho, dur, e.get('pixel', False), hasta=e.get('hasta'))
            alto = self.clip.alto
        else:
            self.clip = None
            im = Image.open(e['imagen']).convert('RGB')
            if e.get('recorte'):
                x, y, an, al = e['recorte']; im = im.crop((x, y, x + an, y + al))
            alto = round(im.size[1] * self.ancho / im.size[0])
            self.imagen = im.resize((self.ancho, alto), Image.LANCZOS)
        self.radio = e.get('radio', 40)
        self.mascara = Image.new('L', (self.ancho, alto), 0)
        ImageDraw.Draw(self.mascara).rounded_rectangle([0, 0, self.ancho - 1, alto - 1], self.radio, fill=255)
        sombra = Image.new('RGBA', (self.ancho + 80, alto + 80), (0, 0, 0, 0))
        ImageDraw.Draw(sombra).rounded_rectangle([40, 50, self.ancho + 40, alto + 40], self.radio, fill=(0, 0, 0, 150))
        self.sombra = sombra.filter(ImageFilter.GaussianBlur(22))

    def tarjeta(self, f):
        im = self.clip.cuadro(round(f * self.dur * FPS)) if self.clip else self.imagen
        t = im.convert('RGBA'); t.putalpha(self.mascara); return t

    def cuadro(self, f):   # f: 0..1 dentro de la escena
        im = self.dibujo(f)
        if self.g.get('presentadora') and self.voz_dur and not self.e.get('final'):
            self.dialogo(im, f * self.dur)
        elif self.g.get('presentadora') and self.eco:   # una pausa: el cuadro anterior, completo, hasta que pasen CALLADA s
            e, vd, d = self.eco
            self.dialogo(im, d + f * self.dur, e, vd)
        return im

    def abajo(self):
        """Hasta dónde puede bajar la pantalla: con presentadora, deja sitio al cuadro de diálogo."""
        if horizontal():
            return H - (350 if self.g.get('presentadora') else 40)
        return 1100 if self.g.get('presentadora') else 1560

    def dibujo(self, f):
        g = self.g; c = g['colores']
        if self.e.get('completo'):
            return self.completo(f)
        if self.e.get('arriba'):
            return self.arriba(f)
        if self.e.get('vertical'):
            return self.vertical(f)
        if self.e.get('lamina'):   # la dibuja el módulo de `laminas` del guion (las series de jlptest, 4-dic-2026)
            return LAMINAS.dibujar(self.e, self.g, f, self.dur, self.voz_dur, W, H)
        if self.fija is not None:
            return self.fija.copy()
        im = Image.new('RGB', (W, H), self.fondo); d = ImageDraw.Draw(im)
        if self.e.get('final'):
            return self.final(im, d, f)
        if self.e.get('palabra'):
            self.fija = self.palabra(im, d); return self.fija.copy()
        if self.e.get('cuenta'):
            self.fija = self.cuenta(im, d); return self.fija.copy()
        # el texto arriba, con una raya del color de la marca
        ft = fuente('bold', 70 if not horizontal() else 60, self.e['texto']); y = 230 if not horizontal() else 70
        salto = round(ft.size * 1.8) if TODO_PIXEL else (88 if not horizontal() else 76)
        for linea in partir(d, self.e['texto'], ft, W - 160):
            pintar(d, (W / 2, y), linea, ft, color(c['texto']), 'ma'); y += salto
        d.rounded_rectangle([W / 2 - 60, y + 14, W / 2 + 60, y + 22], 4, fill=color(c['acento']))
        # la pantalla, con un acercamiento lento; una apaisada va centrada en el hueco que queda
        tar = self.tarjeta(f); z = 1 + 0.035 * f if g.get('acercamiento', True) else 1
        tw = round(tar.size[0] * z); th = round(tar.size[1] * z)
        tar = tar.resize((tw, th), Image.BILINEAR)
        if horizontal():
            arriba = round((y + 50 + self.abajo() - self.mascara.size[1]) / 2)
        else:
            arriba = y + 80 if tar.size[1] > 1000 else round((y + 60 + self.abajo() - self.mascara.size[1]) / 2)
        x0 = (W - tw) // 2; y0 = arriba - round((th - self.mascara.size[1]) / 2)
        som = self.sombra.resize((tw + 80, th + 80))
        im.paste(som, (x0 - 40, y0 - 40), som)
        im.paste(tar, (x0, y0), tar)
        if c.get('borde'):   # sobre fondo negro, una pantalla de juego negra no se distingue sin él
            d.rounded_rectangle([x0 - 3, y0 - 3, x0 + tw + 2, y0 + th + 2], round(self.radio * z) + 3, outline=color(c['borde']), width=3)
        if self.e.get('nota'):   # una línea chica debajo de la pantalla
            pintar(d, (W / 2, y0 + th + 50), self.e['nota'], fuente('medium', 44, self.e['nota']), color(c['tenue']), 'ma')
        return im

    def arriba(self, f):
        """El juego arriba, centrado y a escala entera, sin nada encima: en una partida larga LeIA habla casi todo el
        tiempo, y su cuadro sobre el juego taparía lo de abajo, que en War Zone es donde caen al vacío (Adrián, 30-oct:
        «tapa la acción»). El cuadro de diálogo va debajo, en su sitio de siempre, y a los lados el marcador."""
        im = Image.new('RGB', (W, H), self.fondo)
        juego = self.clip.cuadro(round(f * self.dur * FPS))
        x0 = (W - juego.size[0]) // 2
        im.paste(juego, (x0, 0))
        c = self.g['colores']
        if c.get('borde'):   # una raya a cada lado, para que el cielo negro de un mapa no se funda con el fondo
            d = ImageDraw.Draw(im)
            d.rectangle([x0 - 4, 0, x0 - 1, juego.size[1] - 1], fill=color(c['borde']))
            d.rectangle([x0 + juego.size[0], 0, x0 + juego.size[0] + 3, juego.size[1] - 1], fill=color(c['borde']))
        if self.g.get('marcador'):
            marcador(im, self.g['marcador'], self.e.get('desde', 0) + f * self.dur, x0, juego.size[0], juego.size[1], c)
        return im

    def vertical(self, f):
        """Un juego vertical (la partida larga de ZANEI, 21-nov-2026) a toda la altura y en medio, sin nada encima: la
        nave va abajo, donde el cuadro de diálogo de siempre la taparía. LeIA habla en un cuadro alto a la derecha
        (dialogo(), LADO) y a la izquierda va el marcador."""
        im = Image.new('RGB', (W, H), self.fondo)
        juego = self.clip.cuadro(round(f * self.dur * FPS))
        x0 = (W - juego.size[0]) // 2
        im.paste(juego, (x0, 0))
        c = self.g['colores']
        if c.get('borde'):
            d = ImageDraw.Draw(im)
            d.rectangle([x0 - 4, 0, x0 - 1, H - 1], fill=color(c['borde']))
            d.rectangle([x0 + juego.size[0], 0, x0 + juego.size[0] + 3, H - 1], fill=color(c['borde']))
        if self.g.get('marcador'):
            marcador(im, self.g['marcador'], self.e.get('desde', 0) + f * self.dur, x0, juego.size[0], juego.size[1], c)
        return im

    def completo(self, f):
        """El vídeo a todo el cuadro y, si hay texto, una franja abajo que entra y sale."""
        im = self.clip.cuadro(round(f * self.dur * FPS)).copy()
        texto = self.e.get('texto')
        if texto and self.g.get('presentadora'):
            d = ImageDraw.Draw(im, 'RGBA'); c = self.g['colores']; ft = pixel(24, texto)
            w = d.textlength(texto, font=ft)
            y0 = self.e.get('etiqueta_y', 120)   # debajo de la barra de vida de los juegos (16 px del lienzo a 6x)
            d.rectangle([40, y0, 40 + w + 40, y0 + 60], fill=(*self.fondo, 210))
            d.rectangle([40, y0, 48, y0 + 60], fill=color(c['acento']))
            pintar(d, (68, y0 + 30), texto, ft, color(c['texto']), 'lm')
        elif texto:
            t = f * self.dur; visible = min(1, t / 0.4, (self.e.get('rotulo', self.dur) - t) / 0.4)
            if visible > 0:
                c = self.g['colores']; d = ImageDraw.Draw(im, 'RGBA')
                ft = fuente('bold', 52 if horizontal() else 60, texto)
                w = d.textlength(texto, font=ft); alto = 96
                y0 = H - (150 if horizontal() else 520)
                x0 = 80 if horizontal() else (W - w) / 2 - 40
                fondo = (*self.fondo, round(200 * visible))
                d.rounded_rectangle([x0, y0, x0 + w + 80, y0 + alto], 18, fill=fondo)
                d.rectangle([x0, y0, x0 + 10, y0 + alto], fill=(*color(c['acento']), round(255 * visible)))
                pintar(d, (x0 + 45, y0 + alto / 2), texto, ft, (*color(c['texto']), round(255 * visible)), 'lm')
        return im

    def dialogo(self, im, t, e=None, voz_dur=None):
        """El cuadro de diálogo de RPG: aparece al empezar la voz, el texto se escribe a su ritmo y al acabar
        parpadea el ▼; si ella se queda callada CALLADA s, se va. El retrato con la cara de la escena va a la
        izquierda y el nombre en una placa. `e` y `voz_dur`: los de otra escena (la anterior, en una pausa)."""
        e = e or self.e; voz_dur = self.voz_dur if voz_dur is None else voz_dur
        pr = self.g['presentadora']; c = self.g['colores']
        aparece = min(1, max(0, (t + 0.05) / 0.2), max(0, (voz_dur + CALLADA + 0.25 - t) / 0.25))
        if aparece <= 0:
            return
        al_lado = horizontal() and e.get('vertical')   # el cuadro alto a la derecha de un juego vertical: el retrato arriba, el texto debajo
        if al_lado:
            x0, y0, x1, y1 = LADO; tam = 32
        elif horizontal():
            x0, y0, x1, y1, tam = 60, H - 330, W - 60, H - 36, 32 if JAPONES else 30   # en japonés, múltiplos de 8: Misaki no se emborrona
        else:
            x0, y0, x1, y1, tam = 40, 1150, W - 40, 1470, 24 if JAPONES else 27
            if e.get('completo'):   # el juego llena la pantalla: el cuadro, pegado abajo
                y0, y1 = ABAJO, ABAJO + 320
            elif e.get('arriba'):   # un juego vertical arriba: el cuadro, debajo de él y pegado abajo (letra de 24: la pixel no se emborrona)
                (x0, y0, x1, y1), tam = ABAJO_JUEGO, 32 if JAPONES_K8 else 24   # k8x12 a 48 (4x): a 36 se veía chica en el cuadro (Adrián, 19-dic)
        d = ImageDraw.Draw(im, 'RGBA')
        # la ventana: borde blanco doble y fondo azul de SNES, un poco transparente
        a = round(235 * aparece)
        d.rectangle([x0, y0, x1, y1], fill=(14, 20, 62, a))
        d.rectangle([x0, y0, x1, y1], outline=(255, 255, 255, a), width=5)
        d.rectangle([x0 + 9, y0 + 9, x1 - 9, y1 - 9], outline=(120, 140, 220, a), width=2)
        # el retrato
        cara = Image.open(os.path.join(pr['caras'], f"{pr['nombre'].lower()}-{e.get('cara', 'normal')}.png")).convert('RGBA')
        lado = cara.size[0] * max(1, 256 // cara.size[0])   # a escala entera, cerca de 256 px (64 x4, 128 x2)
        px, py = (x0 + 22, y0 + 40) if al_lado else (x0 + 22, y0 + (y1 - y0 - lado) // 2)
        cara = cara.resize((lado, lado), Image.NEAREST)
        d.rectangle([px - 6, py - 6, px + lado + 5, py + lado + 5], fill=(40, 52, 120, a), outline=(255, 255, 255, a), width=3)
        if aparece < 1:
            cara.putalpha(cara.getchannel('A').point(lambda v: round(v * aparece)))
        im.paste(cara, (px, py), cara)
        # la placa del nombre, montada en el borde de arriba
        fn = pixel(24, pr['nombre']); wn = d.textlength(pr['nombre'], font=fn)
        nx = px + lado + 40
        d.rectangle([nx, y0 - 26, nx + wn + 36, y0 + 18], fill=(*color(c['acento']), a), outline=(255, 255, 255, a), width=4)
        r_, g_, b_ = color(c['acento']); claro = 0.299 * r_ + 0.587 * g_ + 0.114 * b_ > 150   # con acento claro, letra oscura
        d.text((nx + 18, y0 - 4), pr['nombre'], font=fn, fill=((20, 20, 30, a) if claro else (255, 255, 255, a)), anchor='lm')
        # el texto, escribiéndose: termina un poco antes que la voz
        texto = re.sub(r'(?<=\d) (?=\d{3}(?!\d))', '\u00a0', e.get('dice') or e.get('voz') or '')   # «34 000» no se parte entre renglones (23-nov)
        ft = pixel(tam, texto); tx = x0 + 34 if al_lado else px + lado + 40; ancho = x1 - 34 - tx if al_lado else x1 - 40 - tx
        # las líneas: por palabras; en japonés no hay espacios, así que por carácter (Adrián, 27-oct: las letras se
        # salían del cuadro), sin empezar línea con 。、！？ ni cerrar paréntesis
        ja = JAPONES and any(ord(ch) > 0x2E7F for ch in texto)
        partes, sep = (re.findall(r'[A-Za-z0-9.:/]+|.', texto), '') if ja else (re.split('[ \n\t]+', texto.strip()), ' ')   # en japonés, las palabras latinas (LeIA, Daily Challenge, direcciones) enteras
        lineas, actual, ultima = [], '', ''
        for palabra in partes:
            prueba = (actual + sep + palabra) if actual else palabra
            largo = d.textlength(prueba.replace('\u00a0', ' '), font=ft)
            if largo > ancho and actual and palabra not in '。、！？）」・':
                lineas.append(actual); actual = palabra
            elif ja and largo > ancho + 40 and len(actual) > len(ultima) > 0:
                # el signo ya no cabe ni en el margen del cuadro (letra de 48, o dos signos seguidos): baja con lo que cierra
                lineas.append(actual[:-len(ultima)]); actual = ultima + palabra
            else:
                actual = prueba
            ultima = palabra if palabra not in '。、！？）」・' else ultima + palabra
        lineas.append(actual)
        cuantas = round(len(texto) * min(1, max(0, (t - 0.15) / max(0.3, voz_dur * 0.92))))
        y = py + lado + 40 if al_lado else y0 + 58; resto = cuantas
        for linea in lineas:
            if resto <= 0:
                break
            pintar(d, (tx, y), linea[:resto].replace('\u00a0', ' '), ft, (255, 255, 255, a))
            resto -= len(linea) + len(sep); y += round(ft.size * (1.4 if ft.path == K8X12 else 1.75))   # el salto va con la fuente real (Misaki sale un tercio más grande; k8x12 ya trae su interlínea)
        if cuantas >= len(texto) and int(t * 3) % 2 == 0:   # el ▼ de «sigue»
            vx, vy = x1 - 50, y1 - 46
            d.polygon([(vx, vy), (vx + 22, vy), (vx + 11, vy + 14)], fill=(255, 255, 255, a))

    def cuenta(self, im, d):
        """La cuenta regresiva: «faltan», el número enorme, «días para el JLPT»."""
        c = self.g['colores']; q = self.e['cuenta']
        cx, cy = W / 2, H / 2 - (0 if horizontal() else 120)
        d.text((cx, cy - (300 if horizontal() else 360)), q['arriba'], font=fuente('demi', 64 if horizontal() else 72), fill=color(c['tenue']), anchor='mm')
        tam = 560 if horizontal() else 640
        fn = fuente('heavy', tam); w = d.textlength(q['numero'], font=fn)
        d.text((cx, cy + tam * 0.36), q['numero'], font=fn, fill=color(c['texto']), anchor='ms')
        d.rounded_rectangle([cx - w / 2, cy + tam * 0.44, cx + w / 2, cy + tam * 0.44 + 12], 6, fill=color(c['acento']))
        d.text((cx, cy + (400 if horizontal() else 480)), q['abajo'], font=fuente('bold', 64 if horizontal() else 76), fill=color(c['acento']), anchor='mm')
        return im

    def palabra(self, im, d):
        """La tarjeta de una palabra: el japonés grande, la lectura encima y el significado debajo."""
        c = self.g['colores']; p = self.e['palabra']
        cx, cy = W / 2, H / 2 - (0 if horizontal() else 80)
        if p.get('num'):
            d.text((cx, cy - (330 if horizontal() else 520)), p['num'], font=fuente('demi', 44), fill=color(c['tenue']), anchor='mm')
        if self.e.get('texto'):
            d.text((cx, cy - (260 if horizontal() else 430)), self.e['texto'], font=fuente('bold', 50), fill=color(c['acento']), anchor='mm')
        tam = 230 if horizontal() else 250
        if len(p['jp']) > 8:   # una frase, no una palabra: más chica y, si no cabe, en dos líneas por la coma o la mitad
            tam = 110 if horizontal() else 96
            fj = ImageFont.truetype(JAPONESA, tam)
            if d.textlength(p['jp'], font=fj) > W - 160:
                corte = p['jp'].find('、') + 1 or len(p['jp']) // 2
                p = {**p, 'jp': p['jp'][:corte] + '\n' + p['jp'][corte:]}
            d.multiline_text((cx, cy), p['jp'], font=fj, fill=color(c['texto']), anchor='mm', align='center', spacing=28)
            if p.get('es'):
                d.text((cx, cy + 200), p['es'], font=fuente('demi', 60), fill=color(c['acento']), anchor='mm')
            return im
        fj = ImageFont.truetype(JAPONESA, tam)
        while d.textlength(p['jp'], font=fj) > W - 200 and tam > 90:
            tam -= 10; fj = ImageFont.truetype(JAPONESA, tam)
        if p.get('lectura') and p['lectura'] != p['jp']:
            d.text((cx, cy - tam * 0.62), p['lectura'], font=ImageFont.truetype(JAPONESA, 64), fill=color(c['tenue']), anchor='ms')
        d.text((cx, cy), p['jp'], font=fj, fill=color(c['texto']), anchor='mm')
        d.text((cx, cy + tam * 0.62 + 40), p['es'], font=fuente('demi', 64 if horizontal() else 70), fill=color(c['acento']), anchor='mm')
        return im

    def final(self, im, d, f):
        g = self.g; c = g['colores']; m = g['marca']
        # aparece en el primer tercio; una tarjeta `continua` (la segunda página de lo que dice LeIA al final) ya está
        a = 1 if self.e.get('continua') else min(1, f * 3)
        def mezcla(col):
            base = self.fondo; col = color(col)
            return tuple(round(base[i] + (col[i] - base[i]) * a) for i in range(3))
        # posiciones: las del vertical (1920 de alto) o, en horizontal, las mismas apretadas al centro
        Y = (lambda y: y) if not horizontal() else (lambda y: round(540 + (y - 1100) * 0.62))
        if m.get('logo'):   # la imagen del logo (pixel art: se agranda sin suavizar)
            lg = Image.open(m['logo']).convert('RGBA'); k = min(m.get('logo_ancho', 760) / lg.size[0], (420 if not horizontal() else 260) / lg.size[1])
            lg = lg.resize((round(lg.size[0] * k), round(lg.size[1] * k)), Image.NEAREST)
            lg.putalpha(lg.getchannel('A').point(lambda v: round(v * a)))
            im.paste(lg, ((W - lg.size[0]) // 2, Y(880) - lg.size[1]), lg)
        else:
            tam = 150 if not horizontal() else 120
            while True:
                fm = fuente('heavy', tam, m['nombre']); w = d.textlength(m['nombre'], font=fm)
                if w <= W - 200 or tam <= 60:
                    break
                tam -= 6
            pintar(d, ((W - w) / 2 - (20 if m.get('punto') else 0), Y(850)), m['nombre'], fm, mezcla(c['texto']), 'ls')
            if m.get('punto'):
                r = 20; cx = (W + w) / 2 + 10; cy = Y(850) - r
                d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=mezcla(m['punto']))
        pintar(d, (W / 2, Y(930)), m['lema'], fuente('demi', 64 if not horizontal() else 52, m['lema']), mezcla(c['acento']), 'ma')
        if m.get('insignia'):
            # la insignia oficial de la tienda, tal cual (sólo se escala, con suavizado), en lugar de la píldora
            # del sitio, y la nota de marca abajo, como piden las reglas de la insignia de Google Play
            ins = Image.open(m['insignia']).convert('RGBA'); k = m.get('insignia_ancho', 560 if not horizontal() else 420) / ins.size[0]
            ins = ins.resize((round(ins.size[0] * k), round(ins.size[1] * k)), Image.LANCZOS)
            ins.putalpha(ins.getchannel('A').point(lambda v: round(v * a)))
            im.paste(ins, ((W - ins.size[0]) // 2, Y(1040)), ins)
            if m.get('legal'):
                pintar(d, (W / 2, Y(1480)), m['legal'], fuente('regular', 30 if not horizontal() else 24, m['legal']), mezcla(c['tenue']), 'ma')
        else:
            t0 = 72 if not horizontal() else 58
            fs = fuente('bold', t0, m['sitio']); ws = d.textlength(m['sitio'], font=fs)
            if ws > W - 200:
                fs = fuente('bold', round(t0 * (W - 200) / ws), m['sitio']); ws = d.textlength(m['sitio'], font=fs)
            alto = 130 if not horizontal() else 104
            d.rounded_rectangle([W / 2 - ws / 2 - 50, Y(1080), W / 2 + ws / 2 + 50, Y(1080) + alto], alto / 2, fill=mezcla(c['acento']))
            pintar(d, (W / 2, Y(1080) + alto / 2), m['sitio'], fs, mezcla(c.get('sobre_acento', c['fondo'])), 'mm')
        if m.get('pie'):
            pintar(d, (W / 2, Y(1300 if not m.get('insignia') else 1320)), m['pie'], fuente('medium', 44 if not horizontal() else 36, m['pie']), mezcla(c['tenue']), 'ma')
        return im


def main():
    global W, H, TODO_PIXEL, JAPONES, JAPONES_12, JAPONES_K8
    g = json.load(open(sys.argv[1], encoding='utf-8'))
    if g.get('formato') == 'horizontal':
        W, H = 1920, 1080
    TODO_PIXEL = g.get('fuente') in ('pixel', 'pixel-ja', 'pixel-ja12', 'pixel-k8x12'); JAPONES = g.get('fuente') in ('pixel-ja', 'pixel-ja12', 'pixel-k8x12')
    JAPONES_12 = g.get('fuente') == 'pixel-ja12'; JAPONES_K8 = g.get('fuente') == 'pixel-k8x12'
    if JAPONES:   # el punto medio latino no está en Misaki y mide distinto: se cambia antes de medir nada
        ja = lambda t: t.replace('·', '・') if any(ord(ch) > 0x2E7F for ch in t) else t
        for e in g['escenas']:
            for k in ('texto', 'dice', 'nota', 'capitulo'):
                if e.get(k): e[k] = ja(e[k])
        for k in ('nombre', 'lema', 'pie', 'legal'):
            if g['marca'].get(k): g['marca'][k] = ja(g['marca'][k])
    base = os.path.dirname(os.path.abspath(sys.argv[1]))
    for e in g['escenas']:
        for k in ('imagen', 'video'):
            if e.get(k):
                e[k] = os.path.join(base, os.path.expanduser(e[k]))
    if g.get('musica'):
        g['musica']['archivo'] = os.path.join(base, os.path.expanduser(g['musica']['archivo']))
    for k in ('logo', 'insignia'):
        if g['marca'].get(k):
            g['marca'][k] = os.path.join(base, os.path.expanduser(g['marca'][k]))
    if g.get('presentadora'):
        g['presentadora']['caras'] = os.path.join(base, os.path.expanduser(g['presentadora'].get('caras', 'avatar')))
    if isinstance(g.get('marcador'), str):   # el marcador de los lados de las escenas `arriba`, en su JSON
        g['marcador'] = json.load(open(os.path.join(base, os.path.expanduser(g['marcador'])), encoding='utf-8'))
    if g.get('laminas'):   # un .py con dibujar(e, g, f, dur, voz_dur, W, H) -> Image para las escenas `lamina`
        import importlib.util
        global LAMINAS
        spec = importlib.util.spec_from_file_location('laminas', os.path.join(base, os.path.expanduser(g['laminas'])))
        LAMINAS = importlib.util.module_from_spec(spec); spec.loader.exec_module(LAMINAS)
    with tempfile.TemporaryDirectory() as tmp:
        os.chmod(tmp, 0o700)
        cab = os.path.join(tmp, 'h.txt')
        with open(cab, 'w') as h:
            h.write(f'X-Goog-Api-Key: {clave()}\n')
        os.chmod(cab, 0o600)
        voces = [voz_de(e, g, cab) for e in g['escenas']]
        # duraciones: la voz más un respiro; la final, al menos 4 s
        # (`dur` en una escena la alarga, para seguir los cortes de un vídeo)
        durs = [max(len(v) / SR + RESPIRO + (1.2 if e.get('final') else 0) if len(v) else 0, e.get('dur', 0)) for v, e in zip(voces, g['escenas'])]
        durs[-1] = max(durs[-1], 4.0)
        for i, (v, e, d_) in enumerate(zip(voces, g['escenas'], durs)):
            if e.get('dur') and d_ > e['dur'] + 0.01:
                print(f'  ojo: la voz de la escena {i + 1} ({len(v) / SR:.2f} s) no cabe en sus {e["dur"]} s')
            if d_ <= 0:
                sys.exit(f'la escena {i + 1} no tiene voz ni dur')
        inicio = [0.5]
        for d_ in durs[:-1]:
            inicio.append(inicio[-1] + d_)
        total = inicio[-1] + durs[-1]
        print(f'  {len(durs)} escenas, {total:.1f} s')
        # audio: música con la voz encima; la música baja mientras hay voz
        n = int(total * SR); voz = np.zeros(n, dtype=np.float32); hay = np.zeros(n, dtype=np.float32)
        for v, t0 in zip(voces, inicio):
            i0 = int((t0 + 0.15) * SR); k = min(len(v), n - i0)
            if k > 0:
                voz[i0:i0 + k] += v[:k]; hay[i0:i0 + k] = 1
        suav = int(0.25 * SR)
        hay = np.convolve(hay, np.ones(suav) / suav, mode='same')
        if g.get('musica'):   # el sonido de un vídeo (el del juego), desde que empieza la primera escena
            mu = g['musica']
            crudo = subprocess.run([FF, '-loglevel', 'error', '-ss', str(mu.get('desde', 0)), '-i', mu['archivo'],
                                    '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
            pista = np.frombuffer(crudo, dtype=np.int16).astype(np.float32) / 32768
            pista *= mu.get('volumen', 0.07) / max(1e-6, np.sqrt(np.mean(pista ** 2)))
            fondo_ = np.zeros(n, dtype=np.float32); i0 = int(mu.get('en', inicio[0]) * SR); k = min(len(pista), n - i0)
            fondo_[i0:i0 + k] = pista[:k]; del pista, crudo
            fade = int(0.8 * SR); fondo_[-fade:] *= np.linspace(1, 0, fade)
        else:
            fondo_ = musica(total, g.get('bpm', 92)) * g.get('volumen_musica', 1.0)
        agacha = (g.get('musica') or {}).get('agacha', 0.62)
        # mus = fondo_ * (0.9 - agacha * hay) y mezcla = voz * 0.95 + mus, con las mismas cuentas (el wav sale idéntico,
        # byte a byte) pero en su sitio, soltando cada pista en cuanto se usa y pasando a 16 bits antes del estéreo: el
        # estéreo en float64 y su copia por 32767 eran ~900 MB de golpe en un vídeo de 9.5 min, y el 1-dic-2026 el swap
        # subió 1 GB en diez segundos y el vigilante paró el armado de «Programando Snake, parte 2»
        mezcla = np.clip(hay, 0, 1); del hay
        mezcla *= agacha; np.subtract(0.9, mezcla, out=mezcla); mezcla *= fondo_; del fondo_
        mezcla += voz * 0.95; del voz
        mezcla /= max(1e-6, np.abs(mezcla).max() / 0.89)
        m16 = (mezcla * 32767).astype('<i2'); del mezcla
        crudo = np.repeat(m16[:, None], 2, axis=1).tobytes(); del m16
        wav = os.path.join(tmp, 'mezcla.wav')
        subprocess.run([FF, '-loglevel', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', '-', wav],
                       input=crudo, check=True)
        # el audio ya está en el wav: en un vídeo de 7 min estas pistas son ~700 MB que se quedarían en memoria todo el
        # armado (15-nov-2026: con 8 GB de RAM la Mac se iba al intercambio y el disco bajaba 2 GB por vídeo)
        del crudo
        # capítulos, para la descripción de YouTube
        salida = os.path.expanduser(g['salida']); os.makedirs(os.path.dirname(salida), exist_ok=True)
        caps = [{'t': round(t0 if i else 0, 1), 'titulo': e['capitulo']} for i, (e, t0) in enumerate(zip(g['escenas'], inicio)) if e.get('capitulo')]
        if caps:
            json.dump(caps, open(salida[:-4] + '.capitulos.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        # vídeo: las escenas se abren una a una (un clip abierto lee de ffmpeg) y la siguiente, para el cruce
        cmd = [FF, '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
               '-i', '-', '-i', wav, '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p',
               '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', '-shortest', salida]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        abiertas = {}
        def escena(j):
            if j not in abiertas:
                e = g['escenas'][j]
                eco = (g['escenas'][j - 1], len(voces[j - 1]) / SR, durs[j - 1]) if j and e.get('continua') and not len(voces[j]) and len(voces[j - 1]) else None
                abiertas[j] = Escena(e, g, durs[j], len(voces[j]) / SR, eco)
                for viejo in [x for x in abiertas if x < j - 1]:
                    soltar(viejo)
            return abiertas[j]
        def soltar(j):
            clip = getattr(abiertas.pop(j), 'clip', None)
            if clip:
                clip.cerrar()
        fondo = Image.new('RGB', (W, H), color(g['colores']['fondo']))
        for k in range(int(total * FPS)):
            t = k / FPS
            i = max(0, max(j for j, t0 in enumerate(inicio) if t0 <= t) if t >= inicio[0] else 0)
            if t < inicio[0]:
                im = escena(0).cuadro(0); a = t / inicio[0]
                im = Image.blend(fondo, im, a)
            else:
                f = (t - inicio[i]) / durs[i]
                im = escena(i).cuadro(min(1, f))
                # cruce con la siguiente al final de la escena
                if i + 1 < len(durs) and t > inicio[i + 1] - FUNDIDO and not g['escenas'][i + 1].get('continua'):
                    a = (t - (inicio[i + 1] - FUNDIDO)) / FUNDIDO
                    im = Image.blend(im, escena(i + 1).cuadro(0), min(1, a))
                if i == len(durs) - 1 and total - t < 0.6:
                    im = Image.blend(fondo, im, max(0, (total - t) / 0.6))
            p.stdin.write(im.tobytes())
        for j in list(abiertas):
            soltar(j)
        p.stdin.close(); p.wait()
        print(f'{salida}: {total:.1f} s, {len(durs)} escenas' + (f', {len(caps)} capítulos' if caps else ''))


if __name__ == '__main__':
    main()

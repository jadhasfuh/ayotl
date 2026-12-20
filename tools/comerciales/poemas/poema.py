#!/usr/bin/env python
"""Poemas en ASCII (idea de Adrián, 2-dic-2026): arriba el dibujo hecho con letras, animado; abajo, el código que lo
genera, subiendo poco a poco; de fondo, música clásica de partitura (MIDI de dominio público, sintetizado aquí).

    python poema.py luna                 → salida/poema-luna.mp4 (vertical, 1080x1920)
    python poema.py luna --cuadro 0.4    → sólo un PNG de ese instante (para revisar sin montar el vídeo)

El dibujo lo hace de verdad el programa que se enseña (luna.py: `cuadro(t)` devuelve las filas de texto); aquí sólo se
le da color, se pinta con la fuente pixel y se monta. La música: ver POEMAS[...]['midi'] y fuentes-musica de ZANEI
(Mutopia, «Public Domain»). Un solo ffmpeg, por tubería, y se cierra al acabar.
"""
import argparse
import importlib
import io
import keyword
import os
import struct
import subprocess
import sys
import tokenize
import wave
from math import hypot

import numpy as np
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
FUENTE = os.path.join(AQUI, '..', 'fuentes', 'PixelMplus12-Regular.ttf')     # 6x12 y 12x12, con japonés; libre
FFMPEG = os.path.expanduser('~/Documents/code challenge/.venv/lib/python3.14/site-packages/imageio_ffmpeg/binaries/'
                            'ffmpeg-macos-aarch64-v7.1')
W, H, FPS = 1080, 1920, 30
TAM = 36                    # la fuente a 3x: casilla de 18x36
CW, CH = TAM // 2, TAM
ARTE_Y = 196
CODIGO = (36, 1176, 1044, 1806)      # el panel del código
CABECERA = 54

POEMAS = {
    'luna': {
        'titulo': 'LUNA DE OTOÑO', 'autor': 'haiku de Matsuo Bashō, 1686',
        'musica': 'Beethoven: Claro de luna', 'midi': 'moonlight-guitar-duo.mid',
        # el arreglo de Mutopia está en Re menor: un semitono abajo vuelve a Do sostenido menor, y el bajo recupera la
        # octava de la mano izquierda del piano
        'transponer': -1, 'bajo_octava': True,
        'segundos': 48,
    },
}
# las versiones en inglés y japonés: el mismo programa con los nombres en inglés (moon.py y tsuki.py salen de
# idiomas.py) y los rótulos en su idioma
EN = {'cuadro': 'frame', 'luna': 'moon', 'escribe': 'write', 'AGUA': 'WATER', 'TONOS': 'SHADES', 'ANCHO': 'WIDTH',
      'ALTO': 'HEIGHT'}
POEMAS['luna-en'] = dict(POEMAS['luna'], modulo='moon', nombres=EN, titulo='HARVEST MOON',
                         autor='a haiku by Matsuo Bashō, 1686', musica='Beethoven: Moonlight Sonata')
POEMAS['luna-ja'] = dict(POEMAS['luna'], modulo='tsuki', nombres=EN, titulo='名月や',
                         autor='松尾芭蕉の句（1686年）', musica='ベートーヴェン「月光」')


class Programa:
    """El programa del poema, con sus nombres en español sea cual sea el idioma en que está escrito."""

    def __init__(self, mod, nombres=None):
        for es in EN:
            setattr(self, es, getattr(mod, (nombres or {}).get(es, es)))

CREMA, TENUE, BLANCO = (255, 244, 200), (120, 132, 170), (255, 255, 255)


# ─────────────────────────── texto en casillas ───────────────────────────
_fuentes = {}


def fuente(tam=TAM):
    if tam not in _fuentes:
        _fuentes[tam] = ImageFont.truetype(FUENTE, tam)
    return _fuentes[tam]


def ancho_casillas(s):
    return sum(1 + (c > 'ÿ' and c != 'ō') for c in s)


def letra(d, x, y, c, color, tam=TAM):
    """Una letra en su casilla. La fuente no trae «ō»: se pinta la o y su raya."""
    if c == 'ō':
        d.text((x, y), 'o', font=fuente(tam), fill=color)
        u = tam // 12
        d.rectangle((x + u, y + 2 * u, x + 4 * u - 1, y + 3 * u - 1), fill=color)
    elif c != ' ':
        d.text((x, y), c, font=fuente(tam), fill=color)


def texto(d, x, y, s, color, tam=TAM):
    for c in s:
        letra(d, x, y, c, color, tam)
        x += (tam if (c > 'ÿ' and c != 'ō') else tam // 2)


def centrado(d, y, s, color, tam=TAM):
    texto(d, (W - ancho_casillas(s) * tam // 2) // 2, y, s, color, tam)


# ─────────────────────────── el dibujo (luna) ───────────────────────────
def mezcla(a, b, k):
    return tuple(round(a[i] + (b[i] - a[i]) * k) for i in range(3))


def colores_luna(mod, t):
    """Devuelve color(casilla_x, fila, letra, es_poema)."""
    lx, ly = mod.luna(t)
    alba = max(0.0, t - 0.8) * 5

    def color(x, y, c, poema):
        if poema:
            return (255, 214, 150) if c > 'ÿ' else BLANCO
        if y >= mod.AGUA:
            return {'=': mezcla((236, 222, 170), (255, 230, 200), alba), '~': (112, 152, 204)}.get(c, (62, 92, 144))
        if y == mod.AGUA - 1:
            return mezcla((74, 104, 84), (120, 140, 110), alba)
        d = hypot((x - lx) / 2, y - ly)
        if d < 4:
            return mezcla((150, 136, 96), CREMA, mod.TONOS.index(c) / 9 if c in mod.TONOS else 1)
        if d < 5.5:
            return (150, 142, 112)
        return {'*': BLANCO, '+': (186, 198, 232)}.get(c, TENUE)
    return color


def pinta_arte(mod, t, color_de):
    """El cuadro de texto → imagen RGBA del tamaño de la rejilla."""
    im = Image.new('RGBA', (mod.ANCHO * CW, mod.ALTO * CH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    filas = mod.cuadro(t)
    limpias = mod.escribe([' ' * mod.ANCHO for _ in range(mod.ALTO)], t)   # sólo el poema
    color = color_de(mod, t)
    for y, fila in enumerate(filas):
        # dónde cae el verso de esta fila (en casillas), para pintarlo de otro color
        solo = limpias[y]
        ini = len(solo) - len(solo.lstrip(' '))
        fin = ini + ancho_casillas(solo.strip(' '))
        x = 0
        for c in fila:
            a = 2 if c > 'ÿ' else 1
            if c != ' ':
                letra(d, x * CW, y * CH, c, color(x, y, c, solo.strip() != '' and ini <= x < fin) + (255,))
            x += a
    return im


def resplandor(radio=300):
    """Una mancha suave de luz para poner detrás de la luna."""
    yy, xx = np.mgrid[-radio:radio, -radio:radio]
    r = np.sqrt(xx * xx + yy * yy) / radio
    a = np.clip(1 - r, 0, 1) ** 2.2 * 86
    im = np.zeros((2 * radio, 2 * radio, 4), np.uint8)
    im[..., 0], im[..., 1], im[..., 2], im[..., 3] = 255, 240, 196, a.astype(np.uint8)
    return Image.fromarray(im, 'RGBA')


def degradado(arriba, abajo):
    k = np.linspace(0, 1, H)[:, None, None]
    f = (np.array(arriba)[None, None, :] * (1 - k) + np.array(abajo)[None, None, :] * k)
    return Image.fromarray(np.repeat(f, W, axis=1).astype(np.uint8), 'RGB')


# ─────────────────────────── el código ───────────────────────────
C_COD = {'normal': (224, 230, 242), 'clave': (244, 124, 156), 'texto': (232, 196, 124), 'numero': (184, 156, 244),
         'nota': (112, 146, 126), 'def': (130, 204, 255), 'propia': (126, 222, 200), 'signo': (164, 176, 204)}
PROPIAS = {'range', 'sum', 'map', 'len', 'max', 'int', 'print', 'round', 'enumerate', 'abs', 'sin', 'hypot'}


def pinta_codigo(ruta):
    """Todo el código, coloreado, en una imagen alta (una fila de 36 px por línea)."""
    fuente_txt = open(ruta, encoding='utf-8').read()
    lineas = fuente_txt.split('\n')
    while lineas and not lineas[-1].strip():
        lineas.pop()
    cols = (CODIGO[2] - CODIGO[0] - 2 * CW) // CW
    largas = [(i + 1, len(l)) for i, l in enumerate(lineas) if ancho_casillas(l) > cols]
    if largas:
        raise SystemExit(f'líneas que no caben en {cols} columnas: {largas}')
    color = [[C_COD['normal']] * len(l) for l in lineas]
    previo = None
    for tok in tokenize.generate_tokens(io.StringIO(fuente_txt).readline):
        tipo = None
        if tok.type == tokenize.COMMENT:
            tipo = 'nota'
        elif tok.type == tokenize.STRING:
            tipo = 'texto'
        elif tok.type == tokenize.NUMBER:
            tipo = 'numero'
        elif tok.type == tokenize.OP:
            tipo = 'signo'
        elif tok.type == tokenize.NAME:
            tipo = ('clave' if keyword.iskeyword(tok.string) else 'def' if previo == 'def'
                    else 'propia' if tok.string in PROPIAS else None)
        if tok.type == tokenize.NAME or tok.type == tokenize.OP:
            previo = tok.string
        if not tipo:
            continue
        (f0, c0), (f1, c1) = tok.start, tok.end
        for f in range(f0, f1 + 1):
            if f - 1 >= len(lineas):
                break
            a = c0 if f == f0 else 0
            b = c1 if f == f1 else len(lineas[f - 1])
            for c in range(a, b):
                color[f - 1][c] = C_COD[tipo]
    im = Image.new('RGBA', (cols * CW, len(lineas) * CH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for y, l in enumerate(lineas):
        x = 0
        for i, c in enumerate(l):
            letra(d, x * CW, y * CH, c, color[y][i] + (255,))
            x += 2 if (c > 'ÿ' and c != 'ō') else 1
    return im, len(lineas)


# ─────────────────────────── la música ───────────────────────────
def _vlq(d, i):
    v = 0
    while True:
        b = d[i]; i += 1
        v = (v << 7) | (b & 0x7F)
        if not b & 0x80:
            return v, i


def leer_midi(ruta):
    """→ [(inicio_s, fin_s, nota, pista)] con el tempo del propio archivo."""
    d = open(ruta, 'rb').read()
    assert d[:4] == b'MThd', 'no es un MIDI'
    hl = struct.unpack('>I', d[4:8])[0]
    _f, ntr, div = struct.unpack('>HHH', d[8:14])
    i, tempos, crudas = 8 + hl, [], []
    for pista in range(ntr):
        if d[i:i + 4] != b'MTrk':
            break
        ln = struct.unpack('>I', d[i + 4:i + 8])[0]
        j, fin = i + 8, i + 8 + ln
        i = fin
        tick, estado, abiertas = 0, None, {}
        while j < fin:
            dt, j = _vlq(d, j)
            tick += dt
            b = d[j]
            if b == 0xFF:
                tipo = d[j + 1]
                ln2, k = _vlq(d, j + 2)
                if tipo == 0x51:
                    tempos.append((tick, int.from_bytes(d[k:k + ln2], 'big')))
                j = k + ln2
                continue
            if b in (0xF0, 0xF7):
                ln2, k = _vlq(d, j + 1)
                j = k + ln2
                continue
            if b & 0x80:
                estado = b
                j += 1
            tipo, can = estado & 0xF0, estado & 0x0F
            if tipo in (0xC0, 0xD0):
                j += 1
                continue
            x, y = d[j], d[j + 1]
            j += 2
            if tipo == 0x90 and y > 0:
                abiertas.setdefault((can, x), []).append(tick)
            elif tipo == 0x80 or (tipo == 0x90 and y == 0):
                pila = abiertas.get((can, x))
                if pila:
                    crudas.append((pila.pop(0), tick, x, pista))
    tempos = sorted(tempos) or [(0, 500000)]

    def seg(tick):
        s, t0, us = 0.0, 0, tempos[0][1]
        for tk, u in tempos:
            if tk >= tick:
                break
            s += (tk - t0) * us / 1e6 / div
            t0, us = tk, u
        return s + (tick - t0) * us / 1e6 / div
    return sorted((seg(a), seg(b), n, p) for a, b, n, p in crudas)


def sintetiza(notas, dur, ruta, sr=44100):
    """Un piano sencillo: parciales que se apagan, pedal puesto y algo de sala. → WAV estéreo de 16 bits."""
    n = int((dur + 4) * sr)
    izq, der = np.zeros(n), np.zeros(n)
    for t0, t1, m, vol in notas:
        if t0 >= dur:
            continue
        f = 440 * 2 ** ((m - 69) / 12)
        largo = min(t1 - t0 + 2.2, 7.0)                 # con pedal: la cuerda sigue sonando
        t = np.arange(int(largo * sr)) / sr
        tau = 1.5 * (261.6 / f) ** 0.45
        onda = np.zeros_like(t)
        for k in range(1, 9):
            if f * k > 7000:
                break
            fk = f * k * (1 + 0.0004 * k * k) ** 0.5    # la cuerda de verdad desafina un poco hacia arriba
            onda += np.sin(2 * np.pi * fk * t) / k ** 1.5 * np.exp(-t / (tau / k ** 0.75))
        onda *= (1 - np.exp(-t / 0.006)) * vol
        suelta = np.clip((largo - t) / 0.5, 0, 1)        # se apaga al final, sin chasquido
        onda *= suelta
        pan = np.clip((m - 40) / 50, 0.15, 0.85)
        a = int(t0 * sr)
        b = min(n, a + len(onda))
        izq[a:b] += onda[:b - a] * (1 - pan)
        der[a:b] += onda[:b - a] * pan
    # la sala: ruido que se apaga, por convolución
    rng = np.random.default_rng(7)
    cola = int(2.2 * sr)
    tc = np.arange(cola) / sr
    salida = []
    for canal in (izq, der):
        ir = rng.standard_normal(cola) * np.exp(-tc / 0.7)
        ir[:int(0.012 * sr)] = 0
        tam = 1 << int(np.ceil(np.log2(n + cola)))
        humedo = np.fft.irfft(np.fft.rfft(canal, tam) * np.fft.rfft(ir, tam), tam)[:n]
        humedo *= 0.16 * np.abs(canal).max() / (np.abs(humedo).max() or 1)
        salida.append(canal + humedo)
    x = np.stack(salida, 1)[:int(dur * sr)]
    tt = np.arange(len(x)) / sr
    x *= np.clip(tt / 0.4, 0, 1)[:, None] * np.clip((dur - tt) / 3.0, 0, 1)[:, None]
    x *= 0.7 / np.abs(x).max()
    with wave.open(ruta, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((x * 32767).astype('<i2').tobytes())


def musica(cfg, dur, ruta):
    notas = []
    for t0, t1, m, pista in leer_midi(os.path.join(AQUI, cfg['midi'])):
        m += cfg.get('transponer', 0)
        bajo = pista == 2
        notas.append((t0, t1, m, 0.5 if bajo else 0.34 if (t1 - t0) < 0.4 else 0.62))   # arpegio suave, canto arriba
        if bajo and cfg.get('bajo_octava') and t1 - t0 >= 1.5:
            notas.append((t0, t1, m - 12, 0.42))
    sintetiza(notas, dur, ruta)


# ─────────────────────────── el montaje ───────────────────────────
def componer(nombre, salida, solo_cuadro=None):
    cfg = POEMAS[nombre]
    archivo = cfg.get('modulo', nombre)
    mod = Programa(importlib.import_module(archivo), cfg.get('nombres'))
    anim = cfg['segundos']
    ENTRADA, COLA = 1.0, 3.5
    total = ENTRADA + anim + COLA
    noche, alba = degradado((5, 8, 22), (14, 22, 50)), degradado((20, 28, 62), (92, 70, 86))
    luz = resplandor()
    codigo, n_lineas = pinta_codigo(os.path.join(AQUI, archivo + '.py'))
    x0, y0, x1, y1 = CODIGO
    alto_ventana = y1 - y0 - CABECERA - 18
    recorrido = max(0, n_lineas * CH - alto_ventana + CH)
    # la ventana del código se desvanece arriba y abajo
    vel = np.ones((alto_ventana, codigo.width), np.float32)
    borde = 44
    vel[:borde] *= np.linspace(0, 1, borde)[:, None]
    vel[-borde:] *= np.linspace(1, 0, borde)[:, None]
    arte_x = (W - mod.ANCHO * CW) // 2

    fijo = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(fijo)
    centrado(d, 52, cfg['titulo'], CREMA, 60)
    centrado(d, 128, cfg['autor'], (150, 160, 196))
    d.rounded_rectangle((x0, y0, x1, y1), 18, fill=(8, 12, 28, 236), outline=(44, 58, 98, 255), width=3)
    d.line((x0 + 3, y0 + CABECERA, x1 - 3, y0 + CABECERA), fill=(44, 58, 98, 255), width=3)
    for i, c in enumerate(((236, 106, 94), (244, 190, 80), (98, 196, 84))):
        d.ellipse((x0 + 24 + i * 34, y0 + 17, x0 + 44 + i * 34, y0 + 37), fill=c + (255,))
    texto(d, x0 + 140, y0 + 9, archivo + '.py', (170, 182, 214))
    texto(d, x0, 1838, 'ayotl.dev', CREMA)
    texto(d, x1 - ancho_casillas(cfg['musica']) * CW, 1838, cfg['musica'], (150, 160, 196))

    cache = {}

    def cuadro(seg):
        ta = min(max(seg - ENTRADA, 0), anim)
        paso = int(ta * 10)                              # el dibujo cambia 10 veces por segundo
        t = paso / (anim * 10)
        if cache.get('paso') != paso:
            cache['paso'], cache['arte'] = paso, pinta_arte(mod, t, colores_luna)
        k_alba = max(0.0, t - 0.8) * 5
        im = Image.blend(noche, alba, k_alba * 0.85).convert('RGBA') if k_alba > 0 else noche.convert('RGBA')
        lx, ly = mod.luna(t)
        im.alpha_composite(luz, (round(arte_x + lx * CW - luz.width / 2), round(ARTE_Y + (ly + .5) * CH - luz.height / 2)))
        im.alpha_composite(cache['arte'], (arte_x, ARTE_Y))
        im.alpha_composite(fijo)
        # el código, subiendo
        k = min(max((seg - 2.5) / (total - 2.5 - 3.0), 0), 1)
        dy = round(k * recorrido) - CH // 2
        tira = Image.new('RGBA', (codigo.width, alto_ventana), (0, 0, 0, 0))
        tira.paste(codigo, (0, -dy))
        a = np.asarray(tira).copy()
        a[..., 3] = (a[..., 3] * vel).astype(np.uint8)
        im.alpha_composite(Image.fromarray(a, 'RGBA'), (x0 + CW, y0 + CABECERA + 9))
        im = im.convert('RGB')
        negro = min(seg / 0.6, 1) * min((total - seg) / 1.0, 1)
        if negro < 1:
            im = Image.blend(Image.new('RGB', (W, H)), im, max(negro, 0))
        return im

    if solo_cuadro is not None:
        ruta = salida.replace('.mp4', f'-{solo_cuadro:.2f}.png')
        cuadro(ENTRADA + solo_cuadro * anim).save(ruta)
        print('cuadro →', ruta)
        return
    wav = salida.replace('.mp4', '.wav')
    musica(cfg, total, wav)
    print('música →', wav, f'({total:.1f} s)', flush=True)
    ff = subprocess.Popen([FFMPEG, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-', '-i', wav, '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                           '-pix_fmt', 'yuv420p', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '44100', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart',
                           salida], stdin=subprocess.PIPE)
    try:
        cuadros = int(total * FPS)
        for i in range(cuadros):
            ff.stdin.write(cuadro(i / FPS).tobytes())
            if i % 150 == 0:
                print(f'  {i}/{cuadros}', flush=True)
    finally:
        ff.stdin.close()
        ff.wait()
    os.remove(wav)
    print('vídeo →', salida, flush=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('poema', choices=sorted(POEMAS))
    ap.add_argument('--salida')
    ap.add_argument('--cuadro', type=float, help='sólo un PNG de ese instante (0 a 1)')
    a = ap.parse_args()
    componer(a.poema, a.salida or os.path.join(AQUI, '..', 'salida', f'poema-{a.poema}.mp4'), a.cuadro)

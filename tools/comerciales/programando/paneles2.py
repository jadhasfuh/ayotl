"""Los dibujos de la derecha de «Programando Snake, parte 2» (1-dic-2026). Los de la parte 1 están en paneles.py; éstos se
suman a sus PANELES, TITULOS y ANIMADOS cuando snake2.py importa este archivo. Misma forma: cada panel es una función
(im, d, x) sobre un lienzo de PA_W x PA_H, y `x` trae img, e, u, tt, datos, paso, antes y lang (ver paneles.py).
Lo que dicen los números de aquí (los de mulberry32 y hashString, las casillas libres de cada dirección) se calcula con
las mismas cuentas que el código del vídeo; snake2.py comprueba las de rng.js contra Node.
"""
import math
from PIL import Image, ImageDraw
import paneles
from paneles import (pega, chica, casilla, texto, PAL, atari, mezcla, NEGRO, BLANCO, OSCURO, VERDE, VERDEC, ROJO, CIAN, AMAR,
                     GRIS, GRISC, FX, FY, FW)

AZUL, NARANJA, CELESTE = PAL['blue'], PAL['orange'], PAL['lblue']
T2 = {'es': {'nuevo': 'NUEVO', 'muro': 'MURO', 'piso': 'PISO', 'salida': 'SALIDA', 'semilla': 'SEMILLA', 'mismos': 'MISMA SEMILLA,',
             'mismos2': 'MISMOS NÚMEROS', 'otra': 'OTRA SEMILLA, OTROS', 'empate': 'EMPATE A', 'gana': 'GANA LA PRIMERA',
             'extra': 'MUROS EXTRA', 'aqui': 'AQUÍ ESTÁS', 'fruta': 'LA FRUTA', 'alcanza': 'ALCANZA', 'de': 'DE',
             'quita': 'SE QUITA', 'otro': 'OTRO LUGAR', 'bien': 'ENTERA', 'pixel': "'1' = PÍXEL", 'quedan': 'QUEDAN',
             'puntos': 'PUNTOS', 'hambre': 'HAMBRE', 'seg': 'S', 'navegador': 'NAVEGADOR', 'servidor': 'SERVIDOR',
             'teclas': 'TECLAS', 'tick': 'UN CARÁCTER POR TICK', 'consola': 'CONSOLA', 'muere': 'SE ACABÓ'},
      'en': {'nuevo': 'NEW', 'muro': 'WALL', 'piso': 'FLOOR', 'salida': 'START', 'semilla': 'SEED', 'mismos': 'SAME SEED,',
             'mismos2': 'SAME NUMBERS', 'otra': 'ANOTHER SEED, OTHERS', 'empate': 'A TIE AT', 'gana': 'THE FIRST ONE WINS',
             'extra': 'EXTRA WALLS', 'aqui': "YOU'RE HERE", 'fruta': 'THE FRUIT', 'alcanza': 'REACHES', 'de': 'OF',
             'quita': 'TAKEN OUT', 'otro': 'SOMEWHERE ELSE', 'bien': 'IN ONE PIECE', 'pixel': "'1' = PIXEL", 'quedan': 'LEFT',
             'puntos': 'POINTS', 'hambre': 'HUNGER', 'seg': 'S', 'navegador': 'BROWSER', 'servidor': 'SERVER',
             'teclas': 'KEYS', 'tick': 'ONE CHARACTER PER TICK', 'consola': 'CONSOLE', 'muere': 'GAME OVER'}}


# ---------------------------------------------------------------- las cuentas de rng.js, en Python (snake2.py las compara con Node)
def mulberry32(seed):
    a = seed & 0xFFFFFFFF

    def siguiente():
        nonlocal a
        a = (a + 0x6D2B79F5) & 0xFFFFFFFF
        t = a
        t = ((t ^ (t >> 15)) * (t | 1)) & 0xFFFFFFFF
        t ^= (t + (((t ^ (t >> 7)) * (t | 61)) & 0xFFFFFFFF)) & 0xFFFFFFFF
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296
    return siguiente


def hash_string(s):
    h = 0x811C9DC5
    for c in s:
        h = ((h ^ ord(c)) * 0x01000193) & 0xFFFFFFFF
    return h


# ---------------------------------------------------------------- los archivos
def archivos2(im, d, x):
    """Los nueve archivos: los nuevos con su marca; el del que se habla, en color (datos: {idioma: [(nombre, qué hace,
    nuevo)]}, nombre)."""
    lista, cual = x['datos'][0][x['lang']], x['datos'][1]
    t = T2[x['lang']]
    for i, (nombre, hace, nuevo) in enumerate(lista):
        y = 54 + i * 64; on = nombre == cual
        borde = CIAN if on else (mezcla(AMAR, NEGRO, 0.3) if nuevo else atari(9, 3))
        d.rectangle([16, y, 479, y + 56], fill=atari(9, 1) if on else OSCURO, outline=borde, width=4 if on else 2)
        texto(im, 34, y + 11, nombre, BLANCO if on else (GRISC if nuevo else GRIS), 2)
        texto(im, 34, y + 34, hace, AMAR if on else atari(9, 5), 2)
        if nuevo:
            texto(im, 462, y + 11, t['nuevo'], AMAR if on else mezcla(AMAR, NEGRO, 0.45), 2, 'r')


# ---------------------------------------------------------------- el mapa: el texto y la rejilla que sale de él
COLOR_LETRA = {'x': CELESTE, '.': atari(9, 4), 'p': VERDEC, '#': GRIS}


def mapa(im, d, x):
    """datos: (renglones del mapa con el comentario, 'texto' | 'rejilla' | 'hecho'): a la izquierda el texto; con
    'rejilla', a la derecha la rejilla de true y false que sale renglón por renglón; con 'hecho', ya entera."""
    filas, modo = x['datos'][0], x['datos'][1]; t = T2[x['lang']]
    hasta = 99 if modo != 'rejilla' else int(min(1, max(0, (x['u'] - 0.08) / 0.7)) * 17.99)
    modo = 'rejilla' if modo == 'hecho' else modo
    for i, fila in enumerate(filas):
        y = 60 + i * 19; r = i - 1   # el renglón 0 es el comentario
        if modo == 'rejilla' and r == hasta and x['u'] < 0.8:
            d.rectangle([14, y - 2, 279, y + 17], fill=atari(1, 1))
        for j, c in enumerate(fila):
            texto(im, 20 + j * 16, y, c, COLOR_LETRA.get(c, GRIS) if i else GRIS, 2)
    if modo == 'rejilla':
        L, X0, Y0 = 11, 296, 79
        d.rectangle([X0 - 3, Y0 - 3, X0 + 16 * L + 2, Y0 + 17 * L + 2], outline=GRIS, width=2)
        for r, fila in enumerate(filas[1:]):
            if r > hasta:
                break
            for j, c in enumerate(fila):
                color = AZUL if c == 'x' else VERDEC if c == 'p' else (14, 14, 22)
                d.rectangle([X0 + j * L, Y0 + r * L, X0 + j * L + L - 2, Y0 + r * L + L - 2], fill=color)
        texto(im, X0 + 8 * L, Y0 + 17 * L + 14, 'grid', CIAN, 2, 'm')
    leyenda = [("'x'", 'true', t['muro'], CELESTE), ("'.'", 'false', t['piso'], atari(9, 5)), ("'p'", 'start', t['salida'], VERDEC)]
    for i, (c, v, nombre, col) in enumerate(leyenda):
        y = FY + 4 + i * 58
        texto(im, 40, y, c, col, 3)
        if modo == 'rejilla':
            texto(im, 150, y, '→ ' + v, BLANCO, 3)
        else:
            texto(im, 150, y, '= ' + nombre, BLANCO, 3)


def direccion(im, d, x):
    """Desde la salida, cuántas casillas libres hay en cada dirección (datos: (salida, [(dx, dy, flecha, cuántas)],
    'cuenta' | 'gana')); gana la de más y, si empatan, la primera de la lista."""
    p = chica(im, x); t = T2[x['lang']]
    (sx, sy), dirs, modo = x['datos'][0], x['datos'][1], x['datos'][2]
    mejor = max(range(len(dirs)), key=lambda i: (dirs[i][3], -i))
    uu = x['u'] if modo == 'cuenta' else 1.0
    for i, (dx, dy, flecha, n) in enumerate(dirs):
        u = max(0.0, min(1.0, (uu - 0.05 - i * 0.08) * 2.2))
        col = VERDEC if i == mejor and modo == 'gana' and x['u'] > 0.25 else CIAN
        for k in range(1, round(n * u) + 1):
            X, Y = p(sx + dx * k, sy + dy * k)
            d.rectangle([X + 6, Y + 6, X + 13, Y + 13], fill=col)
        if u >= 1:
            X, Y = p(sx + dx * (n + 1), sy + dy * (n + 1))
            texto(im, X + 10, Y + 2, str(n), AMAR if i == mejor and modo == 'gana' and x['u'] > 0.25 else BLANCO, 2, 'm')
    X, Y = p(sx, sy); casilla(d, (X, Y), color=AMAR, ancho=3)
    renglon = '  '.join(f'{f} {n}' for _, _, f, n in dirs)
    texto(im, 248, FY + 24, renglon, BLANCO, 3, 'm')
    if modo == 'gana' and x['u'] > 0.25:
        top = dirs[mejor][3]
        if sum(1 for q in dirs if q[3] == top) > 1:
            texto(im, 248, FY + 84, f"{t['empate']} {top}", AMAR, 3, 'm')
            texto(im, 248, FY + 132, f"{t['gana']}: {dirs[mejor][2]}", VERDEC, 2, 'm')
        else:
            texto(im, 248, FY + 84, dirs[mejor][2], VERDEC, 4, 'm')


# ---------------------------------------------------------------- el azar con semilla
def semilla(im, d, x):
    """Seis números de mulberry32 con dos semillas iguales y una distinta (datos: [semilla, semilla, semilla])."""
    t = T2[x['lang']]; semillas = x['datos'][0]
    u = 1.0 if len(x['datos']) > 1 and x['datos'][1] else x['u']
    cols = [mulberry32(s) for s in semillas]
    for c, s in enumerate(semillas):
        X = 90 + c * 158; igual = semillas.count(s) > 1
        col = VERDEC if igual else NARANJA
        texto(im, X, 66, t['semilla'], GRIS, 2, 'm'); texto(im, X, 92, str(s), col, 4, 'm')
        for i in range(7):
            v = cols[c]()
            if u < 0.08 + i * 0.07 + c * 0.03:
                continue
            texto(im, X, 160 + i * 40, f'{v:.4f}', BLANCO if igual else mezcla(NARANJA, BLANCO, 0.4), 2, 'm')
    if u > 0.62:
        d.rectangle([14, 150, 323, 438], outline=VERDEC, width=3)
        texto(im, 248, FY + 40, t['mismos'], VERDEC, 3, 'm'); texto(im, 248, FY + 86, t['mismos2'], VERDEC, 3, 'm')


def panel_hash(im, d, x):
    """hashString de dos fechas seguidas (datos: ([texto, texto], todo de una vez)): el día se vuelve la semilla."""
    u = 1.0 if len(x['datos']) > 1 and x['datos'][1] else x['u']
    for i, s in enumerate(x['datos'][0]):
        y = 70 + i * 280
        if u < 0.04 + i * 0.45:
            break
        texto(im, 248, y, f"'{s}'", CELESTE, 2, 'm')
        if u > 0.12 + i * 0.45:
            texto(im, 248, y + 44, '▼', GRIS, 3, 'm'); texto(im, 248, y + 86, 'hashString', CIAN, 3, 'm')
            texto(im, 248, y + 130, '▼', GRIS, 3, 'm')
        if u > 0.22 + i * 0.45:
            texto(im, 248, y + 172, str(hash_string(s)), AMAR if i == 0 else NARANJA, 4, 'm')


def muros(im, d, x):
    """La pantalla con los muros extra del día marcados (datos: (las casillas de muro del mapa,)); el estado trae los muros
    de ese momento y la fecha (`x`: {muros, dia})."""
    p = chica(im, x); t = T2[x['lang']]; base = x['datos'][0]
    info = x['e'].get('x') or {}
    extra = [tuple(c) for c in info.get('muros', []) if tuple(c) not in base]
    if int(x['tt'] * 3) % 3 != 2:
        for c in extra:
            casilla(d, p(*c), color=AMAR, ancho=3)
    if info.get('dia'):
        texto(im, 248, FY + 14, f"'{info['dia']}'", CELESTE, 2, 'm')
    texto(im, 248, FY + 64, f"+{len(extra)} {t['extra']}", AMAR, 3, 'm')


# ---------------------------------------------------------------- el relleno de arenaEntera (un ejemplo chico)
EJ = ['xxxxxxxxxxxx',
      'x.....x....x',
      'x.....x....x',
      'x.....x....x',
      'x..........x',
      'x.....x....x',
      'x.....x....x',
      'xxxxxxxxxxxx']
EJ_SALIDA, EJ_FRUTA, EJ_MURO = (2, 4), (9, 2), (6, 4)


def _rellena(muros_):
    """El orden en que arenaEntera visita las casillas (con pila, como el código), desde la salida."""
    visto, orden, pila = {EJ_SALIDA}, [EJ_SALIDA], [EJ_SALIDA]
    while pila:
        cx, cy = pila.pop()
        for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            q = (cx + dx, cy + dy)
            if q in visto or q in muros_:
                continue
            visto.add(q); orden.append(q); pila.append(q)
    return orden


def relleno(im, d, x):
    """datos: ('parte' | 'rellena' | 'quita'): un muro en la única puerta parte la arena; el relleno desde la salida no
    llega a todas las libres, y el muro se quita."""
    modo = x['datos'][0]; t = T2[x['lang']]; u = x['u']
    L, X0, Y0 = 36, 32, 66
    base = {(c, f) for f, fila in enumerate(EJ) for c, ch in enumerate(fila) if ch == 'x'}
    con = base | {EJ_MURO}
    libres = sum(1 for f in range(len(EJ)) for c in range(len(EJ[0])) if (c, f) not in con)
    orden = _rellena(con)
    vistos = set(orden[:round(len(orden) * min(1, u / 0.75))]) if modo == 'rellena' else set(orden)
    quitado = modo == 'quita' and u > 0.55
    for f, fila in enumerate(EJ):
        for c in range(len(fila)):
            X, Y = X0 + c * L, Y0 + f * L; q = (c, f)
            if q in base:
                color = AZUL
            elif q == EJ_MURO and not quitado:
                color = AMAR if int(x['tt'] * 4) % 2 == 0 or modo == 'rellena' else mezcla(AMAR, NEGRO, 0.4)
            elif quitado:
                color = mezcla(CIAN, NEGRO, 0.55)
            elif q in vistos:
                color = mezcla(CIAN, NEGRO, 0.3) if modo != 'parte' else mezcla(CIAN, NEGRO, 0.55)
            elif modo == 'parte':
                color = mezcla(ROJO, NEGRO, 0.6)
            else:
                color = (18, 18, 28)
            d.rectangle([X, Y, X + L - 3, Y + L - 3], fill=color)
    for (c, f), col in ((EJ_SALIDA, VERDEC), (EJ_FRUTA, ROJO)):
        X, Y = X0 + c * L, Y0 + f * L
        d.rectangle([X + 6, Y + 6, X + L - 9, Y + L - 9], fill=col)
    if modo == 'parte':
        texto(im, X0 + 3 * L + L // 2, Y0 + 8 * L + 18, t['aqui'], VERDEC, 2, 'm')
        texto(im, X0 + 9 * L, Y0 + 8 * L + 18, t['fruta'], ROJO, 2, 'm')
    else:
        n = len(vistos)
        texto(im, 248, FY + 20, f"{t['alcanza']} {n} {t['de']} {libres}", BLANCO if modo == 'rellena' else ROJO, 3, 'm')
        if modo == 'quita':
            texto(im, 248, FY + 80, t['quita'] if not quitado else t['otro'], ROJO if not quitado else AMAR, 3, 'm')


# ---------------------------------------------------------------- el bicho
def bicho(im, d, x):
    """El dibujo del bicho, de 10 x 10, que aparece renglón por renglón (datos: (renglones,))."""
    filas = x['datos'][0]; t = T2[x['lang']]; L = 34
    X0 = 248 - 5 * L; Y0 = 64
    for f, fila in enumerate(filas):
        visto = x['u'] * 16 > f
        for c, ch in enumerate(fila):
            X, Y = X0 + c * L, Y0 + f * L
            on = ch == '1' and visto
            d.rectangle([X, Y, X + L - 3, Y + L - 3], fill=AMAR if on else OSCURO, outline=None if on else atari(9, 2))
    texto(im, 248, FY + 12, '10 x 10', CIAN, 4, 'm')
    texto(im, 248, FY + 84, t['pixel'], AMAR, 3, 'm')


def vida(im, d, x):
    """Lo que vale el bicho según los segundos que le quedan: 50 + 5 por segundo."""
    t = T2[x['lang']]
    texto(im, 40, 66, t['quedan'], GRIS, 3); texto(im, 456, 66, t['puntos'], GRIS, 3, 'r')
    for i, s in enumerate((5, 4, 3, 2, 1)):
        if x['u'] < 0.05 + i * 0.09:
            break
        y = 116 + i * 70; v = 50 + 5 * s
        d.rectangle([40, y, 120, y + 51], outline=CIAN, width=3); texto(im, 80, y + 14, f'{s} {t["seg"]}', CIAN, 3, 'm')
        d.rectangle([150, y + 12, 150 + (v - 40) * 6, y + 39], fill=mezcla(AMAR, VERDEC, i / 4))
        texto(im, 456, y + 10, str(v), BLANCO, 4, 'r')
    if x['u'] > 0.55:
        texto(im, 248, FY + 40, '50 + 5 x 5 = 75', AMAR, 3, 'm'); texto(im, 248, FY + 100, '50 + 5 x 1 = 55', GRISC, 3, 'm')


def hambre(im, d, x):
    """La pantalla y, en grande, la barrita del hambre como la pinta render()."""
    chica(im, x); t = T2[x['lang']]; e = x['e']
    h = e.get('hambre', 900); tick = e.get('tick', 0)
    apuro = h < 150
    d.rectangle([24, FY + 12, 471, FY + 52], outline=GRIS, width=3)
    if not apuro or tick % 10 < 6:
        d.rectangle([28, FY + 16, 28 + round(440 * max(0, h) / 900), FY + 48], fill=ROJO if apuro else PAL['gray'])
    texto(im, 40, FY + 80, f"{t['hambre']} {max(0, h)}", ROJO if apuro else BLANCO, 3)
    texto(im, 456, FY + 80, f'{math.ceil(max(0, h) / 30)} {t["seg"]}', ROJO if apuro else GRISC, 3, 'r')
    if e.get('over'):
        texto(im, 248, FY + 136, t['muere'], ROJO, 4, 'm')
    else:
        texto(im, 248, FY + 140, '900 = 30 x 30', GRIS, 2, 'm')


# ---------------------------------------------------------------- el sonido
SONIDOS = [('eat', [(660, 0, 0.06, None), (990, 0.06, 0.08, None)]), ('die', [(400, 0, 0.5, 50)]),
           ('fruta', [(880, 0, 0.07, None), (1174, 0.05, 0.07, None), (1568, 0.1, 0.07, None)])]


def eventos(im, d, x):
    """La pantalla y los tres sonidos con sus notas (alto = frecuencia, largo = duración); el que acaba de sonar, en color."""
    chica(im, x); e = x['e']
    alto = lambda hz, y: y + 44 - round(40 * (math.log(hz) - math.log(50)) / (math.log(1600) - math.log(50)))
    for i, (nombre, notas) in enumerate(SONIDOS):
        y = FY + 2 + i * 62; on = e.get('oido') == nombre
        d.rectangle([8, y, 487, y + 54], fill=atari(9, 1) if on else NEGRO, outline=AMAR if on else atari(9, 2), width=3)
        texto(im, 24, y + 18, f"'{nombre}'", CELESTE if not on else AMAR, 2)
        for hz, t0, dur, a in notas:
            x0, x1 = 196 + round(t0 * 540), 196 + round((t0 + dur) * 540)
            if a:
                for k in range(x0, x1, 3):
                    f = hz * (a / hz) ** ((k - x0) / max(1, x1 - x0))
                    d.rectangle([k, alto(f, y), k + 2, alto(f, y) + 4], fill=AMAR if on else GRISC)
            else:
                d.rectangle([x0, alto(hz, y), x1 - 3, alto(hz, y) + 4], fill=AMAR if on else GRISC)


# ---------------------------------------------------------------- el servidor
def servidor(im, d, x):
    """El navegador y el servidor (datos: ('trampa' | 'teclas' | 'verifica', registro, puntos)): lo que viaja entre los dos."""
    modo, registro, puntos = x['datos'][0], x['datos'][1], x['datos'][2]; t = T2[x['lang']]; u = x['u']
    marcador = 'SCORE ' + str(puntos).rjust(5, '0')
    for y, nombre, col in ((64, t['navegador'], CIAN), (452, t['servidor'], VERDEC)):
        d.rectangle([40, y, 455, y + 120], fill=mezcla(col, NEGRO, 0.8), outline=col, width=4)
        texto(im, 248, y + 18, nombre, col, 3, 'm')
    texto(im, 248, 120, marcador if modo != 'trampa' else 'SCORE 99999', BLANCO, 2, 'm')
    d.line([(248, 196), (248, 440)], fill=GRIS, width=4); d.polygon([(236, 428), (260, 428), (248, 446)], fill=GRIS)
    viaje = min(1, max(0, (u - 0.1) / 0.5))
    y = 210 + round(170 * viaje)
    if modo == 'trampa':
        texto(im, 248, y, 'score: 1000000', ROJO, 2, 'm')
        if u > 0.65:
            d.line([(110, y + 6), (386, y + 6)], fill=ROJO, width=5)
    else:
        texto(im, 248, y - 8, t['teclas'], AMAR, 2, 'm'); texto(im, 248, y + 22, registro, AMAR, 2, 'm')
    if modo == 'verifica' and u > 0.45:
        texto(im, 248, 508, 'verifyRun', CIAN, 2, 'm')
    if modo == 'verifica' and u > 0.7:
        texto(im, 248, 540, marcador, BLANCO, 2, 'm')
    if modo == 'teclas' and u > 0.6:
        texto(im, 248, 520, t['tick'], GRISC, 2, 'm')


def panel_log(im, d, x):
    """La pantalla, el log que va creciendo y lo que escribe la consola (el estado trae `x`: {n, cola})."""
    chica(im, x); t = T2[x['lang']]; e = x['e']; info = e.get('x') or {}
    texto(im, 16, FY + 6, f"log.length = {info.get('n', 0)}", BLANCO, 2)
    cola = info.get('cola', '')
    d.rectangle([8, FY + 36, 487, FY + 82], fill=(10, 10, 18), outline=atari(9, 2), width=2)
    texto(im, 476, FY + 48, cola[-18:], AMAR, 3, 'r')
    if e.get('consola'):
        texto(im, 16, FY + 102, f"> {t['consola']}", GRIS, 2)
        partes = e['consola'].replace('{ ', '{').replace(' }', '}').split(', ')
        texto(im, 16, FY + 130, ', '.join(partes[:2]) + ',', VERDEC, 2); texto(im, 16, FY + 158, ', '.join(partes[2:]), VERDEC, 2)


paneles.PANELES.update({'archivos2': archivos2, 'mapa': mapa, 'direccion': direccion, 'semilla': semilla, 'hash': panel_hash,
                        'muros': muros, 'relleno': relleno, 'bicho': bicho, 'vida': vida, 'hambre': hambre, 'eventos': eventos,
                        'servidor': servidor, 'log': panel_log})
paneles.ANIMADOS.update({'archivos2', 'mapa', 'direccion', 'semilla', 'hash', 'muros', 'relleno', 'bicho', 'vida', 'hambre',
                         'servidor', 'log'})
paneles.TITULOS['es'].update({'archivos2': 'LOS ARCHIVOS', 'mapa': 'EL MAPA', 'direccion': 'HACIA DÓNDE ARRANCA', 'semilla': 'MULBERRY32',
                              'hash': 'LA SEMILLA DEL DÍA', 'muros': 'LOS MUROS DEL DÍA', 'relleno': 'ARENA ENTERA', 'bicho': 'EL BICHO',
                              'vida': 'LO QUE VALE EL BICHO', 'hambre': 'EL HAMBRE', 'eventos': 'LOS SONIDOS', 'servidor': 'EL SERVIDOR',
                              'log': 'EL LOG'})
paneles.TITULOS['en'].update({'archivos2': 'THE FILES', 'mapa': 'THE MAP', 'direccion': 'WHERE IT STARTS', 'semilla': 'MULBERRY32',
                              'hash': "THE DAY'S SEED", 'muros': "THE DAY'S WALLS", 'relleno': 'IN ONE PIECE', 'bicho': 'THE BUG',
                              'vida': 'WHAT THE BUG IS WORTH', 'hambre': 'THE HUNGER', 'eventos': 'THE SOUNDS', 'servidor': 'THE SERVER',
                              'log': 'THE LOG'})

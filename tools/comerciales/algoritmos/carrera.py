"""La vista del duelo de «Algoritmos en pixel» (4-dic-2026): dos ordenamientos lado a lado con el MISMO arreglo.

FondoCarrera hereda de renderizador.Fondo el guardado, el sonido de fondo y los números con separador de miles; lo demás es
suyo, porque aquí hay dos de todo. Cada columna lleva arriba el nombre del algoritmo (con su color), su código chiquito (a
16 px caben 30 letras, así que el archivo del episodio parte los renglones largos sin reescribirlos), sus dos contadores
(comparaciones e intercambios) y sus barras, con los colores de siempre: amarillo lo que se compara, rojo lo que se cambia,
verde lo que ya quedó fijo, morado el pivote, cian el puntero i y el tramo en el que trabaja la llamada. Cuando uno acaba
sale «¡LISTO!» sobre sus barras y el otro sigue.

El ritmo es el del duelo: los dos avanzan por TURNOS, una comparación de cada uno por turno. El archivo del episodio (duelo.py
es el modelo) da un paso 'tic' por turno con lo de cada lado ({'antes': […], 'compara': {…}, 'despues': […]} o None si ese
ya acabó: los pasos de siempre de burbuja.py y rapido.py, los que entiende renderizador.py). Dentro del turno, lo de antes
(el tramo nuevo, el pivote, la pasada) va en el primer 28 %, la comparación hasta el 60 % (las dos a la vez: se oyen juntas) y
lo que provoca (el intercambio, el fijo, el pivote a su casilla) en el resto.

Lo pide VISTA = 'carrera' en el archivo del episodio, que trae además LADOS (las dos columnas: nombre, archivo, código
partido, a qué renglones del partido va cada renglón del original, color y marcas), ROTULOS, TABLA, COMPLEJIDAD (una por
lado), RUTAS (las lecciones) y el guion. Sus vistas: 'inicio' (caen las barras de las dos columnas), 'codigo' (`resalta` por
lado), 'pasos', y tres ventanas que tapan todo menos el título: 'cuenta' (la tabla de 10, 1 000 y 1 000 000 con `filas` y
`complejidad`), 'historia' (`ordena`, `idea` y `descarta`) y 'enlace'. En 'inicio' o 'codigo', `regla` dice desde qué
fracción sale «una comparación por turno» (tapa los contadores, que siguen en cero).
"""
import numpy as np
from PIL import Image, ImageDraw

import renderizador as R
from renderizador import PAL, NEGRO, BLANCO, W, H, atari, en, mezcla, suave, texto, mascara, nota, ruido, tono_de

K = 2                                  # el código, a 16 px
LH = 22                                # el alto de un renglón de código
COLS = [(20, 530), (550, 1060)]        # las dos columnas
NOMBRE_Y = 172
PANEL_Y0 = 212
CABECERA = 32
CODIGO_Y = PANEL_Y0 + CABECERA + 10
RENGLONES = 17                         # el panel de los dos, del alto del más largo (el rápido partido: 17)
PANEL_Y1 = CODIGO_Y + RENGLONES * LH + 10
CONT_Y = PANEL_Y1 + 18                 # los rótulos de los contadores; los números, 28 px abajo
TECHO = 744                            # lo más alto que llega una barra
BASE_Y = 1136                          # el piso de las barras; abajo, las flechas (hasta ~1190)
VEN_Y0, VEN_Y1 = 156, 1226             # las ventanas tapan de aquí a aquí (abajo del 1244 va la placa de LeIA)
ANTES, COMPARA = 0.28, 0.6             # dónde empieza la comparación dentro del turno, y dónde lo que provoca
# cuánto del turno se lleva cada paso dentro de su parte
SUB = {'rango': 0.6, 'marca': 0.6, 'pasada': 0.3, 'fija': 0.7, 'cambia': 1.0, 'linea': 0.4, 'fin': 2.2, 'compara': 1.0}
VERDE = PAL['lgreen']

# lo que armar.py suma a los suyos (4-dic-2026: una vista que trae lo suyo)
PESO = {'tic': 1.0}
MINIMO = {'tic': 0.3}


class Lado:
    """Una columna: su configuración, su geometría, sus pasos en el tiempo y su estado."""

    def __init__(self, cfg, i, valores, lang):
        self.cfg, self.i = cfg, i
        self.x0, self.x1 = COLS[i]; self.cx = (self.x0 + self.x1) // 2
        self.valores = list(valores); self.n = len(valores)
        self.lineas = cfg['codigo'].split('\n'); self.mapa = cfg['mapa']
        assert len(self.lineas) <= RENGLONES and max(map(len, self.lineas)) <= 30, cfg['clave']
        self.color = PAL[cfg['color']]
        self.nombre = en(cfg['nombre'], lang)
        self.marcas_cfg = cfg.get('marcas', {})
        self.e0 = self.x0 + 15
        self.slot = (self.x1 - 15 - self.e0) / self.n
        self.ancho = int(self.slot * 0.76 / 4) * 4
        self.unidad = min(40, (BASE_Y - TECHO) // max(valores))
        self.pasos = []

    def bx(self, pos):
        return self.e0 + self.slot * (pos + 0.5)

    def marca(self, nombre):
        cfg = self.marcas_cfg.get(nombre, {})
        return R.VIVO[cfg.get('color', 'marca')], cfg.get('barra', True), cfg.get('texto', nombre)


class FondoCarrera(R.Fondo):
    def __init__(self, alg, lang, escenas, cola=0.0):
        self.alg, self.lang, self.escenas, self.cola = alg, lang, escenas, cola
        self.r = R.ROTULOS[lang]
        self.rot = {k: en(v, lang) if isinstance(v, dict) else v for k, v in alg.ROTULOS.items()}
        self.duracion = escenas[-1]['t0'] + escenas[-1]['dur']
        self.eventos = [e for s in escenas for e in s['eventos']]
        self.lados = [Lado(cfg, i, alg.ARREGLO, lang) for i, cfg in enumerate(alg.LADOS)]
        self.n = len(alg.ARREGLO)   # para renderizador.Fondo.estado()
        self.repartir()
        self.ventanas = {'cuenta': self.cuenta, 'historia': self.historia, 'enlace': self.enlace}
        self.base = self.pintar_base()
        self.capa_codigo, self.alfa_codigo = self.pintar_codigo()
        # cuándo sale cada cosa de las ventanas (se queda en las escenas siguientes)
        self.filas_t, self.complejidad_t, self.momento = {}, None, {}
        for s in escenas:
            for fila, f in s.get('filas', []):
                self.filas_t.setdefault(fila, s['t0'] + f * s['dur'])
            if s.get('complejidad') is not None and self.complejidad_t is None:
                self.complejidad_t = s['t0'] + s['complejidad'] * s['dur']
            for clave in ('regla', 'ordena', 'idea', 'descarta'):
                if clave in s['guion'] and clave not in self.momento:
                    self.momento[clave] = s['t0'] + s['guion'][clave] * s['dur']

    def repartir(self):
        """Los pasos de cada lado, con su segundo: cada turno se parte en antes, la comparación y lo que provoca."""
        for tic in self.eventos:
            t0, d = tic['t0'], tic['dur']
            for lado, par in zip(self.lados, tic['lados']):
                if par is None:
                    continue
                for lista, a, b in ((par['antes'], 0, ANTES), ([par['compara']], ANTES, COMPARA), (par['despues'], COMPARA, 1)):
                    total = sum(SUB[e['tipo']] for e in lista); x = t0 + a * d
                    for e in lista:
                        e['t0'] = x; e['dur'] = (b - a) * d * SUB[e['tipo']] / total; x += e['dur']
                        lado.pasos.append(e)

    # -------------------------------------------------- lo que no cambia
    def pintar_base(self):
        im = Image.new('RGB', (W, H), NEGRO); d = ImageDraw.Draw(im)
        texto(im, W // 2, 84, self.r['serie'][0], PAL['cyan'], 3, 'm')
        texto(im, W // 2, 118, en(self.alg.TITULO, self.lang), PAL['white'], 4, 'm')
        texto(im, W // 2, NOMBRE_Y + 4, self.rot['vs'], PAL['yellow'], 3, 'm')
        for lado in self.lados:
            x0, x1 = lado.x0, lado.x1
            texto(im, lado.cx, NOMBRE_Y, lado.nombre, lado.color, 4, 'm')
            d.rectangle([x0, PANEL_Y0, x1 - 1, PANEL_Y1 - 1], fill=atari(9, 3))
            d.rectangle([x0 + 4, PANEL_Y0 + 4, x1 - 5, PANEL_Y1 - 5], fill=atari(9, 0))
            d.rectangle([x0 + 4, PANEL_Y0 + 4, x1 - 5, PANEL_Y0 + CABECERA - 1], fill=atari(9, 1))
            texto(im, x0 + 16, PANEL_Y0 + 11, lado.cfg['archivo'], lado.color, 2)
            for i, c in enumerate(('red', 'yellow', 'lgreen')):
                cx = x1 - 64 + 18 * i
                d.rectangle([cx, PANEL_Y0 + 12, cx + 11, PANEL_Y0 + 23], fill=PAL[c])
            for clave, cx in self.columnas(lado):
                texto(im, cx, CONT_Y, self.r[clave], PAL['gray'], 2, 'm')
            d.rectangle([x0 + 6, BASE_Y, x1 - 7, BASE_Y + 3], fill=PAL['dgray'])
        return im

    def columnas(self, lado):
        return [('compara', lado.x0 + 128), ('cambia', lado.x0 + 382)]

    def pintar_codigo(self):
        capa = Image.new('RGB', (W, H), NEGRO); alfa = Image.new('L', (W, H), 0)
        for lado in self.lados:
            for n, linea in enumerate(lado.lineas):
                x, y = lado.x0 + 13, CODIGO_Y + n * LH + 3
                for t, c in R.resaltar(linea):
                    if c != 'ws':
                        m = mascara(t, K)
                        capa.paste(R.SINTAXIS[c], (x, y - 3 * K), m); alfa.paste(255, (x, y - 3 * K), m)
                    x += 8 * K * len(t)
        return capa, alfa

    # -------------------------------------------------- el estado
    def estado(self):
        st = super().estado()
        st['fin_t'] = None
        return st

    def aplicar(self, e, st):
        super().aplicar(e, st)
        if e['tipo'] == 'fin':
            st['fin_t'] = e['t0']

    def cuadros(self):
        for lado in self.lados:
            lado.st = self.estado(); lado.st['a'] = list(range(lado.n)); lado.pend = list(lado.pasos); lado.actual = None
        for f in range(int(round(self.duracion * R.FPS))):
            t = f / R.FPS
            for lado in self.lados:
                while lado.pend and lado.pend[0]['t0'] <= t + 1e-6:
                    lado.actual = lado.pend.pop(0)
                    self.aplicar(lado.actual, lado.st)
            yield self.cuadro(t, self.escena_en(t))

    # -------------------------------------------------- un cuadro
    def cuadro(self, t, esc):
        im = self.base.copy(); d = ImageDraw.Draw(im)
        vista = esc['vista']; f = (t - esc['t0']) / esc['dur']
        if vista in self.ventanas:
            entra = min(1, (t - self.primera(vista)['t0']) / 0.22)
            antes = self.escenas[max(0, self.escenas.index(self.primera(vista)) - 1)]
            if entra < 1 and antes['vista'] in self.ventanas and antes['vista'] != vista:
                self.ventanas[antes['vista']](im, d, t, 1)   # de una ventana a otra: la de antes, entera, debajo
            else:
                self.columnas_cuadro(im, d, t, esc, f, apagadas=True)
            self.ventanas[vista](im, d, t, entra)
            return im
        self.columnas_cuadro(im, d, t, esc, f)
        return im

    def columnas_cuadro(self, im, d, t, esc, f, apagadas=False):
        vista = esc['vista']
        # 1. el resaltado del código de cada lado
        for lado in self.lados:
            filas, tipo = [], None
            if vista == 'codigo':
                for ls, desde, tp in esc['guion'].get('resalta', {}).get(lado.cfg['clave'], []):
                    if f >= desde:
                        filas, tipo = [r for n in ls for r in lado.mapa[n]], tp
            elif vista == 'pasos' and lado.actual is not None:
                e = lado.actual
                tipo = e.get('color', e['tipo'])
                filas = [r for n in e.get('lineas', []) for r in lado.mapa[n]]
            for r in filas:
                y = CODIGO_Y + (r - 1) * LH
                d.rectangle([lado.x0 + 4, y, lado.x1 - 5, y + LH - 1], fill=atari(R.TONO[tipo], 1))
                d.rectangle([lado.x0 + 4, y, lado.x0 + 8, y + LH - 1], fill=R.VIVO[tipo])
        im.paste(self.capa_codigo, (0, 0), self.alfa_codigo)
        # 2. los contadores
        for lado in self.lados:
            st = lado.st
            for clave, cx in self.columnas(lado):
                color = R.VIVO[clave]
                if t - st['mas'][clave] < 0.16:
                    color = BLANCO
                texto(im, cx, CONT_Y + 30, str(st['cuenta'][clave]), color, 5, 'm')
        # 3. las barras (al caer salen de abajo de los contadores: no pasan por encima del código)
        arriba = im.crop((0, 0, W, TECHO - 12)) if vista == 'inicio' else None
        for lado in self.lados:
            e = lado.actual if vista == 'pasos' else None
            self.barras(im, d, t, lado, e, cae=esc if vista == 'inicio' else None, apagadas=apagadas)
        if arriba is not None:
            im.paste(arriba, (0, 0))
        # 4. «una comparación por turno», tapando los contadores (que siguen en cero)
        if vista in ('inicio', 'codigo') and 'regla' in self.momento and t >= self.momento['regla']:
            y = CONT_Y - 10
            d.rectangle([150, y, W - 151, y + 84], fill=PAL['dgray'])
            d.rectangle([154, y + 4, W - 155, y + 80], fill=NEGRO)
            texto(im, W // 2, y + 30, self.rot['regla'], PAL['yellow'], 3, 'm')

    def barras(self, im, d, t, lado, e, cae=None, apagadas=False):
        """Las barras de una columna: las de renderizador.Fondo.barras, en chiquito."""
        st = lado.st; a = st['a']; tipo = e['tipo'] if e else None
        xs = [lado.bx(p) for p in range(lado.n)]; alza = [0.0] * lado.n
        jk = (e['j'], e['k']) if e and tipo in ('compara', 'cambia') else ()
        orden = list(range(lado.n))   # las que se mueven, al final: encima de las demás (el pivote cruza cinco casillas)
        if tipo == 'cambia' and e['j'] != e['k']:
            anim = suave((t - e['t0']) / max(0.06, min(0.42, e['dur'] * 0.8)))
            if anim < 1:
                j, k = e['j'], e['k']
                xs[j] = lado.bx(k) + (lado.bx(j) - lado.bx(k)) * anim
                xs[k] = lado.bx(j) + (lado.bx(k) - lado.bx(j)) * anim
                mov = max(j, k)
                alza[mov] = min(20, BASE_Y - lado.valores[a[mov]] * lado.unidad - TECHO) * np.sin(np.pi * anim)
                orden = [p for p in orden if p not in (j, k)] + [min(j, k), mov]
        marcadas = {pos: nombre for nombre, pos in st['marcas'].items() if lado.marca(nombre)[1]}
        rango = st['rango']
        for pos in orden:
            v = lado.valores[a[pos]]
            color = R.BARRA
            if pos in st['fijas']:
                color = VERDE
            if pos in marcadas:
                color = lado.marca(marcadas[pos])[0]
            if pos in jk and pos not in marcadas:
                color = R.VIVO[tipo]
            if pos in st['destellos'] and 0 <= t - st['destellos'][pos] < 0.12:
                color = BLANCO
            if st['fin_t'] is not None and 0 <= t - st['fin_t'] - pos * 0.05 < 0.1:   # el barrido de «listo»
                color = BLANCO
            dy = 0
            if cae is not None:   # caen una por una, las dos columnas a la vez
                dt = t - cae['t0'] - 0.15 - pos * 0.08 - lado.i * 0.03
                if dt < 0:
                    continue
                dy = -int(360 * max(0, 1 - dt / 0.22) ** 2)
            if rango and not (rango[0] <= pos <= rango[1]):
                color = mezcla(color, NEGRO, 0.6)
            if apagadas:
                color = mezcla(color, NEGRO, 0.75)
            self.barra(im, d, lado, xs[pos], v, color, alza[pos] - dy)
        if apagadas or cae is not None:
            return
        if rango:
            x0 = round(lado.bx(rango[0]) - lado.slot / 2) + 3; x1 = round(lado.bx(rango[1]) + lado.slot / 2) - 3
            d.rectangle([x0, BASE_Y, x1, BASE_Y + 5], fill=PAL['cyan'])
        rotulos = {}
        if e and tipo:
            fl = e.get('flechas')
            if fl is None and jk:
                fl = [(jk[0], 'j'), (jk[1], 'j+1')]
            for pos, s in fl or []:
                rotulos.setdefault(pos, []).append((s, R.VIVO[tipo]))
        for nombre, pos in st['marcas'].items():
            color, _, s = lado.marca(nombre)
            rotulos.setdefault(pos, []).append((s, color))
        for pos, lista in rotulos.items():
            texto(im, lado.bx(pos), BASE_Y + 12, '▲', lista[0][1], 2, 'm')
            ancho = sum(16 * len(s) for s, _ in lista) + 8 * (len(lista) - 1)
            x = lado.bx(pos) - ancho / 2
            for s, color in lista:
                texto(im, x, BASE_Y + 36, s, color, 2); x += 16 * len(s) + 8
        if st['fin_t'] is not None and t >= st['fin_t']:
            texto(im, lado.x0 + 26, TECHO + 22, self.rot['listo'], BLANCO if t - st['fin_t'] < 0.15 else VERDE, 5)

    def barra(self, im, d, lado, cx, v, color, alza=0):
        bw = lado.ancho; x0 = round(cx - bw / 2); x1 = x0 + bw
        y1 = round(BASE_Y - alza); y0 = y1 - v * lado.unidad; p = 4
        d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=color)
        d.rectangle([x0, y0, x1 - 1, y0 + 3], fill=mezcla(color, BLANCO, 0.5))
        d.rectangle([x0, y0, x0 + p - 1, y1 - 1], fill=mezcla(color, BLANCO, 0.35))
        d.rectangle([x1 - p, y0 + 4, x1 - 1, y1 - 1], fill=mezcla(color, NEGRO, 0.35))
        texto(im, round(cx), y1 - 4 - 16, str(v), mezcla(color, NEGRO, 0.85), 2, 'm')

    # -------------------------------------------------- las ventanas
    def ventana(self, d, entra):
        x0, y0, x1, y1 = 8, VEN_Y0, W - 9, VEN_Y1   # a todo lo ancho: que no asomen los paneles
        y1 = y0 + round((y1 - y0) * entra)
        if y1 - y0 > 8:
            d.rectangle([x0, y0, x1, y1], fill=PAL['dgray'])
            d.rectangle([x0 + 4, y0 + 4, x1 - 4, y1 - 4], fill=NEGRO)
        return x0, y0, x1, y1

    def cuenta(self, im, d, t, entra):
        """Las comparaciones con 10, 1 000 y 1 000 000 números: un bloque por renglón, burbuja arriba y el rápido abajo."""
        x0, y0, x1, y1 = self.ventana(d, entra)
        if entra < 1:
            return
        b, r = self.lados
        texto(im, W // 2, y0 + 48, self.rot['tabla'], PAL['gray'], 3, 'm')
        ys = [y0 + 112, y0 + 332, y0 + 552]
        for i, (n, cb, cr) in enumerate(self.alg.TABLA['filas']):
            if i not in self.filas_t or t < self.filas_t[i]:
                continue
            yb = ys[i]
            texto(im, W // 2, yb, self.rot['numeros'].format(self.valor(n)), PAL['white'], 3, 'm')
            texto(im, 70, yb + 64, b.nombre, b.color, 3)
            texto(im, x1 - 60, yb + 56, self.valor(cb), PAL['red'], 5, 'r')
            yr = yb + 124
            texto(im, 70, yr + 8, r.nombre, r.color, 3)
            texto(im, x1 - 60, yr, self.valor(cr), VERDE, 5, 'r')
        if self.complejidad_t is not None and t >= self.complejidad_t:
            for lado, c, cx, color in ((b, self.alg.COMPLEJIDAD[0], 290, PAL['red']), (r, self.alg.COMPLEJIDAD[1], 790, VERDE)):
                texto(im, cx, y0 + 830, lado.nombre, lado.color, 3, 'm')
                texto(im, cx, y0 + 872, c, color, 5, 'm')
        texto(im, W // 2, y0 + 990, self.rot['azar'], PAL['gray'], 2, 'm')

    def historia(self, im, d, t, entra):
        """Tony Hoare, 1959, Moscú: las palabras de una frase en ruso que se ordenan antes de ir al diccionario; luego su
        primera idea (la burbuja, tachada por lenta) y la segunda."""
        x0, y0, x1, y1 = self.ventana(d, entra)
        if entra < 1:
            return
        texto(im, W // 2, y0 + 110, self.rot['nombre'], PAL['white'], 6, 'm')
        texto(im, W // 2, y0 + 196, self.rot['cuando'], PAL['cyan'], 4, 'm')
        # la frase: КОШКА ПЬЕТ МОЛОКО → КОШКА МОЛОКО ПЬЕТ (el 2.º y el 3.º se cambian de lugar en 0.4 s)
        palabras = self.rot['frase']; orden = sorted(range(len(palabras)), key=lambda i: 'КМП'.index(palabras[i][0]))
        anchos = [24 * len(p) + 28 for p in palabras]; hueco = 28
        def xs(seq):
            total = sum(anchos[i] for i in seq) + hueco * (len(seq) - 1); x = W // 2 - total / 2; pos = {}
            for i in seq:
                pos[i] = x; x += anchos[i] + hueco
            return pos
        de, a = xs(range(len(palabras))), xs(orden)
        anim = suave((t - self.momento.get('ordena', 1e9)) / 0.4)
        yw = y0 + 320
        for i, p in enumerate(palabras):
            x = de[i] + (a[i] - de[i]) * anim
            mueve = de[i] != a[i] and 0 < anim < 1
            alza = -26 * np.sin(np.pi * anim) if mueve and a[i] > de[i] else 0
            color = PAL['red'] if mueve else (VERDE if anim >= 1 else R.BARRA)
            d.rectangle([round(x), round(yw + alza), round(x + anchos[i]), round(yw + alza + 64)], fill=atari(9, 1), outline=color, width=4)
            texto(im, x + anchos[i] / 2, yw + alza + 20, p, color, 3, 'm')
        for k, renglon in enumerate(self.rot['pie']):
            texto(im, W // 2, y0 + 450 + 44 * k, renglon, PAL['lgray'], 3, 'm')
        if 'idea' in self.momento and t >= self.momento['idea']:
            b = self.lados[0]
            texto(im, W // 2, y0 + 680, self.rot['idea1'], PAL['gray'], 3, 'm')
            texto(im, W // 2, y0 + 732, b.nombre, b.color, 6, 'm')
            if 'descarta' in self.momento and t >= self.momento['descarta']:
                ancho = 48 * len(b.nombre) + 40
                tachado = suave((t - self.momento['descarta']) / 0.25)
                d.rectangle([W // 2 - ancho // 2, y0 + 752, W // 2 - ancho // 2 + round(ancho * tachado), y0 + 759], fill=PAL['red'])
                if tachado >= 1:
                    texto(im, W // 2, y0 + 820, self.rot['idea2'], PAL['red'], 3, 'm')
                    texto(im, W // 2, y0 + 900, self.rot['idea3'], VERDE, 4, 'm')

    def enlace(self, im, d, t, entra):
        x0, y0, x1, y1 = self.ventana(d, entra)
        if entra < 1:
            return
        y0 += 170   # en medio de la ventana
        texto(im, W // 2, y0 + 150, self.rot['leccion'], PAL['lgray'], 3, 'm')
        url = self.r['url']; w = 8 * 5 * len(url)
        d.rectangle([W // 2 - w // 2 - 36, y0 + 208, W // 2 + w // 2 + 35, y0 + 312], fill=PAL['cyan'])
        texto(im, W // 2, y0 + 240, url, NEGRO, 5, 'm')
        for k, (lado, ruta) in enumerate(zip(self.lados, self.alg.RUTAS[self.lang])):
            texto(im, W // 2, y0 + 370 + 52 * k, ruta, lado.color, 3, 'm')
        texto(im, W // 2, y0 + 520, self.r['gratis'], PAL['gray'], 3, 'm')

    # -------------------------------------------------- el sonido
    def sonido_pasos(self, sfx):
        """Lo de las barras de los dos lados: burbuja con onda cuadrada y el rápido con triangular (y 20 ms después), para
        que se distingan aunque comparen a la vez."""
        for s in self.escenas:
            if s['vista'] == 'inicio':
                for lado in self.lados:
                    for pos in range(lado.n):
                        nota(sfx, s['t0'] + 0.15 + pos * 0.08 + lado.i * 0.03 + 0.22, tono_de(lado.valores[pos]), 0.06, 'triangle', 0.25)
        for lado in self.lados:
            a = list(lado.valores); onda = 'square' if lado.i == 0 else 'triangle'
            vol = 0.085 if lado.i == 0 else 0.2; dt = 0.02 * lado.i
            for e in lado.pasos:
                t0, tipo = e['t0'] + dt, e['tipo']
                if tipo == 'compara':
                    nota(sfx, t0, tono_de(a[e['j']]), 0.045, onda, vol)
                    nota(sfx, t0 + 0.055, tono_de(a[e['k']]), 0.045, onda, vol)
                elif tipo == 'cambia':
                    if e['j'] != e['k']:
                        nota(sfx, t0, tono_de(a[e['j']]), 0.09, onda, vol, hasta=tono_de(a[e['k']]))
                        ruido(sfx, t0, 0.035, 0.07, 3000)
                    a[e['j']], a[e['k']] = a[e['k']], a[e['j']]
                elif tipo == 'fija':
                    nota(sfx, t0, 660, 0.05, 'square', 0.1); nota(sfx, t0 + 0.05, 990, 0.07, 'square', 0.1)
                elif tipo == 'marca':
                    nota(sfx, t0, 720, 0.03, 'triangle', 0.18)
                elif tipo == 'rango':
                    ruido(sfx, t0, 0.03, 0.04, 2500); nota(sfx, t0, 300, 0.04, 'triangle', 0.12, hasta=600)
                elif tipo == 'fin':   # el barrido y 'win'
                    for pos in range(lado.n):
                        nota(sfx, t0 + pos * 0.05, tono_de(a[pos]), 0.06, 'square', 0.1)
                    for i, fr in enumerate([523, 659, 784, 1046, 784, 1046]):
                        nota(sfx, t0 + lado.n * 0.05 + 0.08 + i * 0.09, fr, 0.09, 'square', 0.13)

    def sonido_ventanas(self, sfx):
        for _, ts in sorted(self.filas_t.items()):
            nota(sfx, ts, 880, 0.04, 'square', 0.13)
        if self.complejidad_t is not None:   # 'fruta': gana el rápido
            for i, fr in enumerate([880, 1174, 1568]):
                nota(sfx, self.complejidad_t + i * 0.05, fr, 0.07, 'triangle', 0.25)
            nota(sfx, self.complejidad_t + 0.15, 1568, 0.18, 'square', 0.15)
        if 'idea' in self.momento:
            nota(sfx, self.momento['idea'], 880, 0.04, 'square', 0.13)
        if 'ordena' in self.momento:   # las dos palabras que se cambian
            t0 = self.momento['ordena']
            nota(sfx, t0, 523, 0.1, 'square', 0.1, hasta=784); ruido(sfx, t0, 0.04, 0.08, 3000)
            nota(sfx, t0 + 0.42, 660, 0.05, 'square', 0.12); nota(sfx, t0 + 0.47, 990, 0.07, 'square', 0.12)
        if 'descarta' in self.momento:   # 'perder': la burbuja, tachada
            for i, fr in enumerate([440, 392, 330, 262]):
                nota(sfx, self.momento['descarta'] + i * 0.1, fr, 0.12, 'square', 0.11)
        for vista in ('cuenta', 'historia'):
            if any(s['vista'] == vista for s in self.escenas):   # la ventana que se abre: un 'pop'
                t0 = self.primera(vista)['t0']
                ruido(sfx, t0, 0.05, 0.12, 2500); nota(sfx, t0, 500, 0.04, 'triangle', 0.25, hasta=900)
        if any(s['vista'] == 'enlace' for s in self.escenas):   # 'start'
            t0 = self.primera('enlace')['t0']
            for i, fr in enumerate([440, 550, 660, 880]):
                nota(sfx, t0 + 0.1 + i * 0.07, fr, 0.07, 'square', 0.13)


FONDO = FondoCarrera

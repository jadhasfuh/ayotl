"""La vista de la criba de Eratóstenes de «Algoritmos en pixel» (30-nov-2026): una cuadrícula de números que se tachan.

FondoNumeros hereda de renderizador.Fondo el editor con el código, la línea que corre y el enlace; no lleva los contadores de
siempre. Abajo del código va la cuadrícula de 1 a N, de diez en diez (los múltiplos de 2 y de 5 caen en columnas, los de 3 y
7 en diagonales); arriba de ella, a la izquierda, el número que se mira («p = 7»), en medio su cuadrado («7² = 49»: desde
ahí empieza a tachar; en rojo «11² = 121 > 100» cuando ya no hay nada que tachar) y a la derecha cuántos primos van. El 1
va en gris: la criba empieza en el 2. Un primo se pinta de verde; un tachado, del color del primo que lo tachó primero, con
una raya encima; si otro primo lo vuelve a tachar (el código lo hace: `tachado[m] = true` otra vez), sólo destella un marco
de su color.

El archivo del algoritmo (criba.py es el modelo) la pide con VISTA = 'numeros' y trae ROTULOS por idioma, TABLA, COMPLEJIDAD
y LEYENDA (la ventana 'cuenta'), RAIZ (la ventana 'raiz': por qué basta llegar a √N) y la ventana 'leyenda' (Eratóstenes).
Los renglones del guion pueden decir en qué fracción de su escena sale cada cosa de las ventanas: `ejemplos`, `regla`,
`excede` (en 'raiz') y `tierra` (en 'leyenda').

Los pasos (todos pueden llevar `lineas` y `color`, el tipo con el que se pinta su línea de código):
- caso {n, cols, gancho?}: la cuadrícula nueva, de 1 a n, sin tachar nada;
- examina {p}: el for llega a p y mira si está tachado;
- salta {p}: estaba tachado: continue;
- primo {p}: no estaba tachado: es primo (primos.push);
- tacha {p, m}: tachado[m] = true (si ya lo estaba, sólo el destello);
- excede {p}: p² ya pasa de n: el for de adentro no da ni una vuelta;
- pasa {p, primo}: examina, y salta o es primo, en un solo paso (para el barrido rápido del final);
- ola {p, ms}: todos los múltiplos de p, tachados en una ola (el gancho);
- devuelve: return primos: los primos destellan uno tras otro.
"""
import math

import renderizador as R
from renderizador import PAL, NEGRO, BLANCO, W, atari, en, mezcla, nota, ruido, suave, texto
from torres import formula

X0, X1 = 40, 1040
ABAJO = 1222                          # abajo del 1244 va la placa de LeIA
CABEZA = 62                           # el renglón de arriba: p, p² y los primos
NUEVA = atari(9, 1)                   # una casilla sin tachar
UNO = atari(0, 1)
PRIMO = PAL['lgreen']
COLOR_TACHA = {2: atari(2, 5), 3: atari(5, 5), 5: atari(11, 5), 7: atari(7, 5)}


def color_de(p):
    return COLOR_TACHA.get(p, atari(1, 5))


def miles(v, lang):
    return f'{v:,}'.replace(',', ' ' if lang == 'es' else ',')


class FondoNumeros(R.Fondo):
    PARPADEA = None

    def columnas(self):
        return []

    def medidas(self):
        self.n = 0
        self.techo = self.panel_y1 + 16
        self.rot = {k: en(v, self.lang) for k, v in self.alg.ROTULOS.items()}
        self.ventanas['raiz'] = self.raiz
        self.ventanas['leyenda'] = self.leyenda
        # cuándo sale cada cosa de las ventanas (la fracción la dice su renglón del guion)
        self.momento = {}
        for s in self.escenas:
            for clave in ('ejemplos', 'regla', 'excede', 'tierra'):
                if clave in s['guion'] and clave not in self.momento:
                    self.momento[clave] = s['t0'] + s['guion'][clave] * s['dur']

    def pintar_piso(self, im, d):
        pass

    def ventana(self, d, entra):
        """La que tapa la cuadrícula: a todo lo ancho, como la del Juego de la vida."""
        x0, y0, x1, y1 = X0, self.techo - 4, X1, 1226
        y1 = y0 + round((y1 - y0) * entra)
        if y1 - y0 > 8:
            d.rectangle([x0, y0, x1, y1], fill=PAL['dgray'])
            d.rectangle([x0 + 4, y0 + 4, x1 - 4, y1 - 4], fill=NEGRO)
        return x0, y0, x1, y1

    # -------------------------------------------------- el estado
    def estado(self):
        st = super().estado()
        st.update({'N': 0, 'cols': 10, 'celdas': {}, 'ya': [], 'cursor': None, 'm': None, 'p': None, 'excede': None,
                   'primos': [], 't_caso': -9, 'gancho': False, 'fin_t': None})
        return st

    def nuevo_primo(self, st, p, t0):
        st['celdas'][p] = ('primo', p, t0)
        st['primos'].append((p, t0))

    def tachar(self, st, p, m, t0):
        est = st['celdas'].get(m)
        if est and est[0] == 'tachado':
            st['ya'].append((m, p, t0))          # ya lo había tachado otro: sólo el destello
        else:
            assert not est, (m, est)             # un primo nunca se tacha
            st['celdas'][m] = ('tachado', p, t0)

    def aplicar(self, e, st):
        tipo, t0 = e['tipo'], e['t0']
        if tipo == 'caso':
            st.update({'N': e['n'], 'cols': e.get('cols', 10), 'celdas': {}, 'ya': [], 'cursor': None, 'm': None, 'p': None,
                       'excede': None, 'primos': [], 't_caso': t0, 'gancho': bool(e.get('gancho')), 'fin_t': None})
        elif tipo == 'examina':
            st['cursor'] = ('examina', e['p'], t0); st['p'] = None; st['m'] = None; st['excede'] = None
        elif tipo == 'salta':
            st['cursor'] = ('salta', e['p'], t0)
        elif tipo == 'primo':
            self.nuevo_primo(st, e['p'], t0)
            # en el gancho, los primos grandes sólo se encienden: «37² = 1369» no viene al caso (y no cabe junto a PRIMOS)
            grande = st['gancho'] and e['p'] ** 2 > st['N']
            st['cursor'] = ('primo', e['p'], t0); st['p'] = None if grande else e['p']; st['m'] = None
        elif tipo == 'tacha':
            self.tachar(st, e['p'], e['m'], t0)
            st['m'] = (e['m'], e['p'], t0, e['dur'])
        elif tipo == 'ola':   # los múltiplos, uno tras otro en el 90 % del paso
            paso = e['dur'] * 0.9 / len(e['ms'])
            for i, m in enumerate(e['ms']):
                self.tachar(st, e['p'], m, t0 + i * paso)
            st['m'] = None
        elif tipo == 'excede':
            st['excede'] = t0; st['m'] = None
        elif tipo == 'pasa':
            st['cursor'] = ('pasa', e['p'], t0); st['p'] = None; st['m'] = None; st['excede'] = None
            if e['primo']:
                self.nuevo_primo(st, e['p'], t0)
        elif tipo == 'devuelve':
            st['fin_t'] = t0; st['cursor'] = None; st['p'] = None; st['m'] = None; st['excede'] = None

    # -------------------------------------------------- la geometría
    def marco(self, st):
        """El alto y el ancho de una casilla y la esquina de la cuadrícula, centrada abajo del renglón de arriba."""
        filas = math.ceil(st['N'] / st['cols'])
        y0 = self.techo + CABEZA
        ch = min(64, (ABAJO - y0) // filas); cw = (X1 - X0) // st['cols']
        return ch, cw, X0 + ((X1 - X0) - cw * st['cols']) // 2, y0 + ((ABAJO - y0) - ch * filas) // 2

    def caja(self, st, k):
        ch, cw, ox, oy = self.marco(st)
        return ox + ((k - 1) % st['cols']) * cw, oy + ((k - 1) // st['cols']) * ch, cw, ch

    # -------------------------------------------------- un cuadro
    def dibujo(self, im, d, t, e, st, cae=None, apagadas=False):
        if not st['N']:
            return
        ver = (lambda c: mezcla(c, NEGRO, 0.75)) if apagadas else (lambda c: c)
        rapido_fin = st['fin_t'] is not None
        orden_primo = {k: i for i, (k, _) in enumerate(st['primos'])}
        for k in range(1, st['N'] + 1):
            x, y, cw, ch = self.caja(st, k)
            est, p, tc = st['celdas'].get(k, ('nueva', None, -9))
            if tc > t:   # la ola todavía no llega
                est = 'nueva'
            dt = t - tc
            if k == 1:
                fondo, letra, raya = UNO, PAL['gray'], None
            elif est == 'primo':
                fondo, letra, raya = PRIMO, NEGRO, None
                if dt < 0.12 and not st['gancho']:
                    fondo = BLANCO
                if rapido_fin and 0 <= t - st['fin_t'] - orden_primo.get(k, 0) * 0.05 < 0.12:
                    fondo = BLANCO   # return primos: el barrido
            elif est == 'tachado':
                c = color_de(p)
                fondo, letra, raya = mezcla(c, NEGRO, 0.62), mezcla(c, NEGRO, 0.1), c
                if dt < 0.08:
                    fondo = mezcla(c, BLANCO, 0.6)
            else:
                fondo, letra, raya = NUEVA, PAL['lgray'], None
            self.casilla(im, d, x, y, cw, ch, k, ver(fondo), ver(letra), ver(raya) if raya else None)
        if not apagadas:
            # el que ya estaba tachado y se vuelve a tachar: un marco del color del primo, un momento
            for m, p, ty in st['ya']:
                if 0 <= t - ty < 0.18:
                    x, y, cw, ch = self.caja(st, m)
                    self.marco_de(d, x, y, cw, ch, color_de(p), 4)
            # el múltiplo que se tacha ahora
            if st['m'] is not None:
                m, p, tm, dur = st['m']
                if t - tm < max(0.06, dur):
                    x, y, cw, ch = self.caja(st, m)
                    self.marco_de(d, x, y, cw, ch, BLANCO, 5)
            # el número que mira el for de afuera
            if st['cursor'] is not None:
                tipo, p, tc = st['cursor']
                x, y, cw, ch = self.caja(st, p)
                color = {'examina': PAL['yellow'], 'salta': PAL['red'], 'primo': PAL['yellow'], 'pasa': PAL['yellow']}[tipo]
                if tipo == 'salta' and int((t - tc) * 10) % 2:
                    color = PAL['orange']
                self.marco_de(d, x, y, cw, ch, color, 6)
        self.cabeza(im, t, st, ver)

    def casilla(self, im, d, x, y, cw, ch, k, fondo, letra, raya):
        """Una casilla con su número; la tachada lleva una raya encima, del color de su primo."""
        x0, y0, x1, y1 = x + 3, y + 3, x + cw - 4, y + ch - 4
        d.rectangle([x0, y0, x1, y1], fill=fondo)
        d.rectangle([x0, y0, x1, y0 + 2], fill=mezcla(fondo, BLANCO, 0.3))
        d.rectangle([x0, y1 - 2, x1, y1], fill=mezcla(fondo, NEGRO, 0.35))
        s = str(k); kk = 4 if len(s) < 3 else 3
        cy = (y0 + y1) // 2
        texto(im, (x0 + x1) // 2 + 1, cy - 4 * kk + 1, s, letra, kk, 'm')
        if raya is not None:
            w = 8 * kk * len(s) + 20
            d.rectangle([(x0 + x1) // 2 - w // 2, cy - 3, (x0 + x1) // 2 + w // 2, cy + 2], fill=raya)

    def marco_de(self, d, x, y, cw, ch, color, g):
        x0, y0, x1, y1 = x, y, x + cw - 1, y + ch - 1
        for a, b, c_, e_ in ((x0, y0, x1, y0 + g - 1), (x0, y1 - g + 1, x1, y1), (x0, y0, x0 + g - 1, y1), (x1 - g + 1, y0, x1, y1)):
            d.rectangle([a, b, c_, e_], fill=color)

    def cabeza(self, im, t, st, ver):
        """Arriba de la cuadrícula: el número que se mira, su cuadrado (o que ya pasa de N) y cuántos primos van."""
        y = self.techo + 14
        if st['cursor'] is not None:
            texto(im, X0 + 4, y, f"p = {st['cursor'][1]}", ver(PAL['cyan']), 4)
        if st['excede'] is not None:
            p = st['cursor'][1]
            c = PAL['red'] if int((t - st['excede']) * 4) % 2 == 0 else mezcla(PAL['red'], BLANCO, 0.4)
            # entre «p = 11» y «PRIMOS 5»: centrado en 505 cabe sin tocar ninguno de los dos
            formula(im, 505, y, [(str(p), False), ('2', True), (f" = {p * p} > {st['N']}", False)], ver(c), 4)
        elif st['p'] is not None:
            p = st['p']
            formula(im, W // 2 + 10, y, [(str(p), False), ('2', True), (f' = {p * p}', False)], ver(PAL['yellow']), 4)
        van = sum(1 for _, tp in st['primos'] if tp <= t)
        recien = any(0 <= t - tp < 0.12 for _, tp in st['primos'])
        texto(im, X1 - 4, y, f"{self.rot['primos']} {van}", ver(BLANCO if recien else PRIMO), 4, 'r')

    # -------------------------------------------------- las ventanas
    def cuenta(self, im, d, t, entra):
        """La tabla N · primos · tachadas, y la O grande abajo."""
        x0, y0, x1, y1 = self.ventana(d, entra)
        if entra < 1:
            return
        tabla = self.alg.TABLA
        der = tabla['derechas']; colores = [PAL[c] for c in tabla['colores']]
        for col, x in zip(tabla['columnas'], der):
            texto(im, x, y0 + 56, en(col, self.lang), PAL['gray'], 3, 'r')
        for i, fila in enumerate(tabla['filas']):
            if i in self.filas_t and t >= self.filas_t[i]:
                for v, x, c in zip(fila, der, colores):
                    texto(im, x, y0 + 116 + i * 72, miles(v, self.lang), BLANCO if t - self.filas_t[i] < 0.1 else c, 4, 'r')
        if self.complejidad_t is not None and t >= self.complejidad_t:
            c = BLANCO if t - self.complejidad_t < 0.12 else PAL['lgreen']
            texto(im, W // 2, y0 + 428, self.alg.COMPLEJIDAD, c, 6, 'm')
            texto(im, W // 2, y0 + 520, en(self.alg.LEYENDA, self.lang), PAL['yellow'], 3, 'm')

    def raiz(self, im, d, t, entra):
        """Por qué basta llegar a √N: los compuestos que tachó el 7, cada uno con un factor que no pasa de la raíz."""
        x0, y0, x1, y1 = self.ventana(d, entra)
        if entra < 1:
            return
        r = self.alg.RAIZ
        n = r['n']; raiz = math.isqrt(n)
        self.raiz_de(im, d, W // 2, y0 + 44, str(n), f' = {raiz}', PAL['yellow'], 8)
        t_e = self.momento.get('ejemplos')
        for i, (c, a, b) in enumerate(r['ejemplos']):
            ti = None if t_e is None else t_e + i * 0.35
            if ti is None or t < ti:
                continue
            partes = [(f'{c} = ', BLANCO), (str(a), PRIMO), (' × ', PAL['lgray']), (str(b), PAL['gray'] if b > raiz else PRIMO)]
            ancho = sum(40 * len(s) for s, _ in partes); x = W // 2 - ancho // 2
            for s, col in partes:
                texto(im, x, y0 + 170 + i * 76, s, BLANCO if t - ti < 0.1 else col, 5); x += 40 * len(s)
        if 'regla' in self.momento and t >= self.momento['regla']:
            c = BLANCO if t - self.momento['regla'] < 0.12 else PAL['cyan']
            texto(im, W // 2, y0 + 420, en(r['regla'], self.lang), c, 3, 'm')
        if 'excede' in self.momento and t >= self.momento['excede']:
            c = BLANCO if t - self.momento['excede'] < 0.12 else PAL['red']
            texto(im, W // 2, y0 + 490, r['excede'], c, 4, 'm')

    def raiz_de(self, im, d, cx, y, dentro, resto, color, k):
        """√dentro + resto, centrado en cx, con el radical dibujado a mano (el √ de la fuente parece una J): la colita, la
        bajada, la subida y la raya encima de `dentro`."""
        g = max(2, k)                        # el grueso del trazo
        alto = 8 * k + 3 * g                 # de la raya de arriba al pie
        ancho_r = round(alto * 0.62)
        ancho = ancho_r + 8 * k * (len(dentro) + len(resto)) + k
        x = cx - ancho // 2
        arriba = y - 2 * g - k; pie = y + 8 * k + g
        def trazo(xa, ya, xb, yb):
            pasos = max(abs(xb - xa), abs(yb - ya)) // max(1, g // 2) + 1
            for i in range(pasos + 1):
                px = round(xa + (xb - xa) * i / pasos); py = round(ya + (yb - ya) * i / pasos)
                d.rectangle([px, py, px + g - 1, py + g - 1], fill=color)
        trazo(x, y + 4 * k, x + round(ancho_r * 0.25), y + 3 * k)                  # la colita
        trazo(x + round(ancho_r * 0.25), y + 3 * k, x + round(ancho_r * 0.5), pie)   # la bajada
        trazo(x + round(ancho_r * 0.5), pie, x + ancho_r - g, arriba)                # la subida
        xd = x + ancho_r + k // 2
        d.rectangle([x + ancho_r - g, arriba, xd + 8 * k * len(dentro) + k, arriba + g - 1], fill=color)   # la raya
        texto(im, xd, y, dentro, color, k)
        texto(im, xd + 8 * k * len(dentro) + k, y, resto, color, k)

    def leyenda(self, im, d, t, entra):
        """Eratóstenes de Cirene, y la Tierra que midió: un globo de pixel con su circunferencia que se va trazando."""
        x0, y0, x1, y1 = self.ventana(d, entra)
        if entra < 1:
            return
        texto(im, W // 2, y0 + 44, self.rot['nombre'], PAL['yellow'], 4, 'm')
        texto(im, W // 2, y0 + 100, self.rot['siglo'], PAL['lgray'], 3, 'm')
        cx, cy, rad, b = W // 2, y0 + 318, 130, 10
        for i in range(-rad // b, rad // b + 1):
            for j in range(-rad // b, rad // b + 1):
                px, py = i * b, j * b
                if px * px + py * py > rad * rad:
                    continue
                tierra = math.sin(i * 0.55 + 1.3) + math.cos(j * 0.7 - i * 0.25) > 0.75
                c = atari(13, 4) if tierra else atari(9, 4)
                if px + py < -rad * 0.6:
                    c = mezcla(c, BLANCO, 0.25)   # la luz, arriba a la izquierda
                d.rectangle([cx + px - b // 2, cy + py - b // 2, cx + px + b // 2 - 1, cy + py + b // 2 - 1], fill=c)
        t_t = self.momento.get('tierra')
        if t_t is not None and t >= t_t:
            # la circunferencia, punto por punto, en un segundo y medio
            a = suave((t - t_t) / 1.5)
            pasos = 72
            for k in range(int(pasos * a) + 1):
                ang = -math.pi / 2 + 2 * math.pi * k / pasos
                px, py = cx + (rad + 22) * math.cos(ang), cy + (rad + 22) * math.sin(ang)
                d.rectangle([round(px) - 4, round(py) - 4, round(px) + 3, round(py) + 3], fill=PAL['yellow'])
            c = BLANCO if t - t_t < 0.12 else PAL['cyan']
            texto(im, W // 2, y0 + 530, self.rot['tierra'], c, 3, 'm')

    # -------------------------------------------------- el sonido
    def sonido_pasos(self, sfx):
        """El primo, 'eat' de DC; cada tachada, un golpe que baja con su primo (la que ya estaba, apenas un tic); el que se
        salta, un 'bup'; el 11² que se pasa, 'perder'; el barrido, un tic por número; y al devolver, 'win'."""
        tono = {2: 880, 3: 740, 5: 620, 7: 520}
        for e in self.eventos:
            t0, tipo = e['t0'], e['tipo']
            if tipo == 'caso':
                ruido(sfx, t0, 0.05, 0.10, 2500); nota(sfx, t0, 500, 0.04, 'triangle', 0.25, hasta=900)
            elif tipo == 'examina':
                nota(sfx, t0, 720, 0.03, 'triangle', 0.2)
            elif tipo == 'salta':
                nota(sfx, t0, 220, 0.08, 'square', 0.08, hasta=160)
            elif tipo == 'primo':
                nota(sfx, t0, 660, 0.06, 'square', 0.13); nota(sfx, t0 + 0.06, 990, 0.08, 'square', 0.13)
            elif tipo == 'tacha':
                f = tono.get(e['p'], 440)
                if e.get('ya'):
                    nota(sfx, t0, f * 1.5, 0.02, 'triangle', 0.08)
                else:
                    ruido(sfx, t0, 0.03, 0.07, 3000); nota(sfx, t0, f, 0.04, 'square', 0.08, hasta=f * 0.7)
            elif tipo == 'ola':
                paso = e['dur'] * 0.9 / len(e['ms'])
                for i in range(len(e['ms'])):
                    nota(sfx, t0 + i * paso, tono.get(e['p'], 440), 0.025, 'square', 0.06)
            elif tipo == 'excede':
                for i, fr in enumerate([440, 392, 330, 262]):
                    nota(sfx, t0 + 0.1 + i * 0.1, fr, 0.12, 'square', 0.11)
            elif tipo == 'pasa':
                if e['primo']:
                    nota(sfx, t0, 990, 0.04, 'square', 0.1)
                else:
                    nota(sfx, t0, 1320, 0.012, 'triangle', 0.07)
            elif tipo == 'devuelve':
                for i, fr in enumerate([523, 659, 784, 1046, 784, 1046]):
                    nota(sfx, t0 + 0.1 + i * 0.09, fr, 0.09, 'square', 0.14)

    def sonido_ventanas(self, sfx):
        """La ventana que se abre, cada fila de la tabla, la O grande, los ejemplos de la raíz y el enlace."""
        for vista in ('cuenta', 'raiz', 'leyenda'):
            if any(s['vista'] == vista for s in self.escenas):
                t0 = self.primera(vista)['t0']
                ruido(sfx, t0, 0.05, 0.12, 2500); nota(sfx, t0, 500, 0.04, 'triangle', 0.25, hasta=900)
        for i, ts in sorted(self.filas_t.items()):
            nota(sfx, ts, 660 * 2 ** (i / 4), 0.05, 'square', 0.12)
        if self.complejidad_t is not None:   # 'fruta': casi lineal es buena noticia
            for i, fr in enumerate([880, 1174, 1568]):
                nota(sfx, self.complejidad_t + i * 0.05, fr, 0.07, 'triangle', 0.25)
        if 'ejemplos' in self.momento:
            for i in range(len(self.alg.RAIZ['ejemplos'])):
                nota(sfx, self.momento['ejemplos'] + i * 0.35, 880, 0.04, 'square', 0.12)
        for clave, fr in (('regla', 1174), ('tierra', 784)):
            if clave in self.momento:
                nota(sfx, self.momento[clave], fr, 0.06, 'triangle', 0.25)
        if 'excede' in self.momento:
            nota(sfx, self.momento['excede'], 300, 0.16, 'square', 0.1, hasta=150)
        if any(s['vista'] == 'enlace' for s in self.escenas):   # 'start'
            t0 = self.primera('enlace')['t0']
            for i, fr in enumerate([440, 550, 660, 880]):
                nota(sfx, t0 + 0.1 + i * 0.07, fr, 0.07, 'square', 0.13)

"""La vista de las tablas hash de «Algoritmos en pixel» (4-dic-2026; la estrenó la tabla hash con encadenamiento): las cubetas
una debajo de otra, cada una con su listita de pares [clave, valor], y arriba la función hash que mezcla las letras.

FondoCubetas hereda de arbol.FondoArbol el editor en piezas (PIEZAS en el archivo del algoritmo), la ventana a todo lo ancho y el
enlace. La pieza que se ve la dice el paso que corre (`pieza`), como en un depurador: poner llama a hash y el editor salta a
hash; o la escena, si su renglón del guion trae `codigo` (las ventanas, y el gancho).

Abajo del código, un renglón con la llamada (`poner("mango", 25)`, a la izquierda) y lo que vale `h` o lo que devuelve (a la
derecha). Debajo, las letras de la clave en cajitas, con su código (charCodeAt) abajo: la que se mezcla, en amarillo. Luego la
cuenta de ese momento (`(1 * 31 + 97) % 4 = 0`, `"mango" === "guayaba"`, `cubeta.push(…)`). Y abajo de todo, las cubetas: su
número a la izquierda y su lista de pares a la derecha (`[]` si está vacía). La cubeta que se usa, en amarillo; el par que se
compara, en amarillo; el que coincide, en verde; el que entra, vuela desde la llamada hasta el final de su lista.

El archivo del algoritmo (hash.py es el modelo) la pide con VISTA = 'cubetas' y trae PIEZAS, ROTULOS, CUENTA_HASH (la ventana
'cuenta': la cubeta más llena con una función buena y con una mala) y las ventanas 'historia' y 'usos'. Los renglones del guion
pueden decir en qué fracción de su escena sale algo de la ventana 'cuenta': `buena`, `o1`, `mala` y `on`.

armar.py toma de aquí FONDO, PESO y MINIMO (los tipos de paso de esta vista).

Los pasos (todos llevan `lineas` y `color`; los del programa, `pieza`; `juntas`: las líneas se encienden a la vez):
- tabla {tam, chico?}: una tabla vacía de `tam` cubetas, que aparecen una por una (`chico`: renglones bajos, para ocho);
- llueve {pares: [[clave, cubeta], …]}: esas claves caen de prisa, cada una al final de su cubeta (el gancho);
- llamada {f, clave, valor?}: empieza poner(clave, valor) u obtener(clave);
- hcero {clave}: let h = 0 (salen las letras); letra {i, letra, codigo, antes, h, tam}: h = (antes * 31 + codigo) % tam;
- hfin {h}: return h;
- cubeta {i}: const cubeta = this.cubetas[i];
- coteja {i, j, clave, otra, igual}: find compara el par j con la clave (p[0] === clave);
- vacia {i}: find no encontró nada (undefined);
- agrega {i, clave, valor}: cubeta.push([clave, valor]); actualiza {i, j, antes, valor}: par[1] = valor;
- responde {v, i?, j?}: return par ? par[1] : undefined (v None: undefined).
"""
import renderizador as R
from renderizador import PAL, NEGRO, BLANCO, W, atari, en, mezcla, nota, ruido, suave, texto, tono_de
import arbol

X0, X1 = arbol.X0, arbol.X1
ABAJO = arbol.ABAJO                # abajo del 1244 va la placa de LeIA
LETRA_W, LETRA_H = 84, 60
PAR = atari(10, 6)                 # un par cualquiera (el azul de los nodos)
VALOR = atari(10, 4)               # la parte del valor, un tono más oscuro
INDICE = atari(0, 3)
LINEA = atari(0, 4)

# cuánto pesa cada paso al repartir el tiempo de su escena, y lo menos que dura (armar.py los suma a los suyos)
PESO = {'tabla': 1.2, 'llueve': 3.0, 'llamada': 0.8, 'hcero': 0.5, 'letra': 0.8, 'hfin': 0.9, 'cubeta': 0.9, 'coteja': 1.0,
        'vacia': 0.6, 'agrega': 1.2, 'actualiza': 1.4, 'responde': 1.4}
MINIMO = {'tabla': 0.4, 'llueve': 1.2, 'llamada': 0.15, 'hcero': 0.05, 'letra': 0.05, 'hfin': 0.12, 'cubeta': 0.15,
          'coteja': 0.15, 'vacia': 0.1, 'agrega': 0.3, 'actualiza': 0.4, 'responde': 0.4}


def miles(v, lang):
    return f'{v:,}'.replace(',', ' ' if lang == 'es' else ',')


class FondoCubetas(arbol.FondoArbol):

    # -------------------------------------------------- las medidas
    def medidas(self):
        self.n = 0
        self.techo = self.panel_y1 + 16
        self.y_cab = self.techo + 12           # la llamada y lo que vale h
        self.y_letras = self.y_cab + 60        # las cajitas de las letras
        self.y_codigos = self.y_letras + LETRA_H + 12
        self.y_formula = self.y_codigos + 44   # la cuenta de cada momento
        self.y_cubetas = self.y_formula + 54
        if ABAJO - self.y_cubetas < 380:
            raise SystemExit(f'a las cubetas les quedan {ABAJO - self.y_cubetas} px: el código es muy largo')
        self.rot = {k: en(v, self.lang) for k, v in self.alg.ROTULOS.items()}
        self.ventanas['historia'] = self.historia
        self.ventanas['usos'] = self.usos
        self.momento = {}
        for s in self.escenas:
            for clave in ('buena', 'o1', 'mala', 'on'):
                if clave in s['guion'] and clave not in self.momento:
                    self.momento[clave] = s['t0'] + s['guion'][clave] * s['dur']

    # -------------------------------------------------- un cuadro: el editor con la pieza que corre
    def cuadro(self, t, esc, e, st):
        pieza = esc['guion'].get('codigo') or st['pieza']
        self.capa_codigo, self.alfa_codigo = self.capas[pieza]
        im = self.base.copy(); d = R.ImageDraw.Draw(im)
        vista = esc['vista']
        lineas, tipo = [], None
        if e is not None and vista == 'pasos':
            tipo, ls = e.get('color', e['tipo']), e.get('lineas', [])
            if len(ls) > 1 and e['dur'] >= 0.6 and not e.get('juntas'):   # despacio: una línea tras otra
                i = min(len(ls) - 1, int((t - e['t0']) / (e['dur'] * 0.8 / len(ls))))
                lineas = [ls[i]]
            else:
                lineas = ls
        for n in lineas:
            y = self.codigo_y + (n - 1) * R.LINEA_H
            d.rectangle([R.PANEL_X0 + 4, y, R.PANEL_X1 - 5, y + R.LINEA_H - 1], fill=atari(R.TONO[tipo], 1))
            d.rectangle([R.PANEL_X0 + 4, y, R.PANEL_X0 + 9, y + R.LINEA_H - 1], fill=R.VIVO[tipo])
            texto(im, 62, y + 6, '▶', BLANCO, 3)
        im.paste(self.capa_codigo, (0, 0), self.alfa_codigo)
        if vista in self.ventanas:
            self.dibujo(im, d, t, None, st, apagadas=True)
            entra = min(1, (t - self.primera(vista)['t0']) / 0.22)
            self.ventanas[vista](im, d, t, entra)
        else:
            self.dibujo(im, d, t, e if vista == 'pasos' else None, st)
        return im

    # -------------------------------------------------- el estado
    def estado(self):
        st = R.Fondo.estado(self)
        st.update({'pieza': next(iter(self.alg.PIEZAS)), 'tam': 0, 'chico': False, 'cubetas': [], 'nacen': {},
                   'llamada': None, 'res': None, 'letras': None, 'formula': None, 'activa': None, 'par': None,
                   'cambio': None, 'lluvia': None})
        return st

    def aplicar(self, e, st):
        tipo, t0 = e['tipo'], e['t0']
        if e.get('pieza'):
            st['pieza'] = e['pieza']
        A = lambda s, c: (s, PAL[c], t0)   # un texto que destella al cambiar
        if tipo == 'tabla':
            paso = e['dur'] * 0.8 / e['tam']
            st.update({'tam': e['tam'], 'chico': bool(e.get('chico')), 'cubetas': [[] for _ in range(e['tam'])],
                       'nacen': {i: t0 + i * paso for i in range(e['tam'])}, 'llamada': None, 'res': None,
                       'letras': None, 'formula': None, 'activa': None, 'par': None, 'cambio': None, 'lluvia': None})
            st['formula'] = A(f"new TablaHash({e['tam']})", 'cyan')
        elif tipo == 'llueve':
            paso = e['dur'] * 0.9 / len(e['pares'])
            for n, (clave, i) in enumerate(e['pares']):
                st['cubetas'][i].append({'k': clave, 'v': None, 't': t0 + n * paso, 'como': 'cae'})
            st['lluvia'] = [t0 + n * paso for n in range(len(e['pares']))]
        elif tipo == 'llamada':
            s = f'{e["f"]}("{e["clave"]}", {e["valor"]})' if e['f'] == 'poner' else f'{e["f"]}("{e["clave"]}")'
            st.update({'llamada': A(s, 'cyan'), 'res': None, 'letras': None, 'formula': None, 'activa': None, 'par': None,
                       'cambio': None, 'lluvia': None})
        elif tipo == 'hcero':
            st['letras'] = {'clave': e['clave'], 'i': -1, 't': t0}
            st['res'] = A('h = 0', 'lgray'); st['formula'] = None
        elif tipo == 'letra':
            st['letras'] = dict(st['letras'], i=e['i'], t=t0)
            st['formula'] = A(f"({e['antes']} * 31 + {e['codigo']}) % {e['tam']} = {e['h']}", 'yellow')
            st['res'] = A(f"h = {e['h']}", 'cyan')
        elif tipo == 'hfin':
            st['letras'] = dict(st['letras'], i=len(st['letras']['clave']), t=t0)
            st['formula'] = A(f"return {e['h']}", 'lgreen'); st['res'] = A(f"h = {e['h']}", 'lgreen')
        elif tipo == 'cubeta':
            st['activa'] = (e['i'], t0); st['par'] = None
            st['formula'] = A(f"this.cubetas[{e['i']}]", 'cyan')
        elif tipo == 'coteja':
            st['par'] = (e['i'], e['j'], PAL['lgreen'] if e['igual'] else PAL['yellow'], t0)
            st['formula'] = A(f'"{e["otra"]}" === "{e["clave"]}"', 'lgreen' if e['igual'] else 'yellow')
        elif tipo == 'vacia':
            st['par'] = None; st['formula'] = A('par = undefined', 'gray')
        elif tipo == 'agrega':
            st['cubetas'][e['i']].append({'k': e['clave'], 'v': e['valor'], 't': t0, 'como': 'vuela',
                                          'vuelo': max(0.12, min(0.4, e['dur'] * 0.6))})
            st['par'] = (e['i'], len(st['cubetas'][e['i']]) - 1, PAL['lgreen'], t0 + 0.4)
            st['formula'] = A(f'cubeta.push(["{e["clave"]}", {e["valor"]}])', 'lgreen')
        elif tipo == 'actualiza':
            st['cubetas'][e['i']][e['j']]['v'] = e['valor']
            st['cambio'] = (e['i'], e['j'], e['antes'], t0)
            st['formula'] = A(f"par[1] = {e['valor']}", 'red')
        elif tipo == 'responde':
            if e['v'] is None:
                st['res'] = A('undefined', 'red')
            else:
                st['res'] = A(f"return {e['v']}", 'lgreen')

    # -------------------------------------------------- la geometría de las cubetas
    def renglon(self, st):
        """(alto de cada cubeta, alto de sus cajas, tamaño de letra)."""
        alto = (ABAJO - self.y_cubetas) / st['tam']
        return (alto, 72, 4) if not st['chico'] else (alto, 42, 3)

    def par_ancho(self, st, p):
        _, _, k = self.renglon(st)
        w = 8 * k * len(p['k']) + 6 * k
        return w, (8 * k * len(str(p['v'])) + 6 * k if p['v'] is not None else 0)

    def par_xy(self, st, i, j):
        """La esquina de arriba a la izquierda del par j de la cubeta i."""
        alto, h, k = self.renglon(st)
        x = X0 + 130
        for p in st['cubetas'][i][:j]:
            a, b = self.par_ancho(st, p)
            x += a + b + (30 if not st['chico'] else 16)
        return x, self.y_cubetas + i * alto + (alto - h) / 2

    # -------------------------------------------------- un cuadro
    def dibujo(self, im, d, t, e, st, cae=None, apagadas=False):
        ver = (lambda c: mezcla(c, NEGRO, 0.75)) if apagadas else (lambda c: c)
        flash = lambda c, tc: BLANCO if t - tc < 0.1 else c
        # 1. la llamada y lo que vale h (o lo que devuelve)
        if st['llamada']:
            s, c, tc = st['llamada']
            k = 4 if 32 * len(s) + 32 * len(st['res'][0] if st['res'] else '') < X1 - X0 - 60 else 3
            texto(im, X0 + 4, self.y_cab, s, ver(flash(c, tc)), k)
        if st['res']:
            s, c, tc = st['res']
            texto(im, X1 - 4, self.y_cab, s, ver(flash(c, tc)), 4, 'r')
        if st['lluvia']:   # el gancho: cuántas claves van cayendo
            ya = [tl for tl in st['lluvia'] if tl <= t]
            if ya:
                texto(im, X1 - 4, self.y_cab, f"{len(ya)} {self.rot['claves']}", ver(flash(PAL['lgray'], ya[-1])), 4, 'r')
        # 2. las letras de la clave, con su código abajo
        L = st['letras']
        if L:
            n = len(L['clave']); total = n * (LETRA_W + 12) - 12; x = W / 2 - total / 2
            for i, letra in enumerate(L['clave']):
                if i < L['i']:
                    fondo = PAR
                elif i == L['i']:
                    fondo = BLANCO if t - L['t'] < 0.08 else PAL['yellow']
                else:
                    fondo = atari(0, 3)
                self.bloque(im, d, x, self.y_letras, LETRA_W, LETRA_H, ver(fondo), letra, 4)
                cc = PAL['yellow'] if i == L['i'] else (PAL['lgray'] if i < L['i'] else PAL['gray'])
                texto(im, x + LETRA_W / 2, self.y_codigos, str(ord(letra)), ver(cc), 3, 'm')
                x += LETRA_W + 12
        # 3. la cuenta de este momento
        if st['formula']:
            s, c, tc = st['formula']
            texto(im, W // 2, self.y_formula, s, ver(flash(c, tc)), 3, 'm')
        # 4. las cubetas
        if not st['tam']:
            return
        alto, h, k = self.renglon(st)
        vuelan = []
        for i in range(st['tam']):
            nace = st['nacen'].get(i, -1)
            if t < nace:
                continue
            y = self.y_cubetas + i * alto + (alto - h) / 2
            activa = st['activa'] is not None and st['activa'][0] == i
            if activa:   # la franja de la cubeta que se usa
                d.rectangle([X0, round(y - 6), X1, round(y + h + 5)], fill=ver(mezcla(atari(1, 1), NEGRO, 0.35)))
            fondo = PAL['yellow'] if activa else INDICE
            if activa and t - st['activa'][1] < 0.1:
                fondo = BLANCO
            if t - nace < 0.1:
                fondo = BLANCO
            self.bloque(im, d, X0 + 10, y, 80, h, ver(fondo), str(i), k)
            lista = [p for p in st['cubetas'][i] if p['t'] <= t]
            if not lista:
                texto(im, X0 + 130, y + h / 2 - 4 * 3 + 1, '[]', ver(PAL['gray']), 3)
                continue
            x_ant = X0 + 90
            for j, p in enumerate(st['cubetas'][i]):
                if p['t'] > t:
                    break
                x, yp = self.par_xy(st, i, j)
                a, b = self.par_ancho(st, p)
                self.liga(d, x_ant, x, yp + h / 2, ver(LINEA))
                x_ant = x + a + b
                dt = t - p['t']
                if p['como'] == 'vuela' and dt < p['vuelo']:
                    vuelan.append((p, i, j, dt / p['vuelo'])); continue
                dy = -round((22 if st['chico'] else 40) * (1 - suave(dt / 0.18))) if p['como'] == 'cae' and dt < 0.18 else 0
                fk, fv = PAR, VALOR
                if dt < 0.1:
                    fk = fv = BLANCO
                if st['par'] and st['par'][:2] == (i, j) and t >= st['par'][3]:
                    fk = fv = st['par'][2]
                    if t - st['par'][3] < 0.08:
                        fk = fv = BLANCO
                v = p['v']
                if st['cambio'] and st['cambio'][:2] == (i, j):
                    tc = st['cambio'][3]
                    if t - tc < 0.5:
                        fv = BLANCO if t - tc < 0.08 else PAL['red']
                        # el valor de antes sube y se borra
                        ka = suave((t - tc) / 0.5)
                        texto(im, x + a + b / 2, yp - 14 - 30 * ka, str(st['cambio'][2]),
                              ver(mezcla(PAL['red'], NEGRO, ka)), 3, 'm')
                    elif t - tc < 1.2:
                        fv = PAL['lgreen']
                self.par(im, d, x, yp + dy, a, b, h, k, p['k'], v, ver(fk), ver(fv))
        # 5. lo que vuela, encima: de la llamada al final de su cubeta
        for p, i, j, f in vuelan:
            x, yp = self.par_xy(st, i, j); a, b = self.par_ancho(st, p)
            ka = suave(f); x0, y0 = W / 2 - (a + b) / 2, self.y_cab + 40
            self.par(im, d, x0 + (x - x0) * ka, y0 + (yp - y0) * ka, a, b, h, k, p['k'], p['v'], ver(PAL['lgreen']),
                     ver(PAL['lgreen']))

    def liga(self, d, xa, xb, y, color):
        if xb - xa > 8:
            d.rectangle([round(xa + 2), round(y) - 2, round(xb - 3), round(y) + 1], fill=color)

    def bloque(self, im, d, x0, y0, w, h, fondo, s, k):
        """Un bloque con bisel de pixel art y su texto en medio (el de los nodos de arbol.py, desde la esquina)."""
        x0, y0 = round(x0), round(y0); x1, y1 = x0 + round(w) - 1, y0 + round(h) - 1
        d.rectangle([x0, y0, x1, y1], fill=fondo)
        b = max(2, round(h) // 16)
        d.rectangle([x0, y0, x1, y0 + b], fill=mezcla(fondo, BLANCO, 0.4))
        d.rectangle([x0, y0, x0 + b, y1], fill=mezcla(fondo, BLANCO, 0.25))
        d.rectangle([x0, y1 - b, x1, y1], fill=mezcla(fondo, NEGRO, 0.35))
        d.rectangle([x1 - b, y0, x1, y1], fill=mezcla(fondo, NEGRO, 0.35))
        if s:
            texto(im, (x0 + x1) / 2 + 1, (y0 + y1) / 2 - 4 * k + 1, s, mezcla(fondo, NEGRO, 0.85), k, 'm')

    def par(self, im, d, x, y, a, b, h, k, clave, v, fk, fv):
        """[clave, valor]: la clave y, pegado a la derecha, el valor en otro tono (sin valor en el gancho)."""
        self.bloque(im, d, x, y, a, h, fk, clave, k)
        if v is not None:
            self.bloque(im, d, x + a, y, b, h, fv, str(v), k)

    # -------------------------------------------------- las ventanas
    def cuenta(self, im, d, t, entra):
        """Mil claves en 1024 cubetas: la más llena con la función buena (5) y con la mala (1000); O(1) y O(n)."""
        x0, y0, x1, y1 = self.ventana(d, entra)
        if entra < 1:
            return
        C = self.alg.CUENTA_HASH
        c = lambda clave, col: BLANCO if t - self.momento[clave] < 0.12 else PAL[col]
        ya = lambda clave: clave in self.momento and t >= self.momento[clave]
        texto(im, W // 2, y0 + 44, self.rot['titulo_cuenta'], PAL['lgray'], 3, 'm')
        texto(im, x1 - 60, y0 + 116, self.rot['mas_llena'], PAL['gray'], 3, 'r')
        if ya('buena'):
            texto(im, x0 + 60, y0 + 176, self.rot['buena'], c('buena', 'white'), 4)
            texto(im, x1 - 60, y0 + 172, miles(C['buena'], self.lang), c('buena', 'lgreen'), 5, 'r')
        if ya('o1'):
            texto(im, W // 2, y0 + 268, self.rot['o1'], c('o1', 'lgreen'), 4, 'm')
        if ya('mala'):
            texto(im, x0 + 60, y0 + 380, self.rot['mala'], c('mala', 'white'), 4)
            texto(im, x0 + 60, y0 + 432, self.rot['mala_porque'], PAL['gray'], 3)
            texto(im, x1 - 60, y0 + 376, miles(C['mala'], self.lang), c('mala', 'red'), 5, 'r')
        if ya('on'):
            texto(im, W // 2, y0 + 530, self.rot['on'], c('on', 'red'), 4, 'm')

    def historia(self, im, d, t, entra):
        """1953: Hans Peter Luhn, de IBM, en un memorando interno; cubetas con listas."""
        x0, y0, x1, y1 = self.ventana(d, entra)
        if entra < 1:
            return
        t0 = self.primera('historia')['t0']
        c = lambda dt, col: BLANCO if t - t0 - dt < 0.1 else PAL[col]
        ya = lambda dt: t >= t0 + dt
        texto(im, W // 2, y0 + 70, self.rot['anio'], c(0.25, 'yellow'), 8, 'm')
        if ya(0.7):
            texto(im, W // 2, y0 + 190, self.rot['autor'], c(0.7, 'white'), 4, 'm')
            texto(im, W // 2, y0 + 246, 'IBM', c(0.7, 'cyan'), 4, 'm')
        if ya(1.3):
            texto(im, W // 2, y0 + 316, self.rot['memo'], c(1.3, 'lgray'), 3, 'm')
        if ya(2.0):   # una cubeta con su lista, en chico
            yb = y0 + 400
            self.bloque(im, d, W // 2 - 270, yb, 70, 52, INDICE, '2', 3)
            for j, s in enumerate(('mango', 'guayaba')):
                xa = W // 2 - 170 + j * 230
                self.liga(d, xa - 30, xa, yb + 26, LINEA)
                self.bloque(im, d, xa, yb, 200, 52, PAR if t - t0 - 2.0 > 0.1 else BLANCO, s, 3)
            texto(im, W // 2, y0 + 500, self.rot['encadena'], c(2.0, 'lgreen'), 3, 'm')

    def usos(self, im, d, t, entra):
        """Hoy: los diccionarios de Python y el HashMap de Java."""
        x0, y0, x1, y1 = self.ventana(d, entra)
        if entra < 1:
            return
        t0 = self.primera('usos')['t0']
        c = lambda dt, col: BLANCO if t - t0 - dt < 0.1 else PAL[col]
        texto(im, W // 2, y0 + 60, self.rot['hoy'], c(0.25, 'cyan'), 4, 'm')
        for j, (lengua, nombre) in enumerate(self.alg.ROTULOS['usos']):
            dt = 0.9 + j * 0.7
            if t >= t0 + dt:
                y = y0 + 170 + j * 80
                texto(im, X0 + 120, y + 6, lengua, c(dt, 'gray'), 3)
                texto(im, X0 + 400, y, nombre, c(dt, 'lgreen'), 4)
        if t >= t0 + 2.6:
            texto(im, W // 2, y0 + 380, self.rot['promedio'], c(2.6, 'yellow'), 3, 'm')

    # -------------------------------------------------- el sonido
    def sonido_pasos(self, sfx):
        """Cada cubeta que nace y cada clave que cae, un blip; cada letra que se mezcla, la nota de su código; la cubeta, un
        «tic»; comparar, dos blips (sube si coincide); lo que entra, «eat» de DC; cambiar el valor, un deslizamiento; lo que se
        encuentra, «win», y el undefined, «perder»."""
        for e in self.eventos:
            t0, tipo = e['t0'], e['tipo']
            if tipo == 'tabla':
                ruido(sfx, t0, 0.05, 0.10, 2500)
                paso = e['dur'] * 0.8 / e['tam']
                for i in range(e['tam']):
                    nota(sfx, t0 + i * paso, 440 * 2 ** (i * 2 / 12), 0.04, 'triangle', 0.22)
            elif tipo == 'llueve':
                paso = e['dur'] * 0.9 / len(e['pares'])
                for n, (_, i) in enumerate(e['pares']):
                    nota(sfx, t0 + n * paso, tono_de(i + 1), 0.03, 'square', 0.07)
            elif tipo == 'llamada':
                nota(sfx, t0, 720, 0.03, 'triangle', 0.2); nota(sfx, t0 + 0.05, 900, 0.03, 'triangle', 0.16)
            elif tipo == 'hcero':
                nota(sfx, t0, 1046, 0.022, 'triangle', 0.15)
            elif tipo == 'letra':
                nota(sfx, t0, 220 * 2 ** ((e['codigo'] - 97) / 12), 0.04, 'square', 0.09)
            elif tipo == 'hfin':
                nota(sfx, t0, 784, 0.05, 'square', 0.12); nota(sfx, t0 + 0.05, 1046, 0.06, 'square', 0.12)
            elif tipo == 'cubeta':
                nota(sfx, t0, 600, 0.04, 'triangle', 0.18, hasta=900)
            elif tipo == 'coteja':
                nota(sfx, t0, 660, 0.045, 'square', 0.1)
                nota(sfx, t0 + 0.055, 880 if e['igual'] else 520, 0.045, 'square', 0.1)
            elif tipo == 'vacia':
                nota(sfx, t0, 330, 0.06, 'triangle', 0.15)
            elif tipo == 'agrega':
                nota(sfx, t0, 660, 0.06, 'square', 0.13); nota(sfx, t0 + 0.06, 990, 0.08, 'square', 0.13)
            elif tipo == 'actualiza':
                nota(sfx, t0, 500, 0.12, 'square', 0.1, hasta=900); ruido(sfx, t0, 0.04, 0.08, 3000)
            elif tipo == 'responde':
                if e['v'] is None:
                    for i, fr in enumerate([440, 392, 330, 262]):
                        nota(sfx, t0 + 0.05 + i * 0.1, fr, 0.12, 'square', 0.11)
                else:
                    for i, fr in enumerate([523, 659, 784, 1046]):
                        nota(sfx, t0 + 0.05 + i * 0.08, fr, 0.08, 'square', 0.12)

    def sonido_ventanas(self, sfx):
        """La ventana que se abre; las filas de la cuenta, la O buena («fruta») y la mala («perder»); la historia; los usos; y
        el enlace."""
        for vista in ('cuenta', 'historia', 'usos'):
            if any(s['vista'] == vista for s in self.escenas):
                t0 = self.primera(vista)['t0']
                ruido(sfx, t0, 0.05, 0.12, 2500); nota(sfx, t0, 500, 0.04, 'triangle', 0.25, hasta=900)
        for clave in ('buena', 'mala'):
            if clave in self.momento:
                nota(sfx, self.momento[clave], 880 if clave == 'buena' else 440, 0.05, 'square', 0.12)
        if 'o1' in self.momento:
            for i, fr in enumerate([880, 1174, 1568]):
                nota(sfx, self.momento['o1'] + i * 0.05, fr, 0.07, 'triangle', 0.25)
        if 'on' in self.momento:
            for i, fr in enumerate([440, 392, 330, 262]):
                nota(sfx, self.momento['on'] + i * 0.1, fr, 0.12, 'square', 0.11)
        if any(s['vista'] == 'historia' for s in self.escenas):
            t0 = self.primera('historia')['t0']
            for j, dt in enumerate((0.25, 0.7, 1.3, 2.0)):
                nota(sfx, t0 + dt, 660 * 2 ** (j * 3 / 12), 0.05, 'square', 0.11)
        if any(s['vista'] == 'usos' for s in self.escenas):
            t0 = self.primera('usos')['t0']
            for j, dt in enumerate((0.25, 0.9, 1.6, 2.6)):
                nota(sfx, t0 + dt, 784 * 2 ** (j * 2 / 12), 0.05, 'square', 0.11)
        if any(s['vista'] == 'enlace' for s in self.escenas):   # 'start'
            t0 = self.primera('enlace')['t0']
            for i, fr in enumerate([440, 550, 660, 880]):
                nota(sfx, t0 + 0.1 + i * 0.07, fr, 0.07, 'square', 0.13)


FONDO = FondoCubetas

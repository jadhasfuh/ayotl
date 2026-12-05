"""La vista de los grafos con pesos de «Algoritmos en pixel» (4-dic-2026; la estrenó Dijkstra): los pueblos con sus tramos y sus
kilómetros, la mejor distancia que lleva cada uno, los que ya quedaron fijos y, abajo, la cola de prioridad (el montículo de
parejas [distancia, pueblo]).

FondoGrafo hereda de arbol.FondoArbol la ventana a todo lo ancho y el enlace, pero no las piezas: el código es una sola función
más larga que el editor, así que el editor enseña VISIBLES renglones y se recorre solo (con una barrita a la derecha) para que
siempre se vea la línea que corre, como un editor de verdad. Un renglón del guion puede pedir desde qué línea se ve con
`desde` (las ventanas y el gancho).

Abajo del código, un renglón con la pareja que acaba de salir (`[d, v] = [8, "Jiq"]`, a la izquierda) y cuántas van (`sacadas
3`, a la derecha); otro con la cuenta de cada momento (`nueva = 8 + 45 = 53 < 60`). Debajo, el grafo: cada pueblo, una caja con
su nombre y, abajo, su distancia (vacía mientras sea undefined); el que acaba de salir, en amarillo; los fijos, en verde; el
tramo que se revisa, en amarillo (rojo si no mejora); el que dio la mejor distancia de cada pueblo, en cian. Y abajo de todo,
el montículo: sus parejas en el orden del arreglo, la primera es la más chica.

El archivo del algoritmo (dijkstra.py es el modelo) la pide con VISTA = 'grafo' y trae CODIGO ({es, en}), VISIBLES, NODOS
({nombre: (x, y)} en las coordenadas del dibujo de la lección), TRAMOS ([(a, b, km)]), ROTULOS y las ventanas 'cuenta',
'historia' y 'usos'.

armar.py toma de aquí FONDO, PESO y MINIMO (los tipos de paso de esta vista).

Los pasos (todos llevan `lineas` y `color`; `juntas`: las líneas se encienden a la vez):
- grafo: los pueblos aparecen uno por uno y luego los tramos (el gancho);
- ruta {camino, km, color, texto}: un camino encendido de punta a punta, con su suma arriba (el gancho);
- inicio {origen, heap}: dist[origen] = 0 y heap = [[0, origen]];
- saca {d, v, heap}: const [d, v] = sacar(heap); sacadas++ (`heap`: cómo queda);
- fija {v, d}: d no es mayor que dist[v]: v ya es definitivo;
- vieja {v, d, dist}: d > dist[v]: la pareja vieja se tira (viejas++; continue);
- tramo {v, w, km, d, nueva, antes, mejora}: el tramo de v a w y la cuenta; antes: dist[w] o None (undefined);
- mejora {v, w, nueva, heap}: dist[w] = nueva y meter(heap, [nueva, w]);
- fin {sacadas, viejas}: console.log y return dist.
"""
import math

import renderizador as R
from renderizador import PAL, NEGRO, BLANCO, W, atari, en, mezcla, nota, ruido, suave, texto
import arbol

X0, X1 = arbol.X0, arbol.X1
ABAJO = arbol.ABAJO
CAJA_W, CAJA_H = 128, 92
PUEBLO = atari(10, 6)
LINEA = atari(0, 4)
DIST = atari(10, 4)

PESO = {'grafo': 2.5, 'ruta': 2.0, 'inicio': 1.4, 'saca': 1.2, 'fija': 0.8, 'vieja': 2.0, 'tramo': 1.0, 'mejora': 1.1,
        'fin': 2.0}
MINIMO = {'grafo': 1.2, 'ruta': 0.8, 'inicio': 0.4, 'saca': 0.25, 'fija': 0.15, 'vieja': 0.6, 'tramo': 0.15, 'mejora': 0.2,
          'fin': 0.8}


class FondoGrafo(arbol.FondoArbol):

    # -------------------------------------------------- las medidas
    def medidas(self):
        self.n = 0
        vis = self.alg.VISIBLES
        self.panel_y1 = self.codigo_y + vis * R.LINEA_H + 14   # el editor enseña sólo VISIBLES renglones
        self.techo = self.panel_y1 + 16
        self.y_cab = self.techo + 12
        self.y_formula = self.y_cab + 50
        self.y_grafo = self.y_formula + 48       # la orilla de arriba de las cajas más altas
        self.y_heap = ABAJO - 66                 # el montículo
        abajo_grafo = self.y_heap - 22
        if abajo_grafo - self.y_grafo < 260:
            raise SystemExit(f'al grafo le quedan {abajo_grafo - self.y_grafo} px')
        xs = [x for x, _ in self.alg.NODOS.values()]; ys = [y for _, y in self.alg.NODOS.values()]
        self.xy = {}
        for nombre, (x, y) in self.alg.NODOS.items():
            cx = X0 + 20 + CAJA_W / 2 + (x - min(xs)) / (max(xs) - min(xs)) * (X1 - X0 - 40 - CAJA_W)
            y0 = self.y_grafo + (y - min(ys)) / (max(ys) - min(ys)) * (abajo_grafo - CAJA_H - self.y_grafo)
            self.xy[nombre] = (cx, y0)   # el centro de arriba de su caja
        self.rot = {k: en(v, self.lang) for k, v in self.alg.ROTULOS.items()}
        self.ventanas['historia'] = self.historia
        self.ventanas['usos'] = self.usos
        self.momento = {}
        for s in self.escenas:
            for clave in ('rapida', 'negativos'):
                if clave in s['guion'] and clave not in self.momento:
                    self.momento[clave] = s['t0'] + s['guion'][clave] * s['dur']

    # -------------------------------------------------- el editor que se recorre
    def pintar_codigo(self):
        """Todo el código en una capa alta; cuadro() pega la tira que se ve."""
        alto = len(self.lineas) * R.LINEA_H
        capa = R.Image.new('RGB', (W, alto), NEGRO); alfa = R.Image.new('L', (W, alto), 0)
        for n, linea in enumerate(self.lineas):
            x, y = R.CODIGO_X, n * R.LINEA_H + 6
            for t, c in R.resaltar(linea):
                if c != 'ws':
                    m = R.mascara(t, R.K_CODIGO)
                    capa.paste(R.SINTAXIS[c], (x, y - 3 * R.K_CODIGO), m); alfa.paste(255, (x, y - 3 * R.K_CODIGO), m)
                x += 8 * R.K_CODIGO * len(t)
        # desde qué línea se ve cada escena que lo pide
        for s in self.escenas:
            s['pieza'] = None
        return capa, alfa

    def arriba_para(self, lineas, arriba):
        """La primera línea visible (desde 0) para que se vean `lineas` (desde 1), moviéndose lo menos posible."""
        vis, n = self.alg.VISIBLES, len(self.lineas)
        if lineas:
            lo, hi = min(lineas) - 1, max(lineas) - 1
            if lo < arriba:
                arriba = max(0, lo - 1)
            elif hi >= arriba + vis:
                arriba = hi - vis + 2
        return max(0, min(n - vis, arriba))

    def cuadro(self, t, esc, e, st):
        im = self.base.copy(); d = R.ImageDraw.Draw(im)
        vista = esc['vista']; vis = self.alg.VISIBLES
        lineas, tipo = [], None
        if e is not None and vista == 'pasos':
            tipo, ls = e.get('color', e['tipo']), e.get('lineas', [])
            if len(ls) > 1 and e['dur'] >= 0.6 and not e.get('juntas'):
                i = min(len(ls) - 1, int((t - e['t0']) / (e['dur'] * 0.8 / len(ls))))
                lineas = [ls[i]]
            else:
                lineas = ls
        # el recorrido: suave, de donde estaba a donde va
        a0, a1, ta = st['scroll']
        k = suave((t - ta) / 0.3)
        arriba = a0 + (a1 - a0) * k
        y_ini = self.codigo_y; y_fin = self.codigo_y + vis * R.LINEA_H
        for n in lineas:
            y = self.codigo_y + (n - 1 - arriba) * R.LINEA_H
            ya, yb = max(y_ini, y), min(y_fin, y + R.LINEA_H)
            if yb - ya > 2:
                d.rectangle([R.PANEL_X0 + 4, round(ya), R.PANEL_X1 - 5, round(yb) - 1], fill=atari(R.TONO[tipo], 1))
                d.rectangle([R.PANEL_X0 + 4, round(ya), R.PANEL_X0 + 9, round(yb) - 1], fill=R.VIVO[tipo])
                if y >= y_ini - 2 and y + R.LINEA_H <= y_fin + 2:
                    texto(im, 62, y + 6, '▶', BLANCO, 3)
        sy = round(arriba * R.LINEA_H)
        tira = self.capa_codigo.crop((0, sy, W, sy + vis * R.LINEA_H))
        alfa = self.alfa_codigo.crop((0, sy, W, sy + vis * R.LINEA_H))
        im.paste(tira, (0, self.codigo_y), alfa)
        # la barrita: cuánto del archivo se ve y dónde
        n = len(self.lineas); xb = R.PANEL_X1 - 18
        d.rectangle([xb, y_ini, xb + 5, y_fin - 1], fill=atari(9, 1))
        yb0 = y_ini + (y_fin - y_ini) * arriba / n; yb1 = y_ini + (y_fin - y_ini) * (arriba + vis) / n
        d.rectangle([xb, round(yb0), xb + 5, round(yb1) - 1], fill=atari(9, 4))
        if vista in self.ventanas:
            self.dibujo(im, d, t, None, st, apagadas=True)
            entra = min(1, (t - self.primera(vista)['t0']) / 0.22)
            self.ventanas[vista](im, d, t, entra)
        else:
            self.dibujo(im, d, t, e if vista == 'pasos' else None, st)
        return im

    def cuadros(self):
        """Los de Fondo, pero el recorrido del editor también cambia al empezar una escena que dice `desde`."""
        st = self.estado()
        pendientes = list(self.eventos); actual = None; esc_ant = None
        for f in range(int(round(self.duracion * R.FPS))):
            t = f / R.FPS
            esc = self.escena_en(t)
            if esc is not esc_ant:
                esc_ant = esc
                if 'desde' in esc['guion']:
                    self.mover(st, esc['guion']['desde'] - 1, esc['t0'])
            while pendientes and pendientes[0]['t0'] <= t + 1e-6:
                actual = pendientes.pop(0)
                self.aplicar(actual, st)
            yield self.cuadro(t, esc, actual, st)

    def mover(self, st, arriba, t0):
        a0, a1, ta = st['scroll']
        ahora = a0 + (a1 - a0) * suave((t0 - ta) / 0.3)
        if arriba != a1:
            st['scroll'] = (ahora, arriba, t0)

    # -------------------------------------------------- el estado
    def estado(self):
        st = R.Fondo.estado(self)
        st.update({'scroll': (0, 0, -9), 'nacen': None, 'dist': {}, 'fijos': {}, 'arbol': {}, 'heap': [], 'heap_t': {},
                   'sale': None, 'actual': None, 'tramo': None, 'ruta': [], 'pareja': None, 'cuenta': None,
                   'formula': None, 'tramos_t': None, 'dist_t': {}})
        return st

    def aplicar(self, e, st):
        tipo, t0 = e['tipo'], e['t0']
        A = lambda s, c: (s, PAL[c], t0)
        if e.get('lineas'):
            self.mover(st, self.arriba_para(e['lineas'], st['scroll'][1]), t0)
        if tipo == 'grafo':
            nombres = list(self.alg.NODOS)
            paso = e['dur'] * 0.5 / len(nombres)
            st['nacen'] = {nm: t0 + i * paso for i, nm in enumerate(nombres)}
            st['tramos_t'] = t0 + e['dur'] * 0.55
            st['formula'] = A(self.rot['inventados'], 'gray')
        elif tipo == 'ruta':
            st['ruta'].append((e['camino'], PAL[e['color']], t0))
            st['pareja'] = A(e['texto'], e['color'])
        elif tipo == 'inicio':
            st.update({'ruta': [], 'dist': {e['origen']: 0}, 'dist_t': {e['origen']: t0}, 'fijos': {}, 'arbol': {},
                       'heap': [list(p) for p in e['heap']], 'heap_t': {0: t0}, 'pareja': None,
                       'cuenta': A('sacadas = 0', 'lgray'), 'formula': A(f"dist = {{ {e['origen']}: 0 }}", 'cyan')})
        elif tipo == 'saca':
            st['sale'] = ([e['d'], e['v']], t0)
            st['heap'] = [list(p) for p in e['heap']]; st['heap_t'] = {}
            st['actual'] = e['v']; st['tramo'] = None
            st['pareja'] = A(f'[d, v] = [{e["d"]}, "{e["v"]}"]', 'yellow')
            st['cuenta'] = A(f"sacadas = {e['sacadas']}", 'lgray')
            st['formula'] = A('sacar(heap)', 'yellow')
        elif tipo == 'fija':
            st['fijos'][e['v']] = t0
            st['formula'] = A(f"{e['d']} > {e['dist']}: no", 'lgreen')
        elif tipo == 'vieja':
            st['formula'] = A(f"{e['d']} > {e['dist']}: continue", 'red')
            st['cuenta'] = A(f"viejas = {e['viejas']}", 'red')
            st['actual'] = None; st['sale'] = (st['sale'][0], st['sale'][1], 'vieja', t0)
        elif tipo == 'tramo':
            st['tramo'] = (e['v'], e['w'], e['mejora'], t0)
            if e['antes'] is None:
                s = f"nueva = {e['d']} + {e['km']} = {e['nueva']}, {e['w']}: undefined"
            else:
                s = f"nueva = {e['d']} + {e['km']} = {e['nueva']} {'<' if e['mejora'] else '>='} {e['antes']}"
            st['formula'] = A(s, 'yellow' if e['mejora'] else 'red')
        elif tipo == 'mejora':
            st['dist'][e['w']] = e['nueva']; st['dist_t'][e['w']] = t0
            st['arbol'][e['w']] = (e['v'], t0)
            st['heap'] = [list(p) for p in e['heap']]
            st['heap_t'] = {i: t0 for i, p in enumerate(st['heap']) if p == [e['nueva'], e['w']]}
            st['formula'] = A(f"dist[{e['w']}] = {e['nueva']}", 'lgreen')
        elif tipo == 'fin':
            st['actual'] = None; st['tramo'] = None; st['sale'] = None
            st['pareja'] = A(self.rot['consola'].format(e['sacadas'], e['viejas']), 'cyan')
            st['cuenta'] = None
            st['formula'] = A('return dist', 'lgreen')

    # -------------------------------------------------- un cuadro
    def centro(self, nombre):
        cx, y0 = self.xy[nombre]
        return cx, y0 + CAJA_H / 2

    def dibujo(self, im, d, t, e, st, cae=None, apagadas=False):
        ver = (lambda c: mezcla(c, NEGRO, 0.75)) if apagadas else (lambda c: c)
        flash = lambda c, tc: BLANCO if t - tc < 0.1 else c
        # 1. arriba: la pareja que salió (o la suma del gancho) y cuántas van; abajo de eso, la cuenta
        if st['pareja']:
            s, c, tc = st['pareja']
            texto(im, X0 + 4, self.y_cab, s, ver(flash(c, tc)), 4 if 32 * len(s) < X1 - X0 - 12 else 3)
        if st['cuenta']:
            s, c, tc = st['cuenta']
            texto(im, X1 - 4, self.y_cab + 6, s, ver(flash(c, tc)), 3, 'r')
        if st['formula']:
            s, c, tc = st['formula']
            texto(im, W // 2, self.y_formula, s, ver(flash(c, tc)), 3, 'm')
        if st['nacen'] is None:
            return
        # 2. los tramos, con sus kilómetros en medio
        vivos = [nm for nm, tn in st['nacen'].items() if tn <= t]
        tramos_ya = st['tramos_t'] is not None and t >= st['tramos_t']
        en_ruta = {}
        for camino, color, tr in st['ruta']:
            for a, b in zip(camino, camino[1:]):
                en_ruta[frozenset((a, b))] = (color, tr)
        for i, (a, b, km) in enumerate(self.alg.TRAMOS):
            if not tramos_ya:
                break
            if t < st['tramos_t'] + i * 0.06:
                continue
            c, g = LINEA, 6
            par = frozenset((a, b))
            if any(st['arbol'].get(x, (None,))[0] == y for x, y in ((a, b), (b, a))):
                c, g = PAL['cyan'], 8
            if par in en_ruta:
                c, g = en_ruta[par][0], 10
            if st['tramo'] and frozenset(st['tramo'][:2]) == par:
                c, g = (PAL['yellow'] if st['tramo'][2] else PAL['red']), 10
            (xa, ya), (xb, yb) = self.centro(a), self.centro(b)
            self.rama_libre(d, xa, ya, xb, yb, ver(c), g)
        if tramos_ya:   # los kilómetros, encima de las líneas
            for i, (a, b, km) in enumerate(self.alg.TRAMOS):
                if t < st['tramos_t'] + i * 0.06:
                    continue
                (xa, ya), (xb, yb) = self.centro(a), self.centro(b)
                mx, my = (xa + xb) / 2, (ya + yb) / 2
                s = str(km); w = 24 * len(s) + 16
                encendido = st['tramo'] and frozenset(st['tramo'][:2]) == frozenset((a, b))
                d.rectangle([round(mx - w / 2), round(my - 18), round(mx + w / 2), round(my + 17)], fill=NEGRO)
                texto(im, mx + 1, my - 11, s, ver(PAL['yellow'] if encendido else PAL['lgray']), 3, 'm')
        # 3. los pueblos: nombre arriba y su distancia abajo
        for nm in vivos:
            cx, y0 = self.xy[nm]; dt = t - st['nacen'][nm]
            fondo = PUEBLO
            if nm in st['fijos'] and t >= st['fijos'][nm]:
                fondo = PAL['lgreen'] if t - st['fijos'][nm] > 0.1 else BLANCO
            if nm == st['actual']:
                fondo = PAL['yellow'] if not (nm in st['fijos']) else PAL['lgreen']
            if st['tramo'] and nm == st['tramo'][1]:
                fondo = PAL['yellow'] if st['tramo'][2] else mezcla(PAL['red'], BLANCO, 0.25)
            if dt < 0.1:
                fondo = BLANCO
            dy = -round(30 * (1 - suave(dt / 0.16))) if dt < 0.16 else 0
            marco = PAL['yellow'] if nm == st['actual'] and nm in st['fijos'] else None
            self.caja(im, d, cx, y0 + dy, nm, st['dist'].get(nm), ver(fondo), ver(marco) if marco else None,
                      st['dist_t'].get(nm, -9), t)
        # 4. el montículo, abajo
        self.monticulo(im, d, t, st, ver)

    def caja(self, im, d, cx, y0, nombre, dist, fondo, marco, td, t):
        x0 = round(cx - CAJA_W / 2); y0 = round(y0); x1, y1 = x0 + CAJA_W - 1, y0 + CAJA_H - 1
        if marco is not None:
            d.rectangle([x0 - 6, y0 - 6, x1 + 6, y1 + 6], fill=marco)
            d.rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], fill=NEGRO)
        d.rectangle([x0, y0, x1, y1], fill=fondo)
        b = 4
        d.rectangle([x0, y0, x1, y0 + b], fill=mezcla(fondo, BLANCO, 0.4))
        d.rectangle([x0, y0, x0 + b, y1], fill=mezcla(fondo, BLANCO, 0.25))
        d.rectangle([x0, y1 - b, x1, y1], fill=mezcla(fondo, NEGRO, 0.35))
        d.rectangle([x1 - b, y0, x1, y1], fill=mezcla(fondo, NEGRO, 0.35))
        tinta = mezcla(fondo, NEGRO, 0.85)
        texto(im, cx + 1, y0 + 16, nombre, tinta, 3, 'm')
        # la distancia, en su franja de abajo
        d.rectangle([x0 + 8, y0 + 46, x1 - 8, y1 - 10], fill=mezcla(fondo, NEGRO, 0.55))
        if dist is not None:
            c = BLANCO if t - td < 0.12 else mezcla(fondo, BLANCO, 0.75)
            texto(im, cx + 1, y0 + 52, str(dist), c, 3, 'm')

    def monticulo(self, im, d, t, st, ver):
        y = self.y_heap
        texto(im, X0 + 4, y + 18, 'heap', ver(PAL['gray']), 3)
        x = X0 + 130; h = 52
        for i, (dd, v) in enumerate(st['heap']):
            a, b = 24 * len(str(dd)) + 22, 24 * len(v) + 22
            fondo = DIST if i else atari(1, 5)   # la primera, la más chica, en amarillo oscuro
            tn = st['heap_t'].get(i)
            if tn is not None and t - tn < 0.12:
                fondo = BLANCO
            self.bloque(im, d, x, y, a, h, ver(fondo), str(dd))
            self.bloque(im, d, x + a, y, b, h, ver(mezcla(fondo, BLANCO, 0.3)), v)
            x += a + b + 14
        if not st['heap'] and st['nacen'] is not None and any(k in st for k in ('dist',)) and st['dist']:
            texto(im, X0 + 130, y + 18, '[]', ver(PAL['gray']), 3)
        # la pareja que acaba de salir: sube del montículo y se borra (roja si es vieja)
        if st['sale']:
            (dd, v), ts = st['sale'][0], st['sale'][1]
            vieja = len(st['sale']) > 2
            tf = st['sale'][3] if vieja else ts
            k = (t - tf) / 0.45
            if 0 <= k < 1:
                a, b = 24 * len(str(dd)) + 22, 24 * len(v) + 22
                c = mezcla(PAL['red'] if vieja else PAL['yellow'], NEGRO, k)
                self.bloque(im, d, X0 + 130, y - 70 * suave(k), a, h, ver(c), str(dd))
                self.bloque(im, d, X0 + 130 + a, y - 70 * suave(k), b, h, ver(c), v)

    def bloque(self, im, d, x0, y0, w, h, fondo, s, k=3):
        x0, y0 = round(x0), round(y0); x1, y1 = x0 + round(w) - 1, y0 + round(h) - 1
        d.rectangle([x0, y0, x1, y1], fill=fondo)
        d.rectangle([x0, y0, x1, y0 + 3], fill=mezcla(fondo, BLANCO, 0.4))
        d.rectangle([x0, y1 - 3, x1, y1], fill=mezcla(fondo, NEGRO, 0.35))
        texto(im, (x0 + x1) / 2 + 1, (y0 + y1) / 2 - 4 * k + 1, s, mezcla(fondo, NEGRO, 0.85), k, 'm')

    # -------------------------------------------------- las ventanas
    def cuenta(self, im, d, t, entra):
        """Con la cola de prioridad, O((V + E) log V); y sin pesos negativos (para eso, Bellman-Ford)."""
        x0, y0, x1, y1 = self.ventana(d, entra)
        if entra < 1:
            return
        c = lambda clave, col: BLANCO if t - self.momento[clave] < 0.12 else PAL[col]
        ya = lambda clave: clave in self.momento and t >= self.momento[clave]
        texto(im, W // 2, y0 + 44, self.rot['titulo_cuenta'], PAL['lgray'], 3, 'm')
        if ya('rapida'):
            texto(im, W // 2, y0 + 130, self.rot['con_cola'], c('rapida', 'gray'), 3, 'm')
            texto(im, W // 2, y0 + 186, 'O((V + E) log V)', c('rapida', 'lgreen'), 5, 'm')
            texto(im, W // 2, y0 + 262, self.rot['ve'], PAL['gray'], 3, 'm')
        if ya('negativos'):
            texto(im, W // 2, y0 + 380, self.rot['negativos'], c('negativos', 'yellow'), 4, 'm')
            texto(im, W // 2, y0 + 440, self.rot['bellman'], PAL['lgray'], 3, 'm')

    def historia(self, im, d, t, entra):
        """1956, Ámsterdam: Edsger W. Dijkstra, en un café, en unos veinte minutos; lo publicó en 1959."""
        x0, y0, x1, y1 = self.ventana(d, entra)
        if entra < 1:
            return
        t0 = self.primera('historia')['t0']
        c = lambda dt, col: BLANCO if t - t0 - dt < 0.1 else PAL[col]
        ya = lambda dt: t >= t0 + dt
        texto(im, W // 2, y0 + 70, '1956', c(0.25, 'yellow'), 8, 'm')
        if ya(0.7):
            texto(im, W // 2, y0 + 190, 'EDSGER W. DIJKSTRA', c(0.7, 'white'), 4, 'm')
        if ya(1.4):
            texto(im, W // 2, y0 + 262, self.rot['cafe'], c(1.4, 'cyan'), 3, 'm')
        if ya(2.2):
            texto(im, W // 2, y0 + 330, self.rot['minutos'], c(2.2, 'lgreen'), 4, 'm')
        if ya(3.0):
            texto(im, W // 2, y0 + 420, self.rot['publico'], c(3.0, 'lgray'), 3, 'm')

    def usos(self, im, d, t, entra):
        """Hoy: los routers de internet, con OSPF (y su árbol de caminos más cortos)."""
        x0, y0, x1, y1 = self.ventana(d, entra)
        if entra < 1:
            return
        t0 = self.primera('usos')['t0']
        c = lambda dt, col: BLANCO if t - t0 - dt < 0.1 else PAL[col]
        texto(im, W // 2, y0 + 60, self.rot['hoy'], c(0.25, 'cyan'), 4, 'm')
        if t >= t0 + 0.9:
            texto(im, W // 2, y0 + 170, 'OSPF', c(0.9, 'lgreen'), 7, 'm')
            texto(im, W // 2, y0 + 262, 'RFC 2328 · 1998', c(0.9, 'gray'), 3, 'm')
        if t >= t0 + 1.8:
            texto(im, W // 2, y0 + 340, self.rot['routers'], c(1.8, 'yellow'), 3, 'm')
            texto(im, W // 2, y0 + 384, self.rot['routers2'], c(1.8, 'yellow'), 3, 'm')

    # -------------------------------------------------- el sonido
    def sonido_pasos(self, sfx):
        """Cada pueblo que aparece, un blip; la ruta, su suma; lo que sale del montículo, un «pop»; lo que queda fijo, «eat»
        de DC; revisar un tramo, un blip (grave si no mejora); mejorar, una nota que sube; la pareja vieja, «perder» corto; y
        al final la fanfarria de ganar."""
        for e in self.eventos:
            t0, tipo = e['t0'], e['tipo']
            if tipo == 'grafo':
                n = len(self.alg.NODOS); paso = e['dur'] * 0.5 / n
                for i in range(n):
                    nota(sfx, t0 + i * paso, 440 * 2 ** (i * 3 / 12), 0.04, 'triangle', 0.22)
                for i in range(len(self.alg.TRAMOS)):
                    nota(sfx, t0 + e['dur'] * 0.55 + i * 0.06, 1200, 0.015, 'triangle', 0.08)
            elif tipo == 'ruta':
                buena = e['color'] == 'lgreen'
                for i, fr in enumerate([523, 659, 784] if buena else [440, 392, 330]):
                    nota(sfx, t0 + 0.05 + i * 0.09, fr, 0.09, 'square', 0.11)
            elif tipo == 'inicio':
                nota(sfx, t0, 660, 0.06, 'square', 0.13); nota(sfx, t0 + 0.06, 990, 0.08, 'square', 0.13)
            elif tipo == 'saca':
                ruido(sfx, t0, 0.04, 0.10, 2500); nota(sfx, t0, 380, 0.08, 'triangle', 0.18, hasta=760)
            elif tipo == 'fija':
                nota(sfx, t0, 660, 0.06, 'square', 0.13); nota(sfx, t0 + 0.06, 990, 0.08, 'square', 0.13)
            elif tipo == 'vieja':
                for i, fr in enumerate([440, 392, 330, 262]):
                    nota(sfx, t0 + 0.05 + i * 0.1, fr, 0.12, 'square', 0.11)
            elif tipo == 'tramo':
                nota(sfx, t0, 880 if e['mejora'] else 420, 0.045, 'square', 0.1)
            elif tipo == 'mejora':
                nota(sfx, t0, 600, 0.08, 'square', 0.11, hasta=1000)
            elif tipo == 'fin':
                for i, fr in enumerate([523, 659, 784, 1046, 784, 1046]):
                    nota(sfx, t0 + 0.05 + i * 0.08, fr, 0.08, 'square', 0.13)

    def sonido_ventanas(self, sfx):
        for vista in ('cuenta', 'historia', 'usos'):
            if any(s['vista'] == vista for s in self.escenas):
                t0 = self.primera(vista)['t0']
                ruido(sfx, t0, 0.05, 0.12, 2500); nota(sfx, t0, 500, 0.04, 'triangle', 0.25, hasta=900)
        if 'rapida' in self.momento:
            for i, fr in enumerate([880, 1174, 1568]):
                nota(sfx, self.momento['rapida'] + i * 0.05, fr, 0.07, 'triangle', 0.25)
        if 'negativos' in self.momento:
            nota(sfx, self.momento['negativos'], 720, 0.05, 'square', 0.12)
        if any(s['vista'] == 'historia' for s in self.escenas):
            t0 = self.primera('historia')['t0']
            for j, dt in enumerate((0.25, 0.7, 1.4, 2.2, 3.0)):
                nota(sfx, t0 + dt, 660 * 2 ** (j * 3 / 12), 0.05, 'square', 0.11)
        if any(s['vista'] == 'usos' for s in self.escenas):
            t0 = self.primera('usos')['t0']
            for j, dt in enumerate((0.25, 0.9, 1.8)):
                nota(sfx, t0 + dt, 784 * 2 ** (j * 2 / 12), 0.05, 'square', 0.11)
        if any(s['vista'] == 'enlace' for s in self.escenas):
            t0 = self.primera('enlace')['t0']
            for i, fr in enumerate([440, 550, 660, 880]):
                nota(sfx, t0 + 0.1 + i * 0.07, fr, 0.07, 'square', 0.13)


FONDO = FondoGrafo

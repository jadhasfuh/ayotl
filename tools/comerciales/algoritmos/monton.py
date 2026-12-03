"""La vista del montículo de «Algoritmos en pixel» (3-dic-2026; la estrenó el montículo mínimo, heap): un árbol guardado en un
arreglo, y los dos a la vez.

FondoMonton hereda de arbol.FondoArbol el editor en piezas (PIEZAS en el archivo del algoritmo), la ventana a todo lo ancho, el
enlace y el dibujo de un nodo. La pieza que se ve la dice el paso que corre (`pieza`), como en un depurador: meter llama a subir
y el editor salta a subir; o la escena, si su renglón del guion trae `codigo` (las ventanas, y el gancho).

Abajo del código, un renglón con la variable (`i = 3`, a la izquierda), lo que se compara o se hace (en medio) y lo que vale
otra (`p = 1`, `n = 5`, `return 1`, a la derecha). Debajo, el arreglo: una casilla por lugar (punteada si está libre), con su
índice abajo y, arriba, las marcas de las variables que apuntan ahí (i, p, izq, der, menor). Y abajo de todo, el árbol: la
posición i va en el piso ⌊log₂(i + 1)⌋, repartida a lo ancho, con el mismo color por piso que su casilla (el arreglo guarda el
árbol piso por piso). Lo que se compara, en amarillo; lo que se cambia, en rojo, y se ve moverse en el árbol y en el arreglo;
lo que se queda en su lugar, un destello verde; lo que sale, en naranja.

El archivo del algoritmo (monticulo.py es el modelo) la pide con VISTA = 'monton' y trae PIEZAS, ROTULOS, TABLA y COMPLEJIDAD
(la ventana 'cuenta'), y SALEN (la ventana 'historia'). Las ventanas: 'cuenta' (los pisos hasta un millón y la O grande),
'historia' (heapsort, 1964, J. W. J. Williams y Floyd), 'usos' (la cola de prioridad de Python y de Java) y 'enlace'.

Los pasos (todos llevan `lineas` y `color`; los del programa, `pieza`):
- monton {cap, chico?}: un arreglo vacío de `cap` casillas (`chico`: nodos chicos, para un árbol de cuatro pisos);
- aparece {vs}: esos valores llenan el arreglo de prisa, uno tras otro (el gancho);
- regla {i}: el padre i contra sus hijos; pisos: cada piso destella, en el árbol y en el arreglo;
- hijos {i}: los hijos de i, en 2i + 1 y 2i + 2; padre_de {i, p}: el padre de i, en (i - 1) >> 1;
- push {v, i}: heap.push(v); invoca {f}: la llamada a subir o a bajar;
- subir {i}; padre {i, p}; cotejo {a, b, va, vb, cambia}: heap[p] <= heap[i]; trueque {a, b, v, dir}: se cambian (dir 'sube'
  o 'baja'); avanza {i, f}: i = p, o i = menor; queda {i, por}: se queda (por 'break', 'raiz' o 'menor');
- minimo {v}: const min = heap[0]; quita {v, de}: heap.pop(); raiz {v, de, min}: heap[0] = ultimo; agota: no quedó nada;
- bajar {i, n}; izqder {i, izq, der, n}; elige {i, lado, h, n, antes, menor, vh, vm}: el hijo `lado` contra el menor hasta ahí;
- regresa {v}: return min; ordena: desde aquí, arriba se ve `salen = […]`, lo que va saliendo.
"""
import math

import renderizador as R
from renderizador import PAL, NEGRO, BLANCO, W, atari, en, mezcla, nota, ruido, suave, texto
import arbol

X0, X1 = arbol.X0, arbol.X1
ABAJO = arbol.ABAJO                # abajo del 1244 va la placa de LeIA
CELDA_H = 48
TAM = {'grande': {'w': 84, 'h': 52, 'k': 4, 'g': 4, 'pisos': 3}, 'chico': {'w': 56, 'h': 40, 'k': 3, 'g': 3, 'pisos': 4}}
TINTE = [atari(10, 6), atari(9, 5), atari(7, 6), atari(6, 5)]   # el color de cada piso, en el árbol y en su casilla
MARCA = {'i': 'yellow', 'p': 'cyan', 'izq': 'cyan', 'der': 'cyan', 'menor': 'orange'}


def piso(i):
    return (i + 1).bit_length() - 1


def miles(v, lang):
    return f'{v:,}'.replace(',', ' ' if lang == 'es' else ',')


class FondoMonton(arbol.FondoArbol):

    # -------------------------------------------------- las medidas
    def medidas(self):
        self.n = 0
        self.techo = self.panel_y1 + 16
        self.y_cab = self.techo + 12          # el renglón de las variables
        self.y_marca = self.y_cab + 46        # las marcas, arriba de las casillas
        self.y_celda = self.y_marca + 22
        self.y_indice = self.y_celda + CELDA_H + 8
        self.y_arbol = self.y_indice + 24
        if ABAJO - self.y_arbol < 200:
            raise SystemExit(f'al árbol le quedan {ABAJO - self.y_arbol} px: el código es muy largo')
        self.rot = {k: en(v, self.lang) for k, v in self.alg.ROTULOS.items()}
        self.ventanas['historia'] = self.historia
        self.ventanas['usos'] = self.usos

    def cuadro(self, t, esc, e, st):
        """La pieza del código: la del renglón del guion, si la dice; si no, la del último paso que la dijo."""
        pieza = esc['guion'].get('codigo') or st['pieza']
        self.capa_codigo, self.alfa_codigo = self.capas[pieza]
        return R.Fondo.cuadro(self, t, esc, e, st)

    # -------------------------------------------------- el estado
    def estado(self):
        st = R.Fondo.estado(self)
        st.update({'pieza': next(iter(self.alg.PIEZAS)), 'cap': 0, 'tam': None, 'heap': [], 'nace': {}})
        self.limpiar(st)
        st.update({'anim': None, 'flota': None, 'sale': None, 'verde': None, 'pisos': None, 'salen': [], 'ver_salen': None,
                   'izq': None, 'cmp': None, 'der': None})
        return st

    def limpiar(self, st):
        """Lo que pinta un paso y se va con el siguiente."""
        st.update({'relleno': {}, 'marco': {}, 'aristas': {}, 'marcas': {}, 'pisos': None})

    def aplicar(self, e, st):
        tipo, t0 = e['tipo'], e['t0']
        if e.get('pieza'):
            st['pieza'] = e['pieza']
        h = st['heap']
        A = lambda s, c: (s, PAL[c], t0)   # un texto de arriba que destella al cambiar
        self.limpiar(st)
        if tipo == 'monton':
            st.update({'cap': e['cap'], 'tam': TAM['chico' if e.get('chico') else 'grande'], 'heap': [], 'nace': {},
                       'anim': None, 'flota': None, 'sale': None, 'verde': None, 'pisos': None, 'izq': None, 'cmp': None,
                       'der': None})
        elif tipo == 'aparece':
            paso = e['dur'] * 0.9 / len(e['vs'])
            st['heap'] = list(e['vs'])
            st['nace'] = {i: t0 + i * paso for i in range(len(e['vs']))}
        elif tipo == 'regla':
            i = e['i']; hijos = [c for c in (2 * i + 1, 2 * i + 2) if c < len(h)]
            st['relleno'] = {i: PAL['yellow']}; st['marco'] = {c: PAL['cyan'] for c in hijos}
            st['aristas'] = {c: PAL['cyan'] for c in hijos}
            st['izq'] = A(f"{self.rot['padre']} {h[i]}", 'yellow')
            st['der'] = A(f"{self.rot['hijos']} " + ', '.join(str(h[c]) for c in hijos), 'cyan'); st['cmp'] = None
        elif tipo == 'pisos':
            st['pisos'] = (t0, e['dur']); st['izq'] = st['der'] = st['cmp'] = None
        elif tipo == 'hijos':
            i = e['i']; a, b = 2 * i + 1, 2 * i + 2
            st['relleno'] = {i: PAL['yellow']}; st['marco'] = {a: PAL['cyan'], b: PAL['cyan']}
            st['aristas'] = {a: PAL['cyan'], b: PAL['cyan']}; st['marcas'] = {'i': i}   # 2i+1 y 2i+2, arriba (no caben)
            st['izq'] = A(f'i = {i}', 'yellow'); st['cmp'] = A(f'2i+1 = {a}', 'cyan'); st['der'] = A(f'2i+2 = {b}', 'cyan')
        elif tipo == 'padre_de':
            i, p = e['i'], e['p']
            st['relleno'] = {i: PAL['yellow']}; st['marco'] = {p: PAL['cyan']}; st['aristas'] = {i: PAL['cyan']}
            st['marcas'] = {'i': i, 'p': p}
            st['izq'] = A(f'i = {i}', 'yellow'); st['cmp'] = A(f'({i} - 1) >> 1 = {p}', 'cyan'); st['der'] = None
        elif tipo == 'push':
            h.append(e['v']); st['nace'][e['i']] = t0; st['verde'] = None
            st['izq'] = A(f"valor = {e['v']}", 'cyan'); st['cmp'] = A('heap.push', 'lgreen'); st['der'] = None
        elif tipo == 'invoca':
            pass
        elif tipo == 'subir':
            st['marcas'] = {'i': e['i']}; st['relleno'] = {e['i']: PAL['yellow']}
            st['izq'] = A(f"i = {e['i']}", 'yellow'); st['cmp'] = None; st['der'] = None
        elif tipo == 'padre':
            i, p = e['i'], e['p']
            st['marcas'] = {'i': i, 'p': p}; st['relleno'] = {i: PAL['yellow']}; st['marco'] = {p: PAL['cyan']}
            st['aristas'] = {i: PAL['cyan']}; st['der'] = A(f'p = {p}', 'cyan')
        elif tipo == 'cotejo':
            a, b = e['a'], e['b']
            st['marcas'] = {'i': b, 'p': a}; st['relleno'] = {a: PAL['yellow'], b: PAL['yellow']}; st['aristas'] = {b: PAL['yellow']}
            st['cmp'] = A(f"{e['va']} > {e['vb']}", 'yellow') if e['cambia'] else A(f"{e['va']} <= {e['vb']}", 'lgreen')
        elif tipo == 'trueque':
            a, b = e['a'], e['b']
            h[a], h[b] = h[b], h[a]
            st['anim'] = (a, b, t0, max(0.08, min(0.38, e['dur'] * 0.75)))
            st['relleno'] = {a: PAL['red'], b: PAL['red']}
            if e['dir'] == 'sube':   # a es el padre y b el hijo: el chico, ya arriba, es heap[a]
                st['marcas'] = {'i': b, 'p': a}; st['cmp'] = A(f'↑ {h[a]}', 'red')
            else:                    # a es i y b el menor de sus hijos: el grande, ya abajo, es heap[b]
                st['marcas'] = {'i': a, 'menor': b}; st['cmp'] = A(f'↓ {h[b]}', 'red')
        elif tipo == 'avanza':
            st['marcas'] = {'i': e['i']}; st['relleno'] = {e['i']: PAL['yellow']}
            st['izq'] = A(f"i = {e['i']}", 'yellow'); st['cmp'] = None
            st['der'] = None if e['f'] == 'subir' else A(f"n = {e['n']}", 'lgray')
        elif tipo == 'queda':
            st['verde'] = (e['i'], t0); st['marcas'] = {'i': e['i']}
            if e['por'] == 'raiz':
                st['cmp'] = A('i = 0', 'lgreen')
            elif e['por'] == 'menor':
                st['cmp'] = A('menor === i', 'lgreen')
            # con break se queda el «3 <= 9» del cotejo
        elif tipo == 'minimo':
            st['relleno'] = {0: PAL['yellow']}; st['marcas'] = {}
            st['izq'] = A(f"min = {e['v']}", 'cyan'); st['cmp'] = None; st['der'] = None
        elif tipo == 'quita':
            h.pop(); st['flota'] = (e['v'], e['de'], t0)
            st['der'] = A(f"ultimo = {e['v']}", 'orange')
            if h:
                st['relleno'] = {0: PAL['yellow']}
        elif tipo == 'raiz':
            h[0] = e['v']; st['flota'] = None
            st['anim'] = ('raiz', e['de'], t0, max(0.1, min(0.4, e['dur'] * 0.75)))
            st['sale'] = (e['min'], t0)
            st['relleno'] = {0: PAL['orange']}; st['cmp'] = A(f"heap[0] = {e['v']}", 'orange'); st['der'] = None
        elif tipo == 'agota':
            st['cmp'] = A('heap.length 0', 'gray')
        elif tipo == 'bajar':
            st['marcas'] = {'i': e['i']}; st['relleno'] = {e['i']: PAL['yellow']}
            st['izq'] = A(f"i = {e['i']}", 'yellow'); st['cmp'] = None; st['der'] = A(f"n = {e['n']}", 'lgray')
        elif tipo == 'izqder':
            i, a, b, n = e['i'], e['izq'], e['der'], e['n']
            st['marcas'] = {'i': i, 'izq': a, 'der': b}; st['relleno'] = {i: PAL['yellow']}
            st['marco'] = {c: PAL['cyan'] for c in (a, b) if c < n}; st['aristas'] = dict(st['marco'])
            st['cmp'] = A(f'izq = {a}, der = {b}', 'cyan')
        elif tipo == 'elige':
            i, hh, n = e['i'], e['h'], e['n']
            otro = 2 * i + 1 if e['lado'] == 'der' else 2 * i + 2
            st['marcas'] = {'i': i, e['lado']: hh}
            if e['menor'] != i:
                st['marcas']['menor'] = e['menor']
            st['relleno'] = {i: PAL['yellow']}
            if otro < n:
                st['marco'] = {otro: PAL['cyan']}
            if hh < n:
                st['relleno'] = {hh: PAL['yellow'], e['antes']: PAL['yellow']}; st['aristas'] = {hh: PAL['yellow']}
                gana = e['menor'] == hh
                st['cmp'] = A(f"{e['vh']} {'<' if gana else '>='} {e['vm']}", 'yellow' if gana else 'gray')
            else:
                st['cmp'] = A(f"{e['lado']} >= n", 'gray')
            st['der'] = A(f"menor = {e['menor']}", 'orange')
        elif tipo == 'regresa':
            st['salen'].append((e['v'], t0)); st['flota'] = None
            st['der'] = A(f"return {e['v']}", 'lgreen'); st['cmp'] = None; st['marcas'] = {}
            if not h:
                st['sale'] = (e['v'], t0)
        elif tipo == 'ordena':
            st['ver_salen'] = t0; st['izq'] = st['cmp'] = st['der'] = None

    # -------------------------------------------------- la geometría
    def celda_x(self, st, i):
        return X0 + (i + 0.5) * (X1 - X0) / st['cap']

    def nodo_xy(self, st, i):
        """La esquina de arriba al centro del nodo de la posición i: el piso ⌊log₂(i + 1)⌋, repartido a lo ancho."""
        T = st['tam']; p = piso(i); k = i + 1 - 2 ** p
        y = self.y_arbol + p * (ABAJO - self.y_arbol - T['h']) / (T['pisos'] - 1)
        return X0 + (k + 0.5) * (X1 - X0) / 2 ** p, y

    def tam_celda(self, st):
        T = st['tam']
        return {'tam': {'w': round((X1 - X0) / st['cap']) - 8, 'h': CELDA_H, 'k': T['k'], 'g': 4}}

    # -------------------------------------------------- un cuadro
    def dibujo(self, im, d, t, e, st, cae=None, apagadas=False):
        if st['tam'] is None:
            return
        ver = (lambda c: mezcla(c, NEGRO, 0.75)) if apagadas else (lambda c: c)
        T = st['tam']; h = st['heap']; n = len(h); cap = st['cap']
        nacidos = [i for i in range(n) if st['nace'].get(i, -1) <= t]
        # dónde va cada valor ahora: en su lugar, o de camino si se está moviendo
        mov = {}   # i -> (posición de donde viene, avance 0..1)
        anim = st['anim']
        if anim and anim[0] != 'raiz':
            a, b, ta, da = anim
            k = suave((t - ta) / da)
            if k < 1:
                mov[a] = (b, k); mov[b] = (a, k)
        elif anim and anim[0] == 'raiz':
            _, de, ta, da = anim
            k = suave((t - ta) / da)
            if k < 1:
                mov[0] = (de, k)

        def color_de(i):
            c = TINTE[piso(i)]
            if st['pisos']:
                tp, dp = st['pisos']
                for p in range(T['pisos']):
                    if piso(i) == p and 0 <= t - tp - (p + 0.3) * dp / (T['pisos'] + 0.6) < 0.28:
                        c = BLANCO
            if i in st['relleno']:
                c = st['relleno'][i]
            if st['verde'] and st['verde'][0] == i and t - st['verde'][1] < 0.45:
                c = BLANCO if t - st['verde'][1] < 0.08 else PAL['lgreen']
            nace = st['nace'].get(i)
            if nace is not None and t - nace < 0.1:
                c = BLANCO
            return c

        # 1. el arreglo: las casillas (punteadas las libres), los índices y las marcas
        C = self.tam_celda(st); cw = C['tam']['w']
        for i in range(cap):
            cx = self.celda_x(st, i)
            marcada = [m for m, j in st['marcas'].items() if j == i]
            ci = PAL[MARCA[marcada[0]]] if marcada else st['marco'].get(i, PAL['gray'])
            texto(im, cx, self.y_indice, str(i), ver(ci), 2, 'm')
            if i >= n or i not in nacidos:
                self.punteado_celda(d, cx, cw, ver(PAL['dgray']))
        for j in sorted(set(st['marcas'].values())):
            if j < cap:   # las de la misma casilla (der y menor), una al lado de otra
                juntas = [m for m, y in st['marcas'].items() if y == j]
                x = self.celda_x(st, j) - (sum(16 * len(m) for m in juntas) + 16 * (len(juntas) - 1)) / 2
                for m in juntas:
                    texto(im, x, self.y_marca, m, ver(PAL[MARCA[m]]), 2); x += 16 * len(m) + 16
        for i in nacidos:
            if i in mov:
                continue
            self.casilla(im, d, st, C, self.celda_x(st, i), self.y_celda, h[i], ver(color_de(i)), self.marco(st, i, ver), t, i)
        # 2. el árbol: las ramas, el mínimo que sale (se borra hacia arriba, debajo del que llega) y los nodos
        if st['sale'] is not None:
            v, ts = st['sale']; k = (t - ts) / 0.3
            if 0 <= k < 1:
                x, y = self.nodo_xy(st, 0)
                c = mezcla(BLANCO if k < 0.2 else PAL['lgreen'], NEGRO, k)
                self.nodo(im, d, st, x, y - 40 * suave(k), v, ver(c), None)
        for i in nacidos:
            if i == 0:
                continue
            p = (i - 1) >> 1
            c = st['aristas'].get(i, mezcla(TINTE[piso(i)], NEGRO, 0.45))
            (xa, ya), (xb, yb) = self.nodo_xy(st, p), self.nodo_xy(st, i)
            self.rama_libre(d, xa, ya + T['h'] - 2, xb, yb + 2, ver(c), T['g'])
        for i in nacidos:
            if i in mov:
                continue
            x, y = self.nodo_xy(st, i); dy = 0
            nace = st['nace'].get(i)
            if nace is not None and t - nace < 0.16:
                dy = -round(30 * (1 - suave((t - nace) / 0.16)))
            self.nodo(im, d, st, x, y + dy, h[i], ver(color_de(i)), self.marco(st, i, ver))
        # 3. lo que se mueve, encima: los dos que se cambian, o el último que sube a la raíz
        for i, (de, k) in mov.items():
            c = ver(color_de(i))
            (xa, ya), (xb, yb) = self.nodo_xy(st, de), self.nodo_xy(st, i)
            alza = -18 * math.sin(math.pi * k) * (1 if i < de else -1)
            self.nodo(im, d, st, xa + (xb - xa) * k, ya + (yb - ya) * k + alza, h[i], c, None)
            xa, xb = self.celda_x(st, de), self.celda_x(st, i)
            self.casilla(im, d, st, C, xa + (xb - xa) * k, self.y_celda + alza * 0.6, h[i], c, None, t, i)
        # 4. el último, ya fuera del arreglo (heap.pop()), flotando en naranja hasta que sube a la raíz
        if st['flota'] is not None:
            v, de, tf = st['flota']
            alza = -round(14 * suave((t - tf) / 0.15))
            x, y = self.nodo_xy(st, de)
            self.nodo(im, d, st, x, y + alza, v, ver(PAL['orange']), None)
            self.casilla(im, d, st, C, self.celda_x(st, de), self.y_celda + alza * 0.6, v, ver(PAL['orange']), None, t, de)
        # 5. arriba: la variable, lo que se hace y otra variable; o, desde «ordena», lo que va saliendo
        self.cabeza(im, t, st, ver)

    def marco(self, st, i, ver):
        c = st['marco'].get(i)
        return ver(c) if c else None

    def casilla(self, im, d, st, C, cx, y, v, fondo, marco, t, i):
        self.nodo(im, d, C, cx, y, v, fondo, marco)

    def punteado_celda(self, d, cx, w, color):
        x0, y0 = round(cx - w / 2), self.y_celda; x1, y1 = x0 + w - 1, y0 + CELDA_H - 1
        for x in range(x0, x1, 12):
            d.rectangle([x, y0, min(x1, x + 5), y0 + 3], fill=color); d.rectangle([x, y1 - 3, min(x1, x + 5), y1], fill=color)
        for y in range(y0, y1, 12):
            d.rectangle([x0, y, x0 + 3, min(y1, y + 5)], fill=color); d.rectangle([x1 - 3, y, x1, min(y1, y + 5)], fill=color)

    def cabeza(self, im, t, st, ver):
        y = self.y_cab
        flash = lambda c, tc: BLANCO if t - tc < 0.1 else c
        if st['ver_salen'] is not None:
            vs = [(v, tv) for v, tv in st['salen'] if tv <= t]
            s = 'salen = [' + ', '.join(str(v) for v, _ in vs) + ']'
            ult = vs[-1][1] if vs else st['ver_salen']
            texto(im, W // 2, y, s, ver(flash(PAL['lgreen'], ult)), 4, 'm')
            return
        if st['pisos']:
            tp, dp = st['pisos']; T = st['tam']
            p = max(0, min(T['pisos'] - 1, int((t - tp) / (dp / (T['pisos'] + 0.6)) - 0.3)))
            if t - tp >= 0.3 * dp / (T['pisos'] + 0.6):
                texto(im, W // 2, y, f"{self.rot['piso']} {p}", ver(TINTE[p]), 4, 'm')
            return
        if st['izq']:
            s, c, tc = st['izq']
            texto(im, X0 + 4, y, s, ver(flash(c, tc)), 4)
        if st['cmp']:
            s, c, tc = st['cmp']
            izq_fin = X0 + 4 + 32 * len(st['izq'][0] if st['izq'] else '')
            der_ini = X1 - 4 - 32 * len(st['der'][0] if st['der'] else '')
            cx = min(max(W // 2, izq_fin + 40 + 16 * len(s)), der_ini - 40 - 16 * len(s))
            texto(im, cx, y, s, ver(flash(c, tc)), 4, 'm')
        if st['der']:
            s, c, tc = st['der']
            texto(im, X1 - 4, y, s, ver(flash(c, tc)), 4, 'r')

    # -------------------------------------------------- las ventanas
    def cuenta(self, im, d, t, entra):
        """Los pisos de un montículo de n, hasta un millón, y la O grande."""
        x0, y0, x1, y1 = self.ventana(d, entra)
        if entra < 1:
            return
        tabla = self.alg.TABLA; der = tabla['derechas']
        texto(im, W // 2, y0 + 34, self.rot['titulo_cuenta'], PAL['lgray'], 3, 'm')
        for col, x in zip((self.rot['n'], self.rot['pisos']), der):
            texto(im, x, y0 + 84, col, PAL['gray'], 3, 'r')
        for i, fila in enumerate(tabla['filas']):
            if i in self.filas_t and t >= self.filas_t[i]:
                for v, x, c in zip(fila, der, (PAL['white'], PAL['lgreen'])):
                    texto(im, x, y0 + 130 + i * 52, miles(v, self.lang), BLANCO if t - self.filas_t[i] < 0.1 else c, 4, 'r')
        if self.complejidad_t is not None and t >= self.complejidad_t:
            c = BLANCO if t - self.complejidad_t < 0.12 else PAL['lgreen']
            texto(im, W // 2, y0 + 296, self.alg.COMPLEJIDAD, c, 5, 'm')
            texto(im, W // 2, y0 + 352, self.rot['leyenda'], PAL['yellow'], 3, 'm')

    def historia(self, im, d, t, entra):
        """Heapsort, 1964: J. W. J. Williams; lo que salió ordenado; y Floyd, que lo mejoró ese mismo año."""
        x0, y0, x1, y1 = self.ventana(d, entra)
        if entra < 1:
            return
        t0 = self.primera('historia')['t0']
        aparece = lambda dt: t >= t0 + dt
        c = lambda dt, col: BLANCO if t - t0 - dt < 0.1 else PAL[col]
        texto(im, W // 2, y0 + 56, self.rot['heapsort'], c(0.25, 'yellow'), 6, 'm')
        if aparece(0.6):
            texto(im, W // 2, y0 + 136, self.rot['autor'], c(0.6, 'white'), 4, 'm')
        if aparece(1.1):
            s = '[' + ', '.join(map(str, self.alg.SALEN)) + ']'
            texto(im, W // 2, y0 + 208, s, c(1.1, 'lgreen'), 4, 'm')
        if aparece(1.8):
            uno, dos = self.rot['floyd']
            texto(im, W // 2, y0 + 290, uno, c(1.8, 'lgray'), 3, 'm')
            texto(im, W // 2, y0 + 330, dos, c(1.8, 'lgray'), 3, 'm')

    def usos(self, im, d, t, entra):
        """La cola de prioridad de hoy: heapq en Python, PriorityQueue en Java."""
        x0, y0, x1, y1 = self.ventana(d, entra)
        if entra < 1:
            return
        t0 = self.primera('usos')['t0']
        c = lambda dt, col: BLANCO if t - t0 - dt < 0.1 else PAL[col]
        texto(im, W // 2, y0 + 56, self.rot['cola'], c(0.25, 'cyan'), 5, 'm')
        for j, (lengua, nombre) in enumerate(self.alg.ROTULOS['usos']):
            dt = 0.9 + j * 0.6
            if t >= t0 + dt:
                y = y0 + 150 + j * 70
                texto(im, X0 + 120, y + 6, lengua, c(dt, 'gray'), 3)
                texto(im, X0 + 360, y, nombre, c(dt, 'lgreen'), 4)
        if t >= t0 + 2.6:
            texto(im, W // 2, y0 + 320, self.rot['urgente'], c(2.6, 'yellow'), 3, 'm')

    # -------------------------------------------------- el sonido
    @staticmethod
    def tono(v):
        return 440 * 2 ** ((62 + 0.8 * v - 69) / 12)

    def sonido_pasos(self, sfx):
        """Cada valor que entra, «eat» de DC; comparar, dos blips con el tono de cada uno; cambiar, un deslizamiento del uno
        al otro; quedarse, «fija»; el que sale, un «pop» hacia abajo y, al regresar, la nota de lo que sale (sube: sale
        ordenado, y se oye)."""
        salidos = 0
        for e in self.eventos:
            t0, tipo = e['t0'], e['tipo']
            if tipo == 'monton':
                ruido(sfx, t0, 0.05, 0.10, 2500); nota(sfx, t0, 500, 0.04, 'triangle', 0.25, hasta=900)
            elif tipo == 'aparece':
                paso = e['dur'] * 0.9 / len(e['vs'])
                for i, v in enumerate(e['vs']):
                    nota(sfx, t0 + i * paso, self.tono(v), 0.03, 'square', 0.07)
            elif tipo == 'regla':
                nota(sfx, t0, 880, 0.03, 'triangle', 0.16); nota(sfx, t0 + 0.05, 1046, 0.03, 'triangle', 0.14)
            elif tipo == 'pisos':   # una nota por piso, cuando destella (el del gancho: cuatro)
                for p in range(4):
                    nota(sfx, t0 + (p + 0.3) * e['dur'] / 4.6, 523 * 2 ** (p * 4 / 12), 0.07, 'square', 0.11)
            elif tipo in ('hijos', 'padre_de'):
                nota(sfx, t0, 720, 0.03, 'triangle', 0.2); nota(sfx, t0 + 0.08, 960 if tipo == 'hijos' else 540, 0.04, 'triangle', 0.18)
            elif tipo == 'push':
                nota(sfx, t0, 660, 0.06, 'square', 0.13); nota(sfx, t0 + 0.06, 990, 0.08, 'square', 0.13)
            elif tipo in ('subir', 'bajar', 'invoca', 'izqder', 'padre'):
                nota(sfx, t0, 1046, 0.022, 'triangle', 0.15)
            elif tipo == 'cotejo':
                nota(sfx, t0, self.tono(e['va']), 0.045, 'square', 0.11)
                nota(sfx, t0 + 0.055, self.tono(e['vb']), 0.045, 'square', 0.11)
            elif tipo == 'elige':
                if e['vh'] is not None:
                    nota(sfx, t0, self.tono(e['vh']), 0.045, 'square', 0.1)
                    nota(sfx, t0 + 0.055, self.tono(e['vm']), 0.045, 'square', 0.1)
                else:
                    nota(sfx, t0, 1320, 0.012, 'triangle', 0.06)
            elif tipo == 'trueque':
                f = self.tono(e['v'])
                nota(sfx, t0, f * (0.75 if e['dir'] == 'sube' else 1.33), 0.11, 'square', 0.10, hasta=f)
                ruido(sfx, t0, 0.04, 0.10, 3000)
            elif tipo == 'avanza':
                nota(sfx, t0, 820, 0.02, 'triangle', 0.12)
            elif tipo == 'queda':
                nota(sfx, t0, 784, 0.05, 'square', 0.12); nota(sfx, t0 + 0.05, 1046, 0.07, 'square', 0.12)
            elif tipo == 'minimo':
                nota(sfx, t0, 720, 0.03, 'triangle', 0.2)
            elif tipo == 'quita':
                ruido(sfx, t0, 0.04, 0.10, 2500); nota(sfx, t0, 600, 0.05, 'triangle', 0.18, hasta=380)
            elif tipo == 'raiz':
                nota(sfx, t0, 380, 0.14, 'square', 0.10, hasta=900)
            elif tipo == 'regresa':
                salidos += 1
                nota(sfx, t0, R.tono_de(salidos), 0.09, 'square', 0.13)
        # el último que sale: la fanfarria de ganar
        ultimos = [e for e in self.eventos if e['tipo'] == 'regresa']
        if ultimos:
            t0 = ultimos[-1]['t0'] + 0.2
            for i, fr in enumerate([523, 659, 784, 1046]):
                nota(sfx, t0 + i * 0.08, fr, 0.08, 'square', 0.12)

    def sonido_ventanas(self, sfx):
        """La ventana que se abre; las filas de la tabla y la O buena («fruta»); heapsort; los usos; y el enlace."""
        for vista in ('cuenta', 'historia', 'usos'):
            if any(s['vista'] == vista for s in self.escenas):
                t0 = self.primera(vista)['t0']
                ruido(sfx, t0, 0.05, 0.12, 2500); nota(sfx, t0, 500, 0.04, 'triangle', 0.25, hasta=900)
        for i, ts in sorted(self.filas_t.items()):
            nota(sfx, ts, 660 * 2 ** (i / 4), 0.05, 'square', 0.12)
        if self.complejidad_t is not None:
            for i, fr in enumerate([880, 1174, 1568]):
                nota(sfx, self.complejidad_t + i * 0.05, fr, 0.07, 'triangle', 0.25)
        if any(s['vista'] == 'historia' for s in self.escenas):
            t0 = self.primera('historia')['t0']
            for j, dt in enumerate((0.25, 0.6, 1.1, 1.8)):
                nota(sfx, t0 + dt, 660 * 2 ** (j * 3 / 12), 0.05, 'square', 0.11)
        if any(s['vista'] == 'usos' for s in self.escenas):
            t0 = self.primera('usos')['t0']
            for j, dt in enumerate((0.25, 0.9, 1.5, 2.6)):
                nota(sfx, t0 + dt, 784 * 2 ** (j * 2 / 12), 0.05, 'square', 0.11)
        if any(s['vista'] == 'enlace' for s in self.escenas):   # 'start'
            t0 = self.primera('enlace')['t0']
            for i, fr in enumerate([440, 550, 660, 880]):
                nota(sfx, t0 + 0.1 + i * 0.07, fr, 0.07, 'square', 0.13)

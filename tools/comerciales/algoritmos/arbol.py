"""La vista de los árboles de «Algoritmos en pixel» (2-dic-2026; la estrenó el árbol binario de búsqueda): un árbol binario que
se dibuja nodo a nodo, de arriba abajo, con su raíz en medio.

FondoArbol hereda de renderizador.Fondo el editor con el código, la línea que corre y el enlace; no lleva los contadores de
siempre. El código puede ser de varias piezas (PIEZAS en el archivo del algoritmo: insertar, buscar, inorden…): no caben juntas
en el teléfono, así que el editor enseña la que pide cada renglón del guion con `codigo` (la última que se pidió, si no dice);
el editor mide lo de la pieza más larga, para que el dibujo no brinque al cambiar.

Abajo del código, un renglón con la variable (`valor = 7`, a la izquierda), la comparación que se hace ahora (`← 7 < 8`, en
medio: la flecha va del lado al que baja) y, a la derecha, cuántos nodos hay o el `pasos` de buscar (y lo que devuelve). Debajo,
el árbol: cada nodo, en el lugar que le da su camino desde la raíz (la mitad del ancho que le queda, a la izquierda o a la
derecha), así que meter uno nuevo nunca mueve a los demás. El que se compara, en amarillo; el camino, con marco cian; lo que una
búsqueda descarta, apagado; lo encontrado y lo que ya salió en el recorrido en orden, en verde; el hueco (null) al que se llega,
punteado. El recorrido en orden escribe su `salida` en el renglón de abajo.

El archivo del algoritmo (bst.py es el modelo) la pide con VISTA = 'arbol' y trae PIEZAS, ROTULOS por idioma, ORDENADOS y AVL
(las ventanas 'lista' y 'avl'), TABLA, COMPLEJIDAD, COMPLEJIDAD_LISTA y LEYENDA (la ventana 'cuenta'). Los renglones del guion
pueden decir en qué fracción de su escena pasa algo de las ventanas: `lineal` (la O(n) de la tabla) y `equilibra` (el AVL).

Los pasos (todos llevan `lineas` y `color`, el tipo con el que se pinta su línea de código):
- arbol {chico?}: un árbol vacío (`chico`: nodos chicos, para uno de cinco pisos);
- brota {vs}: todos esos valores entran de prisa, uno tras otro (el gancho);
- inserta {v}: empieza insertar(raiz, v);
- baja {v, nodo, lado}: v se compara con nodo y baja a su `lado` ('izq' o 'der');
- cuelga {v, padre, lado}: llegó a un hueco: new Nodo(v), colgado de padre (o la raíz, sin padre);
- sube: return raiz, de vuelta hasta arriba;
- busca {v}: empieza buscar(raiz, v): pasos = 0;
- visita {nodo, pasos}: pasos++ en ese nodo;
- gira {v, nodo, lado}: no es: baja a su `lado`, y el otro lado se apaga entero;
- halla {v, nodo, pasos}: valor === nodo.valor: return pasos;
- nulo {v, padre, lado, devuelve}: el nodo es null: no está, return -pasos;
- recorre {nodo, padre, lado}: el recorrido en orden entra a ese nodo;
- vacio {padre, lado}: entra a un hijo null y regresa;
- anota {nodo}: salida.push(nodo.valor);
- entrega: return salida, con toda la salida.
"""
import renderizador as R
from renderizador import PAL, NEGRO, BLANCO, W, atari, en, mezcla, nota, ruido, suave, texto, tono_de

X0, X1 = 40, 1040
ABAJO = 1222                  # abajo del 1244 va la placa de LeIA
CABEZA = 62                   # el renglón de la variable, la comparación y los pasos
DX0 = 250                     # lo que se aparta de su padre un hijo de la raíz; cada piso, la mitad
PISOS = 5                     # de la raíz (0) al piso 4: el hueco de abajo del 4 también cabe
NODO = atari(10, 6)           # un nodo cualquiera (el azul de las barras)
LINEA = atari(0, 4)
TAM = {'grande': {'w': 88, 'h': 64, 'k': 4, 'g': 4}, 'chico': {'w': 48, 'h': 44, 'k': 2, 'g': 3}}


def miles(v, lang):
    return f'{v:,}'.replace(',', ' ' if lang == 'es' else ',')


class FondoArbol(R.Fondo):
    PARPADEA = None

    def columnas(self):
        return []

    # -------------------------------------------------- el editor con sus piezas
    def pintar_codigo(self):
        """Una capa por pieza del código; empieza con la del primer renglón del guion."""
        piezas = getattr(self.alg, 'PIEZAS', {'codigo': self.alg.CODIGO})
        self.capas = {}
        guardadas = self.lineas
        for nombre, codigo in piezas.items():
            self.lineas = en(codigo, self.lang).split('\n')
            largo = max(map(len, self.lineas))
            if R.CODIGO_X + 8 * R.K_CODIGO * largo > R.PANEL_X1 - 20:
                raise SystemExit(f'{nombre}: una línea mide {largo} caracteres: a 24 px caben {(R.PANEL_X1 - 20 - R.CODIGO_X) // 24}')
            if len(self.lineas) > len(guardadas):
                raise SystemExit(f'{nombre} tiene {len(self.lineas)} renglones: CODIGO tiene que ser la pieza más larga')
            self.capas[nombre] = super().pintar_codigo()
        self.lineas = guardadas
        # la pieza de cada escena: la que dice su renglón, o la de antes
        actual = next(iter(piezas))
        for s in self.escenas:
            actual = s['guion'].get('codigo', actual)
            if actual not in self.capas:
                raise SystemExit(f'el guion pide la pieza {actual!r}, que no está en PIEZAS')
            s['pieza'] = actual
        return self.capas[self.escenas[0]['pieza']]

    def cuadro(self, t, esc, e, st):
        self.capa_codigo, self.alfa_codigo = self.capas[esc['pieza']]
        return super().cuadro(t, esc, e, st)

    # -------------------------------------------------- las medidas
    def medidas(self):
        self.n = 0
        self.techo = self.panel_y1 + 16
        self.y_arbol = self.techo + CABEZA
        self.rot = {k: en(v, self.lang) for k, v in self.alg.ROTULOS.items()}
        self.ventanas['lista'] = self.lista
        self.ventanas['avl'] = self.avl
        self.momento = {}
        for s in self.escenas:
            for clave in ('lineal', 'equilibra'):
                if clave in s['guion'] and clave not in self.momento:
                    self.momento[clave] = s['t0'] + s['guion'][clave] * s['dur']

    def pintar_piso(self, im, d):
        pass

    def ventana(self, d, entra):
        """La que tapa el árbol: a todo lo ancho, como la del Juego de la vida."""
        x0, y0, x1, y1 = X0, self.techo - 4, X1, 1226
        y1 = y0 + round((y1 - y0) * entra)
        if y1 - y0 > 8:
            d.rectangle([x0, y0, x1, y1], fill=PAL['dgray'])
            d.rectangle([x0 + 4, y0 + 4, x1 - 4, y1 - 4], fill=NEGRO)
        return x0, y0, x1, y1

    # -------------------------------------------------- el estado
    def estado(self):
        st = super().estado()
        st.update({'tam': None, 'nodos': {}, 'hijos': {}, 'modo': None, 'izq': None, 'cmp': None, 'der': None,
                   'activo': None, 'camino': [], 'arista': None, 'hueco': None, 'apagados': set(), 'hallado': None,
                   'anotados': [], 'entrega': None, 'n': 0})
        return st

    def nuevo(self, st, v, padre, lado, t0):
        """Cuelga el nodo v de padre (o como raíz), en su lugar: la mitad de lo que le queda a ese piso."""
        if padre is None:
            x, piso = W / 2, 0
        else:
            p = st['nodos'][padre]; piso = p['piso'] + 1
            x = p['x'] + (DX0 / 2 ** p['piso']) * (-1 if lado == 'izq' else 1)
            assert st['hijos'][padre][lado] is None, (padre, lado)
            st['hijos'][padre][lado] = v
        assert piso < PISOS, v
        st['nodos'][v] = {'x': x, 'piso': piso, 'padre': padre, 'lado': lado, 't': t0}
        st['hijos'][v] = {'izq': None, 'der': None}

    def debajo(self, st, v):
        """v y todo lo que cuelga de él."""
        if v is None:
            return set()
        h = st['hijos'][v]
        return {v} | self.debajo(st, h['izq']) | self.debajo(st, h['der'])

    def aplicar(self, e, st):
        tipo, t0 = e['tipo'], e['t0']
        if tipo == 'arbol':
            st.update({'tam': TAM['chico' if e.get('chico') else 'grande'], 'nodos': {}, 'hijos': {}, 'modo': None,
                       'izq': None, 'cmp': None, 'der': None, 'activo': None, 'camino': [], 'arista': None,
                       'hueco': None, 'apagados': set(), 'hallado': None, 'anotados': [], 'entrega': None, 'n': 0})
        elif tipo == 'brota':   # uno tras otro en el 90 % del paso, cada uno por su camino
            paso = e['dur'] * 0.9 / len(e['vs'])
            for i, v in enumerate(e['vs']):
                padre, lado = self.lugar(st, v)
                self.nuevo(st, v, padre, lado, t0 + i * paso)
            st['n'] = len(st['nodos'])
        elif tipo == 'inserta':
            st.update({'modo': 'insertar', 'izq': f"valor = {e['v']}", 'cmp': None, 'activo': None, 'camino': [],
                       'arista': None, 'hueco': None, 'apagados': set(), 'hallado': None})
            st['der'] = (f"{self.rot['nodos']} {st['n']}", PAL['lgray'], -9)
        elif tipo == 'baja':
            st['activo'] = e['nodo']; st['camino'].append(e['nodo']); st['arista'] = (e['nodo'], e['lado'], t0)
            st['cmp'] = (self.comparacion(e['v'], e['nodo'], e['lado']), PAL['yellow'], t0)
        elif tipo == 'cuelga':
            self.nuevo(st, e['v'], e['padre'], e['lado'], t0)
            st['n'] += 1; st['activo'] = None
            st['cmp'] = ('new Nodo', PAL['lgreen'], t0)
            st['der'] = (f"{self.rot['nodos']} {st['n']}", PAL['lgray'], t0)
        elif tipo == 'sube':
            st['activo'] = None; st['arista'] = None; st['cmp'] = None
        elif tipo == 'busca':
            st.update({'modo': 'buscar', 'izq': f"valor = {e['v']}", 'cmp': None, 'activo': None, 'camino': [],
                       'arista': None, 'hueco': None, 'apagados': set(), 'hallado': None,
                       'der': ('pasos = 0', PAL['cyan'], -9)})
        elif tipo == 'visita':
            st['activo'] = e['nodo']; st['camino'].append(e['nodo']); st['cmp'] = None; st['arista'] = None
            st['der'] = (f"pasos = {e['pasos']}", PAL['cyan'], t0)
        elif tipo == 'gira':
            st['arista'] = (e['nodo'], e['lado'], t0)
            st['cmp'] = (self.comparacion(e['v'], e['nodo'], e['lado']), PAL['yellow'], t0)
            otro = st['hijos'][e['nodo']]['der' if e['lado'] == 'izq' else 'izq']
            st['apagados'] |= self.debajo(st, otro)
        elif tipo == 'halla':
            st['activo'] = None; st['hallado'] = (e['nodo'], t0)
            st['cmp'] = (f"{e['v']} === {e['nodo']}", PAL['lgreen'], t0)
            st['der'] = (f"return {e['pasos']}", PAL['lgreen'], t0)
        elif tipo == 'nulo':
            st['activo'] = None; st['hueco'] = (e['padre'], e['lado'], PAL['red'], t0)
            st['cmp'] = ('null', PAL['red'], t0)
            st['der'] = (f"return {e['devuelve']}", PAL['red'], t0)
        elif tipo == 'recorre':
            if st['modo'] != 'inorden':
                st.update({'modo': 'inorden', 'cmp': None, 'der': None, 'camino': [], 'apagados': set(), 'hallado': None,
                           'hueco': None, 'anotados': [], 'entrega': None})
            st['activo'] = e['nodo']; st['izq'] = f"nodo = {e['nodo']}"; st['hueco'] = None
            st['arista'] = (e['padre'], e['lado'], t0) if e['padre'] is not None else None
        elif tipo == 'vacio':
            st['activo'] = None; st['izq'] = 'nodo = null'
            st['hueco'] = (e['padre'], e['lado'], PAL['gray'], t0); st['arista'] = (e['padre'], e['lado'], t0)
        elif tipo == 'anota':
            st['activo'] = e['nodo']; st['izq'] = f"nodo = {e['nodo']}"; st['hueco'] = None; st['arista'] = None
            st['anotados'].append((e['nodo'], t0))
        elif tipo == 'entrega':
            st['activo'] = None; st['hueco'] = None; st['arista'] = None; st['entrega'] = t0; st['izq'] = None

    def lugar(self, st, v):
        """Dónde caería v si se insertara ahora: (padre, lado), o (None, None) si el árbol está vacío."""
        if not st['nodos']:
            return None, None
        x = next(k for k, nd in st['nodos'].items() if nd['padre'] is None)
        while True:
            lado = 'izq' if v < x else 'der'
            if st['hijos'][x][lado] is None:
                return x, lado
            x = st['hijos'][x][lado]

    def comparacion(self, v, nodo, lado):
        return f'← {v} < {nodo}' if lado == 'izq' else f'{v} > {nodo} →'

    # -------------------------------------------------- la geometría
    def piso_y(self, st, piso):
        """La orilla de arriba de los nodos de ese piso: los cinco pisos llenan lo que hay entre el renglón de arriba y LeIA."""
        h = st['tam']['h']
        return self.y_arbol + piso * (ABAJO - self.y_arbol - h) / (PISOS - 1)

    def hueco_xy(self, st, padre, lado):
        p = st['nodos'][padre]
        return p['x'] + (DX0 / 2 ** p['piso']) * (-1 if lado == 'izq' else 1), p['piso'] + 1

    # -------------------------------------------------- un cuadro
    def dibujo(self, im, d, t, e, st, cae=None, apagadas=False):
        if st['tam'] is None:
            return
        ver = (lambda c: mezcla(c, NEGRO, 0.75)) if apagadas else (lambda c: c)
        T = st['tam']
        vivos = {v: nd for v, nd in st['nodos'].items() if nd['t'] <= t}
        camino = set(st['camino'])
        anotados = {v: ta for v, ta in st['anotados'] if ta <= t}
        arista = st['arista'] if not apagadas else None
        # 1. las ramas
        for v, nd in vivos.items():
            if nd['padre'] is None:
                continue
            c = LINEA
            if v in camino and nd['padre'] in camino:
                c = PAL['cyan']
            if st['hallado'] and v == st['hallado'][0] and nd['padre'] in camino:
                c = PAL['cyan']
            if v in st['apagados']:
                c = mezcla(c, NEGRO, 0.65)
            if arista and arista[0] == nd['padre'] and arista[1] == nd['lado']:
                c = PAL['yellow']
            self.rama(d, st, vivos[nd['padre']], nd, ver(c))
        # 2. la rama encendida que va a un hueco, y el hueco punteado
        if arista and arista[0] is not None and st['hijos'][arista[0]][arista[1]] not in vivos:
            hx, hp = self.hueco_xy(st, arista[0], arista[1])
            color = st['hueco'][2] if st['hueco'] and st['hueco'][:2] == arista[:2] else PAL['yellow']
            self.rama(d, st, vivos[arista[0]], {'x': hx, 'piso': hp}, color)
            self.punteado(im, d, st, hx, hp, color)
        elif st['hueco'] and not apagadas:
            hx, hp = self.hueco_xy(st, st['hueco'][0], st['hueco'][1])
            self.punteado(im, d, st, hx, hp, st['hueco'][2])
        # 3. los nodos
        for v, nd in vivos.items():
            dt = t - nd['t']
            fondo, marco = NODO, None
            if v in anotados:
                fondo = PAL['lgreen']
            if st['hallado'] and v == st['hallado'][0]:
                fondo = PAL['lgreen'] if t - st['hallado'][1] > 0.12 else BLANCO
            elif v == st['activo'] and not apagadas and v not in anotados:
                fondo = PAL['yellow']
            elif v in camino:
                marco = PAL['cyan']
            if v in st['apagados']:
                fondo = mezcla(fondo, NEGRO, 0.68)
            if v in anotados and t - anotados[v] < 0.1:
                fondo = BLANCO
            if st['entrega'] is not None:
                orden = [x for x, _ in st['anotados']].index(v) if v in anotados else 0
                if 0 <= t - st['entrega'] - orden * 0.06 < 0.12:
                    fondo = BLANCO
            dy = 0
            if dt < 0.1:
                fondo = BLANCO
            if dt < 0.16:
                dy = -round(36 * (1 - suave(dt / 0.16)))
            self.nodo(im, d, st, nd['x'], self.piso_y(st, nd['piso']) + dy, v, ver(fondo), ver(marco) if marco else None)
        # 4. arriba: la variable, la comparación y los pasos (o cuántos nodos)
        y = self.techo + 14
        if st['izq']:
            texto(im, X0 + 4, y, st['izq'], ver(PAL['cyan']), 4)
        if st['cmp'] is not None:
            # en medio; si no cabe holgada entre la variable y los pasos («valor = 60  60 === 60  return 5»), se corre
            s, c, tc = st['cmp']
            izq_fin = X0 + 4 + 32 * len(st['izq'] or ''); der_ini = X1 - 4 - 32 * len(st['der'][0] if st['der'] else '')
            cx = min(max(W // 2, izq_fin + 48 + 16 * len(s)), der_ini - 48 - 16 * len(s))
            texto(im, cx, y, s, ver(BLANCO if t - tc < 0.1 else c), 4, 'm')
        if st['der'] is not None:
            s, c, tc = st['der']
            texto(im, X1 - 4, y, s, ver(BLANCO if t - tc < 0.1 else c), 4, 'r')
        # 5. abajo: la salida del recorrido en orden, en su lugar desde el principio (no se recorre al crecer)
        if st['modo'] == 'inorden':
            self.salida(im, t, st, ver)

    def rama(self, d, st, a, b, color):
        """La rama de un padre a su hijo, en escalones de pixel: de la orilla de abajo del padre a la de arriba del hijo."""
        T = st['tam']; g = T['g']
        xa, ya = a['x'], self.piso_y(st, a['piso']) + T['h'] - 2
        xb, yb = b['x'], self.piso_y(st, b['piso']) + 2
        pasos = int(max(abs(xb - xa), abs(yb - ya)) / g) + 1
        for i in range(pasos + 1):
            x = round(xa + (xb - xa) * i / pasos); y = round(ya + (yb - ya) * i / pasos)
            d.rectangle([x - g // 2, y - g // 2, x - g // 2 + g - 1, y - g // 2 + g - 1], fill=color)

    def nodo(self, im, d, st, cx, y, v, fondo, marco):
        """Un nodo: un bloque con bisel de pixel art y su valor."""
        T = st['tam']; w, h, k = T['w'], T['h'], T['k']
        x0, y0 = round(cx - w / 2), round(y); x1, y1 = x0 + w - 1, y0 + h - 1
        if marco is not None:
            d.rectangle([x0 - 6, y0 - 6, x1 + 6, y1 + 6], fill=marco)
            d.rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], fill=NEGRO)
        d.rectangle([x0, y0, x1, y1], fill=fondo)
        b = max(2, h // 16)
        d.rectangle([x0, y0, x1, y0 + b], fill=mezcla(fondo, BLANCO, 0.4))
        d.rectangle([x0, y0, x0 + b, y1], fill=mezcla(fondo, BLANCO, 0.25))
        d.rectangle([x0, y1 - b, x1, y1], fill=mezcla(fondo, NEGRO, 0.35))
        d.rectangle([x1 - b, y0, x1, y1], fill=mezcla(fondo, NEGRO, 0.35))
        texto(im, round(cx) + 1, (y0 + y1) / 2 - 4 * k + 1, str(v), mezcla(fondo, NEGRO, 0.85), k, 'm')

    def punteado(self, im, d, st, cx, piso, color):
        """El hueco: un marco punteado del tamaño de un nodo, con «null» adentro."""
        T = st['tam']; w, h = T['w'], T['h']
        x0, y0 = round(cx - w / 2), round(self.piso_y(st, piso)); x1, y1 = x0 + w - 1, y0 + h - 1
        for x in range(x0, x1, 12):
            d.rectangle([x, y0, min(x1, x + 5), y0 + 3], fill=color); d.rectangle([x, y1 - 3, min(x1, x + 5), y1], fill=color)
        for y in range(y0, y1, 12):
            d.rectangle([x0, y, x0 + 3, min(y1, y + 5)], fill=color); d.rectangle([x1 - 3, y, x1, min(y1, y + 5)], fill=color)
        texto(im, round(cx) + 1, (y0 + y1) / 2 - 7, 'null', color, 2, 'm')

    def salida(self, im, t, st, ver):
        """[1, 3, 4, …]: cada valor en su lugar del renglón final, y se escribe al hacer push."""
        final = self.alg.INORDEN_FINAL
        s = '[' + ', '.join(map(str, final)) + ']'
        k = 4; ancho = 8 * k * len(s); x = W // 2 - ancho // 2
        y = self.piso_y(st, PISOS - 1) + 14
        texto(im, X0 + 4, y - 44, 'salida', ver(PAL['gray']), 3)
        hechos = [(v, ta) for v, ta in st['anotados'] if ta <= t]
        pos = 0
        texto(im, x, y, '[', ver(PAL['lgray']), k)
        for i, v in enumerate(final):
            pos = 1 + sum(len(str(u)) + 2 for u in final[:i])
            if i < len(hechos):
                ta = hechos[i][1]
                c = BLANCO if t - ta < 0.12 else PAL['lgreen']
                if st['entrega'] is not None and 0 <= t - st['entrega'] - i * 0.06 < 0.12:
                    c = BLANCO
                texto(im, x + 8 * k * pos, y, str(v), ver(c), k)
                if i + 1 < len(final):
                    texto(im, x + 8 * k * (pos + len(str(v))), y, ',', ver(PAL['lgray']), k)
        if len(hechos) == len(final):
            texto(im, x + ancho - 8 * k, y, ']', ver(PAL['lgray']), k)

    # -------------------------------------------------- las ventanas
    def enlace(self, im, d, t, entra):
        """La de siempre, pero la ruta de la lección en dos renglones si no cabe en uno."""
        x0, y0, x1, y1 = self.ventana(d, entra)
        if entra < 1:
            return
        texto(im, W // 2, y0 + 60, self.r['leccion'], PAL['lgray'], 3, 'm')
        url = self.r['url']; w = 8 * 5 * len(url)
        d.rectangle([W // 2 - w // 2 - 36, y0 + 118, W // 2 + w // 2 + 35, y0 + 222], fill=PAL['cyan'])
        texto(im, W // 2, y0 + 150, url, NEGRO, 5, 'm')
        ruta = en(self.alg.RUTA, self.lang)
        if 24 * len(ruta) > (x1 - x0) - 60:
            corte = ruta.rstrip('/').rfind('/') + 1
            texto(im, W // 2, y0 + 262, ruta[:corte], PAL['cyan'], 3, 'm')
            texto(im, W // 2, y0 + 302, ruta[corte:], PAL['cyan'], 3, 'm')
            texto(im, W // 2, y0 + 366, self.r['gratis'], PAL['gray'], 3, 'm')
        else:
            texto(im, W // 2, y0 + 262, ruta, PAL['cyan'], 3, 'm')
            texto(im, W // 2, y0 + 318, self.r['gratis'], PAL['gray'], 3, 'm')

    def vara(self, y0):
        """Dónde va cada nodo de la lista torcida: en diagonal, de arriba a la izquierda a abajo a la derecha."""
        return [(110 + i * 118, y0 + 34 + i * 66) for i in range(len(self.alg.ORDENADOS))]

    def lista_tiempos(self):
        s = self.primera('lista'); n = len(self.alg.ORDENADOS)
        paso = s['dur'] * 0.7 / n
        return [s['t0'] + 0.3 + i * paso for i in range(n)], paso

    def nodo_chico(self, im, d, cx, y, v, fondo, marco=None):
        self.nodo(im, d, {'tam': {'w': 72, 'h': 52, 'k': 3, 'g': 4}}, cx, y, v, fondo, marco)

    def rama_libre(self, d, xa, ya, xb, yb, color, g=4):
        pasos = int(max(abs(xb - xa), abs(yb - ya)) / g) + 1
        for i in range(pasos + 1):
            x = round(xa + (xb - xa) * i / pasos); y = round(ya + (yb - ya) * i / pasos)
            d.rectangle([x - g // 2, y - g // 2, x - g // 2 + g - 1, y - g // 2 + g - 1], fill=color)

    def lista(self, im, d, t, entra):
        """Los mismos ocho, insertados ya ordenados: cada uno recorre toda la vara y cae a la derecha del último."""
        x0, y0, x1, y1 = self.ventana(d, entra)
        if entra < 1:
            return
        vals = self.alg.ORDENADOS; pos = self.vara(y0)
        llega, paso = self.lista_tiempos()
        texto(im, x1 - 40, y0 + 50, self.rot['ordenados'], PAL['gray'], 3, 'r')
        texto(im, x1 - 40, y0 + 96, ' '.join(map(str, vals)), BLANCO, 3, 'r')
        for i in range(1, len(vals)):
            if t >= llega[i]:
                (xa, ya), (xb, yb) = pos[i - 1], pos[i]
                self.rama_libre(d, xa, ya + 50, xb, yb + 2, LINEA)
        for i, v in enumerate(vals):
            if t < llega[i]:
                continue
            dt = t - llega[i]
            fondo = BLANCO if dt < 0.1 else NODO
            # el que viene bajando: antes de colgarse, pasa por todos los de arriba (uno por uno, en amarillo)
            sig = next((j for j in range(len(vals)) if t < llega[j]), None)
            if sig is not None and sig > 0:
                desde = llega[sig] - paso * 0.9
                if t >= desde:
                    k = min(sig - 1, int((t - desde) / (paso * 0.9 / sig)))
                    if i == k:
                        fondo = PAL['yellow']
            self.nodo_chico(im, d, pos[i][0], pos[i][1], v, fondo)
        fin = llega[-1] + 0.35
        if t >= fin:
            c = BLANCO if t - fin < 0.12 else PAL['red']
            texto(im, x1 - 40, y0 + 160, f"{self.rot['altura']} {len(vals)}", c, 4, 'r')
            texto(im, x0 + 40, y1 - 90, self.rot['lista'], c, 5)

    def avl(self, im, d, t, entra):
        """La vara se acomoda sola en un árbol de cuatro pisos: el que deja el AVL con los mismos ocho, en el mismo orden."""
        x0, y0, x1, y1 = self.ventana(d, entra)
        if entra < 1:
            return
        vals = self.alg.ORDENADOS; vara = dict(zip(vals, self.vara(y0)))
        forma = self.alg.AVL   # {valor: (padre, lado)}
        lugar = {}
        hondo = lambda v: 0 if forma[v][0] is None else 1 + hondo(forma[v][0])
        for v in sorted(vals, key=hondo):   # los padres antes que sus hijos
            padre, lado = forma[v]
            if padre is None:
                lugar[v] = (W / 2, 0)
            else:
                px, pp = lugar[padre]
                lugar[v] = (px + (DX0 / 2 ** pp) * (-1 if lado == 'izq' else 1), pp + 1)
        destino = {v: (x, y0 + 40 + p * 100) for v, (x, p) in lugar.items()}
        te = self.momento.get('equilibra', 1e9)
        a = suave((t - te) / 0.9) if t >= te else 0.0
        xy = {v: (vara[v][0] + (destino[v][0] - vara[v][0]) * a, vara[v][1] + (destino[v][1] - vara[v][1]) * a) for v in vals}
        if a == 0:
            for i in range(1, len(vals)):
                (xa, ya), (xb, yb) = xy[vals[i - 1]], xy[vals[i]]
                self.rama_libre(d, xa, ya + 50, xb, yb + 2, LINEA)
        else:
            for v in vals:
                padre = forma[v][0]
                if padre is not None:
                    self.rama_libre(d, xy[padre][0], xy[padre][1] + 50, xy[v][0], xy[v][1] + 2, LINEA)
        for v in vals:
            fondo = NODO if a < 1 else PAL['lgreen']
            if a >= 1 and t - te - 0.9 < 0.12:
                fondo = BLANCO
            self.nodo_chico(im, d, xy[v][0], xy[v][1], v, fondo)
        alto = self.alg.AVL_ALTURA
        if a < 1:
            texto(im, x1 - 40, y0 + 50, f"{self.rot['altura']} {len(vals)}", PAL['red'], 4, 'r')
        else:
            c = BLANCO if t - te - 0.9 < 0.12 else PAL['lgreen']
            texto(im, x1 - 40, y0 + 50, f"{self.rot['altura']} {alto}", c, 4, 'r')
            tc = te + 1.1
            if t >= tc:
                c = BLANCO if t - tc < 0.12 else PAL['yellow']
                texto(im, W // 2, y1 - 120, self.rot['avl'], c, 6, 'm')
                texto(im, W // 2, y1 - 52, self.rot['autores'], PAL['lgray'], 3, 'm')

    def cuenta(self, im, d, t, entra):
        """Pasos en el peor caso: repartido contra en lista, y las dos O grandes."""
        x0, y0, x1, y1 = self.ventana(d, entra)
        if entra < 1:
            return
        tabla = self.alg.TABLA
        texto(im, W // 2, y0 + 44, en(tabla['titulo'], self.lang), PAL['lgray'], 3, 'm')
        der = tabla['derechas']; colores = [PAL[c] for c in tabla['colores']]
        for col, x in zip(tabla['columnas'], der):
            texto(im, x, y0 + 110, en(col, self.lang), PAL['gray'], 3, 'r')
        for i, fila in enumerate(tabla['filas']):
            if i in self.filas_t and t >= self.filas_t[i]:
                for v, x, c in zip(fila, der, colores):
                    texto(im, x, y0 + 170 + i * 74, miles(v, self.lang), BLANCO if t - self.filas_t[i] < 0.1 else c, 4, 'r')
        # cada O grande abajo de su columna, alineada a la derecha como los números
        if self.complejidad_t is not None and t >= self.complejidad_t:
            c = BLANCO if t - self.complejidad_t < 0.12 else PAL['lgreen']
            texto(im, der[1], y0 + 420, self.alg.COMPLEJIDAD, c, 5, 'r')
        tl = self.momento.get('lineal')
        if tl is not None and t >= tl:
            c = BLANCO if t - tl < 0.12 else PAL['red']
            texto(im, der[2], y0 + 420, self.alg.COMPLEJIDAD_LISTA, c, 5, 'r')
            texto(im, W // 2, y0 + 508, en(self.alg.LEYENDA, self.lang), PAL['yellow'], 3, 'm')

    # -------------------------------------------------- el sonido
    def sonido_pasos(self, sfx):
        """Cada nodo que se cuelga, «eat» de DC; al bajar, un blip (más grave a la izquierda que a la derecha);
        el que se encuentra, «win»; el null de una búsqueda, «perder»; y en el recorrido en orden, cada push una nota de la
        escala que sube: sale ordenado, y se oye."""
        rango = {}
        for e in self.eventos:
            t0, tipo = e['t0'], e['tipo']
            if tipo == 'arbol':
                ruido(sfx, t0, 0.05, 0.10, 2500); nota(sfx, t0, 500, 0.04, 'triangle', 0.25, hasta=900)
            elif tipo == 'brota':
                paso = e['dur'] * 0.9 / len(e['vs'])
                orden = sorted(e['vs'])
                for i, v in enumerate(e['vs']):
                    nota(sfx, t0 + i * paso, 330 * 2 ** (orden.index(v) / 15), 0.03, 'square', 0.07)
            elif tipo in ('inserta', 'busca'):
                nota(sfx, t0, 720, 0.03, 'triangle', 0.2)
            elif tipo in ('baja', 'gira'):
                f = 880 if e['lado'] == 'der' else 660
                nota(sfx, t0, f, 0.05, 'square', 0.1, hasta=f * 0.75)
            elif tipo == 'visita':
                nota(sfx, t0, 1046, 0.025, 'triangle', 0.18)
            elif tipo == 'cuelga':
                nota(sfx, t0, 660, 0.06, 'square', 0.13); nota(sfx, t0 + 0.06, 990, 0.08, 'square', 0.13)
            elif tipo == 'sube':
                nota(sfx, t0, 600, 0.04, 'triangle', 0.15, hasta=900)
            elif tipo == 'halla':
                for i, fr in enumerate([523, 659, 784, 1046, 784, 1046]):
                    nota(sfx, t0 + 0.05 + i * 0.08, fr, 0.08, 'square', 0.13)
            elif tipo == 'nulo':
                for i, fr in enumerate([440, 392, 330, 262]):
                    nota(sfx, t0 + 0.05 + i * 0.1, fr, 0.12, 'square', 0.11)
            elif tipo == 'recorre':
                nota(sfx, t0, 820, 0.02, 'triangle', 0.14)
            elif tipo == 'vacio':
                nota(sfx, t0, 1320, 0.012, 'triangle', 0.06)
            elif tipo == 'anota':
                i = rango.setdefault('i', 0); rango['i'] += 1
                nota(sfx, t0, tono_de(i + 1), 0.09, 'square', 0.13)
            elif tipo == 'entrega':
                for i in range(len(self.alg.INORDEN_FINAL)):
                    nota(sfx, t0 + i * 0.06, tono_de(i + 1), 0.06, 'square', 0.1)
                for i, fr in enumerate([523, 659, 784, 1046]):
                    nota(sfx, t0 + 0.55 + i * 0.08, fr, 0.08, 'square', 0.12)

    def sonido_ventanas(self, sfx):
        """La ventana que se abre; en la lista, un tic por cada nodo que recorre el que baja y un «pop» al colgarse; las filas
        de la tabla, la O buena («fruta») y la mala («perder»); el AVL que se acomoda; y el enlace."""
        for vista in ('lista', 'cuenta', 'avl'):
            if any(s['vista'] == vista for s in self.escenas):
                t0 = self.primera(vista)['t0']
                ruido(sfx, t0, 0.05, 0.12, 2500); nota(sfx, t0, 500, 0.04, 'triangle', 0.25, hasta=900)
        if any(s['vista'] == 'lista' for s in self.escenas):
            llega, paso = self.lista_tiempos()
            for i, tl in enumerate(llega):
                for j in range(i):
                    nota(sfx, tl - paso * 0.9 + j * paso * 0.9 / i, 1200, 0.015, 'triangle', 0.08)
                nota(sfx, tl, 520 * 2 ** (-i / 12), 0.05, 'square', 0.12)
        for i, ts in sorted(self.filas_t.items()):
            nota(sfx, ts, 660 * 2 ** (i / 4), 0.05, 'square', 0.12)
        if self.complejidad_t is not None:
            for i, fr in enumerate([880, 1174, 1568]):
                nota(sfx, self.complejidad_t + i * 0.05, fr, 0.07, 'triangle', 0.25)
        if 'lineal' in self.momento:
            for i, fr in enumerate([440, 392, 330, 262]):
                nota(sfx, self.momento['lineal'] + i * 0.1, fr, 0.12, 'square', 0.11)
        if 'equilibra' in self.momento:
            te = self.momento['equilibra']
            nota(sfx, te, 300, 0.8, 'triangle', 0.18, hasta=900)
            for i, fr in enumerate([523, 659, 784, 1046]):
                nota(sfx, te + 0.95 + i * 0.07, fr, 0.07, 'square', 0.12)
        if any(s['vista'] == 'enlace' for s in self.escenas):   # 'start'
            t0 = self.primera('enlace')['t0']
            for i, fr in enumerate([440, 550, 660, 880]):
                nota(sfx, t0 + 0.1 + i * 0.07, fr, 0.07, 'square', 0.13)

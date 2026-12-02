"""El árbol binario de búsqueda: «Algoritmos en pixel» / «LeIA enseña programación» (2-dic-2026, para el 6-dic). El formato está
explicado en burbuja.py y la vista, en arbol.py: el árbol que se dibuja nodo a nodo, la comparación de cada paso y el camino.

El gancho es un árbol de 31 nodos que brota en un segundo y encuentra el 60 en 5 pasos, apagando la mitad que descarta en cada
uno («un millón, 20 pasos»). Luego el programa de verdad, el de la lección: insertar 8, 3, 10, 1, 6, 14, 4 y 7 (el árbol del
dibujo de la lección), con el 7 despacio (menor que 8, mayor que 3, mayor que 6: a la derecha del 6); buscar el 7 (4 pasos; el
10 y el 14 ni se miran) y el 5 (llega a un hueco: devuelve -4); y el recorrido en orden, que sale [1, 3, 4, 6, 7, 8, 10, 14].
Después, los mismos ocho metidos ya ordenados, que hacen una lista de 8 pisos; la tabla de pasos en el peor caso (repartido
contra en lista, hasta un millón: 20 contra 1 000 000) y el AVL, que se equilibra solo.

El código es el de la lección «Buscar e insertar en un BST» (src/lib/aprende/estructuras/u08-arboles-de-busqueda.ts), en tres
piezas que el editor enseña por turnos (no caben juntas en el teléfono): insertar (de BASE), buscar y inorden (INORDEN), con las
mismas palabras y en el mismo orden; los renglones que pasan de 38 letras van partidos y sin los comentarios. Lo que se ve lo
calculan insertar(), buscar() e inorden() de aquí, que hacen lo mismo que las piezas; y además las piezas TAL COMO SE VEN, con la
clase Nodo de la lección, se corren en Node y tienen que dar el mismo árbol, los mismos pasos y la misma salida.

Los hechos: el AVL es de Adelson-Velski y Landis, de 1962, y fue el primer árbol de búsqueda que se equilibra solo (Wikipedia en
inglés, «AVL tree», y en español, «Árbol AVL»; consultadas el 2-dic-2026). La forma del AVL de la ventana la calcula avl() de
aquí, con las rotaciones de siempre, al insertar los ocho en orden.
"""
import json, math, shutil, subprocess

CLAVE = 'bst'
VISTA = 'arbol'
TITULO = {'es': 'ÁRBOL BINARIO DE BÚSQUEDA', 'en': 'BINARY SEARCH TREE'}
EPISODIO = {'es': 'Árbol binario de búsqueda', 'en': 'Binary search tree'}   # el lema de la tarjeta final (caben 26 letras)
ARCHIVO = 'bst.js'
# la lección no está en /aprende/algoritmos, sino en el curso de estructuras de datos (comprobadas el 2-dic: 200)
RUTA = {'es': '/aprende/estructuras-de-datos/bst-buscar-insertar', 'en': '/en/learn/estructuras-de-datos/bst-buscar-insertar'}

# Las de la lección: insertar es el de BASE; buscar, el del segundo programa; inorden, INORDEN. Si cambia una, cambia la otra.
# Allá `if (raiz === null) return new Nodo(valor);` y las dos ramas de insertar van en un renglón (hasta 66 letras) y aquí
# partidos; lo mismo el `if` y el `nodo = …` de buscar. revisar-codigo.py comprueba que cada pieza esté en la lección.
PIEZAS = {
    'insertar': '''function insertar(raiz, valor) {
  if (raiz === null)
    return new Nodo(valor);
  if (valor < raiz.valor)
    raiz.izq =
      insertar(raiz.izq, valor);
  else if (valor > raiz.valor)
    raiz.der =
      insertar(raiz.der, valor);
  return raiz;
}''',
    'buscar': '''function buscar(raiz, valor) {
  let nodo = raiz, pasos = 0;
  while (nodo !== null) {
    pasos++;
    if (valor === nodo.valor)
      return pasos;
    nodo = valor < nodo.valor
      ? nodo.izq : nodo.der;
  }
  return -pasos;
}''',
    'inorden': '''function inorden(nodo, salida = []) {
  if (nodo === null) return salida;
  inorden(nodo.izq, salida);
  salida.push(nodo.valor);
  inorden(nodo.der, salida);
  return salida;
}''',
}
CODIGO = PIEZAS['insertar']   # la más larga (11 renglones, como buscar): el editor mide eso
# la clase de la lección (BASE), que no sale en el vídeo: sólo para correr las piezas en Node
NODO_JS = '''class Nodo {
  constructor(valor) {
    this.valor = valor;
    this.izq = null;
    this.der = null;
  }
}'''

ARREGLO = []
VARIABLE = ('', 'valor', '{}')   # sin contadores de los de siempre: la vista lleva los suyos
ROTULOS = {'nodos': {'es': 'NODOS', 'en': 'NODES'},
           'ordenados': {'es': 'LLEGAN ORDENADOS:', 'en': 'SORTED INPUT:'},
           'altura': {'es': 'ALTURA', 'en': 'HEIGHT'},
           'lista': {'es': 'UNA LISTA', 'en': 'A LIST'},
           'avl': 'AVL · 1962',
           'autores': {'es': 'ADELSON-VELSKII Y LANDIS', 'en': 'ADELSON-VELSKY AND LANDIS'}}

VALORES = [8, 3, 10, 1, 6, 14, 4, 7]   # los de la lección, en su orden
# el gancho: 31 números en el orden que deja el árbol parejo (la mitad primero), y uno de abajo para buscar
GANCHO_DATOS = [3, 5, 8, 11, 14, 17, 19, 22, 25, 28, 31, 33, 36, 40, 42, 45, 47, 51, 54, 58, 60, 63, 67, 70, 72, 75, 79, 83,
                86, 90, 94]
GANCHO_BUSCA = 60


class Nodo:
    def __init__(self, valor):
        self.valor = valor; self.izq = None; self.der = None


def insertar(raiz, valor, ev, padre=None, lado=None):
    """Lo mismo que PIEZAS['insertar'], y en `ev` lo que hace cada llamada: baja (compara y se llama con un hijo) o cuelga."""
    if raiz is None:
        ev.append({'tipo': 'cuelga', 'v': valor, 'padre': padre, 'lado': lado})
        return Nodo(valor)
    if valor < raiz.valor:
        ev.append({'tipo': 'baja', 'v': valor, 'nodo': raiz.valor, 'lado': 'izq'})
        raiz.izq = insertar(raiz.izq, valor, ev, raiz.valor, 'izq')
    elif valor > raiz.valor:
        ev.append({'tipo': 'baja', 'v': valor, 'nodo': raiz.valor, 'lado': 'der'})
        raiz.der = insertar(raiz.der, valor, ev, raiz.valor, 'der')
    return raiz


def buscar(raiz, valor, ev):
    """Lo mismo que PIEZAS['buscar']: cada vuelta del while, visita (pasos++) y halla o gira; al salir, nulo."""
    nodo, pasos, padre, lado = raiz, 0, None, None
    while nodo is not None:
        pasos += 1
        ev.append({'tipo': 'visita', 'nodo': nodo.valor, 'pasos': pasos})
        if valor == nodo.valor:
            ev.append({'tipo': 'halla', 'v': valor, 'nodo': nodo.valor, 'pasos': pasos})
            return pasos
        padre, lado = nodo.valor, ('izq' if valor < nodo.valor else 'der')
        ev.append({'tipo': 'gira', 'v': valor, 'nodo': nodo.valor, 'lado': lado})
        nodo = nodo.izq if valor < nodo.valor else nodo.der
    ev.append({'tipo': 'nulo', 'v': valor, 'padre': padre, 'lado': lado, 'devuelve': -pasos})
    return -pasos


def inorden(nodo, salida, ev, padre=None, lado=None):
    """Lo mismo que PIEZAS['inorden']: entra (recorre o vacio), la izquierda, push (anota) y la derecha."""
    if nodo is None:
        ev.append({'tipo': 'vacio', 'padre': padre, 'lado': lado})
        return salida
    ev.append({'tipo': 'recorre', 'nodo': nodo.valor, 'padre': padre, 'lado': lado})
    inorden(nodo.izq, salida, ev, nodo.valor, 'izq')
    salida.append(nodo.valor)
    ev.append({'tipo': 'anota', 'nodo': nodo.valor})
    inorden(nodo.der, salida, ev, nodo.valor, 'der')
    return salida


def armar(valores):
    raiz = None
    for v in valores:
        raiz = insertar(raiz, v, [])
    return raiz


def forma(n):
    return None if n is None else [n.valor, forma(n.izq), forma(n.der)]


def altura(n):
    """La de la lección (nodos del camino más largo), sin recursión: la lista de un millón no cabría en la pila de Python."""
    h, piso = 0, [n] if n else []
    while piso:
        h += 1; piso = [c for x in piso for c in (x.izq, x.der) if c is not None]
    return h


def meter(raiz, v):
    """insertar() sin recursión, para la tabla (la lista de mil se hunde mil llamadas): el mismo árbol."""
    nuevo = Nodo(v)
    if raiz is None:
        return nuevo
    x = raiz
    while True:
        if v < x.valor:
            if x.izq is None:
                x.izq = nuevo; return raiz
            x = x.izq
        elif v > x.valor:
            if x.der is None:
                x.der = nuevo; return raiz
            x = x.der
        else:
            return raiz


def parejo(datos):
    """Los datos ordenados en el orden que deja el árbol parejo: la mitad primero, y luego las mitades de cada lado, piso por piso."""
    orden, cola = [], [(0, len(datos) - 1)]
    while cola:
        a, b = cola.pop(0)
        if a <= b:
            m = (a + b) // 2; orden.append(datos[m]); cola += [(a, m - 1), (m + 1, b)]
    return orden


def avl(valores):
    """El AVL de siempre (rotaciones simples y dobles) al insertar `valores` en ese orden: {valor: (padre, lado)} y su altura."""
    class A:
        def __init__(s, v):
            s.valor, s.izq, s.der, s.h = v, None, None, 1
    h = lambda n: n.h if n else 0
    def arregla(n):
        n.h = 1 + max(h(n.izq), h(n.der))
        return n
    def rot_der(y):
        x = y.izq; y.izq = x.der; x.der = y; arregla(y); return arregla(x)
    def rot_izq(x):
        y = x.der; x.der = y.izq; y.izq = x; arregla(x); return arregla(y)
    def mete(n, v):
        if n is None:
            return A(v)
        if v < n.valor:
            n.izq = mete(n.izq, v)
        else:
            n.der = mete(n.der, v)
        arregla(n); b = h(n.izq) - h(n.der)
        if b > 1:
            if v > n.izq.valor:
                n.izq = rot_izq(n.izq)
            return rot_der(n)
        if b < -1:
            if v < n.der.valor:
                n.der = rot_der(n.der)
            return rot_izq(n)
        return n
    raiz = None
    for v in valores:
        raiz = mete(raiz, v)
    lugar = {}
    def recorre(n, padre, lado):
        if n:
            lugar[n.valor] = (padre, lado)
            assert abs(h(n.izq) - h(n.der)) <= 1
            recorre(n.izq, n.valor, 'izq'); recorre(n.der, n.valor, 'der')
    recorre(raiz, None, None)
    return lugar, raiz.h


# ---------------------------------------------------------------- lo que se dice, comprobado
RAIZ = armar(VALORES)
assert forma(RAIZ) == [8, [3, [1, None, None], [6, [4, None, None], [7, None, None]]], [10, None, [14, None, None]]]
INORDEN_FINAL = inorden(RAIZ, [], [])
assert INORDEN_FINAL == sorted(VALORES) == [1, 3, 4, 6, 7, 8, 10, 14]
assert altura(RAIZ) == 4
_ev = []
assert buscar(RAIZ, 7, _ev) == 4 and [e['nodo'] for e in _ev if e['tipo'] == 'visita'] == [8, 3, 6, 7]   # «el 7, en 4 pasos»
assert not {10, 14} & {e['nodo'] for e in _ev if e['tipo'] == 'visita'}                               # «el 10 y el 14 ni se miran»
_ev = []
assert buscar(RAIZ, 5, _ev) == -4 and _ev[-1]['padre'] == 4 and _ev[-1]['lado'] == 'der'               # «no está: devuelve -4»
for _v in range(0, 17):   # cada búsqueda encuentra lo que está (en tantos pasos como su piso + 1) y no lo que no está
    _ev = []; _p = buscar(RAIZ, _v, _ev)
    assert (_p > 0) == (_v in VALORES)
    assert abs(_p) == sum(e['tipo'] == 'visita' for e in _ev)                                           # los pasos dibujados
    assert sum(e['tipo'] == 'gira' for e in _ev) == abs(_p) - (_p > 0)
_ev = []   # el 7 despacio: menor que 8, mayor que 3, mayor que 6; y cuelga a la derecha del 6
insertar(armar(VALORES[:-1]), 7, _ev)
assert [(e['nodo'], e['lado']) for e in _ev if e['tipo'] == 'baja'] == [(8, 'izq'), (3, 'der'), (6, 'der')]
assert _ev[-1] == {'tipo': 'cuelga', 'v': 7, 'padre': 6, 'lado': 'der'}
# el gancho: 31 parejos, cinco pisos, y el 60 en 5 pasos
GANCHO_ORDEN = parejo(GANCHO_DATOS)
GANCHO_RAIZ = armar(GANCHO_ORDEN)
assert len(set(GANCHO_DATOS)) == 31 and GANCHO_DATOS == sorted(GANCHO_DATOS) and altura(GANCHO_RAIZ) == 5
assert inorden(GANCHO_RAIZ, [], []) == GANCHO_DATOS
assert buscar(GANCHO_RAIZ, GANCHO_BUSCA, []) == 5
# la lista: los mismos ocho, ya ordenados, hacen una vara de 8 pisos; el AVL los deja en 4
ORDENADOS = sorted(VALORES)
assert altura(armar(ORDENADOS)) == 8 and forma(armar(ORDENADOS))[1] is None
AVL, AVL_ALTURA = avl(ORDENADOS)
assert AVL_ALTURA == 4 and set(AVL) == set(ORDENADOS)
assert AVL == {6: (None, None), 3: (6, 'izq'), 1: (3, 'izq'), 4: (3, 'der'), 8: (6, 'der'), 7: (8, 'izq'), 10: (8, 'der'),
               14: (10, 'der')}
# la tabla: pasos en el peor caso = la altura; repartido es ⌈log₂(n + 1)⌉, en lista es n
for _n in (8, 15, 100, 1000):
    _par, _ord = None, None
    for _v in parejo(list(range(_n))):
        _par = meter(_par, _v)
    for _v in range(_n):
        _ord = meter(_ord, _v)
    assert altura(_par) == math.ceil(math.log2(_n + 1)) and altura(_ord) == _n, _n
for _vs in (VALORES, GANCHO_ORDEN, ORDENADOS):   # meter() hace el mismo árbol que insertar()
    _r = None
    for _v in _vs:
        _r = meter(_r, _v)
    assert forma(_r) == forma(armar(_vs))
TABLA = {'titulo': {'es': 'PASOS EN EL PEOR CASO', 'en': 'STEPS IN THE WORST CASE'},
         'columnas': ['N', {'es': 'REPARTIDO', 'en': 'BALANCED'}, {'es': 'EN LISTA', 'en': 'AS A LIST'}],
         'filas': [[8, altura(RAIZ), altura(armar(ORDENADOS))]] +
                  [[n, math.ceil(math.log2(n + 1)), n] for n in (1000, 1_000_000)],
         'derechas': [370, 680, 1000], 'colores': ['white', 'lgreen', 'orange']}
assert TABLA['filas'] == [[8, 4, 8], [1000, 10, 1000], [1_000_000, 20, 1_000_000]]   # «un millón, 20 pasos»
COMPLEJIDAD = 'O(log n)'
COMPLEJIDAD_LISTA = 'O(n)'
LEYENDA = {'es': 'BUSCAR CUESTA LA ALTURA: O(h)', 'en': 'SEARCHING COSTS THE HEIGHT: O(h)'}


def _en_node():
    """Las piezas tal como se ven, con la clase Nodo de la lección, corridas en Node: el mismo árbol, los mismos pasos, la
    misma salida que lo que se dibuja."""
    node = shutil.which('node') or '/usr/local/bin/node'
    prog = '\n\n'.join([NODO_JS, PIEZAS['insertar'], PIEZAS['buscar'], PIEZAS['inorden'], f'''
const forma = (n) => n === null ? null : [n.valor, forma(n.izq), forma(n.der)];
let raiz = null;
for (const v of {json.dumps(VALORES)}) raiz = insertar(raiz, v);
let gancho = null;
for (const v of {json.dumps(GANCHO_ORDEN)}) gancho = insertar(gancho, v);
const busq = {{}};
for (let v = 0; v <= 16; v++) busq[v] = buscar(raiz, v);
console.log(JSON.stringify({{forma: forma(raiz), gancho: forma(gancho), g: buscar(gancho, {GANCHO_BUSCA}), busq,
  inorden: inorden(raiz)}}));'''])
    r = subprocess.run([node, '-'], input=prog, capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


_js = _en_node()
assert _js['forma'] == forma(RAIZ) and _js['gancho'] == forma(GANCHO_RAIZ) and _js['g'] == 5
assert _js['inorden'] == INORDEN_FINAL
assert all(_js['busq'][str(v)] == buscar(RAIZ, v, []) for v in range(17))


def pasos(_):
    # el gancho: el árbol de 31 brota y encuentra el 60 (sin resaltar código: en el editor está insertar)
    yield {'tipo': 'arbol', 'chico': True, 'lineas': [], 'color': 'caso', 'peso': 0.1}
    yield {'tipo': 'brota', 'vs': GANCHO_ORDEN, 'lineas': [], 'color': 'caso', 'peso': 2.4}
    yield {'tipo': 'busca', 'v': GANCHO_BUSCA, 'lineas': [], 'color': 'lee', 'peso': 0.2}
    ev = []
    buscar(armar(GANCHO_ORDEN), GANCHO_BUSCA, ev)
    for e in ev:
        yield dict(e, lineas=[], color='lee', peso={'visita': 0.22, 'gira': 0.3, 'halla': 1.3}[e['tipo']])
    # el programa de verdad: insertar
    yield {'tipo': 'arbol', 'lineas': [], 'color': 'caso', 'peso': 1.6}
    raiz = None
    for v in VALORES:
        lento = v in (3, 10, 7)        # los que nombra LeIA, despacio; el 8 también, pero sólo cuelga
        yield {'tipo': 'inserta', 'v': v, 'lineas': [1], 'color': 'lee', 'peso': 0.6 if lento or v == 8 else 0.3}
        ev = []
        raiz = insertar(raiz, v, ev)
        for e in ev:
            if e['tipo'] == 'baja':
                izq = e['lado'] == 'izq'
                lineas = ([2, 4, 6] if izq else [2, 4, 7, 9]) if lento else ([4, 6] if izq else [7, 9])
                yield dict(e, lineas=lineas, color='compara', peso=1.2 if lento else 0.6)
            else:
                yield dict(e, lineas=[2, 3], color='mete', peso=1.4 if lento or v == 8 else 0.6)
        if len(ev) > 1:   # las llamadas de arriba devuelven su raiz
            yield {'tipo': 'sube', 'lineas': [10], 'color': 'pasada', 'peso': 0.3 if lento else 0.15}
    # buscar el 7 y el 5
    for v in (7, 5):
        yield {'tipo': 'busca', 'v': v, 'lineas': [2], 'color': 'lee', 'peso': 0.6}
        ev = []
        buscar(raiz, v, ev)
        for e in ev:
            t = e['tipo']
            yield dict(e, lineas={'visita': [3, 4], 'gira': [5, 7, 8], 'halla': [5, 6], 'nulo': [3, 10]}[t],
                       color={'visita': 'lee', 'gira': 'compara', 'halla': 'resultado', 'nulo': 'mal'}[t])
    # el recorrido en orden
    ev = []
    inorden(raiz, [], ev)
    for e in ev:
        t = e['tipo']
        if t in ('recorre', 'vacio'):
            lineas = [1, 2] if e['padre'] is None else ([3, 2] if e['lado'] == 'izq' else [5, 2])
            yield dict(e, lineas=lineas, color='lee' if t == 'recorre' else 'linea')
        else:
            yield dict(e, lineas=[4], color='mete')
    yield {'tipo': 'entrega', 'lineas': [6], 'color': 'resultado'}


# cuántos pasos lleva cada renglón del guion
_EV = list(pasos(None))
_ARBOL = [i for i, e in enumerate(_EV) if e['tipo'] == 'arbol']
_INS = {e['v']: i for i, e in enumerate(_EV) if e['tipo'] == 'inserta'}
_BUSCA = [i for i, e in enumerate(_EV) if e['tipo'] == 'busca']
_RECORRE = next(i for i, e in enumerate(_EV) if e['tipo'] == 'recorre')
TROZOS = [_ARBOL[1],                    # el gancho
          _INS[3] - _ARBOL[1],          # el árbol vacío y el 8, la raíz
          _INS[1] - _INS[3],            # el 3 a la izquierda, el 10 a la derecha
          _INS[7] - _INS[1],            # el 1, el 6, el 14 y el 4
          _BUSCA[1] - _INS[7],          # el 7, despacio
          _BUSCA[2] - _BUSCA[1],        # buscar el 7
          _RECORRE - _BUSCA[2],         # buscar el 5
          len(_EV) - _RECORRE]          # el recorrido en orden
assert sum(TROZOS) == len(_EV)
assert _EV[_BUSCA[1]]['v'] == 7 and _EV[_BUSCA[2]]['v'] == 5 and _EV[_RECORRE - 1]['tipo'] == 'nulo'
assert [e['nodo'] for e in _EV[_BUSCA[1]:_BUSCA[2]] if e['tipo'] == 'visita'] == [8, 3, 6, 7]

CUENTA = {'filas': [(0, 0.03), (1, 0.14), (2, 0.26)], 'complejidad': 0.5, 'lineal': 0.86}

GUION = {'es': [
    {'pasos': TROZOS[0], 'cara': 'sorpresa', 'dice': 'Un millón de números, y encuentras cualquiera en 20 pasos. ¿Cómo?',
     'voz': 'Un millón de números, y encuentras cualquiera en veinte pasos. ¿Cómo?'},
    {'pasos': TROZOS[1], 'cara': 'pensando', 'dice': 'Con un árbol binario de búsqueda. El 8 entra primero: es la raíz.',
     'voz': 'Con un árbol binario de búsqueda. El ocho entra primero: es la raíz.'},
    {'pasos': TROZOS[2], 'cara': 'feliz', 'dice': 'La regla: el 3 es menor, a la izquierda; el 10 es mayor, a la derecha.',
     'voz': 'La regla: el tres es menor, a la izquierda; el diez es mayor, a la derecha.'},
    {'pasos': TROZOS[3], 'cara': 'normal', 'dice': 'Cada uno compara y baja hasta un hueco vacío: ahí se queda.'},
    {'pasos': TROZOS[4], 'cara': 'pensando', 'dice': 'El 7: menor que 8, mayor que 3, mayor que 6: a la derecha del 6.',
     'voz': 'El siete: menor que ocho, mayor que tres, mayor que seis: a la derecha del seis.'},
    {'pasos': TROZOS[5], 'codigo': 'buscar', 'cara': 'feliz', 'dice': 'Buscar es igual: el 7, en 4 pasos; el 10 y el 14 ni se miran.',
     'voz': 'Buscar es igual: el siete, en cuatro pasos; el diez y el catorce ni se miran.'},
    {'pasos': TROZOS[6], 'cara': 'sorpresa', 'dice': '¿Y el 5? Llega a un hueco vacío: no está. Devuelve -4.',
     'voz': '¿Y el cinco? Llega a un hueco vacío: no está. Devuelve menos cuatro.'},
    {'pasos': TROZOS[7], 'codigo': 'inorden', 'cara': 'feliz', 'dice': 'Y en orden, izquierda, nodo y derecha, sale ordenado.'},
    {'vista': 'lista', 'codigo': 'insertar', 'cara': 'sorpresa',
     'dice': 'Pero si llegan ya ordenados, todos caen a la derecha: es una lista.'},
    {'vista': 'cuenta', 'codigo': 'buscar', **CUENTA, 'cara': 'pensando',
     'dice': 'Repartido, un millón son 20 pasos: O(log n). En lista, un millón: O(n).',
     'voz': 'Repartido, un millón son veinte pasos: o de log ene. En lista, un millón, o de ene.'},
    {'vista': 'avl', 'equilibra': 0.3, 'cara': 'normal',
     'dice': 'Por eso hay árboles que se equilibran solos, como el AVL, de 1962.',
     'voz': 'Por eso hay árboles que se equilibran solos, como el a ve ele, de mil novecientos sesenta y dos.'},
    {'vista': 'enlace', 'cara': 'guino', 'dice': 'Pruébalo tú en la lección: ayotl.dev/aprende',
     'voz': 'Pruébalo tú en la lección: áyotl punto dev, diagonal aprende.'},
    {'final': True, 'cara': 'guino', 'dice': '¿Ya estás suscrito? Síguenos para más.'},
], 'en': [
    {'pasos': TROZOS[0], 'cara': 'sorpresa', 'dice': 'A million numbers, and you find any of them in 20 steps. How?',
     'voz': 'A million numbers, and you find any of them in twenty steps. How?'},
    {'pasos': TROZOS[1], 'cara': 'pensando', 'dice': "With a binary search tree. 8 goes in first: it's the root.",
     'voz': "With a binary search tree. Eight goes in first: it's the root."},
    {'pasos': TROZOS[2], 'cara': 'feliz', 'dice': 'The rule: 3 is smaller, so left; 10 is bigger, so right.',
     'voz': 'The rule: three is smaller, so left; ten is bigger, so right.'},
    {'pasos': TROZOS[3], 'cara': 'normal', 'dice': "Each one compares and goes down to an empty gap: that's its spot."},
    {'pasos': TROZOS[4], 'cara': 'pensando', 'dice': '7: smaller than 8, bigger than 3, bigger than 6: right of 6.',
     'voz': 'Seven: smaller than eight, bigger than three, bigger than six: right of six.'},
    {'pasos': TROZOS[5], 'codigo': 'buscar', 'cara': 'feliz', 'dice': 'Searching is the same: 7 shows up in 4 steps, and 10 and 14 are never looked at.',
     'voz': 'Searching is the same: seven shows up in four steps, and ten and fourteen are never looked at.'},
    {'pasos': TROZOS[6], 'cara': 'sorpresa', 'dice': "And 5? It reaches an empty gap: it's not there. It returns -4.",
     'voz': "And five? It reaches an empty gap: it's not there. It returns minus four."},
    {'pasos': TROZOS[7], 'codigo': 'inorden', 'cara': 'feliz', 'dice': 'Walk it in order, left, node, right, and it comes out sorted.'},
    {'vista': 'lista', 'codigo': 'insertar', 'cara': 'sorpresa',
     'dice': "But if they arrive already sorted, they all fall to the right: it's a list."},
    {'vista': 'cuenta', 'codigo': 'buscar', **CUENTA, 'cara': 'pensando',
     'dice': 'Balanced, a million is 20 steps: O(log n). As a list, a million: O(n).',
     'voz': 'Balanced, a million is twenty steps: O of log n. As a list, a million: O of n.'},
    {'vista': 'avl', 'equilibra': 0.3, 'cara': 'normal',
     'dice': "That's why some trees balance themselves, like the AVL tree, from 1962.",
     'voz': "That's why some trees balance themselves, like the A V L tree, from nineteen sixty-two."},
    {'vista': 'enlace', 'cara': 'guino', 'dice': 'Try it yourself in the lesson: ayotl.dev/en/learn',
     'voz': 'Try it yourself in the lesson, at Ah-yotl dot dev.'},
    {'final': True, 'cara': 'guino', 'dice': 'Are you subscribed yet? Follow us for more.'},
]}

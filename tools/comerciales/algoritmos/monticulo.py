"""El montículo (heap): «Algoritmos en pixel» / «LeIA enseña programación» (3-dic-2026, para el 8-dic). El formato está
explicado en burbuja.py y la vista, en monton.py: el arreglo arriba (con sus índices) y, debajo, el árbol que guarda, los dos a
la vez y con el mismo color por piso.

El gancho es un arreglo de 14 que no está ordenado; entra un 3 al final y sube tres pisos, hasta quedar primero. Luego la regla
(cada padre es menor que sus hijos), los pisos guardados en el arreglo, los índices (los hijos de i en 2i + 1 y 2i + 2; su padre
en (i - 1) >> 1) y el programa de verdad, con los números de la lección: meter 5, 3, 8, 1, 9 y 2 (el 1 despacio: sube dos
veces); sacar el mínimo dos veces (el 8 baja un piso, el 9 baja dos) y sacar el resto, que sale ordenado (heapsort). Después,
por qué cuesta O(log n) (los pisos: un millón cabe en 20), de quién es y dónde se usa hoy.

El código es el de la lección «Un árbol guardado en un arreglo» (src/lib/aprende/estructuras/u09-monticulos.ts: SUBIR, BAJAR y
el meter y el sacar de METER_SACAR), en cuatro piezas que el editor enseña por turnos, como un depurador: meter llama a subir y
el editor salta a subir; sacar llama a bajar y salta a bajar. Los renglones que pasan de 38 letras van partidos. Lo que se ve lo
calculan meter(), subir(), sacar() y bajar() de aquí, que hacen lo mismo que las piezas; y además las piezas TAL COMO SE VEN se
corren en Node y tienen que dar los mismos arreglos y los mismos mínimos.

Los hechos (consultados el 3-dic-2026): el montículo binario lo presentó J. W. J. Williams en 1964, como la estructura de
heapsort (Wikipedia en inglés, «Heapsort» y «Binary heap»; NIST, Dictionary of Algorithms and Data Structures, «heapsort»: J.
W. J. Williams, «Algorithm 232: Heapsort», Communications of the ACM 7(6), junio de 1964); ese mismo año Robert W. Floyd publicó
una versión mejorada («Algorithm 245: Treesort 3», CACM 7(12), diciembre de 1964: las dos fuentes). Las colas de prioridad de hoy:
heapq de Python («implementation of the heap queue algorithm, also known as the priority queue algorithm», con el mínimo en
heap[0] y los hijos en 2k + 1 y 2k + 2) y PriorityQueue de Java («an unbounded priority queue based on a priority heap»),
según su documentación oficial. La Wikipedia en español no trae la historia: no se usó.
"""
import json, shutil, subprocess

CLAVE = 'monticulo'
VISTA = 'monton'
TITULO = {'es': 'EL MONTÍCULO (HEAP)', 'en': 'THE HEAP'}
EPISODIO = {'es': 'El montículo (heap)', 'en': 'The heap (min-heap)'}   # el lema de la tarjeta final (caben 26 letras)
ARCHIVO = 'heap.js'
# la lección no está en /aprende/algoritmos, sino en el curso de estructuras de datos (comprobadas el 3-dic: 200)
RUTA = {'es': '/aprende/estructuras-de-datos/monticulo-en-arreglo', 'en': '/en/learn/estructuras-de-datos/monticulo-en-arreglo'}

# Las de la lección: subir es SUBIR; bajar, BAJAR; meter y sacar, los de METER_SACAR (y de sus programas). Si cambia una, cambia
# la otra. Allá el intercambio y los dos `if` de bajar van en un renglón (hasta 56 letras), y `const izq = …, der = …;` también;
# aquí van partidos. revisar-codigo.py comprueba que cada pieza esté en la lección.
PIEZAS = {
    'meter': '''function meter(heap, valor) {
  heap.push(valor);
  subir(heap, heap.length - 1);
}''',
    'subir': '''function subir(heap, i) {
  while (i > 0) {
    const p = (i - 1) >> 1;
    if (heap[p] <= heap[i]) break;
    [heap[p], heap[i]] =
      [heap[i], heap[p]];
    i = p;
  }
}''',
    'sacar': '''function sacar(heap) {
  const min = heap[0];
  const ultimo = heap.pop();
  if (heap.length > 0) {
    heap[0] = ultimo;
    bajar(heap, 0);
  }
  return min;
}''',
    'bajar': '''function bajar(heap, i) {
  const n = heap.length;
  while (true) {
    const izq = 2 * i + 1,
      der = 2 * i + 2;
    let menor = i;
    if (izq < n && heap[izq] <
        heap[menor]) menor = izq;
    if (der < n && heap[der] <
        heap[menor]) menor = der;
    if (menor === i) break;
    [heap[menor], heap[i]] =
      [heap[i], heap[menor]];
    i = menor;
  }
}''',
}
CODIGO = PIEZAS['bajar']   # la más larga (16 renglones): el editor mide eso

ARREGLO = []
VARIABLE = ('', 'i', '{}')   # sin contadores de los de siempre: la vista lleva los suyos
ROTULOS = {'padre': {'es': 'PADRE', 'en': 'PARENT'}, 'hijos': {'es': 'HIJOS', 'en': 'CHILDREN'},
           'piso': {'es': 'PISO', 'en': 'LEVEL'},
           'titulo_cuenta': {'es': 'PISOS DEL MONTÍCULO', 'en': 'LEVELS IN THE HEAP'},
           'n': 'N', 'pisos': {'es': 'PISOS', 'en': 'LEVELS'},
           'leyenda': {'es': 'SUBIR O BAJAR: A LO MÁS LA ALTURA', 'en': 'UP OR DOWN: AT MOST THE HEIGHT'},
           'heapsort': 'HEAPSORT · 1964', 'autor': 'J. W. J. WILLIAMS',
           'floyd': {'es': ['ROBERT W. FLOYD LO MEJORÓ', 'ESE MISMO AÑO'], 'en': ['ROBERT W. FLOYD IMPROVED IT', 'THAT SAME YEAR']},
           'cola': {'es': 'COLA DE PRIORIDAD', 'en': 'PRIORITY QUEUE'},
           'usos': [('PYTHON', 'heapq'), ('JAVA', 'PriorityQueue')],
           'urgente': {'es': 'SALE PRIMERO LO MÁS URGENTE', 'en': 'THE MOST URGENT GOES FIRST'}}

VALORES = [5, 3, 8, 1, 9, 2]          # los de la lección («Meter: al final, y subir»), en su orden
GANCHO = [4, 9, 6, 15, 12, 11, 20, 31, 18, 14, 27, 40, 13, 25]   # un montículo de 14 que no está ordenado
GANCHO_METE = 3                       # entra al final (la posición 14) y sube tres pisos
CAP = 7                               # las casillas del arreglo de la lección: un árbol de tres pisos lleno
CAP_GANCHO = 15


# ---------------------------------------------------------------- lo mismo que las piezas, con lo que pasa en cada paso
def meter(heap, valor, ev):
    """PIEZAS['meter']: push (al final) y la llamada a subir."""
    heap.append(valor)
    ev.append({'tipo': 'push', 'v': valor, 'i': len(heap) - 1})
    ev.append({'tipo': 'invoca', 'f': 'subir'})
    subir(heap, len(heap) - 1, ev)


def subir(heap, i, ev):
    """PIEZAS['subir']: mientras no sea la raíz, el padre; si el padre ya es menor o igual, break; si no, se cambian."""
    ev.append({'tipo': 'subir', 'i': i})
    while i > 0:
        p = (i - 1) >> 1
        ev.append({'tipo': 'padre', 'i': i, 'p': p})
        if heap[p] <= heap[i]:
            ev.append({'tipo': 'cotejo', 'a': p, 'b': i, 'va': heap[p], 'vb': heap[i], 'cambia': False})
            ev.append({'tipo': 'queda', 'i': i, 'por': 'break'})
            return
        ev.append({'tipo': 'cotejo', 'a': p, 'b': i, 'va': heap[p], 'vb': heap[i], 'cambia': True})
        heap[p], heap[i] = heap[i], heap[p]
        ev.append({'tipo': 'trueque', 'a': p, 'b': i, 'v': heap[p], 'dir': 'sube'})
        i = p
        ev.append({'tipo': 'avanza', 'i': i, 'f': 'subir'})
    ev.append({'tipo': 'queda', 'i': 0, 'por': 'raiz'})


def sacar(heap, ev):
    """PIEZAS['sacar']: el mínimo, el último fuera, el último a la raíz y la llamada a bajar."""
    m = heap[0]
    ev.append({'tipo': 'minimo', 'v': m})
    ultimo = heap.pop()
    ev.append({'tipo': 'quita', 'v': ultimo, 'de': len(heap)})
    if len(heap) > 0:
        heap[0] = ultimo
        ev.append({'tipo': 'raiz', 'v': ultimo, 'de': len(heap), 'min': m})
        ev.append({'tipo': 'invoca', 'f': 'bajar'})
        bajar(heap, 0, ev)
    else:
        ev.append({'tipo': 'agota', 'v': m})
    ev.append({'tipo': 'regresa', 'v': m})
    return m


def bajar(heap, i, ev):
    """PIEZAS['bajar']: los dos hijos, el menor de los tres; si es él mismo, break; si no, se cambian."""
    n = len(heap)
    ev.append({'tipo': 'bajar', 'i': i, 'n': n})
    while True:
        izq, der = 2 * i + 1, 2 * i + 2
        ev.append({'tipo': 'izqder', 'i': i, 'izq': izq, 'der': der, 'n': n})
        menor = i
        for lado, h in (('izq', izq), ('der', der)):
            antes = menor
            if h < n and heap[h] < heap[menor]:
                menor = h
            ev.append({'tipo': 'elige', 'i': i, 'lado': lado, 'h': h, 'n': n, 'antes': antes, 'menor': menor,
                       'vh': heap[h] if h < n else None, 'vm': heap[antes]})
        if menor == i:
            ev.append({'tipo': 'queda', 'i': i, 'por': 'menor'})
            return
        heap[menor], heap[i] = heap[i], heap[menor]
        ev.append({'tipo': 'trueque', 'a': i, 'b': menor, 'v': heap[menor], 'dir': 'baja'})
        i = menor
        ev.append({'tipo': 'avanza', 'i': i, 'f': 'bajar', 'n': n})


def es_monticulo(h):
    return all(h[(i - 1) >> 1] <= h[i] for i in range(1, len(h)))


def pisos(n):
    """Los pisos de un montículo de n: está lleno salvo el último, así que ⌊log₂ n⌋ + 1."""
    return n.bit_length()


# ---------------------------------------------------------------- lo que se dice, comprobado
# el gancho: no está ordenado, es montículo, y el 3 entra al final y sube tres pisos hasta quedar primero
assert es_monticulo(GANCHO) and GANCHO != sorted(GANCHO) and len(GANCHO) == CAP_GANCHO - 1 and pisos(CAP_GANCHO) == 4
_h = list(GANCHO); _ev = []
meter(_h, GANCHO_METE, _ev)
assert _h[0] == GANCHO_METE == min(_h) and es_monticulo(_h) and sum(e['tipo'] == 'trueque' for e in _ev) == 3
GANCHO_FIN = _h
# «cada padre es menor que sus hijos» (en el del gancho, ya con el 3: de la posición 0 a la 6)
PADRES = [i for i in range(len(GANCHO_FIN)) if 2 * i + 1 < len(GANCHO_FIN)]
assert PADRES == list(range(7))
# los índices que se enseñan: los hijos de 1 y de 6; el padre de 13 y de 3 (impares: la cuenta sale sin decimales)
assert [(2 * i + 1, 2 * i + 2) for i in (1, 6)] == [(3, 4), (13, 14)] and [(i - 1) >> 1 for i in (13, 3)] == [6, 1]
# la lección: los arreglos después de cada meter («[3, 5, 8, 1]» antes de subir el 1, y el final [1, 3, 2, 5, 9, 8])
_h = []; _subidas = []; _estados = []
for _v in VALORES:
    _ev = []; meter(_h, _v, _ev)
    _subidas.append(sum(e['tipo'] == 'trueque' for e in _ev)); _estados.append(list(_h))
    assert es_monticulo(_h)
assert _estados == [[5], [3, 5], [3, 5, 8], [1, 3, 8, 5], [1, 3, 8, 5, 9], [1, 3, 2, 5, 9, 8]]
assert _subidas == [0, 1, 0, 2, 0, 1]              # «el 1 sube dos veces», «el 9 no sube», «el 2 sube una vez»
LLENO = list(_h)
# sacar el mínimo: sale el 1, el 8 (el último) pasa arriba y baja una vez, por el 2 (el menor de 3 y 2): [2, 3, 8, 5, 9]
_ev = []
assert sacar(_h, _ev) == 1 and _h == [2, 3, 8, 5, 9] and es_monticulo(_h)
assert [e['v'] for e in _ev if e['tipo'] == 'raiz'] == [8] and sum(e['tipo'] == 'trueque' for e in _ev) == 1
assert [e['menor'] for e in _ev if e['tipo'] == 'elige'][:2] == [1, 2]   # primero el 3 (izq), luego el 2 (der), que es menor
# otra vez: sale el 2, el 9 pasa arriba y baja dos pisos
_ev = []
assert sacar(_h, _ev) == 2 and _h == [3, 5, 8, 9] and es_monticulo(_h)
assert [e['v'] for e in _ev if e['tipo'] == 'raiz'] == [9] and sum(e['tipo'] == 'trueque' for e in _ev) == 2
# sacar todo: sale ordenado (heapsort); la lección saca todo desde [2, 3, 8, 5, 9] y da [2, 3, 5, 8, 9]
_salen = [1, 2]
while _h:
    _salen.append(sacar(_h, []))
assert _salen == sorted(VALORES) == [1, 2, 3, 5, 8, 9]
_h = [2, 3, 8, 5, 9]; _l = []
while _h:
    _l.append(sacar(_h, []))
assert _l == [2, 3, 5, 8, 9]
SALEN = _salen
# los pisos: un millón cabe en 20; y el peor caso de meter (todos suben hasta arriba) cambia pisos - 1 veces
assert [pisos(n) for n in (6, 1000, 1_000_000)] == [3, 10, 20] and 2 ** 19 <= 1_000_000 < 2 ** 20
for _n in (6, 1000):
    _h = []; _peor = 0
    for _v in range(_n, 0, -1):   # de mayor a menor: cada uno sube hasta la raíz
        _ev = []; meter(_h, _v, _ev); _peor = max(_peor, sum(e['tipo'] == 'trueque' for e in _ev))
    assert _peor == pisos(_n) - 1 and es_monticulo(_h)
TABLA = {'filas': [[n, pisos(n)] for n in (6, 1000, 1_000_000)], 'derechas': [470, 830]}
assert TABLA['filas'] == [[6, 3], [1000, 10], [1_000_000, 20]]
COMPLEJIDAD = 'O(log n)'


def _en_node():
    """Las piezas tal como se ven, corridas en Node: los mismos arreglos y los mismos mínimos que lo que se dibuja."""
    node = shutil.which('node') or '/usr/local/bin/node'
    prog = '\n\n'.join([PIEZAS['subir'], PIEZAS['bajar'], PIEZAS['meter'], PIEZAS['sacar'], f'''
const g = {json.dumps(GANCHO)};
meter(g, {GANCHO_METE});
const heap = [], estados = [];
for (const v of {json.dumps(VALORES)}) {{ meter(heap, v); estados.push([...heap]); }}
const s1 = sacar(heap), d1 = [...heap];
const s2 = sacar(heap), d2 = [...heap];
const salen = [s1, s2];
while (heap.length > 0) salen.push(sacar(heap));
console.log(JSON.stringify({{g, estados, d1, d2, salen}}));'''])
    r = subprocess.run([node, '-'], input=prog, capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


_js = _en_node()
assert _js['g'] == GANCHO_FIN and _js['estados'] == _estados and _js['d1'] == [2, 3, 8, 5, 9] and _js['d2'] == [3, 5, 8, 9]
assert _js['salen'] == SALEN


# ---------------------------------------------------------------- los pasos que se dibujan
LINEAS = {   # (pieza, renglones, color) de cada tipo; los de subir/bajar según quién llama
    'push': ('meter', [2], 'mete'), 'subir': ('subir', [1, 2], 'lee'), 'padre': ('subir', [3], 'lee'),
    'cotejo': ('subir', [4], 'compara'), 'minimo': ('sacar', [2], 'lee'), 'quita': ('sacar', [3], 'saca'),
    'raiz': ('sacar', [4, 5], 'saca'), 'agota': ('sacar', [4], 'linea'), 'regresa': ('sacar', [8], 'resultado'),
    'bajar': ('bajar', [1, 2], 'lee'), 'izqder': ('bajar', [4, 5, 6], 'lee'),
}


def vestir(e, lento=True):
    """Le pone a un paso su pieza, sus renglones y su color (y, si no es lento, sin pasearse por los renglones)."""
    t = e['tipo']
    if t in LINEAS:
        pieza, lineas, color = LINEAS[t]
    elif t == 'invoca':
        pieza, lineas, color = ('meter', [3], 'lee') if e['f'] == 'subir' else ('sacar', [6], 'lee')
    elif t == 'trueque':
        pieza, lineas, color = ('subir', [5, 6], 'cambia') if e['dir'] == 'sube' else ('bajar', [12, 13], 'cambia')
    elif t == 'avanza':
        pieza, lineas, color = ('subir', [7], 'pasada') if e['f'] == 'subir' else ('bajar', [14], 'pasada')
    elif t == 'elige':
        pieza, lineas, color = 'bajar', ([7, 8] if e['lado'] == 'izq' else [9, 10]), 'compara'
    elif t == 'queda':
        pieza, lineas, color = {'break': ('subir', [4], 'resultado'), 'raiz': ('subir', [2], 'resultado'),
                                'menor': ('bajar', [11], 'resultado')}[e['por']]
    else:
        raise ValueError(t)
    return dict(e, pieza=pieza, lineas=lineas if lento else lineas[:1], color=color)


def _escenas():
    """Los pasos de cada renglón del guion que lleva dibujo, en listas (TROZOS sale de sus largos)."""
    E = []
    # 1. el gancho: el arreglo de 14 brota y el 3 entra al final y sube (sin resaltar código: el editor enseña meter)
    g = [{'tipo': 'monton', 'cap': CAP_GANCHO, 'chico': True, 'lineas': [], 'color': 'caso', 'peso': 0.1},
         {'tipo': 'aparece', 'vs': GANCHO, 'lineas': [], 'color': 'caso', 'peso': 2.6}]
    ev = []; meter(list(GANCHO), GANCHO_METE, ev)
    g += [dict(e, lineas=[], color='lee', peso={'trueque': 0.9, 'queda': 1.2, 'push': 0.9}.get(e['tipo'], 0.3)) for e in ev]
    E.append(g)
    # 2. la regla (cada padre contra sus hijos: if (heap[p] <= heap[i]) de subir) y los pisos, guardados en el arreglo
    E.append([{'tipo': 'regla', 'i': i, 'pieza': 'subir', 'lineas': [4], 'color': 'compara'} for i in PADRES] +
             [{'tipo': 'pisos', 'pieza': 'subir', 'lineas': [], 'color': 'caso'}])
    # 3. los índices: los hijos (las dos cuentas de bajar) y el padre (la de subir)
    E.append([{'tipo': 'hijos', 'i': i, 'pieza': 'bajar', 'lineas': [4, 5], 'color': 'lee'} for i in (1, 6)] +
             [{'tipo': 'padre_de', 'i': i, 'p': (i - 1) >> 1, 'pieza': 'subir', 'lineas': [3], 'color': 'lee'} for i in (13, 3)])
    # 4-6. meter los de la lección: 5, 3 y 8 de corrido; el 1 despacio; el 9 y el 2
    heap = []
    for grupo, lento in (([5, 3, 8], False), ([1], True), ([9, 2], False)):
        pasos_ = [{'tipo': 'monton', 'cap': CAP, 'lineas': [], 'color': 'caso', 'peso': 0.6}] if grupo[0] == 5 else []
        for v in grupo:
            ev = []; meter(heap, v, ev)
            pasos_ += [vestir(e, lento) for e in ev]
        E.append(pasos_)
    assert heap == LLENO
    # 7-8. sacar el mínimo dos veces, con todo
    for _ in range(2):
        ev = []; sacar(heap, ev)
        E.append([vestir(e) for e in ev])
    # 9. sacar el resto de prisa: sólo lo que mueve algo (y lo que sale), para que se vea salir en orden
    rapido = [{'tipo': 'ordena', 'lineas': [], 'color': 'caso', 'peso': 0.4}]
    while heap:
        ev = []; sacar(heap, ev)
        rapido += [vestir(e, lento=False) for e in ev if e['tipo'] in ('minimo', 'quita', 'raiz', 'trueque', 'regresa')]
    rapido[-1]['peso'] = 5.0   # el último return: que se lea entero «salen = [1, 2, 3, 5, 8, 9]» antes de la ventana
    E.append(rapido)
    return E


ESCENAS = _escenas()
TROZOS = [len(s) for s in ESCENAS]
_TODOS = [e for s in ESCENAS for e in s]
assert [e['v'] for e in _TODOS if e['tipo'] == 'regresa'] == SALEN
assert all(e['lineas'] == [] or e.get('pieza') for e in _TODOS)


def pasos(_):
    yield from _TODOS


CUENTA = {'filas': [(0, 0.04), (1, 0.18), (2, 0.32)], 'complejidad': 0.62}

# (los «\u00a0» de los índices: comercial.py no parte el renglón ahí, y en pantalla son espacios)
GUION = {'es': [
    {'pasos': TROZOS[0], 'codigo': 'meter', 'cara': 'sorpresa',
     'dice': 'Este arreglo no está ordenado, pero el más chico siempre queda primero. ¿Cómo?'},
    {'pasos': TROZOS[1], 'cara': 'pensando',
     'dice': 'Es un montículo: cada padre es menor que sus hijos. Y vive en un arreglo, piso por piso.'},
    {'pasos': TROZOS[2], 'cara': 'feliz', 'dice': 'Los hijos de i están en 2i\u00a0+\u00a01 y 2i\u00a0+\u00a02; su padre, en (i\u00a0-\u00a01)\u00a0/\u00a02.',
     'voz': 'Los hijos de i están en dos i más uno y dos i más dos; su padre, en i menos uno, entre dos.'},
    {'pasos': TROZOS[3], 'cara': 'normal', 'dice': 'Meter: va al final, y sube mientras sea menor que su padre.'},
    {'pasos': TROZOS[4], 'cara': 'sorpresa', 'dice': 'El 1 entra al final y sube dos veces, hasta la raíz.',
     'voz': 'El uno entra al final y sube dos veces, hasta la raíz.'},
    {'pasos': TROZOS[5], 'cara': 'feliz', 'dice': 'El 9 ya es mayor que su padre: se queda. El 2 sube una vez.',
     'voz': 'El nueve ya es mayor que su padre: se queda. El dos sube una vez.'},
    {'pasos': TROZOS[6], 'cara': 'pensando', 'dice': 'Sacar el mínimo: el último pasa a la raíz y baja por el hijo menor.'},
    {'pasos': TROZOS[7], 'cara': 'feliz', 'dice': 'Otra vez: sale el 2, y el 9 baja dos pisos.',
     'voz': 'Otra vez: sale el dos, y el nueve baja dos pisos.'},
    {'pasos': TROZOS[8], 'cara': 'sorpresa', 'dice': 'Si sacas todo, salen en orden: eso es heapsort.',
     'voz': 'Si sacas todo, salen en orden: eso es jip sort.'},
    {'vista': 'cuenta', 'codigo': 'bajar', **CUENTA, 'cara': 'pensando',
     'dice': 'Subir o bajar cuesta la altura: un millón cabe en 20 pisos. O(log n).',
     'voz': 'Subir o bajar cuesta la altura: un millón cabe en veinte pisos. O de log ene.'},
    {'vista': 'historia', 'codigo': 'sacar', 'cara': 'normal',
     'dice': 'Lo presentó J. W. J. Williams en 1964, para ordenar: heapsort.',
     'voz': 'Lo presentó Williams en mil novecientos sesenta y cuatro, para ordenar: jip sort.'},
    {'vista': 'usos', 'codigo': 'meter', 'cara': 'feliz',
     'dice': 'Hoy es la cola de prioridad de Python y de Java: sale primero lo más urgente.',
     'voz': 'Hoy es la cola de prioridad de Páiton y de Yava: sale primero lo más urgente.'},
    {'vista': 'enlace', 'cara': 'guino', 'dice': 'Pruébalo tú en la lección: ayotl.dev/aprende',
     'voz': 'Pruébalo tú en la lección: áyotl punto dev, diagonal aprende.'},
    {'final': True, 'cara': 'guino', 'dice': '¿Ya estás suscrito? Síguenos para más.'},
], 'en': [
    {'pasos': TROZOS[0], 'codigo': 'meter', 'cara': 'sorpresa',
     'dice': "This array isn't sorted, yet the smallest always ends up first. How?"},
    {'pasos': TROZOS[1], 'cara': 'pensando',
     'dice': "It's a heap: every parent is smaller than its children. And it lives in an array, level by level."},
    {'pasos': TROZOS[2], 'cara': 'feliz', 'dice': 'The children of i are at 2i\u00a0+\u00a01 and 2i\u00a0+\u00a02; its parent, at (i\u00a0-\u00a01)\u00a0/\u00a02.',
     'voz': 'The children of i are at two i plus one and two i plus two; its parent, at i minus one, over two.'},
    {'pasos': TROZOS[3], 'cara': 'normal', 'dice': "Push: it goes at the end, and moves up while it's smaller than its parent."},
    {'pasos': TROZOS[4], 'cara': 'sorpresa', 'dice': '1 goes in at the end and moves up twice, all the way to the root.',
     'voz': 'One goes in at the end and moves up twice, all the way to the root.'},
    {'pasos': TROZOS[5], 'cara': 'feliz', 'dice': '9 is already bigger than its parent: it stays. 2 moves up once.',
     'voz': 'Nine is already bigger than its parent: it stays. Two moves up once.'},
    {'pasos': TROZOS[6], 'cara': 'pensando', 'dice': 'Pop the minimum: the last one jumps to the root and sinks through the smaller child.'},
    {'pasos': TROZOS[7], 'cara': 'feliz', 'dice': 'Again: out goes 2, and 9 sinks two levels.',
     'voz': 'Again: out goes two, and nine sinks two levels.'},
    {'pasos': TROZOS[8], 'cara': 'sorpresa', 'dice': "Pop them all and they come out in order: that's heapsort."},
    {'vista': 'cuenta', 'codigo': 'bajar', **CUENTA, 'cara': 'pensando',
     'dice': 'Moving up or down costs the height: a million fits in 20 levels. O(log n).',
     'voz': 'Moving up or down costs the height: a million fits in twenty levels. O of log n.'},
    {'vista': 'historia', 'codigo': 'sacar', 'cara': 'normal',
     'dice': 'J. W. J. Williams introduced it in 1964, precisely to sort: heapsort.',
     'voz': 'J. W. J. Williams introduced it in nineteen sixty-four, precisely to sort: heapsort.'},
    {'vista': 'usos', 'codigo': 'meter', 'cara': 'feliz',
     'dice': "Today it's the priority queue in Python and Java: the most urgent goes first."},
    {'vista': 'enlace', 'cara': 'guino', 'dice': 'Try it yourself in the lesson: ayotl.dev/en/learn',
     'voz': 'Try it yourself in the lesson, at Ah-yotl dot dev.'},
    {'final': True, 'cara': 'guino', 'dice': 'Are you subscribed yet? Follow us for more.'},
]}

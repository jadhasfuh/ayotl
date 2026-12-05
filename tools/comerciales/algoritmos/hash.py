"""La tabla hash: «Algoritmos en pixel» / «LeIA enseña programación» (4-dic-2026, para el jueves 10-dic). El formato está
explicado en burbuja.py y la vista, en cubetas.py: la función hash que mezcla las letras de la clave y, abajo, las cubetas con
su listita de pares.

El gancho son 24 frutas que caen en 8 cubetas, y para encontrar el kiwi sólo se revisan dos (el coco y el kiwi). Luego el
programa de verdad, el de la lección: new TablaHash(4); la función hash de «mango», letra por letra (da 2); poner mango, 25;
guayaba, 30 (también da 2: la colisión, al final de la misma lista); tuna, 18 y lima, 12 (la 0 y la 1); mango otra vez, con 28
(find lo encuentra y sólo cambia el valor); obtener mango (28) y kiwi (cae en la 0, donde sólo está tuna: undefined). Después,
la cuenta de la lección (mil claves en 1024 cubetas: la más llena tiene 5 con esta función y 1000 con una que sólo mira el
largo), de quién es la idea y dónde se usa hoy.

El código es el de la lección «La función hash y las cubetas» (src/lib/aprende/estructuras/u05-tablas-hash.ts: la clase
TablaHash del segundo programa), en cuatro piezas que el editor enseña por turnos, como un depurador: el constructor (con la
línea de la clase), hash, poner y obtener; poner y obtener llaman a hash y el editor salta a hash. Los renglones que pasan de 38
letras van partidos y sin los comentarios (en la lección, el `for` de hash va en un renglón de 76 letras). Lo que se ve lo
calculan hash_(), poner() y obtener() de aquí, que hacen lo mismo que las piezas; y además las piezas TAL COMO SE VEN, juntas en
la clase, se corren en Node con el programa de la lección y tienen que dar las mismas cubetas, el 28 y el undefined.

Los hechos (consultados el 4-dic-2026): en enero de 1953 Hans Peter Luhn escribió un memorando interno de IBM que usaba hashing
con encadenamiento (Wikipedia en inglés, «Hash table», que cita a Knuth, TAOCP vol. 3; e IEEE Spectrum, Hallam Stevens, «Hans
Peter Luhn and the Birth of the Hashing Algorithm», 30-ene-2018: «In early 1953, Luhn had written an internal IBM memo in which
he suggested putting information into "buckets"»). La Wikipedia dice también que la idea surgió por separado en varios lugares:
por eso LeIA dice que Luhn «ya proponía» cubetas con listas, no que lo inventó. Los usos de hoy: los diccionarios de CPython («implemented as
resizable hash tables», FAQ de diseño de Python) y HashMap de Java («Hash table based implementation of the Map interface»,
documentación de Java SE 21); los dos, también en la Wikipedia, «Hash table».
"""
import json, shutil, subprocess

CLAVE = 'hash'
VISTA = 'cubetas'
TITULO = {'es': 'LA TABLA HASH', 'en': 'THE HASH TABLE'}
EPISODIO = {'es': 'La tabla hash', 'en': 'The hash table'}   # el lema de la tarjeta final (caben 26 letras)
ARCHIVO = 'tabla-hash.js'
# la lección no está en /aprende/algoritmos, sino en el curso de estructuras de datos (comprobadas el 4-dic: 200)
RUTA = {'es': '/aprende/estructuras-de-datos/funcion-hash-y-cubetas',
        'en': '/en/learn/estructuras-de-datos/funcion-hash-y-cubetas'}

# Las de la lección (la clase TablaHash del segundo programa de «La función hash y las cubetas»). Si cambia una, cambia la otra.
# Allá el `for` de hash va en un renglón (76 letras), `this.cubetas = Array.from(…)` también, y poner y obtener traen su
# `const cubeta = …` y su `find` en un renglón cada uno; aquí van partidos y sin los comentarios de poner. revisar-codigo.py
# comprueba que cada pieza esté en la lección.
PIEZAS = {
    'constructor': '''class TablaHash {
  constructor(tam = 4) {
    this.tam = tam;
    this.cubetas = Array.from(
      { length: tam }, () => []);
  }''',
    'hash': '''  hash(clave) {
    let h = 0;
    for (const letra of clave)
      h = (h * 31 +
        letra.charCodeAt(0))
        % this.tam;
    return h;
  }''',
    'poner': '''  poner(clave, valor) {
    const cubeta =
      this.cubetas[this.hash(clave)];
    const par = cubeta.find(
      (p) => p[0] === clave);
    if (par) par[1] = valor;
    else cubeta.push([clave, valor]);
  }''',
    'obtener': '''  obtener(clave) {
    const cubeta =
      this.cubetas[this.hash(clave)];
    const par = cubeta.find(
      (p) => p[0] === clave);
    return par ? par[1] : undefined;
  }''',
}
CODIGO = PIEZAS['hash']   # la más larga (8 renglones, como poner): el editor mide eso

ARREGLO = []
VARIABLE = ('', 'h', '{}')   # sin contadores de los de siempre: la vista lleva los suyos
ROTULOS = {'titulo_cuenta': {'es': '1000 CLAVES · 1024 CUBETAS', 'en': '1,000 KEYS · 1,024 BUCKETS'},
           'mas_llena': {'es': 'LA MÁS LLENA', 'en': 'FULLEST BUCKET'},
           'buena': {'es': 'BUENA', 'en': 'GOOD'}, 'mala': {'es': 'MALA', 'en': 'BAD'},
           'mala_porque': {'es': 'SÓLO MIRA CUÁNTAS LETRAS TIENE', 'en': 'ONLY LOOKS AT THE LENGTH'},
           'o1': {'es': 'O(1) EN PROMEDIO', 'en': 'O(1) ON AVERAGE'},
           'on': {'es': 'O(n): UN ARREGLO DISFRAZADO', 'en': 'O(n): AN ARRAY IN DISGUISE'},
           'anio': '1953', 'autor': 'HANS PETER LUHN',
           'memo': {'es': 'UN MEMORANDO INTERNO', 'en': 'AN INTERNAL MEMO'},
           'encadena': {'es': 'CUBETAS CON LISTAS', 'en': 'BUCKETS WITH CHAINS'},
           'hoy': {'es': 'TABLAS HASH DE HOY', 'en': 'HASH TABLES TODAY'},
           'usos': [('PYTHON', 'dict'), ('JAVA', 'HashMap')],
           'promedio': {'es': 'BUSCAR Y METER: O(1) EN PROMEDIO', 'en': 'GET AND PUT: O(1) ON AVERAGE'},
           'claves': {'es': 'CLAVES', 'en': 'KEYS'}}

TAM = 4                                   # new TablaHash(4), el de la lección
PONER = [('mango', 25), ('guayaba', 30), ('tuna', 18), ('lima', 12), ('mango', 28)]   # los de la lección, en su orden
OBTENER = ['mango', 'kiwi']
# el gancho: 24 frutas en 8 cubetas (de 2 a 4 por cubeta), y el kiwi, segundo en la suya
GANCHO_TAM = 8
GANCHO = ['mango', 'tuna', 'coco', 'lima', 'fresa', 'mamey', 'granada', 'durazno', 'pera', 'higo', 'zapote', 'kiwi',
          'papaya', 'nanche', 'cereza', 'mora', 'naranja', 'lichi', 'pitaya', 'uva', 'ciruela', 'toronja', 'pomelo',
          'manzana']
GANCHO_BUSCA = 'kiwi'


# ---------------------------------------------------------------- lo mismo que las piezas, con lo que pasa en cada paso
def hash_(clave, tam, ev):
    """PIEZAS['hash']: h = 0 y, por cada letra, h = (h * 31 + su código) % tam (charCodeAt de una letra ASCII = ord)."""
    ev.append({'tipo': 'hcero', 'clave': clave})
    h = 0
    for i, letra in enumerate(clave):
        antes = h; h = (h * 31 + ord(letra)) % tam
        ev.append({'tipo': 'letra', 'i': i, 'letra': letra, 'codigo': ord(letra), 'antes': antes, 'h': h, 'tam': tam})
    ev.append({'tipo': 'hfin', 'h': h})
    return h


def buscar_par(cubetas, i, clave, ev):
    """El find de poner y obtener: compara cada par de la cubeta i con la clave, hasta que uno coincide."""
    ev.append({'tipo': 'cubeta', 'i': i})
    for j, p in enumerate(cubetas[i]):
        igual = p[0] == clave
        ev.append({'tipo': 'coteja', 'i': i, 'j': j, 'clave': clave, 'otra': p[0], 'igual': igual})
        if igual:
            return j, p
    ev.append({'tipo': 'vacia', 'i': i})
    return None, None


def poner(cubetas, clave, valor, ev):
    """PIEZAS['poner']: la cubeta de hash(clave), el find y, si ya estaba, par[1] = valor; si no, push."""
    ev.append({'tipo': 'llamada', 'f': 'poner', 'clave': clave, 'valor': valor})
    i = hash_(clave, len(cubetas), ev)
    j, par = buscar_par(cubetas, i, clave, ev)
    if par is not None:
        ev.append({'tipo': 'actualiza', 'i': i, 'j': j, 'antes': par[1], 'valor': valor})
        par[1] = valor
    else:
        ev.append({'tipo': 'agrega', 'i': i, 'clave': clave, 'valor': valor})
        cubetas[i].append([clave, valor])


def obtener(cubetas, clave, ev, responde=True):
    """PIEZAS['obtener']: la cubeta de hash(clave), el find y return par ? par[1] : undefined (None)."""
    ev.append({'tipo': 'llamada', 'f': 'obtener', 'clave': clave})
    i = hash_(clave, len(cubetas), ev)
    j, par = buscar_par(cubetas, i, clave, ev)
    v = par[1] if par is not None else None
    if responde:
        ev.append({'tipo': 'responde', 'v': v, 'i': i, 'j': j})
    return v


def buena(clave, tam):   # la función de la lección (la misma de hash)
    h = 0
    for letra in clave:
        h = (h * 31 + ord(letra)) % tam
    return h


def mala(clave, tam):    # la de la lección que sólo mira el largo
    return len(clave) % tam


def peor_cubeta(funcion, claves, tam):
    cuenta = [0] * tam
    for c in claves:
        cuenta[funcion(c, tam)] += 1
    return max(cuenta)


# ---------------------------------------------------------------- lo que se dice, comprobado
# la lección: mango y guayaba en la 2, tuna en la 0, lima en la 1 (el dibujo de la lección: [["tuna"], ["lima"], ["mango",
# "guayaba"], []]); mango da 2 letra por letra: 1, 0, 2, 1, 2
assert [buena(f, TAM) for f in ('mango', 'guayaba', 'tuna', 'lima', 'kiwi')] == [2, 2, 0, 1, 0]
_ev = []; hash_('mango', TAM, _ev)
assert [e['h'] for e in _ev if e['tipo'] == 'letra'] == [1, 0, 2, 1, 2]
TABLA = [[] for _ in range(TAM)]
_pasos_poner = []
for _c, _v in PONER:
    _ev = []; poner(TABLA, _c, _v, _ev); _pasos_poner.append(_ev)
assert TABLA == [[['tuna', 18]], [['lima', 12]], [['mango', 28], ['guayaba', 30]], []]
# guayaba: la colisión (compara con mango, no es, y va al final); el segundo mango sólo cambia 25 por 28
assert [(e['otra'], e['igual']) for e in _pasos_poner[1] if e['tipo'] == 'coteja'] == [('mango', False)]
assert [e['tipo'] for e in _pasos_poner[1]][-2:] == ['vacia', 'agrega']
assert [(e['antes'], e['valor']) for e in _pasos_poner[4] if e['tipo'] == 'actualiza'] == [(25, 28)]
assert not any(e['tipo'] == 'coteja' for e in _pasos_poner[2] + _pasos_poner[3])   # tuna y lima, a cubetas vacías
_ev = []
assert obtener(TABLA, 'mango', _ev) == 28 and sum(e['tipo'] == 'coteja' for e in _ev) == 1
_ev = []
assert obtener(TABLA, 'kiwi', _ev) is None and [(e['otra'], e['igual']) for e in _ev if e['tipo'] == 'coteja'] == [('tuna', False)]
# el gancho: 24 frutas en 8 cubetas, de 2 a 4 en cada una; el kiwi cae en una de 3 y es el segundo: se revisan dos
GANCHO_TABLA = [[] for _ in range(GANCHO_TAM)]
for _f in GANCHO:
    poner(GANCHO_TABLA, _f, None, [])
assert len(GANCHO) == len(set(GANCHO)) == 24
assert sorted(len(c) for c in GANCHO_TABLA) == [2, 2, 3, 3, 3, 3, 4, 4]
_ev = []; obtener(GANCHO_TABLA, GANCHO_BUSCA, _ev, responde=False)
assert [(e['otra'], e['igual']) for e in _ev if e['tipo'] == 'coteja'] == [('coco', False), ('kiwi', True)]
GANCHO_PARES = []
for _f in GANCHO:
    GANCHO_PARES.append([_f, buena(_f, GANCHO_TAM)])
# la cuenta de la lección: mil claves «c000»… en 1024 cubetas: la más llena tiene 5 con la buena y 1000 con la mala
CLAVES = ['c' + str(i).zfill(3) for i in range(1000)]
CUENTA_HASH = {'buena': peor_cubeta(buena, CLAVES, 1024), 'mala': peor_cubeta(mala, CLAVES, 1024)}
assert CUENTA_HASH == {'buena': 5, 'mala': 1000}


def _en_node():
    """Las piezas tal como se ven, juntas en la clase, corridas en Node con el programa de la lección (y el gancho)."""
    node = shutil.which('node') or '/usr/local/bin/node'
    clase = '\n'.join([PIEZAS['constructor'], PIEZAS['hash'], PIEZAS['poner'], PIEZAS['obtener'], '}'])
    prog = clase + f'''

const precios = new TablaHash(4);
precios.poner("mango", 25);
precios.poner("guayaba", 30);
precios.poner("tuna", 18);
precios.poner("lima", 12);
precios.poner("mango", 28);
const g = new TablaHash({GANCHO_TAM});
for (const f of {json.dumps(GANCHO)}) g.poner(f, 1);
function buena(clave, tam) {{
  let h = 0;
  for (const letra of clave) h = (h * 31 + letra.charCodeAt(0)) % tam;
  return h;
}}
function mala(clave, tam) {{
  return clave.length % tam;
}}
function peorCubeta(funcion, claves, tam) {{
  const cuenta = new Array(tam).fill(0);
  for (const c of claves) cuenta[funcion(c, tam)]++;
  return Math.max(...cuenta);
}}
const claves = [];
for (let i = 0; i < 1000; i++) claves.push("c" + String(i).padStart(3, "0"));
console.log(JSON.stringify({{mango: precios.obtener("mango"), kiwi: precios.obtener("kiwi") === undefined,
  cubetas: precios.cubetas, gancho: g.cubetas.map((c) => c.map((p) => p[0])),
  buena: peorCubeta(buena, claves, 1024), mala: peorCubeta(mala, claves, 1024)}}));'''
    r = subprocess.run([node, '-'], input=prog, capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


_js = _en_node()
assert _js['mango'] == 28 and _js['kiwi'] is True and _js['cubetas'] == TABLA
assert _js['gancho'] == [[p[0] for p in c] for c in GANCHO_TABLA]
assert (_js['buena'], _js['mala']) == (5, 1000)


# ---------------------------------------------------------------- los pasos que se dibujan
LINEAS = {   # (pieza, renglones, color) de cada tipo; los de la cubeta y el find, según quién llama
    'hcero': ('hash', [1, 2], 'lee'), 'letra': ('hash', [3, 4, 5, 6], 'compara'), 'hfin': ('hash', [7], 'resultado'),
    'agrega': ('poner', [7], 'mete'), 'actualiza': ('poner', [6], 'cambia'),
}


def vestir(e, quien, lento=True):
    """Le pone a un paso su pieza, sus renglones y su color; `quien` es poner u obtener (la que llama)."""
    t = e['tipo']
    if t in LINEAS:
        pieza, lineas, color = LINEAS[t]
    elif t == 'llamada':
        pieza, lineas, color = quien, [1], 'caso'
    elif t == 'cubeta':
        pieza, lineas, color = quien, [2, 3], 'lee'
    elif t == 'coteja':
        pieza, lineas, color = quien, [4, 5], 'compara' if not e['igual'] else 'resultado'
    elif t == 'vacia':
        pieza, lineas, color = quien, [4, 5], 'linea'
    elif t == 'responde':
        pieza, lineas, color = 'obtener', [6], 'resultado' if e['v'] is not None else 'mal'
    else:
        raise ValueError(t)
    r = dict(e, pieza=pieza, lineas=lineas, color=color, juntas=True)
    if t == 'letra' and not lento:
        r['peso'] = 0.22
    if t in ('hcero', 'hfin') and not lento:
        r['peso'] = 0.3
    return r


def _escenas():
    """Los pasos de cada renglón del guion que lleva dibujo, en listas (TROZOS sale de sus largos)."""
    E = []
    # 0. el gancho: 8 cubetas, las 24 frutas caen y se busca el kiwi (sin resaltar código: el editor enseña obtener)
    g = [{'tipo': 'tabla', 'tam': GANCHO_TAM, 'chico': True, 'lineas': [], 'color': 'caso', 'peso': 0.5},
         {'tipo': 'llueve', 'pares': GANCHO_PARES, 'lineas': [], 'color': 'caso', 'peso': 3.2}]
    ev = []; obtener(GANCHO_TABLA, GANCHO_BUSCA, ev, responde=False)
    peso = {'llamada': 0.6, 'hcero': 0.15, 'letra': 0.2, 'hfin': 0.4, 'cubeta': 0.6, 'coteja': 0.7}
    g += [dict(e, lineas=[], color='lee', peso=peso[e['tipo']]) for e in ev]
    g[-1]['peso'] = 1.6   # el kiwi encontrado: que se vea en verde
    E.append(g)
    # 1. la tabla de la lección: new TablaHash(4), sus cuatro cubetas vacías
    E.append([{'tipo': 'tabla', 'tam': TAM, 'pieza': 'constructor', 'lineas': [2, 3, 4, 5], 'color': 'caso', 'juntas': True}])
    # 2-3. poner mango, 25: la función hash despacio (escena 2) y lo que hace poner con el 2 (escena 3)
    cub = [[] for _ in range(TAM)]
    ev = []; poner(cub, *PONER[0], ev)
    corte = next(k for k, e in enumerate(ev) if e['tipo'] == 'cubeta')
    E.append([vestir(e, 'poner') for e in ev[:corte]])
    E.append([vestir(e, 'poner') for e in ev[corte:]])
    # 4. guayaba (la colisión); 5. tuna y lima; 6. mango otra vez, con 28
    for grupo in (PONER[1:2], PONER[2:4], PONER[4:5]):
        pasos_ = []
        for c, v in grupo:
            ev = []; poner(cub, c, v, ev)
            pasos_ += [vestir(e, 'poner', lento=False) for e in ev]
        E.append(pasos_)
    assert cub == TABLA
    # 7-8. obtener mango y kiwi
    for c in OBTENER:
        ev = []; obtener(cub, c, ev)
        E.append([vestir(e, 'obtener', lento=False) for e in ev])
    return E


ESCENAS = _escenas()
TROZOS = [len(s) for s in ESCENAS]
_TODOS = [e for s in ESCENAS for e in s]
assert [e['v'] for e in _TODOS if e['tipo'] == 'responde'] == [28, None]
assert all(e['lineas'] == [] or e.get('pieza') for e in _TODOS)


def pasos(_):
    yield from _TODOS


GUION = {'es': [
    {'pasos': TROZOS[0], 'codigo': 'obtener', 'cara': 'sorpresa',
     'dice': '24 frutas, y para encontrar el kiwi sólo revisa dos. ¿Cómo?',
     'voz': 'Veinticuatro frutas, y para encontrar el kiwi sólo revisa dos. ¿Cómo?'},
    {'pasos': TROZOS[1], 'cara': 'pensando', 'dice': 'Es una tabla hash: con la clave misma calcula en qué cubeta va.'},
    {'pasos': TROZOS[2], 'cara': 'normal',
     'dice': 'La función mezcla las letras: h por 31, más el código de cada una, y el residuo entre 4.',
     'voz': 'La función mezcla las letras: hache por treinta y uno, más el código de cada una, y el residuo entre cuatro.'},
    {'pasos': TROZOS[3], 'cara': 'feliz', 'dice': 'Mango da 2: el par mango, 25 va a la cubeta 2.',
     'voz': 'Mango da dos: el par mango, veinticinco, va a la cubeta dos.'},
    {'pasos': TROZOS[4], 'cara': 'sorpresa',
     'dice': 'Guayaba también da 2: una colisión. No pasa nada: se forma en la misma lista.',
     'voz': 'Guayaba también da dos: una colisión. No pasa nada: se forma en la misma lista.'},
    {'pasos': TROZOS[5], 'cara': 'normal', 'dice': 'Tuna cae en la 0, y lima en la 1.',
     'voz': 'Tuna cae en la cero, y lima en la uno.'},
    {'pasos': TROZOS[6], 'cara': 'feliz', 'dice': 'Si mango vuelve con 28, find lo encuentra y sólo cambia su valor.',
     'voz': 'Si mango vuelve con veintiocho, fáind lo encuentra y sólo cambia su valor.'},
    {'pasos': TROZOS[7], 'cara': 'pensando', 'dice': 'Obtener hace la misma cuenta y revisa sólo esa cubeta: 28.',
     'voz': 'Obtener hace la misma cuenta y revisa sólo esa cubeta: veintiocho.'},
    {'pasos': TROZOS[8], 'cara': 'sorpresa', 'dice': '¿Y el kiwi? Cae en la 0 y no está: undefined.',
     'voz': '¿Y el kiwi? Cae en la cero y no está: andefáind.'},
    {'vista': 'cuenta', 'codigo': 'hash', 'buena': 0.3, 'o1': 0.78, 'cara': 'pensando',
     'dice': 'Mil claves en 1024 cubetas: la más llena tiene 5. O(1) en promedio.',
     'voz': 'Mil claves en mil veinticuatro cubetas: la más llena tiene cinco. O de uno, en promedio.'},
    {'vista': 'cuenta', 'mala': 0.25, 'on': 0.75, 'cara': 'sorpresa',
     'dice': 'Con una función que sólo mira cuántas letras hay, caen las mil juntas: O(n).',
     'voz': 'Con una función que sólo mira cuántas letras hay, caen las mil juntas: O de ene.'},
    {'vista': 'historia', 'codigo': 'poner', 'cara': 'normal',
     'dice': 'Hans Peter Luhn, de IBM, ya proponía cubetas con listas en 1953.',
     'voz': 'Hans Peter Lun, de I B M, ya proponía cubetas con listas en mil novecientos cincuenta y tres.'},
    {'vista': 'usos', 'codigo': 'obtener', 'cara': 'feliz',
     'dice': 'Hoy son los diccionarios de Python y el HashMap de Java.',
     'voz': 'Hoy son los diccionarios de Páiton y el jash map de Yava.'},
    {'vista': 'enlace', 'cara': 'guino', 'dice': 'Pruébalo tú en la lección: ayotl.dev/aprende',
     'voz': 'Pruébalo tú en la lección: áyotl punto dev, diagonal aprende.'},
    {'final': True, 'cara': 'guino', 'dice': '¿Ya estás suscrito? Síguenos para más.'},
], 'en': [
    {'pasos': TROZOS[0], 'codigo': 'obtener', 'cara': 'sorpresa',
     'dice': '24 fruits, and to find the kiwi it only checks two. How?',
     'voz': 'Twenty-four fruits, and to find the kiwi it only checks two. How?'},
    {'pasos': TROZOS[1], 'cara': 'pensando', 'dice': "It's a hash table: the key itself tells it which bucket to use."},
    {'pasos': TROZOS[2], 'cara': 'normal',
     'dice': "The function mixes the letters: h times 31, plus each letter's code, remainder by 4.",
     'voz': "The function mixes the letters: h times thirty-one, plus each letter's code, and the remainder after dividing by four."},
    {'pasos': TROZOS[3], 'cara': 'feliz', 'dice': 'Mango gives 2: the pair mango, 25 goes into bucket 2.',
     'voz': 'Mango gives two: the pair mango, twenty-five, goes into bucket two.'},
    {'pasos': TROZOS[4], 'cara': 'sorpresa',
     'dice': 'Guayaba gives 2 too: a collision. No problem: it joins the same list.',
     'voz': 'Guayaba gives two as well: a collision. No problem: it joins the same list.'},
    {'pasos': TROZOS[5], 'cara': 'normal', 'dice': 'Tuna lands in 0, and lima in 1.',
     'voz': 'Tuna lands in zero, and lima in one.'},
    {'pasos': TROZOS[6], 'cara': 'feliz', 'dice': 'If mango comes back with 28, find spots it and just updates its value.',
     'voz': 'If mango comes back with twenty-eight, find spots it and just updates its value.'},
    {'pasos': TROZOS[7], 'cara': 'pensando', 'dice': 'Getting does the same math and checks only that bucket: 28.',
     'voz': 'Getting does the same math and checks only that bucket: twenty-eight.'},
    {'pasos': TROZOS[8], 'cara': 'sorpresa', 'dice': "And the kiwi? It lands in 0 and isn't there: undefined.",
     'voz': "And the kiwi? It lands in zero and isn't there: undefined."},
    {'vista': 'cuenta', 'codigo': 'hash', 'buena': 0.3, 'o1': 0.78, 'cara': 'pensando',
     'dice': 'A thousand keys in 1,024 buckets: the fullest holds 5. O(1) on average.',
     'voz': 'A thousand keys in ten twenty-four buckets: the fullest holds five. O of one, on average.'},
    {'vista': 'cuenta', 'mala': 0.25, 'on': 0.75, 'cara': 'sorpresa',
     'dice': 'With a function that only counts letters, all thousand pile up together: O(n).',
     'voz': 'With a function that only counts letters, all thousand pile up together: O of n.'},
    {'vista': 'historia', 'codigo': 'poner', 'cara': 'normal',
     'dice': 'Hans Peter Luhn at IBM was already proposing buckets with lists in 1953.',
     'voz': 'Hans Peter Luhn at I B M was already proposing buckets with lists in nineteen fifty-three.'},
    {'vista': 'usos', 'codigo': 'obtener', 'cara': 'feliz',
     'dice': "Today it's Python's dictionaries and Java's HashMap."},
    {'vista': 'enlace', 'cara': 'guino', 'dice': 'Try it yourself in the lesson: ayotl.dev/en/learn',
     'voz': 'Try it yourself in the lesson, at Ah-yotl dot dev.'},
    {'final': True, 'cara': 'guino', 'dice': 'Are you subscribed yet? Follow us for more.'},
]}

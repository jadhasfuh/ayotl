"""El camino más corto, Dijkstra: «Algoritmos en pixel» / «LeIA enseña programación» (4-dic-2026, para el sábado 12-dic). El
formato está explicado en burbuja.py y la vista, en grafo.py: los cinco pueblos de la lección con sus tramos, la distancia que
lleva cada uno, los que ya quedaron fijos y, abajo, la cola de prioridad.

El gancho es el de la lección: de Sahuayo a Zamora hay un tramo directo de 60, pero por Jiquilpan son 8 + 45 = 53 (los
kilómetros son inventados para el ejercicio, como dice la lección, y se ve escrito). Luego el programa de verdad, con la cola
de prioridad: sale Sahuayo (0) y mete a sus cuatro vecinos; sale Venustiano Carranza (6) y por ahí nada mejora (Jiquilpan
quedaría en 10, no en 8); sale Jiquilpan (8) y Zamora baja de 60 a 53; sale Cotija (50) sin mejorar nada; sale Zamora (53); y
al final sale la pareja vieja [60, Zam], que se tira: «parejas sacadas: 6 · viejas: 1». Después, cuánto cuesta y la condición
de los pesos no negativos, de quién es y dónde se usa hoy.

El código es el de la lección «El camino más corto: Dijkstra» (src/lib/aprende/estructuras/u10-grafos.ts: la función dijkstra
de la tarjeta «Más rápido con un montículo»), el mismo, con sus renglones de más de 38 letras partidos y sin el comentario; el
del inglés cambia sólo en los textos del console.log, como en la lección. Son 22 renglones y el editor enseña 12: se recorre
solo, como un editor de verdad. Lo que se ve lo calcula dijkstra() de aquí, con el meter() y el sacar() de la lección (el
montículo compacto que ordena por la distancia); y además la función TAL COMO SE VE, con el ady, el meter y el sacar de la
lección, se corre en Node y tiene que dar las mismas distancias, el mismo orden de salida y el mismo console.log.

Los hechos (consultados el 4-dic-2026): Dijkstra lo pensó en 1956, sentado en la terraza de un café de Ámsterdam con su
prometida, «en unos veinte minutos», y lo publicó en 1959 (Wikipedia en inglés, «Dijkstra's algorithm», que cita la entrevista
de Philip L. Frana, «An Interview with Edsger W. Dijkstra», Communications of the ACM 53(8), agosto de 2010; y el CWI, donde
trabajaba, «E.W. Dijkstra: brilliant, colourful and opinionated»: «a twenty-minute invention», en 1956 para el ARMAC, publicado
en 1959). OSPF: «Using the Dijkstra algorithm, a tree is formed…» (RFC 2328, OSPF versión 2, J. Moy, abril de 1998, sección
16.1) y la Wikipedia («Dijkstra's algorithm is usually the working principle behind link-state routing protocols, OSPF and
IS-IS being the most common ones»).
"""
import json, shutil, subprocess

CLAVE = 'dijkstra'
VISTA = 'grafo'
TITULO = {'es': 'DIJKSTRA: EL CAMINO MÁS CORTO', 'en': "DIJKSTRA'S SHORTEST PATH"}
EPISODIO = {'es': 'El camino más corto', 'en': 'The shortest path'}   # el lema de la tarjeta final (caben 26 letras)
ARCHIVO = 'dijkstra.js'
# la lección está en el curso de estructuras de datos (comprobadas el 4-dic: 200)
RUTA = {'es': '/aprende/estructuras-de-datos/dijkstra', 'en': '/en/learn/estructuras-de-datos/dijkstra'}

# La de la lección (la tarjeta «Más rápido con un montículo»). Si cambia una, cambia la otra. Allá el `if` de la pareja vieja
# (con su comentario), el `if` de relajar y el console.log van en un renglón cada uno; aquí van partidos. revisar-codigo.py
# comprueba que esté en la lección, en los dos idiomas.
_CUERPO = '''function dijkstra(origen) {
  const dist = { [origen]: 0 };
  const heap = [[0, origen]];
  let sacadas = 0, viejas = 0;
  while (heap.length > 0) {
    const [d, v] = sacar(heap);
    sacadas++;
    if (d > dist[v])
      { viejas++; continue; }
    for (const [w, km] of ady[v]) {
      const nueva = d + km;
      if (dist[w] === undefined ||
          nueva < dist[w]) {
        dist[w] = nueva;
        meter(heap, [nueva, w]);
      }
    }
  }
%s
  return dist;
}'''
CODIGO = {'es': _CUERPO % '''  console.log("parejas sacadas:",
    sacadas, "· viejas:", viejas);''',
          'en': _CUERPO % '''  console.log("pairs popped:",
    sacadas, "· stale:", viejas);'''}
VISIBLES = 12   # los renglones que caben en el editor

ARREGLO = []
VARIABLE = ('', 'v', '{}')   # sin contadores de los de siempre: la vista lleva los suyos
# los pueblos, en el lugar del dibujo de la lección (Zam arriba a la izquierda, Jiq arriba a la derecha, Sah en medio…)
NODOS = {'Zam': (60, 40), 'Jiq': (260, 40), 'Sah': (160, 130), 'Ven': (290, 160), 'Cot': (40, 200)}
TRAMOS = [('Sah', 'Jiq', 8), ('Sah', 'Ven', 6), ('Ven', 'Jiq', 4), ('Sah', 'Zam', 60), ('Jiq', 'Zam', 45), ('Sah', 'Cot', 50),
          ('Cot', 'Zam', 40)]
# el ady de la lección (PUEBLOS), en su orden: el for de dijkstra los revisa así
ADY = {'Sah': [('Jiq', 8), ('Ven', 6), ('Zam', 60), ('Cot', 50)],
       'Jiq': [('Sah', 8), ('Ven', 4), ('Zam', 45)],
       'Ven': [('Sah', 6), ('Jiq', 4)],
       'Cot': [('Sah', 50), ('Zam', 40)],
       'Zam': [('Sah', 60), ('Jiq', 45), ('Cot', 40)]}
ORIGEN = 'Sah'
# el ady de la lección, tal cual, y su montículo compacto (para correr la función en Node)
PUEBLOS_JS = '''const ady = {
  Sah: [["Jiq", 8], ["Ven", 6], ["Zam", 60], ["Cot", 50]],
  Jiq: [["Sah", 8], ["Ven", 4], ["Zam", 45]],
  Ven: [["Sah", 6], ["Jiq", 4]],
  Cot: [["Sah", 50], ["Zam", 40]],
  Zam: [["Sah", 60], ["Jiq", 45], ["Cot", 40]],
};'''
MONTICULO_JS = '''function meter(h, par) {
  h.push(par);
  let i = h.length - 1;
  while (i > 0) {
    const p = (i - 1) >> 1;
    if (h[p][0] <= h[i][0]) break;
    [h[p], h[i]] = [h[i], h[p]];
    i = p;
  }
}
function sacar(h) {
  const arriba = h[0], ultimo = h.pop();
  if (h.length > 0) {
    h[0] = ultimo;
    let i = 0;
    while (true) {
      const a = 2 * i + 1, b = 2 * i + 2;
      let m = i;
      if (a < h.length && h[a][0] < h[m][0]) m = a;
      if (b < h.length && h[b][0] < h[m][0]) m = b;
      if (m === i) break;
      [h[m], h[i]] = [h[i], h[m]];
      i = m;
    }
  }
  return arriba;
}'''
ROTULOS = {'inventados': {'es': 'km inventados para el ejercicio', 'en': 'made-up km, just for the exercise'},
           'consola': {'es': 'parejas sacadas: {} · viejas: {}', 'en': 'pairs popped: {} · stale: {}'},
           'titulo_cuenta': {'es': 'CUÁNTO CUESTA', 'en': 'WHAT IT COSTS'},
           'con_cola': {'es': 'CON LA COLA DE PRIORIDAD', 'en': 'WITH A PRIORITY QUEUE'},
           've': {'es': 'V: PUEBLOS · E: TRAMOS', 'en': 'V: TOWNS · E: ROADS'},
           'negativos': {'es': 'SIN PESOS NEGATIVOS', 'en': 'NO NEGATIVE WEIGHTS'},
           'bellman': {'es': 'PARA ESO: BELLMAN-FORD', 'en': 'FOR THOSE: BELLMAN-FORD'},
           'cafe': {'es': 'EN UN CAFÉ DE ÁMSTERDAM', 'en': 'AT A CAFÉ IN AMSTERDAM'},
           'minutos': {'es': 'UNOS 20 MINUTOS', 'en': 'ABOUT 20 MINUTES'},
           'publico': {'es': 'LO PUBLICÓ EN 1959', 'en': 'PUBLISHED IN 1959'},
           'hoy': {'es': 'HOY, EN INTERNET', 'en': 'TODAY, ON THE INTERNET'},
           'routers': {'es': 'LOS ROUTERS CALCULAN SUS RUTAS', 'en': 'ROUTERS WORK OUT THEIR ROUTES'},
           'routers2': {'es': 'CON EL ALGORITMO DE DIJKSTRA', 'en': "WITH DIJKSTRA'S ALGORITHM"}}


# ---------------------------------------------------------------- lo mismo que la función, con lo que pasa en cada paso
def meter(h, par):
    """El meter de la lección: al final y sube mientras su distancia sea menor que la de su padre."""
    h.append(par); i = len(h) - 1
    while i > 0:
        p = (i - 1) >> 1
        if h[p][0] <= h[i][0]:
            break
        h[p], h[i] = h[i], h[p]; i = p


def sacar(h):
    """El sacar de la lección: la de arriba; la última sube a la raíz y baja por la hija menor."""
    arriba = h[0]; ultimo = h.pop()
    if h:
        h[0] = ultimo; i = 0
        while True:
            a, b = 2 * i + 1, 2 * i + 2; m = i
            if a < len(h) and h[a][0] < h[m][0]:
                m = a
            if b < len(h) and h[b][0] < h[m][0]:
                m = b
            if m == i:
                break
            h[m], h[i] = h[i], h[m]; i = m
    return arriba


def dijkstra(origen, ev):
    """La función del vídeo, renglón por renglón (los números de `lineas` son los del editor)."""
    dist = {origen: 0}; heap = [[0, origen]]; sacadas = viejas = 0
    ev.append({'tipo': 'inicio', 'origen': origen, 'heap': [list(p) for p in heap], 'lineas': [2, 3, 4], 'color': 'caso',
               'juntas': True})
    while heap:
        d, v = sacar(heap); sacadas += 1
        ev.append({'tipo': 'saca', 'd': d, 'v': v, 'sacadas': sacadas, 'heap': [list(p) for p in heap], 'lineas': [6, 7],
                   'color': 'saca', 'juntas': True})
        if d > dist[v]:
            viejas += 1
            ev.append({'tipo': 'vieja', 'v': v, 'd': d, 'dist': dist[v], 'viejas': viejas, 'lineas': [8, 9], 'color': 'mal',
                       'juntas': True})
            continue
        ev.append({'tipo': 'fija', 'v': v, 'd': d, 'dist': dist[v], 'lineas': [8], 'color': 'resultado'})
        for w, km in ADY[v]:
            nueva = d + km; antes = dist.get(w)
            mejora = antes is None or nueva < antes
            ev.append({'tipo': 'tramo', 'v': v, 'w': w, 'km': km, 'd': d, 'nueva': nueva, 'antes': antes, 'mejora': mejora,
                       'lineas': [10, 11, 12, 13], 'color': 'compara'})
            if mejora:
                dist[w] = nueva; meter(heap, [nueva, w])
                ev.append({'tipo': 'mejora', 'v': v, 'w': w, 'nueva': nueva, 'heap': [list(p) for p in heap],
                           'lineas': [14, 15], 'color': 'mete', 'juntas': True})
    ev.append({'tipo': 'fin', 'sacadas': sacadas, 'viejas': viejas, 'lineas': [19, 20, 21], 'color': 'resultado',
               'juntas': True})
    return dist, sacadas, viejas


# ---------------------------------------------------------------- lo que se dice, comprobado
_ev = []
DIST, SACADAS, VIEJAS = dijkstra(ORIGEN, _ev)
assert DIST == {'Sah': 0, 'Jiq': 8, 'Ven': 6, 'Zam': 53, 'Cot': 50} and (SACADAS, VIEJAS) == (6, 1)
# el gancho: directo 60; por Jiquilpan 8 + 45 = 53 (los dos tramos de la lección)
_km = {frozenset((a, b)): k for a, b, k in TRAMOS}
assert _km[frozenset(('Sah', 'Zam'))] == 60 and _km[frozenset(('Sah', 'Jiq'))] + _km[frozenset(('Jiq', 'Zam'))] == 53 == DIST['Zam']
assert all(_km[frozenset((a, w))] == k for a in ADY for w, k in ADY[a]) and sum(len(v) for v in ADY.values()) == 2 * len(TRAMOS)
# el orden en que salen: Sah 0, Ven 6, Jiq 8, Cot 50, Zam 53 y la vieja [60, Zam]
SALEN = [(e['d'], e['v']) for e in _ev if e['tipo'] == 'saca']
assert SALEN == [(0, 'Sah'), (6, 'Ven'), (8, 'Jiq'), (50, 'Cot'), (53, 'Zam'), (60, 'Zam')]
assert [(e['v'], e['d'], e['dist']) for e in _ev if e['tipo'] == 'vieja'] == [('Zam', 60, 53)]
# lo que dice LeIA de cada pueblo que sale: Sah mete a los cuatro (8, 6, 60, 50); por Ven, Jiquilpan quedaría en 10 (no
# mejora el 8); por Jiq, Zamora baja de 60 a 53; Cotija y Zamora no mejoran nada
_por = {}
for e in _ev:
    if e['tipo'] == 'tramo':
        _por.setdefault(e['v'], []).append((e['w'], e['nueva'], e['antes'], e['mejora']))
assert _por['Sah'] == [('Jiq', 8, None, True), ('Ven', 6, None, True), ('Zam', 60, None, True), ('Cot', 50, None, True)]
assert _por['Ven'] == [('Sah', 12, 0, False), ('Jiq', 10, 8, False)]
assert _por['Jiq'] == [('Sah', 16, 0, False), ('Ven', 12, 6, False), ('Zam', 53, 60, True)]
assert not any(m for *_, m in _por['Cot'] + _por['Zam'])
# el montículo nunca pasa de 4 parejas (caben en el renglón de abajo)
assert max(len(e['heap']) for e in _ev if 'heap' in e) == 4


def _en_node(lang):
    """La función tal como se ve (en ese idioma), con el ady y el montículo de la lección, corrida en Node."""
    node = shutil.which('node') or '/usr/local/bin/node'
    prog = '\n\n'.join([PUEBLOS_JS, MONTICULO_JS, CODIGO[lang], '''
const salen = [];
const _sacar = sacar;
sacar = (h) => { const p = _sacar(h); salen.push([...p]); return p; };
const dist = dijkstra("Sah");
console.log(JSON.stringify({dist, salen}));'''])
    r = subprocess.run([node, '-'], input=prog, capture_output=True, text=True, check=True)
    consola, datos = r.stdout.strip().split('\n')
    return consola, json.loads(datos)


for _lang, _consola in (('es', 'parejas sacadas: 6 · viejas: 1'), ('en', 'pairs popped: 6 · stale: 1')):
    _c, _js = _en_node(_lang)
    assert _c == _consola == ROTULOS['consola'][_lang].format(SACADAS, VIEJAS), _c
    assert _js['dist'] == DIST and [tuple(p) for p in _js['salen']] == SALEN


# ---------------------------------------------------------------- los pasos que se dibujan
def _escenas():
    E = []
    # 0. el gancho: los pueblos, el tramo directo (60) y el camino por Jiquilpan (53)
    E.append([{'tipo': 'grafo', 'lineas': [], 'color': 'caso'},
              {'tipo': 'ruta', 'camino': ['Sah', 'Zam'], 'km': 60, 'color': 'red', 'texto': 'Sah → Zam = 60', 'lineas': [],
               'peso': 1.6},
              {'tipo': 'ruta', 'camino': ['Sah', 'Jiq', 'Zam'], 'km': 53, 'color': 'lgreen',
               'texto': 'Sah → Jiq → Zam = 8 + 45 = 53', 'lineas': [], 'peso': 2.6}])
    # 1-6. el programa: el inicio; luego, de un `saca` al siguiente, cada pueblo que sale (Cotija y Zamora juntos; la pareja
    # vieja con el final)
    ev = []; dijkstra(ORIGEN, ev)
    cortes = [i for i, e in enumerate(ev) if e['tipo'] == 'saca']
    trozos = [ev[:cortes[0]]] + [ev[a:b] for a, b in zip(cortes, cortes[1:] + [len(ev)])]
    # [inicio], [Sah], [Ven], [Jiq], [Cot], [Zam], [vieja + fin]
    assert len(trozos) == 7
    E += [trozos[0], trozos[1], trozos[2], trozos[3], trozos[4] + trozos[5], trozos[6]]
    return E


ESCENAS = _escenas()
TROZOS = [len(s) for s in ESCENAS]
_TODOS = [e for s in ESCENAS for e in s]
assert [e['tipo'] for e in ESCENAS[-1]] == ['saca', 'vieja', 'fin']


def pasos(_):
    yield from _TODOS


# (los «\u00a0» de la O grande: comercial.py no parte el renglón ahí, y en pantalla son espacios)
GUION = {'es': [
    {'pasos': TROZOS[0], 'desde': 1, 'cara': 'sorpresa',
     'dice': 'De Sahuayo a Zamora, directo, son 60 km. Por Jiquilpan, sólo 53. ¿Cómo se encuentra?',
     'voz': 'De Sahuayo a Zamora, directo, son sesenta kilómetros. Por Jiquilpan, sólo cincuenta y tres. ¿Cómo se encuentra?'},
    {'pasos': TROZOS[1], 'cara': 'pensando',
     'dice': 'Dijkstra lo resuelve: cada pueblo guarda su mejor distancia, y sale primero el más cercano.',
     'voz': 'Dáikstra lo resuelve: cada pueblo guarda su mejor distancia, y sale primero el más cercano.'},
    {'pasos': TROZOS[2], 'cara': 'normal',
     'dice': 'Sale Sahuayo, a 0. Sus tramos: Jiquilpan 8, Venustiano 6, Zamora 60, Cotija 50.',
     'voz': 'Sale Sahuayo, a cero. Sus tramos: Jiquilpan ocho, Venustiano Carranza seis, Zamora sesenta, Cotija cincuenta.'},
    {'pasos': TROZOS[3], 'cara': 'feliz',
     'dice': 'Luego el más cercano: Venustiano, a 6. Por ahí, Jiquilpan quedaría en 10: no mejora.',
     'voz': 'Luego el más cercano: Venustiano, a seis. Por ahí, Jiquilpan quedaría en diez: no mejora.'},
    {'pasos': TROZOS[4], 'cara': 'sorpresa', 'dice': 'Sale Jiquilpan, a 8, y Zamora mejora: 8 más 45, 53.',
     'voz': 'Sale Jiquilpan, a ocho, y Zamora mejora: ocho más cuarenta y cinco, cincuenta y tres.'},
    {'pasos': TROZOS[5], 'cara': 'normal', 'dice': 'Cotija, a 50, no mejora nada. Zamora sale a 53, y ya es definitiva.',
     'voz': 'Cotija, a cincuenta, no mejora nada. Zamora sale a cincuenta y tres, y ya es definitiva.'},
    {'pasos': TROZOS[6], 'cara': 'pensando', 'dice': 'Queda la pareja vieja de Zamora, la de 60: es mayor que 53, y se tira.',
     'voz': 'Queda la pareja vieja de Zamora, la de sesenta: es mayor que cincuenta y tres, y se tira.'},
    {'vista': 'cuenta', 'desde': 5, 'rapida': 0.1, 'negativos': 0.62, 'cara': 'pensando',
     'dice': 'Con la cola de prioridad cuesta O((V\u00a0+\u00a0E)\u00a0log\u00a0V). Eso sí: sin pesos negativos.',
     'voz': 'Con la cola de prioridad cuesta O de, ve más e, por log de ve. Eso sí: sin pesos negativos.'},
    {'vista': 'historia', 'desde': 1, 'cara': 'normal',
     'dice': 'Dijkstra lo pensó en 1956, en la terraza de un café de Ámsterdam, en unos veinte minutos.',
     'voz': 'Dáikstra lo pensó en mil novecientos cincuenta y seis, en la terraza de un café de Ámsterdam, en unos veinte minutos.'},
    {'vista': 'usos', 'cara': 'feliz', 'dice': 'Hoy los routers de internet calculan sus rutas así, con OSPF.',
     'voz': 'Hoy los routers de internet calculan sus rutas así, con o ese pe efe.'},
    {'vista': 'enlace', 'cara': 'guino', 'dice': 'Pruébalo tú en la lección: ayotl.dev/aprende',
     'voz': 'Pruébalo tú en la lección: áyotl punto dev, diagonal aprende.'},
    {'final': True, 'cara': 'guino', 'dice': '¿Ya estás suscrito? Síguenos para más.'},
], 'en': [
    {'pasos': TROZOS[0], 'desde': 1, 'cara': 'sorpresa',
     'dice': 'From Sahuayo to Zamora, direct, is 60 km. Via Jiquilpan, just 53. How do you find it?',
     'voz': 'From Sahuayo to Zamora, direct, is sixty kilometers. Via Jiquilpan, just fifty-three. How do you find it?'},
    {'pasos': TROZOS[1], 'cara': 'pensando',
     'dice': 'Dijkstra solves it: each town keeps its best distance, and the closest one goes first.'},
    {'pasos': TROZOS[2], 'cara': 'normal',
     'dice': 'Out comes Sahuayo, at 0. Its roads: Jiquilpan 8, Venustiano 6, Zamora 60, Cotija 50.',
     'voz': 'Out comes Sahuayo, at zero. Its roads: Jiquilpan eight, Venustiano Carranza six, Zamora sixty, Cotija fifty.'},
    {'pasos': TROZOS[3], 'cara': 'feliz',
     'dice': 'Next, the closest: Venustiano, at 6. That way, Jiquilpan would be 10: no better.',
     'voz': 'Next, the closest: Venustiano, at six. That way, Jiquilpan would be ten: no better.'},
    {'pasos': TROZOS[4], 'cara': 'sorpresa', 'dice': 'Out comes Jiquilpan, at 8, and Zamora improves: 8 plus 45, 53.',
     'voz': 'Out comes Jiquilpan, at eight, and Zamora improves: eight plus forty-five, fifty-three.'},
    {'pasos': TROZOS[5], 'cara': 'normal', 'dice': "Cotija, at 50, improves nothing. Zamora comes out at 53, and that's final.",
     'voz': "Cotija, at fifty, improves nothing. Zamora comes out at fifty-three, and that's final."},
    {'pasos': TROZOS[6], 'cara': 'pensando', 'dice': "Left over is Zamora's stale pair, the 60 one: it's bigger than 53, so out it goes.",
     'voz': "Left over is Zamora's stale pair, the sixty one: it's bigger than fifty-three, so out it goes."},
    {'vista': 'cuenta', 'desde': 5, 'rapida': 0.1, 'negativos': 0.62, 'cara': 'pensando',
     'dice': 'With a priority queue it costs O((V\u00a0+\u00a0E)\u00a0log\u00a0V). One catch: no negative weights.',
     'voz': 'With a priority queue it costs O of, V plus E, times log V. One catch: no negative weights.'},
    {'vista': 'historia', 'desde': 1, 'cara': 'normal',
     'dice': 'Dijkstra thought it up in 1956 on a café terrace in Amsterdam, in about 20 minutes.',
     'voz': 'Dijkstra thought it up in nineteen fifty-six on a café terrace in Amsterdam, in about twenty minutes.'},
    {'vista': 'usos', 'cara': 'feliz', 'dice': 'Today, internet routers work out their routes this way, with OSPF.',
     'voz': 'Today, internet routers work out their routes this way, with O S P F.'},
    {'vista': 'enlace', 'cara': 'guino', 'dice': 'Try it yourself in the lesson: ayotl.dev/en/learn',
     'voz': 'Try it yourself in the lesson, at Ah-yotl dot dev.'},
    {'final': True, 'cara': 'guino', 'dice': 'Are you subscribed yet? Follow us for more.'},
]}

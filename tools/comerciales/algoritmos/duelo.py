"""Duelo: burbuja contra rápido. «Algoritmos en pixel» / «LeIA enseña programación» (4-dic-2026, para el 14-dic). El formato
está explicado en burbuja.py y la vista, en carrera.py: dos columnas con el MISMO arreglo, cada una con su nombre, su código
chiquito y sus contadores, y los dos ordenando al mismo ritmo: una comparación por turno.

Los pasos de cada uno son los de burbuja.py y rapido.py (el mismo código de sus lecciones, src/lib/aprende/algoritmos/
a01-ordenar.ts), repartidos en turnos: cada turno es UNA comparación de cada uno, con lo que la rodea (el intercambio que
provoca, el número que queda fijo, el pivote que se elige o el tramo nuevo). Con estos diez números burbuja hace 45
comparaciones (con diez, siempre: n(n - 1)/2) y el rápido, 23: la mediana de las 3 628 800 maneras de revolver del 1 al 10
(el promedio es 24.4; se eligió un caso típico, no el mejor, que serían 19). En el turno 9 los dos fijan su primer número (el
10 de burbuja llega al final y el pivote 5 queda en su casilla); en el 23 acaba el rápido, con burbuja a la mitad; el 1 de
burbuja, que empieza casi al final, avanza un lugar por pasada. Todo eso se comprueba aquí abajo.

La tabla del final: comparaciones con 10, 1 000 y 1 000 000 números. Burbuja, n(n - 1)/2 (las cuenta igual vengan como vengan;
la lección de burbuja lo comprueba con un ciclo). El rápido, CONTADAS corriendo el código de la lección con el contador de su
paso «Promedio y peor caso» (`c++` dentro del for): con 10, el arreglo del duelo; con 1 000, los mismos números al azar de la
lección (alAzar, semilla 42: 10 811, lo que imprime la lección); con un millón, del 1 al 1 000 000 revueltos con el mismo
generador (Fisher-Yates, semilla 42): 24 136 897, a 2.6 % del promedio teórico 2(n + 1)Hₙ - 4n = 24 785 482 (Wikipedia en
inglés, «Quicksort»: 2n ln n ≈ 1.39 n log₂ n). Con alAzar no sirve para un millón: sólo hay mil valores distintos y este
rápido (Lomuto) se vuelve cuadrático con tantos repetidos. `python3 duelo.py --comprobar` lo vuelve a contar en Node con el
código de la lección.

Los hechos (consultados el 4-dic-2026):
- Tony Hoare (C. A. R. Hoare) inventó el quicksort en 1959, en Moscú (era estudiante visitante de la Universidad Estatal):
  Wikipedia en inglés («Quicksort»: «developed in 1959 by Tony Hoare while he was a visiting student at Moscow State
  University»), su página en Oxford (cs.ox.ac.uk/people/tony.hoare: «In 1959, as a graduate student at Moscow State
  University…»), la ficha de su historia oral en el Computer History Museum (catálogo 102658017: «In 1959, while studying
  machine translation of languages in Moscow, he invented… Quicksort») y el obituario del CHM (murió el 5-mar-2026). La
  Wikipedia de Tony Hoare dice «1959–1960»: dentro de lo mismo. Lo publicó en 1961 (Algorithm 64, Communications of the
  ACM 4(7): Wikipedia y el registro de Oxford, publication8194); en el vídeo no se dice.
- Para qué: un proyecto de traducción automática del ruso al inglés; el diccionario estaba en orden alfabético en una cinta
  magnética, así que convenía ordenar las palabras de la frase antes de buscarlas, para leer la cinta una sola vez (la
  historia oral del CHM, Bowen, 2006, pág. 12; Wikipedia en inglés; Oxford: «to assist in efficient look-up of words in a
  dictionary»).
- Su primera idea fue la burbuja y la descartó por lenta: la historia oral del CHM, pág. 12, con sus palabras («I thought of
  the obvious algorithm, which is now called bubble sort, and rejected that, because that was obviously rather slow, and
  thought of Quicksort as the second thing») y la entrevista de Plus Magazine (Marianne Freiberger, «Happy birthday
  Quicksort!», 4-jun-2021). OJO: la Wikipedia en inglés dice «insertion sort», sin cita propia; las dos fuentes con sus
  palabras dicen burbuja, y LeIA lo cuenta como la primera idea de Hoare, no como un dato de Wikipedia.
- La frase rusa del dibujo, «КОШКА ПЬЕТ МОЛОКО» («el gato toma leche», con е por ё, como se escribe a diario): ordenada por
  el alfabeto ruso (К < М < П) queda КОШКА, МОЛОКО, ПЬЕТ.
"""
import math, os, subprocess, sys

import burbuja
import rapido

CLAVE = 'duelo'
VISTA = 'carrera'
TITULO = {'es': 'DUELO DE ORDENAMIENTOS', 'en': 'SORTING DUEL'}   # los nombres de los dos van abajo, en sus columnas
EPISODIO = {'es': 'Burbuja contra rápido', 'en': 'Bubble sort vs quicksort'}   # el lema de la tarjeta final (caben 26 letras)
ARCHIVO = 'duelo.js'
RUTA = {'es': '/aprende/algoritmos/rapido', 'en': '/en/learn/algoritmos/rapido'}
RUTAS = {'es': ['/aprende/algoritmos/burbuja', '/aprende/algoritmos/rapido'],
         'en': ['/en/learn/algoritmos/burbuja', '/en/learn/algoritmos/rapido']}

ARREGLO = [7, 2, 10, 3, 6, 9, 4, 8, 1, 5]
VARIABLE = ('', 'i', '{}')   # la vista lleva sus propios contadores


def partir(codigo, cortes):
    """El código en media pantalla: a 16 px caben 30 letras por renglón, así que los renglones largos se parten en dos sin
    reescribirlos (la regla de la serie; revisar-codigo.py lo compara sin espacios con la lección). `cortes` = {renglón:
    (el texto con el que empieza el pedazo de abajo, su sangría)}. Devuelve el código partido y, por cada renglón del
    original (desde 1), los renglones del partido en que quedó."""
    salida, mapa = [], {}
    for n, linea in enumerate(codigo.split('\n'), 1):
        if n in cortes:
            corte, sangria = cortes[n]
            k = linea.index(corte)
            mapa[n] = [len(salida) + 1, len(salida) + 2]
            salida += [linea[:k].rstrip(), ' ' * sangria + linea[k:]]
        else:
            mapa[n] = [len(salida) + 1]
            salida.append(linea)
    return '\n'.join(salida), mapa


CODIGO_BURBUJA, MAPA_BURBUJA = partir(burbuja.CODIGO, {3: ('i < n;', 7), 4: ('j < n - i;', 9)})
CODIGO_RAPIDO, MAPA_RAPIDO = partir(rapido.CODIGO, {5: ('j < fin;', 7), 7: ('[a[j], a[i]];', 8), 11: ('[a[fin], a[i]];', 4)})
assert max(map(len, CODIGO_BURBUJA.split('\n'))) <= 30 and max(map(len, CODIGO_RAPIDO.split('\n'))) <= 30
# para revisar-codigo.py: los dos, partidos, tienen que estar enteros en sus lecciones
CODIGO = CODIGO_BURBUJA
PIEZAS = {'rapido': CODIGO_RAPIDO}

# las dos columnas: su nombre, su archivo, su código partido y su color (el del nombre y el de su renglón en la tabla)
LADOS = [
    {'clave': 'burbuja', 'nombre': {'es': 'BURBUJA', 'en': 'BUBBLE SORT'}, 'archivo': 'burbuja.js',
     'codigo': CODIGO_BURBUJA, 'mapa': MAPA_BURBUJA, 'color': 'orange', 'marcas': {}},
    {'clave': 'rapido', 'nombre': {'es': 'RÁPIDO', 'en': 'QUICKSORT'}, 'archivo': 'rapido.js',
     'codigo': CODIGO_RAPIDO, 'mapa': MAPA_RAPIDO, 'color': 'cyan', 'marcas': rapido.MARCAS},
]
ROTULOS = {'vs': 'VS', 'regla': {'es': 'UNA COMPARACIÓN POR TURNO', 'en': 'ONE COMPARISON PER TURN'},
           'listo': {'es': '¡LISTO!', 'en': 'DONE!'},
           'tabla': {'es': 'COMPARACIONES', 'en': 'COMPARISONS'},
           'numeros': {'es': '{} NÚMEROS', 'en': '{} NUMBERS'},
           'azar': {'es': 'RÁPIDO, CON NÚMEROS AL AZAR', 'en': 'QUICKSORT ON RANDOM NUMBERS'},
           'leccion': {'es': 'LAS LECCIONES, CON ESTE MISMO CÓDIGO:', 'en': 'THE LESSONS, WITH THIS SAME CODE:'},
           # la ventana de la historia
           'nombre': 'TONY HOARE', 'cuando': {'es': '1959 · MOSCÚ', 'en': '1959 · MOSCOW'},
           'frase': ['КОШКА', 'ПЬЕТ', 'МОЛОКО'],
           'pie': {'es': ['ORDENABA LAS PALABRAS', 'ANTES DE BUSCARLAS', 'EN EL DICCIONARIO'],
                   'en': ['HE SORTED THE WORDS', 'BEFORE LOOKING THEM UP', 'IN THE DICTIONARY']},
           'idea1': {'es': 'SU PRIMERA IDEA:', 'en': 'HIS FIRST IDEA:'},
           'idea2': {'es': 'MUY LENTA', 'en': 'TOO SLOW'},
           'idea3': {'es': 'LA SEGUNDA: QUICKSORT', 'en': 'THE SECOND: QUICKSORT'}}
assert sorted(ROTULOS['frase'], key=lambda p: ['КМП'.index(p[0])]) == ['КОШКА', 'МОЛОКО', 'ПЬЕТ']


# ---------------------------------------------------------------- los turnos
def agrupar(eventos):
    """Los pasos de un algoritmo en turnos de una comparación: lo que va antes de ella (`antes`: el tramo nuevo, el pivote,
    la pasada, los tramos de uno que quedan fijos al entrar), la comparación y lo que provoca (`despues`: el intercambio, el
    i++, el número que queda fijo, el pivote a su casilla). Lo que sobra al final va con el último turno."""
    turnos, antes = [], []
    for e in eventos:
        if e['tipo'] == 'compara':
            turnos.append({'antes': antes, 'compara': e, 'despues': []}); antes = []
        elif e['tipo'] in ('rango', 'pasada', 'marca') or antes or not turnos:
            antes.append(e)
        else:
            turnos[-1]['despues'].append(e)
    turnos[-1]['despues'] += antes
    return turnos


def turnos_de(arreglo):
    return agrupar(list(burbuja.pasos(arreglo))), agrupar(list(rapido.pasos(arreglo)))


def pasos(arreglo):
    """Un paso 'tic' por turno, con lo de cada lado (None cuando ese ya acabó). El turno en que acaba uno dura más, para
    que se vea el barrido y se oiga la fanfarria."""
    lados = turnos_de(arreglo)
    for k in range(max(map(len, lados))):
        par = [t[k] if k < len(t) else None for t in lados]
        acaba = any(p and any(e['tipo'] == 'fin' for e in p['despues']) for p in par)
        yield {'tipo': 'tic', 'n': k + 1, 'lados': par, 'lineas': [], 'peso': 2.6 if acaba else 1.0}


# ---------------------------------------------------------------- lo que dice LeIA, comprobado
def simula(arreglo):
    """Turno por turno: el arreglo de cada lado, sus contadores y sus fijos al acabar cada turno."""
    b_turnos, r_turnos = turnos_de(arreglo)
    estado = []
    for lado_turnos in (b_turnos, r_turnos):
        a = list(arreglo); fijas = set(); comp = camb = 0; filas = []
        for t in lado_turnos:
            for e in t['antes'] + [t['compara']] + t['despues']:
                if e['tipo'] == 'compara':
                    comp += 1
                elif e['tipo'] == 'cambia':
                    camb += 1; a[e['j']], a[e['k']] = a[e['k']], a[e['j']]
                elif e['tipo'] == 'fija':
                    fijas.add(e['k'])
            filas.append({'a': list(a), 'fijas': set(fijas), 'comp': comp, 'camb': camb})
        estado.append(filas)
    return estado


_B, _R = simula(ARREGLO)
TURNOS = len(_B)
assert TURNOS == 45 == burbuja.comparaciones(10) and len(_R) == 23                    # 45 contra 23
assert _B[-1]['a'] == _R[-1]['a'] == sorted(ARREGLO) and len(_B[-1]['fijas']) == len(_R[-1]['fijas']) == 10
assert (_B[-1]['camb'], _R[-1]['camb']) == (25, 13)
assert ARREGLO[-1] == 5                                                                # «un pivote: el 5»
assert _B[0]['a'][:2] == [2, 7]                                                       # el primer turno de burbuja cambia 7 y 2
assert len(_B[7]['fijas']) == len(_R[7]['fijas']) == 0                                # hasta el turno 9, nadie fijo…
assert _B[8]['fijas'] == {9} and _B[8]['a'][9] == 10                                  # «el 10 llega al final»
assert _R[8]['fijas'] == {4} and _R[8]['a'][4] == 5                                   # «y el 5, a su lugar»
assert 0.45 < 23 / 45 < 0.55 and len(_B[22]['fijas']) == 2                            # «burbuja va a la mitad»
# «el 1 empezó casi al final y sólo avanza un lugar por pasada»: su casilla al acabar cada pasada (9, 8, 7… comparaciones)
_fin_pasada = [sum(range(9, 9 - p, -1)) - 1 for p in range(1, 10)]
_donde_1 = [_B[t]['a'].index(1) for t in _fin_pasada]
assert ARREGLO.index(1) == 8 and _donde_1 == [7, 6, 5, 4, 3, 2, 1, 0, 0]
# los turnos de cada renglón del guion: con qué turno empieza cada uno
CORTES = [1, 3, 10, 18, 24, 31, 40]
assert _R[-1]['comp'] == 23 and CORTES[4] == 24                                       # el rápido acaba en el renglón de antes
assert _B[29]['a'].index(1) == 4 and _B[38]['a'].index(1) == 2                         # en los turnos 31-39 el 1 da dos saltos


def al_azar(n):
    """alAzar de la lección: let s = 42; s = s * 16807 % 2147483647; el número es s % 1000."""
    s, v = 42, []
    for _ in range(n):
        s = s * 16807 % 2147483647; v.append(s % 1000)
    return v


def comparaciones_rapido(v):
    """Las comparaciones (`if (a[j] < p)`) que hace el rápido de la lección; sin recursión, para no toparse con el límite."""
    a, c, pila = list(v), 0, [(0, len(v) - 1)]
    while pila:
        ini, fin = pila.pop()
        if ini >= fin:
            continue
        p, i = a[fin], ini
        for j in range(ini, fin):
            c += 1
            if a[j] < p:
                a[i], a[j] = a[j], a[i]; i += 1
        a[i], a[fin] = a[fin], a[i]
        pila += [(i + 1, fin), (ini, i - 1)]
    assert a == sorted(v)
    return c


assert comparaciones_rapido(ARREGLO) == 23 and comparaciones_rapido(al_azar(1000)) == 10_811
RAPIDO_MILLON = 24_136_897   # contadas en Node con el código de la lección (python3 duelo.py --comprobar)
_H = math.log(1e6) + 0.5772156649 + 1 / 2e6                                            # el número armónico H(1 000 000)
assert abs(RAPIDO_MILLON / (2 * (1e6 + 1) * _H - 4e6) - 1) < 0.03
TABLA = {'filas': [[10, burbuja.comparaciones(10), 23],
                   [1000, burbuja.comparaciones(1000), 10_811],
                   [1_000_000, burbuja.comparaciones(1_000_000), RAPIDO_MILLON]]}
assert TABLA['filas'][2][1] == 499_999_500_000
assert 4.9e11 < TABLA['filas'][2][1] < 5.1e11 and 23.5e6 < RAPIDO_MILLON < 24.5e6        # «medio billón», «unos 24 millones»
assert round(10_811, -2) == 10_800                                                       # «unas 10 800»
COMPLEJIDAD = ['O(n²)', 'O(n log n)']

GUION = {'es': [
    {'vista': 'inicio', 'cara': 'feliz', 'regla': 0.5,
     'dice': '¡Duelo! Burbuja contra rápido, con los mismos números y una comparación por turno.'},
    {'pasos': CORTES[1] - CORTES[0], 'cara': 'normal', 'dice': 'Burbuja compara vecinos. El rápido, todos contra un pivote: el 5.',
     'voz': 'Burbuja compara vecinos. El rápido, todos contra un pivote: el cinco.'},
    {'pasos': CORTES[2] - CORTES[1], 'cara': 'pensando', 'dice': 'Nueve comparaciones cada uno: el 10 llega al final y el 5, a su lugar.',
     'voz': 'Nueve comparaciones cada uno: el diez llega al final y el cinco, a su lugar.'},
    {'pasos': CORTES[3] - CORTES[2], 'cara': 'sorpresa', 'dice': '¡Parejos! Pero el rápido ya trabaja en dos pedazos más chicos.'},
    {'pasos': CORTES[4] - CORTES[3], 'cara': 'feliz', 'dice': 'Y cada pedazo, en otros más chicos… ¡y listo!'},
    {'pasos': CORTES[5] - CORTES[4], 'cara': 'sorpresa', 'dice': '¡El rápido terminó en 23 comparaciones! Burbuja va a la mitad.',
     'voz': '¡El rápido terminó en veintitrés comparaciones! Burbuja va a la mitad.'},
    {'pasos': CORTES[6] - CORTES[5], 'cara': 'pensando', 'dice': 'Mira el 1: sólo avanza un lugar por pasada.',
     'voz': 'Mira el uno: sólo avanza un lugar por pasada.'},
    {'pasos': 'resto', 'cara': 'normal', 'dice': 'Burbuja sigue… ¡por fin! 45 comparaciones.',
     'voz': 'Burbuja sigue… ¡por fin! Cuarenta y cinco comparaciones.'},
    {'vista': 'cuenta', 'filas': [(0, 0.02), (1, 0.3)], 'cara': 'sorpresa',
     'dice': 'Con mil números: medio millón contra unas 10 800.',
     'voz': 'Con mil números: medio millón contra unas diez mil ochocientas.'},
    {'vista': 'cuenta', 'filas': [(2, 0.04)], 'complejidad': 0.66, 'cara': 'sorpresa',
     'dice': 'Con un millón: ¡medio billón contra unos 24 millones! Es n² contra n log n.',
     'voz': 'Con un millón: ¡medio billón contra unos veinticuatro millones! Es ene cuadrada contra ene log ene.'},
    {'vista': 'historia', 'ordena': 0.55, 'cara': 'normal',
     'dice': 'Lo inventó Tony Hoare en 1959, en Moscú: ordenaba palabras para buscarlas en un diccionario.',
     'voz': 'Lo inventó Toni Jor en mil novecientos cincuenta y nueve, en Moscú: ordenaba palabras para buscarlas en un diccionario.'},
    {'vista': 'historia', 'idea': 0.05, 'descarta': 0.62, 'cara': 'guino',
     'dice': '¿Y su primera idea? ¡La burbuja! La descartó por lenta.'},
    {'vista': 'enlace', 'cara': 'guino', 'dice': 'Pruébalos en las lecciones: ayotl.dev/aprende',
     'voz': 'Pruébalos en las lecciones: áyotl punto dev, diagonal aprende.'},
    {'final': True, 'cara': 'guino', 'dice': '¿Ya estás suscrito? Síguenos para más.'},
], 'en': [
    {'vista': 'inicio', 'cara': 'feliz', 'regla': 0.5,
     'dice': 'Sorting duel! Bubble sort versus quicksort: same numbers, one comparison per turn.'},
    {'pasos': CORTES[1] - CORTES[0], 'cara': 'normal', 'dice': 'Bubble sort compares neighbors. Quicksort compares them all to a pivot: the 5.',
     'voz': 'Bubble sort compares neighbors. Quicksort compares them all to a pivot: the five.'},
    {'pasos': CORTES[2] - CORTES[1], 'cara': 'pensando', 'dice': 'Nine comparisons each: the 10 reaches the end, and the 5 lands in its place.',
     'voz': 'Nine comparisons each: the ten reaches the end, and the five lands in its place.'},
    {'pasos': CORTES[3] - CORTES[2], 'cara': 'sorpresa', 'dice': 'Tied! But quicksort is already working on two smaller pieces.'},
    {'pasos': CORTES[4] - CORTES[3], 'cara': 'feliz', 'dice': 'And each piece into smaller ones… done!'},
    {'pasos': CORTES[5] - CORTES[4], 'cara': 'sorpresa', 'dice': 'Quicksort finished in 23 comparisons! Bubble sort is only halfway.',
     'voz': 'Quicksort finished in twenty-three comparisons! Bubble sort is only halfway.'},
    {'pasos': CORTES[6] - CORTES[5], 'cara': 'pensando', 'dice': 'Look at the 1: it only moves one spot per pass.',
     'voz': 'Look at the one: it only moves one spot per pass.'},
    {'pasos': 'resto', 'cara': 'normal', 'dice': 'Bubble sort keeps going… finally! 45 comparisons.',
     'voz': 'Bubble sort keeps going… finally! Forty-five comparisons.'},
    {'vista': 'cuenta', 'filas': [(0, 0.02), (1, 0.3)], 'cara': 'sorpresa',
     'dice': 'With a thousand numbers: half a million versus about 10,800.',
     'voz': 'With a thousand numbers: half a million versus about ten thousand eight hundred.'},
    {'vista': 'cuenta', 'filas': [(2, 0.04)], 'complejidad': 0.66, 'cara': 'sorpresa',
     'dice': "With a million: half a trillion versus about 24 million! It's n² versus n log n.",
     'voz': "With a million: half a trillion versus about twenty-four million! It's n squared versus n log n."},
    {'vista': 'historia', 'ordena': 0.55, 'cara': 'normal',
     'dice': 'Tony Hoare invented it in 1959, in Moscow, to sort words before looking them up in a dictionary.',
     'voz': 'Tony Hoar invented it in nineteen fifty-nine, in Moscow, to sort words before looking them up in a dictionary.'},
    {'vista': 'historia', 'idea': 0.05, 'descarta': 0.6, 'cara': 'guino',
     'dice': 'His first idea? Bubble sort! He dropped it for being too slow.'},
    {'vista': 'enlace', 'cara': 'guino', 'dice': 'Try them in the lessons: ayotl.dev/en/learn',
     'voz': 'Try them in the lessons, at Ah-yotl dot dev.'},
    {'final': True, 'cara': 'guino', 'dice': 'Are you subscribed yet? Follow us for more.'},
]}


def renglones(texto):
    """Cuántos renglones ocupa en el cuadro de diálogo de comercial.py (642 px: 23 letras de Press Start a 27 px; las cifras
    con espacio de miles no se parten). Caben 5: el sexto se sale del cuadro y comercial.py no avisa."""
    import re
    n, largo = 1, 0
    for palabra in re.sub(r'(?<=\d) (?=\d{3}(?!\d))', ' ', texto).split():
        if largo and largo + 1 + len(palabra) > 23:
            n += 1; largo = len(palabra)
        else:
            largo += (1 if largo else 0) + len(palabra)
    return n


for _lang, _g in GUION.items():
    assert sum(r.get('pasos', 0) for r in _g if isinstance(r.get('pasos'), int)) == CORTES[-1] - 1
    for _r in _g:
        assert renglones(_r['dice']) <= 5, (_lang, _r['dice'])
assert len(EPISODIO['es']) <= 26 and len(EPISODIO['en']) <= 26


def comprobar():
    """Vuelve a contar el rápido con el código de la lección, en Node: el arreglo del duelo, alAzar(1000) y un millón
    revuelto (Fisher-Yates con el mismo generador)."""
    codigo = rapido.CODIGO.replace('  for (let j = ini; j < fin; j++) {\n', '  for (let j = ini; j < fin; j++) {\n    c++;\n')
    assert 'c++' in codigo
    js = f'''let c = 0;
{codigo}
function alAzar(n) {{
  let s = 42;
  return Array.from({{ length: n }}, () => (s = s * 16807 % 2147483647) % 1000);
}}
function revueltos(n) {{
  let s = 42;
  const a = Array.from({{ length: n }}, (_, i) => i + 1);
  for (let k = n - 1; k > 0; k--) {{
    s = s * 16807 % 2147483647;
    const r = s % (k + 1);
    [a[k], a[r]] = [a[r], a[k]];
  }}
  return a;
}}
const salida = [];
for (const v of [{ARREGLO}, alAzar(1000), revueltos(1000000)]) {{
  c = 0; rapido(v, 0, v.length - 1);
  for (let k = 1; k < v.length; k++) if (v[k - 1] > v[k]) throw new Error("no quedó ordenado");
  salida.push(c);
}}
console.log(JSON.stringify(salida));'''
    r = subprocess.run(['node', '-e', js], capture_output=True, text=True, check=True)
    cuentas = eval(r.stdout)
    print('el rápido de la lección, contado en Node:', cuentas)
    assert cuentas == [23, 10_811, RAPIDO_MILLON], cuentas
    print('cuadra con la tabla')


if __name__ == '__main__':
    if '--comprobar' in sys.argv:
        comprobar()
    else:
        print(__doc__.split('\n')[0])
        print(CODIGO_BURBUJA); print(); print(CODIGO_RAPIDO)

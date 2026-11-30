"""La criba de Eratóstenes: «Algoritmos en pixel» / «LeIA enseña programación» (30-nov-2026, para el 4-dic). El formato está
explicado en burbuja.py y la vista, en numeros.py: la cuadrícula del 1 al 100, el primo que se mira y sus múltiplos tachándose.

El gancho es la criba entera, de prisa: el 2, el 3, el 5 y el 7 tachan sus múltiplos en olas y quedan los 25 primos. Luego el
programa de verdad, paso por paso: el 2 es primo y tacha de dos en dos desde el 4; el 3, desde el 9 (el 6 ya cayó con el 2);
el 4 se salta; el 5 tacha desde el 25; el 7, desde el 49, y sólo le quedan tres nuevos (49, 77 y 91); al 11 le tocaría desde
el 121, que ya pasa del 100, y lo que queda sin tachar es primo. Después, por qué basta llegar a √100 = 10, cuánto trabaja
(tachadas contra N) y de quién es.

Todo lo calcula criba(), que hace lo mismo que CODIGO; aquí abajo se comprueba que da los mismos primos que dividir uno por
uno (hasta 3 000), que cada primo tacha sólo múltiplos suyos y nunca antes de su cuadrado, que a cada compuesto lo tacha
primero su factor primo más chico, que ningún primo se tacha, que después del 7 no se tacha nada (11² > 100), y las cifras
de la tabla.

Los hechos (Wikipedia en inglés, «Sieve of Eratosthenes» y «Eratosthenes»; en español, «Eratóstenes» y «Criba de
Eratóstenes»; MathWorld, «Sieve of Eratosthenes»; consultadas el 30-nov-2026): Eratóstenes de Cirene, matemático griego
del siglo III a. C. (nació hacia el 276 a. C. en Cirene, hoy Libia: las dos Wikipedias), director de la Biblioteca de
Alejandría, el primero que se sepa que calculó la circunferencia de la Tierra (las dos). La criba se le ATRIBUYE: la
referencia más antigua es de Nicómaco de Gerasa, siglo II d. C., que se la atribuye (Wikipedia en inglés y MathWorld); por
eso LeIA dice «se le atribuye». O(n log log n): Wikipedia en inglés y en español.
"""
import math

CLAVE = 'criba'
VISTA = 'numeros'
TITULO = {'es': 'LA CRIBA DE ERATÓSTENES', 'en': 'THE SIEVE OF ERATOSTHENES'}
EPISODIO = {'es': 'La criba de Eratóstenes', 'en': 'The Sieve of Eratosthenes'}   # el lema de la tarjeta final (caben 26 letras)
ARCHIVO = 'criba.js'
RUTA = {'es': '/aprende/algoritmos/criba-de-eratostenes', 'en': '/en/learn/algoritmos/criba-de-eratostenes'}

# El mismo de la lección (src/lib/aprende/algoritmos/a06-numeros.ts, CRIBA): si cambia uno, cambia el otro. `p*p` va sin
# espacios porque a 24 px caben 38 caracteres por renglón (renderizador.py lo revisa) y con ellos serían 39.
CODIGO = '''function criba(n) {
  const tachado = [], primos = [];
  for (let p = 2; p <= n; p++) {
    if (tachado[p]) continue;
    primos.push(p);
    for (let m = p*p; m <= n; m += p)
      tachado[m] = true;
  }
  return primos;
}'''

ARREGLO = []
VARIABLE = ('', 'p', '{}')   # sin contadores de los de siempre: la vista lleva los suyos
ROTULOS = {'primos': {'es': 'PRIMOS', 'en': 'PRIMES'},
           'nombre': {'es': 'ERATÓSTENES DE CIRENE', 'en': 'ERATOSTHENES OF CYRENE'},
           'siglo': {'es': 'SIGLO III A. C.', 'en': '3RD CENTURY BC'},
           'tierra': {'es': 'CALCULÓ EL TAMAÑO DE LA TIERRA', 'en': 'HE WORKED OUT THE SIZE OF THE EARTH'}}
N = 100


def criba(n):
    """Lo mismo que CODIGO, y además cada tachada en orden: (p, m, si ya estaba tachado)."""
    tachado = [False] * (n + 1); primos = []; tachas = []
    for p in range(2, n + 1):
        if tachado[p]:
            continue
        primos.append(p)
        for m in range(p * p, n + 1, p):
            tachas.append((p, m, tachado[m])); tachado[m] = True
    return primos, tachas


def contar(n):
    """Cuántos primos y cuántas tachadas hasta n, sin guardar la lista (para la tabla: hasta un millón)."""
    tachado = bytearray(n + 1); primos = tachas = 0
    for p in range(2, n + 1):
        if tachado[p]:
            continue
        primos += 1
        if p * p <= n:
            k = len(range(p * p, n + 1, p)); tachas += k
            tachado[p * p::p] = b'\x01' * k
    return primos, tachas


def es_primo(k):
    return k > 1 and all(k % d for d in range(2, math.isqrt(k) + 1))


def menor_factor(k):
    return next(d for d in range(2, k + 1) if k % d == 0)


# lo que se dice: los mismos primos que dividir, desde p² y nunca un primo; el primero que tacha es el factor más chico
for _n in range(0, 3001, 7):
    assert criba(_n)[0] == [k for k in range(2, _n + 1) if es_primo(k)], _n
PRIMOS, TACHAS = criba(N)
assert len(PRIMOS) == 25 and len(TACHAS) == 104
assert all(m % p == 0 and m >= p * p for p, m, _ in TACHAS)                       # nadie se tacha desde antes de p²
_primero = {}
for _p, _m, _ya in TACHAS:
    assert _ya == (_m in _primero)
    _primero.setdefault(_m, _p)
assert set(_primero) == {k for k in range(2, N + 1) if not es_primo(k)}          # todo compuesto, y ningún primo
assert all(_primero[m] == menor_factor(m) for m in _primero)                      # lo tacha primero su factor más chico
assert max(p for p, _, _ in TACHAS) == 7 and 11 * 11 > N and math.isqrt(N) == 10  # después del 7, nada (11² = 121)
assert [m for p, m, ya in TACHAS if p == 7 and not ya] == [49, 77, 91]            # «sólo le quedan tres nuevos»
assert [m for p, m, _ in TACHAS if p == 3][0] == 9 and [m for p, m, _ in TACHAS if p == 5][0] == 25
# la ventana de la raíz: los tres nuevos del 7, con su factor chico (≤ 10) y el grande
RAIZ = {'n': N, 'ejemplos': [(49, 7, 7), (77, 7, 11), (91, 7, 13)],
        'regla': {'es': 'EL FACTOR CHICO NUNCA PASA DE 10', 'en': 'THE SMALL FACTOR IS NEVER OVER 10'},
        'excede': '11 × 11 = 121 > 100'}
assert all(c == a * b and a <= math.isqrt(N) for c, a, b in RAIZ['ejemplos'])
# todo compuesto hasta N tiene un factor ≤ √N
assert all(menor_factor(k) <= math.isqrt(k) for k in range(4, 3001) if not es_primo(k))
# la tabla: N, primos y tachadas; hasta un millón, unas dos tachadas por número
TABLA = {'columnas': ['N', {'es': 'PRIMOS', 'en': 'PRIMES'}, {'es': 'TACHADAS', 'en': 'CROSSED OUT'}],
         'filas': [[n, *contar(n)] for n in (100, 1000, 10_000, 1_000_000)],
         'derechas': [370, 650, 1000], 'colores': ['white', 'lgreen', 'orange']}
assert TABLA['filas'] == [[100, 25, 104], [1000, 168, 1411], [10_000, 1229, 16_981], [1_000_000, 78_498, 2_122_048]]
assert round(2_122_048 / 1_000_000) == 2
COMPLEJIDAD = 'O(n log log n)'
LEYENDA = {'es': 'UNAS 2 TACHADAS POR NÚMERO', 'en': 'ABOUT 2 PER NUMBER'}


def pasos(_):
    # el gancho: la criba entera, en olas
    yield {'tipo': 'caso', 'n': N, 'cols': 10, 'gancho': True, 'lineas': [], 'peso': 0.2}
    for p in PRIMOS:
        if p * p > N:
            break
        yield {'tipo': 'primo', 'p': p, 'lineas': [], 'peso': 0.4}
        ms = [m for q, m, _ in TACHAS if q == p]
        yield {'tipo': 'ola', 'p': p, 'ms': ms, 'lineas': [], 'peso': 0.3 + len(ms) / 50}
    for p in PRIMOS:
        if p * p > N:
            yield {'tipo': 'primo', 'p': p, 'lineas': [], 'peso': 0.05}
    yield {'tipo': 'devuelve', 'lineas': [], 'peso': 1.4}   # los 25, con su destello, un momento antes de empezar otra vez
    # el programa de verdad
    yield {'tipo': 'caso', 'n': N, 'cols': 10, 'lineas': [2], 'color': 'linea'}
    tachado = set()
    for p in range(2, N + 1):
        if p >= 12:   # el barrido del final: examina y salta (o es primo) en un solo paso
            yield {'tipo': 'pasa', 'p': p, 'primo': p not in tachado, 'lineas': [3, 4] if p in tachado else [3, 4, 5], 'color': 'lee'}
            continue
        yield {'tipo': 'examina', 'p': p, 'lineas': [3, 4], 'color': 'lee', **({'peso': 0.35} if 8 <= p <= 10 else {})}
        if p in tachado:
            yield {'tipo': 'salta', 'p': p, 'lineas': [4], 'color': 'mal', **({'peso': 0.35} if 8 <= p <= 10 else {})}
            continue
        yield {'tipo': 'primo', 'p': p, 'lineas': [5], 'color': 'mete'}
        if p * p > N:
            yield {'tipo': 'excede', 'p': p, 'lineas': [6], 'color': 'mal'}
            continue
        for i, m in enumerate(range(p * p, N + 1, p)):
            # despacio los que nombra LeIA (los tres primeros; los del 7, los tres nuevos), los demás de prisa
            lento = (m not in tachado) if p == 7 else i < 3
            yield {'tipo': 'tacha', 'p': p, 'm': m, 'ya': m in tachado, 'lineas': [6, 7], 'color': 'cambia',
                   'peso': 1.0 if lento else (0.4 if p == 7 else 0.14)}
            tachado.add(m)
    yield {'tipo': 'devuelve', 'lineas': [9], 'color': 'resultado', 'peso': 3.0}


# cuántos pasos lleva cada renglón del guion
_EV = list(pasos(None))
_CASO2 = [i for i, e in enumerate(_EV) if e['tipo'] == 'caso'][1]
_i = lambda tipo, p: next(i for i, e in enumerate(_EV) if i > _CASO2 and e['tipo'] == tipo and e.get('p') == p)
_T = [_i('examina', p) for p in (2, 3, 4, 6, 8)]
_TACHA2 = next(i for i, e in enumerate(_EV) if e['tipo'] == 'tacha')
_PASA = next(i for i, e in enumerate(_EV) if e['tipo'] == 'pasa')
TROZOS = [_CASO2,                       # el gancho
          _TACHA2 - _CASO2,             # la cuadrícula otra vez, y el 2 es primo
          _T[1] - _TACHA2,              # sus múltiplos
          _T[2] - _T[1],                # el 3, desde el 9
          _T[3] - _T[2],                # el 4 se salta; el 5, desde el 25
          _T[4] - _T[3],                # el 6 se salta; el 7, desde el 49
          _PASA - _T[4],                # el 8, el 9 y el 10 se saltan; el 11, y 121 > 100
          len(_EV) - _PASA]             # lo que queda sin tachar, y return primos
assert sum(TROZOS) == len(_EV)
assert _EV[_TACHA2 - 1]['tipo'] == 'primo' and _EV[_TACHA2 - 1]['p'] == 2 and _EV[_T[1] - 1]['p'] == 2
assert _EV[_PASA - 1]['tipo'] == 'excede' and _EV[_PASA - 1]['p'] == 11
assert all(menor_factor(k) <= 10 for k in range(4, N + 1) if not es_primo(k))      # «un factor de 10 o menos»

CUENTA = {'filas': [(0, 0.04), (1, 0.16), (2, 0.28), (3, 0.42)], 'complejidad': 0.78}

GUION = {'es': [
    {'pasos': TROZOS[0], 'cara': 'sorpresa', 'dice': 'Los 25 primos hasta el 100, sin una sola división.',
     'voz': 'Los veinticinco primos hasta el cien, sin una sola división.'},
    {'pasos': TROZOS[1], 'cara': 'pensando', 'dice': 'Es la criba de Eratóstenes. Empieza en el 2: nadie lo tachó, es primo.',
     'voz': 'Es la criba de Eratóstenes. Empieza en el dos: nadie lo tachó, es primo.'},
    {'pasos': TROZOS[2], 'cara': 'feliz', 'dice': 'Y tacha sus múltiplos: 4, 6, 8… de dos en dos, sólo sumando.',
     'voz': 'Y tacha sus múltiplos: cuatro, seis, ocho… de dos en dos, sólo sumando.'},
    {'pasos': TROZOS[3], 'cara': 'pensando', 'dice': 'El 3 es primo: tacha desde el 9, porque el 6 ya cayó con el 2.',
     'voz': 'El tres es primo: tacha desde el nueve, porque el seis ya cayó con el dos.'},
    {'pasos': TROZOS[4], 'cara': 'normal', 'dice': 'El 4 ya está tachado: se salta. El 5, desde el 25.',
     'voz': 'El cuatro ya está tachado: se salta. El cinco, desde el veinticinco.'},
    {'pasos': TROZOS[5], 'cara': 'feliz', 'dice': 'El 7, desde el 49: sólo le quedan tres nuevos.',
     'voz': 'El siete, desde el cuarenta y nueve: sólo le quedan tres nuevos.'},
    {'pasos': TROZOS[6], 'cara': 'sorpresa', 'dice': 'Al 11 le tocaría desde el 121… y eso ya pasa del 100.',
     'voz': 'Al once le tocaría desde el ciento veintiuno… y eso ya pasa del cien.'},
    {'pasos': TROZOS[7], 'cara': 'feliz', 'dice': 'Así que todo lo que quedó sin tachar es primo: 25.',
     'voz': 'Así que todo lo que quedó sin tachar es primo: veinticinco.'},
    {'vista': 'raiz', 'ejemplos': 0.32, 'regla': 0.6, 'excede': 0.84, 'cara': 'pensando',
     'dice': 'Basta llegar a la raíz de 100: todo compuesto hasta 100 tiene un factor de 10 o menos.',
     'voz': 'Basta llegar a la raíz de cien: todo número compuesto hasta cien tiene un factor de diez o menos.'},
    {'vista': 'cuenta', **CUENTA, 'cara': 'sorpresa', 'dice': 'Hasta un millón, tacha unos dos millones de veces: apenas dos por número.'},
    {'vista': 'leyenda', 'tierra': 0.55, 'cara': 'normal',
     'dice': 'Se le atribuye a Eratóstenes de Cirene, el griego que calculó el tamaño de la Tierra.'},
    {'vista': 'enlace', 'cara': 'guino', 'dice': 'Pruébalo tú en la lección: ayotl.dev/aprende',
     'voz': 'Pruébalo tú en la lección: áyotl punto dev, diagonal aprende.'},
    {'final': True, 'cara': 'guino', 'dice': '¿Ya estás suscrito? Síguenos para más.'},
], 'en': [
    {'pasos': TROZOS[0], 'cara': 'sorpresa', 'dice': 'All 25 primes up to 100, without a single division.',
     'voz': 'All twenty-five primes up to a hundred, without a single division.'},
    {'pasos': TROZOS[1], 'cara': 'pensando', 'dice': "It's the sieve of Eratosthenes. Start at 2: nobody crossed it out, so it's prime.",
     'voz': "It's the sieve of Eratosthenes. Start at two: nobody crossed it out, so it's prime."},
    {'pasos': TROZOS[2], 'cara': 'feliz', 'dice': 'Then cross out its multiples: 4, 6, 8… counting by twos, just adding.',
     'voz': 'Then cross out its multiples: four, six, eight… counting by twos, just adding.'},
    {'pasos': TROZOS[3], 'cara': 'pensando', 'dice': '3 is prime: it starts at 9, because 6 already fell with 2.',
     'voz': 'Three is prime: it starts at nine, because six already fell with two.'},
    {'pasos': TROZOS[4], 'cara': 'normal', 'dice': '4 is already crossed out: skip it. 5 starts at 25.',
     'voz': 'Four is already crossed out: skip it. Five starts at twenty-five.'},
    {'pasos': TROZOS[5], 'cara': 'feliz', 'dice': '7 starts at 49: only three new ones are left.',
     'voz': 'Seven starts at forty-nine: only three new ones are left.'},
    {'pasos': TROZOS[6], 'cara': 'sorpresa', 'dice': "11 would start at 121… and that's past 100.",
     'voz': "Eleven would start at a hundred twenty-one… and that's past a hundred."},
    {'pasos': TROZOS[7], 'cara': 'feliz', 'dice': 'So everything left uncrossed is prime: 25.',
     'voz': 'So everything left uncrossed is prime: twenty-five.'},
    {'vista': 'raiz', 'ejemplos': 0.32, 'regla': 0.6, 'excede': 0.84, 'cara': 'pensando',
     'dice': 'Going up to the square root of 100 is enough: every composite up to 100 has a factor of 10 or less.',
     'voz': 'Going up to the square root of a hundred is enough: every composite number up to a hundred has a factor of ten or less.'},
    {'vista': 'cuenta', **CUENTA, 'cara': 'sorpresa', 'dice': 'Up to a million, it crosses out about two million times: barely two per number.'},
    {'vista': 'leyenda', 'tierra': 0.55, 'cara': 'normal',
     'dice': "It's credited to Eratosthenes of Cyrene, the Greek who worked out the size of the Earth."},
    {'vista': 'enlace', 'cara': 'guino', 'dice': 'Try it yourself in the lesson: ayotl.dev/en/learn',
     'voz': 'Try it yourself in the lesson, at Ah-yotl dot dev.'},
    {'final': True, 'cara': 'guino', 'dice': 'Are you subscribed yet? Follow us for more.'},
]}

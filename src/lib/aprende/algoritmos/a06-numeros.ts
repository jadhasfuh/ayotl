import type { Unidad } from "../tipos";

/**
 * Unidad 6: números. La criba de Eratóstenes (4-dic-2026), con la misma `criba` del Short de «Algoritmos en pixel»
 * (tools/comerciales/algoritmos/criba.py): si cambia una, cambia la otra (revisar-codigo.py lo comprueba). `p*p` va sin
 * espacios porque en el vídeo caben 38 caracteres por renglón.
 *
 * Los hechos, de Wikipedia («Sieve of Eratosthenes», «Eratosthenes», «Nicomachus», «Eratóstenes», «Criba de Eratóstenes»)
 * y MathWorld («Sieve of Eratosthenes»), 30-nov-2026: Eratóstenes de Cirene, siglo III a. C., el primero que se sepa que
 * calculó la circunferencia de la Tierra; la criba se le atribuye: la referencia más antigua es la «Introducción a la
 * aritmética» de Nicómaco de Gerasa (hacia el año 100), que se la atribuye. O(n log log n).
 */
const CRIBA = `function criba(n) {
  const tachado = [], primos = [];
  for (let p = 2; p <= n; p++) {
    if (tachado[p]) continue;
    primos.push(p);
    for (let m = p*p; m <= n; m += p)
      tachado[m] = true;
  }
  return primos;
}`;

export const A06: Unidad = {
  id: "numeros",
  titulo: { es: "Números", en: "Numbers" },
  lecciones: [
    {
      id: "criba-de-eratostenes",
      video: { es: { id: "tT5dt8UjoYE", desde: "2026-12-04T16:00:00-06:00" }, en: { id: "w6vXD7BX4K0", desde: "2026-12-04T16:20:00-06:00" } },
      titulo: { es: "La criba de Eratóstenes", en: "The sieve of Eratosthenes" },
      resumen: {
        es: "Todos los primos hasta n sin hacer una sola división: tachar los múltiplos de cada primo desde su cuadrado, por qué basta llegar a √n y por qué trabaja casi lo mismo que contar.",
        en: "All the primes up to n without a single division: crossing out the multiples of each prime from its square, why going up to √n is enough, and why it works almost as little as counting.",
      },
      retos: ["prime-number-check"],
      enlaces: [
        { url: "https://es.wikipedia.org/wiki/Criba_de_Erat%C3%B3stenes", texto: { es: "Criba de Eratóstenes (Wikipedia)", en: "Sieve of Eratosthenes (Wikipedia, Spanish)" } },
        { url: "https://en.wikipedia.org/wiki/Sieve_of_Eratosthenes", texto: { es: "Sieve of Eratosthenes (Wikipedia en inglés, con su historia)", en: "Sieve of Eratosthenes (Wikipedia)" } },
        { url: "/aprende/estructuras-de-datos/big-o", texto: { es: "La notación O grande, en «Estructuras de datos»", en: "Big O notation, in \"Data structures\"" } },
      ],
      pasos: [
        {
          tipo: "explica",
          titulo: { es: "Los primos, y la forma lenta de encontrarlos", en: "Primes, and the slow way to find them" },
          texto: {
            es: "Un número es **primo** si sólo se divide exacto entre 1 y entre sí mismo: 2, 3, 5, 7, 11, 13… El 1 no cuenta como primo. Los demás, como 4, 6, 9 o 91, son **compuestos**: se pueden escribir como un producto (91 = 7 × 13).\n\nLa forma directa de saber si k es primo es probar divisores: 2, 3, 4… Basta llegar a √k, porque si k = a × b, uno de los dos no pasa de √k (si los dos pasaran, el producto pasaría de k). Pero para encontrar **todos** los primos hasta n hay que hacer esa prueba con cada número, y cada intento es una división.",
            en: "A number is **prime** if it divides evenly only by 1 and by itself: 2, 3, 5, 7, 11, 13… 1 doesn't count as prime. The others, like 4, 6, 9 or 91, are **composite**: they can be written as a product (91 = 7 × 13).\n\nThe direct way to tell whether k is prime is to try divisors: 2, 3, 4… Going up to √k is enough, because if k = a × b, one of the two is no bigger than √k (if both were, the product would be bigger than k). But to find **all** the primes up to n you have to run that test on every number, and every try is a division.",
          },
          programa: {
            codigo: {
              es: `let divisiones = 0;\n\n// ¿k es primo? Prueba divisores hasta √k\nfunction esPrimo(k) {\n  if (k < 2) return false;\n  for (let d = 2; d * d <= k; d++) {\n    divisiones++;\n    if (k % d === 0) return false;\n  }\n  return true;\n}\n\nconst primos = [];\nfor (let k = 1; k <= 30; k++) if (esPrimo(k)) primos.push(k);\nconsole.log(primos.join(" "));\nconsole.log("divisiones:", divisiones);\nconsole.log("¿91 es primo?", esPrimo(91), "| ¿97?", esPrimo(97));`,
              en: `let divisiones = 0;   // divisions\n\n// is k prime? Try divisors up to √k\nfunction esPrimo(k) {\n  if (k < 2) return false;\n  for (let d = 2; d * d <= k; d++) {\n    divisiones++;\n    if (k % d === 0) return false;\n  }\n  return true;\n}\n\nconst primos = [];   // primes\nfor (let k = 1; k <= 30; k++) if (esPrimo(k)) primos.push(k);\nconsole.log(primos.join(" "));\nconsole.log("divisions:", divisiones);\nconsole.log("is 91 prime?", esPrimo(91), "| 97?", esPrimo(97));`,
            },
            notas: {
              es: "- Hasta 30 hay 10 primos, y salieron con 45 divisiones.\n- `d * d <= k` es la forma de decir «hasta √k» sin sacar raíces.",
              en: "- Up to 30 there are 10 primes, found with 45 divisions.\n- `d * d <= k` is a way of saying \"up to √k\" without taking square roots.",
            },
          },
        },
        {
          tipo: "explica",
          titulo: { es: "La criba: tachar los múltiplos", en: "The sieve: crossing out the multiples" },
          texto: {
            es: "La criba no prueba divisores: **tacha**. Pon en fila los números del 2 a n, sin tachar, y recórrelos en orden:\n\n- Si el número ya está tachado, es compuesto: se salta (`continue`).\n- Si no, ningún primo más chico lo divide (si no, ya lo habría tachado): **es primo**. Se guarda y se tachan sus múltiplos, contando de p en p.\n\nNo hay ni una división: sólo sumas (`m += p`). Éste es el código del vídeo. `tachado` empieza vacío: `tachado[p]` vale `undefined` mientras nadie lo tache, y en el `if` eso cuenta como falso.\n\nSe le atribuye a Eratóstenes de Cirene, el matemático griego del siglo III a. C. que calculó el tamaño de la Tierra. La descripción más antigua que se conserva es de Nicómaco de Gerasa, hacia el año 100, que se la atribuye.",
            en: "The sieve doesn't try divisors: it **crosses out**. Line up the numbers from 2 to n, none crossed out, and go through them in order:\n\n- If the number is already crossed out, it's composite: skip it (`continue`).\n- If not, no smaller prime divides it (otherwise it would have crossed it out): **it's prime**. Keep it and cross out its multiples, counting by p.\n\nThere isn't a single division: only additions (`m += p`). This is the code from the video; `tachado` means crossed out and `primos`, primes. `tachado` starts empty: `tachado[p]` is `undefined` until someone crosses it out, and in the `if` that counts as false.\n\nIt's credited to Eratosthenes of Cyrene, the Greek mathematician of the 3rd century BC who worked out the size of the Earth. The oldest description that survives is by Nicomachus of Gerasa, around the year 100, who credits it to him.",
          },
          dibujo: {
            tipo: "rejilla",
            filas: [".ppxpxpxxx", "pxpxxxpxpx", "xxpxxxxxpx", "pxxxxxpxxx", "pxpxxxpxxx", "xxpxxxxxpx", "pxxxxxpxxx", "pxpxxxxxpx", "xxpxxxxxpx", "xxxxxxpxxx"],
            leyenda: {
              p: { es: "los 25 primos hasta 100, de diez en diez (el 1, arriba a la izquierda, no cuenta)", en: "the 25 primes up to 100, ten per row (1, at the top left, doesn't count)" },
              x: { es: "los tachados: los compuestos", en: "the crossed-out ones: the composites" },
            },
          },
          programa: {
            codigo: {
              es: `${CRIBA}\n\nconst primos = criba(100);\nconsole.log(primos.join(" "));\nconsole.log(primos.length, "primos hasta 100");`,
              en: `${CRIBA}\n\nconst primos = criba(100);\nconsole.log(primos.join(" "));\nconsole.log(primos.length, "primes up to 100");`,
            },
            notas: {
              es: "- Son 25, del 2 al 97: los verdes del dibujo.\n- Cambia el 100 por 1000: salen 168.",
              en: "- There are 25, from 2 to 97: the green ones in the drawing.\n- Change 100 to 1000: you get 168.",
            },
          },
        },
        {
          tipo: "explica",
          titulo: { es: "¿Por qué desde p²?", en: "Why start at p²?" },
          texto: {
            es: "Cuando le toca al 7, el 14, el 21, el 28, el 35 y el 42 ya están tachados: son 7 × 2, 7 × 3, 7 × 4, 7 × 5 y 7 × 6, y cada uno tiene un factor más chico que 7, al que ya le tocó tachar. El primero que ningún primo menor pudo tachar es 7 × 7 = 49. Por eso el `for` de adentro empieza en `p*p`.\n\nUn número sí puede tacharse más de una vez (al 12 lo tachan el 2 y el 3), y no pasa nada: `tachado[m] = true` otra vez. El programa cuenta cuántas veces se tacha si se empieza en `2 * p` y si se empieza en `p * p`.",
            en: "When 7's turn comes, 14, 21, 28, 35 and 42 are already crossed out: they're 7 × 2, 7 × 3, 7 × 4, 7 × 5 and 7 × 6, and each one has a factor smaller than 7 that already had its turn. The first one no smaller prime could cross out is 7 × 7 = 49. That's why the inner `for` starts at `p*p`.\n\nA number can be crossed out more than once (12 gets crossed out by 2 and by 3), and that's fine: `tachado[m] = true` again. The program counts how many times something gets crossed out when you start at `2 * p` and when you start at `p * p`.",
          },
          programa: {
            codigo: {
              es: `// la criba, contando; \`desde(p)\` dice dónde empieza a tachar cada primo\nfunction contar(n, desde) {\n  const tachado = [];\n  let primos = 0, tachadas = 0;\n  for (let p = 2; p <= n; p++) {\n    if (tachado[p]) continue;\n    primos++;\n    for (let m = desde(p); m <= n; m += p) {\n      tachado[m] = true;\n      tachadas++;\n    }\n  }\n  return primos + " primos, " + tachadas + " tachadas";\n}\n\nfor (const n of [100, 10000]) {\n  console.log("hasta", n, "| desde 2p:", contar(n, (p) => 2 * p));\n  console.log("hasta", n, "| desde p²:", contar(n, (p) => p * p));\n}`,
              en: `// the sieve, counting; \`desde(p)\` says where each prime starts crossing out\nfunction contar(n, desde) {\n  const tachado = [];\n  let primos = 0, tachadas = 0;\n  for (let p = 2; p <= n; p++) {\n    if (tachado[p]) continue;\n    primos++;\n    for (let m = desde(p); m <= n; m += p) {\n      tachado[m] = true;\n      tachadas++;\n    }\n  }\n  return primos + " primes, " + tachadas + " crossed out";\n}\n\nfor (const n of [100, 10000]) {\n  console.log("up to", n, "| from 2p:", contar(n, (p) => 2 * p));\n  console.log("up to", n, "| from p²:", contar(n, (p) => p * p));\n}`,
            },
            notas: {
              es: "- Hasta 100: 146 tachadas contra 104, y los mismos 25 primos.\n- Hasta 10 000: 23 071 contra 16 981. Empezar en p² ahorra trabajo sin cambiar el resultado.",
              en: "- Up to 100: 146 crossings against 104, and the same 25 primes.\n- Up to 10,000: 23,071 against 16,981. Starting at p² saves work without changing the result.",
            },
          },
        },
        {
          tipo: "explica",
          titulo: { es: "Basta llegar a √n", en: "Going up to √n is enough" },
          texto: {
            es: "Con n = 100, después del 7 viene el 11, y 11 × 11 = 121 ya pasa de 100: el `for` de adentro no da ni una vuelta, ni para el 11 ni para ningún primo que siga. Todo lo que quedó sin tachar es primo.\n\nLa razón es la misma que en la prueba de divisores: un compuesto hasta n tiene un factor que no pasa de √n, y a ese factor ya le tocó tachar. En el código del vídeo el `for` de afuera llega hasta n porque también es el que **junta** los primos; si sólo quisieras tachar, bastaría con `p * p <= n`.\n\nEl programa busca, entre los compuestos hasta n, el que tiene el factor primo más chico más grande de todos.",
            en: "With n = 100, after 7 comes 11, and 11 × 11 = 121 is already past 100: the inner `for` doesn't run even once, not for 11 nor for any prime after it. Everything left uncrossed is prime.\n\nThe reason is the same as in the divisor test: a composite up to n has a factor no bigger than √n, and that factor has already had its turn. In the video's code the outer `for` goes all the way to n because it's also the one that **collects** the primes; if you only wanted to cross out, `p * p <= n` would be enough.\n\nThe program looks, among the composites up to n, for the one whose smallest prime factor is the biggest of all.",
          },
          programa: {
            codigo: {
              es: `// el primo más chico que divide a k\nconst menor = (k) => { for (let d = 2; ; d++) if (k % d === 0) return d; };\n\nfor (const n of [100, 1000]) {\n  let mayor = 0, quien = 0;\n  for (let k = 4; k <= n; k++) {\n    const d = menor(k);\n    if (d !== k && d > mayor) { mayor = d; quien = k; }   // d === k: k es primo\n  }\n  console.log("hasta", n, "| el factor chico más grande:", mayor, "(en el " + quien + ") | raíz:", Math.sqrt(n).toFixed(1));\n}`,
              en: `// the smallest prime that divides k\nconst menor = (k) => { for (let d = 2; ; d++) if (k % d === 0) return d; };\n\nfor (const n of [100, 1000]) {\n  let mayor = 0, quien = 0;\n  for (let k = 4; k <= n; k++) {\n    const d = menor(k);\n    if (d !== k && d > mayor) { mayor = d; quien = k; }   // d === k: k is prime\n  }\n  console.log("up to", n, "| biggest smallest factor:", mayor, "(in " + quien + ") | root:", Math.sqrt(n).toFixed(1));\n}`,
            },
            notas: {
              es: "- Hasta 100 es el 49 = 7 × 7: ningún compuesto necesita un factor de más de 10.\n- Hasta 1000 es el 961 = 31 × 31, y √1000 ≈ 31.6. Siempre es el cuadrado del último primo cuyo cuadrado no pasa de n.",
              en: "- Up to 100 it's 49 = 7 × 7: no composite needs a factor bigger than 10.\n- Up to 1000 it's 961 = 31 × 31, and √1000 ≈ 31.6. It's always the square of the last prime whose square doesn't go past n.",
            },
          },
        },
        {
          tipo: "explica",
          titulo: { es: "¿Cuánto trabaja? O(n log log n)", en: "How much work? O(n log log n)" },
          texto: {
            es: "Cada primo p tacha unos n / p números, así que el total anda por n/2 + n/3 + n/5 + n/7 + … Esa suma de los inversos de los primos crece muy despacio, como log log n: hasta un millón, la criba tacha unas **2 veces por número**. Es **O(n log log n)**, casi lineal: casi como sólo contar.\n\nLa prueba de divisores, en cambio, hace cada vez más trabajo por número. Lo que la criba gasta es memoria: un lugar por número. Para llegar a miles de millones se hace por tramos (la criba segmentada).",
            en: "Each prime p crosses out about n / p numbers, so the total is around n/2 + n/3 + n/5 + n/7 + … That sum of the reciprocals of the primes grows very slowly, like log log n: up to a million, the sieve crosses out about **2 times per number**. It's **O(n log log n)**, almost linear: almost like just counting.\n\nThe divisor test, on the other hand, does more and more work per number. What the sieve spends is memory: one slot per number. To reach the billions it's done in chunks (the segmented sieve).",
          },
          programa: {
            codigo: {
              es: `// cuántas veces tacha la criba\nfunction tachadas(n) {\n  const tachado = [];\n  let cuenta = 0;\n  for (let p = 2; p <= n; p++) {\n    if (tachado[p]) continue;\n    for (let m = p * p; m <= n; m += p) { tachado[m] = true; cuenta++; }\n  }\n  return cuenta;\n}\n\n// cuántas divisiones hace la prueba de divisores con cada número\nfunction divisiones(n) {\n  let cuenta = 0;\n  for (let k = 2; k <= n; k++)\n    for (let d = 2; d * d <= k; d++) { cuenta++; if (k % d === 0) break; }\n  return cuenta;\n}\n\nfor (const n of [100, 1000, 10000, 100000]) {\n  const t = tachadas(n);\n  console.log("n =", n, "| tachadas:", t, "(" + (t / n).toFixed(2) + " por número) | divisiones:", divisiones(n));\n}`,
              en: `// how many times the sieve crosses out\nfunction tachadas(n) {\n  const tachado = [];\n  let cuenta = 0;\n  for (let p = 2; p <= n; p++) {\n    if (tachado[p]) continue;\n    for (let m = p * p; m <= n; m += p) { tachado[m] = true; cuenta++; }\n  }\n  return cuenta;\n}\n\n// how many divisions the divisor test makes on every number\nfunction divisiones(n) {\n  let cuenta = 0;\n  for (let k = 2; k <= n; k++)\n    for (let d = 2; d * d <= k; d++) { cuenta++; if (k % d === 0) break; }\n  return cuenta;\n}\n\nfor (const n of [100, 1000, 10000, 100000]) {\n  const t = tachadas(n);\n  console.log("n =", n, "| crossed out:", t, "(" + (t / n).toFixed(2) + " per number) | divisions:", divisiones(n));\n}`,
            },
            notas: {
              es: "- Hasta 100 000: 193 078 tachadas (1.93 por número) contra 2 745 694 divisiones.\n- Las tachadas por número casi no crecen (1.04, 1.41, 1.70, 1.93); las divisiones por número pasan de 2 a 27.",
              en: "- Up to 100,000: 193,078 crossings (1.93 per number) against 2,745,694 divisions.\n- Crossings per number barely grow (1.04, 1.41, 1.70, 1.93); divisions per number go from 2 to 27.",
            },
          },
        },
        {
          tipo: "elige",
          pregunta: { es: "Cuando le toca al 5, ¿desde qué número empieza a tachar?", en: "When it's 5's turn, which number does it start crossing out from?" },
          opciones: ["25", "10", "5", "15"],
          correcta: 0,
          porque: {
            es: "El 10, el 15 y el 20 ya los tacharon el 2 y el 3: el primero que le queda es 5 × 5 = 25. Y el 5 no se tacha: es primo.",
            en: "10, 15 and 20 were already crossed out by 2 and 3: the first one left for it is 5 × 5 = 25. And 5 itself isn't crossed out: it's prime.",
          },
        },
        {
          tipo: "elige",
          pregunta: { es: "Con n = 200, ¿cuál es el último primo que todavía tacha algo?", en: "With n = 200, which is the last prime that still crosses something out?" },
          opciones: ["13", "17", "11", "199"],
          correcta: 0,
          porque: {
            es: "13 × 13 = 169 cabe en 200; el siguiente primo, 17, empezaría en 289. √200 ≈ 14.1: los primos hasta ahí son los que tachan.",
            en: "13 × 13 = 169 fits in 200; the next prime, 17, would start at 289. √200 ≈ 14.1: the primes up to there are the ones that cross out.",
          },
        },
        {
          tipo: "elige",
          pregunta: { es: "¿Por qué `tachado` puede empezar como un arreglo vacío?", en: "Why can `tachado` start as an empty array?" },
          opciones: [
            { es: "Porque `tachado[p]` vale `undefined`, y en el `if` eso cuenta como falso", en: "Because `tachado[p]` is `undefined`, and in the `if` that counts as false" },
            { es: "Porque JavaScript llena los arreglos nuevos con `false`", en: "Because JavaScript fills new arrays with `false`" },
            { es: "Porque el `for` de afuera lo llena antes de leerlo", en: "Because the outer `for` fills it before reading it" },
            { es: "No puede: hace falta `.fill(false)`", en: "It can't: you need `.fill(false)`" },
          ],
          correcta: 0,
          porque: {
            es: "Leer una posición que nadie escribió da `undefined`, que el `if` toma como falso. `Array(n + 1).fill(false)` también sirve, y deja claro desde el principio cuánto mide.",
            en: "Reading a slot nobody wrote to gives `undefined`, which the `if` takes as false. `Array(n + 1).fill(false)` works too, and makes its size clear from the start.",
          },
        },
        {
          tipo: "completa",
          pregunta: { es: "Completa la criba.", en: "Complete the sieve." },
          codigo: "function criba(n) {\n  const tachado = [], primos = [];\n  for (let p = 2; p <= n; p++) {\n    if (tachado[p]) ___;\n    primos.push(p);\n    for (let m = ___; m <= n; m += ___)\n      tachado[m] = true;\n  }\n  return primos;\n}",
          huecos: ["continue", "p*p", "p"],
          banco: ["continue", "break", "p*p", "p+p", "p", "1"],
          porque: {
            es: "Si ya está tachado, se salta al siguiente (`break` cortaría el ciclo entero y no saldría ni un primo más). Los múltiplos empiezan en p × p y van de p en p.",
            en: "If it's already crossed out, skip to the next one (`break` would end the whole loop and no more primes would come out). The multiples start at p × p and go up by p.",
          },
        },
        {
          tipo: "ordena",
          pregunta: { es: "Ordena los renglones de `criba`.", en: "Put the lines of `criba` in order." },
          lineas: [
            "function criba(n) {",
            "  const tachado = [], primos = [];",
            "  for (let p = 2; p <= n; p++) {",
            "    if (tachado[p]) continue;",
            "    primos.push(p);",
            "    for (let m = p*p; m <= n; m += p)",
            "      tachado[m] = true;",
            "  }",
            "  return primos;",
            "}",
          ],
          porque: {
            es: "Las dos listas primero; luego el `for` de afuera, que se salta los tachados, guarda el primo y tacha sus múltiplos con el de adentro; al final, `return`.",
            en: "The two lists first; then the outer `for`, which skips the crossed-out ones, keeps the prime and crosses out its multiples with the inner one; at the end, `return`.",
          },
        },
        {
          tipo: "escribe",
          pregunta: {
            es: "Escribe `contarPrimos(n)`: cuántos primos hay del 2 a n, con la criba (sin dividir).",
            en: "Write `contarPrimos(n)` (count primes): how many primes there are from 2 to n, with the sieve (no dividing).",
          },
          inicial: {
            es: "function contarPrimos(n) {\n  // tacha como en la criba y cuenta los que no estaban tachados\n  return 0;\n}\n\nconsole.log(contarPrimos(100));",
            en: "function contarPrimos(n) {\n  // cross out as in the sieve and count the ones that weren't crossed out\n  return 0;\n}\n\nconsole.log(contarPrimos(100));",
          },
          pruebas: [
            { llamada: "contarPrimos(1)", espera: "0" },
            { llamada: "contarPrimos(2)", espera: "1" },
            { llamada: "contarPrimos(10)", espera: "4" },
            { llamada: "contarPrimos(100)", espera: "25" },
            { llamada: "contarPrimos(1000)", espera: "168" },
            { llamada: "contarPrimos(10000)", espera: "1229" },
          ],
          solucion: "function contarPrimos(n) {\n  const tachado = [];\n  let cuantos = 0;\n  for (let p = 2; p <= n; p++) {\n    if (tachado[p]) continue;\n    cuantos++;\n    for (let m = p * p; m <= n; m += p) tachado[m] = true;\n  }\n  return cuantos;\n}",
          porque: {
            es: "Es la criba sin la lista: en vez de `primos.push(p)`, `cuantos++`. Hasta 10 000 son 1 229.",
            en: "It's the sieve without the list: instead of `primos.push(p)`, `cuantos++`. Up to 10,000 there are 1,229.",
          },
        },
        {
          tipo: "escribe",
          pregunta: {
            es: "Escribe `gemelos(n)`: los pares de primos **gemelos** hasta n, los que se llevan 2 (como 11 y 13), en un arreglo de pares `[p, p + 2]` con los dos menores o iguales que n.",
            en: "Write `gemelos(n)` (twins): the pairs of **twin** primes up to n, the ones 2 apart (like 11 and 13), as an array of pairs `[p, p + 2]` with both less than or equal to n.",
          },
          inicial: {
            es: "function gemelos(n) {\n  // 1. una criba hasta n\n  // 2. los p con p y p + 2 sin tachar\n  return [];\n}\n\nconsole.log(gemelos(20));",
            en: "function gemelos(n) {\n  // 1. a sieve up to n\n  // 2. every p where p and p + 2 aren't crossed out\n  return [];\n}\n\nconsole.log(gemelos(20));",
          },
          pruebas: [
            { llamada: "gemelos(4)", espera: "[]" },
            { llamada: "gemelos(10)", espera: "[[3,5],[5,7]]" },
            { llamada: "gemelos(20)", espera: "[[3,5],[5,7],[11,13],[17,19]]" },
            { llamada: "gemelos(100).length", espera: "8" },
            { llamada: "gemelos(1000).length", espera: "35" },
          ],
          solucion: "function gemelos(n) {\n  const tachado = [];\n  for (let p = 2; p <= n; p++) {\n    if (tachado[p]) continue;\n    for (let m = p * p; m <= n; m += p) tachado[m] = true;\n  }\n  const pares = [];\n  for (let p = 2; p + 2 <= n; p++)\n    if (!tachado[p] && !tachado[p + 2]) pares.push([p, p + 2]);\n  return pares;\n}",
          porque: {
            es: "Primero la criba entera; después basta mirar dos casillas: p y p + 2 sin tachar. Hasta 1000 hay 35 pares. Nadie sabe todavía si se acaban alguna vez: es la conjetura de los primos gemelos.",
            en: "First the whole sieve; then it's enough to look at two slots: p and p + 2 not crossed out. Up to 1000 there are 35 pairs. Nobody knows yet whether they ever run out: it's the twin prime conjecture.",
          },
        },
      ],
    },
  ],
};

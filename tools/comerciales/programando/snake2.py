"""«Programando Snake», parte 2 (1-dic-2026, para el domingo 6-dic 18:00): LeIA parte del código con que acaba la parte 1
(snake1.py, FINAL) y llega, paso a paso, al Snake de Daily Challenge: mapas de texto con muros, azar con semilla, los muros
extra del día, el bicho de premio, el hambre, el sonido y la idea del servidor, que vuelve a jugar la partida con la misma
semilla y las mismas teclas. Los nombres y la lógica son los de public/arcade/games/snake.js, core/rng.js, core/map.js,
core/audio.js y verify.js de Daily Challenge; igual.py snake2 lo comprueba tick por tick.

El formato es el de la parte 1 (snake1.py y armar.py): cada versión de un archivo se hace de la anterior con tras(), antes(),
cambia() o bloque(), y P(…, ed=(archivo, versión)) la escribe en pantalla. Lo que corre a la derecha es ese mismo código
(correr.mjs). Renglones de 54 caracteres o menos; cada dato de lo que dice LeIA se comprueba con `armar.py snake2 --revisar`
o contra el código de DC.
"""
from pasos import P, antes, bloque, cambia, tras
import snake1

CLAVE = 'snake-2'
TITULO = {'es': ('PROGRAMANDO', 'SNAKE', 'PARTE 2'), 'en': ('CODING', 'SNAKE', 'PART 2')}
LEMA = {'es': 'Parte 2: muros y servidor', 'en': 'Part 2: walls and a server'}
SUBTITULO = {'es': 'MAPAS, AZAR Y SERVIDOR', 'en': 'MAPS, SEEDS, A SERVER'}
ORDEN = ['index.html', 'renderer.js', 'input.js', 'rng.js', 'map.js', 'audio.js', 'snake.js', 'verify.js', 'main.js']
CAPITULOS = {'es': ['LOS MAPAS', 'LA SEMILLA', 'LOS MUROS DEL DÍA', 'EL BICHO', 'EL HAMBRE', 'EL SONIDO', 'EL SERVIDOR',
                    'A JUGAR'],
             'en': ['THE MAPS', 'THE SEED', "THE DAY'S WALLS", 'THE BUG', 'THE HUNGER', 'THE SOUND', 'THE SERVER',
                    "LET'S PLAY"]}
INICIO = dict(snake1.FINAL)        # de donde parte: el código con que acaba la parte 1
TOTAL1 = snake1.TOTAL
FUENTE = snake1.FUENTE

# ---------------------------------------------------------------- las versiones de cada archivo
# renderer.js: dos colores más (los de core/palette.js) y sprite(), la de core/renderer.js
REN = INICIO['renderer.js']
REN1 = tras(REN, "red: 'hsl(343,70%,54%)',", "  blue: 'hsl(223,70%,54%)',")
REN2 = tras(REN1, 'x += 4;', '''    }
  }

  sprite(rows, x, y, color) {
    rows.forEach((row, j) => {
      for (let i = 0; i < row.length; i++)
        if (row[i] === '1')
          this.rect(x + i, y + j, 1, 1, color);
    });''', quita=1)
REN3 = tras(REN2, "dgray: 'rgb(68,68,68)',", "  gray: 'rgb(136,136,136)',")

# map.js: el mapa snake_01 de content/maps (en un arreglo de renglones, para no pedir el .txt a un servidor) y
# parseMap, la de core/map.js
MAPA = ['xxxxxxxxxxxxxxxx', 'x..............x', 'x..xx......xx..x', 'x..xx......xx..x'] + ['x..............x'] * 4 + [
    'x......p.......x'] + ['x..............x'] * 4 + ['x..xx......xx..x', 'x..xx......xx..x', 'x..............x',
                                                       'xxxxxxxxxxxxxxxx']
MAP1 = 'export const MAP = [\n  \'# snake_01\',\n' + '\n'.join(f"  '{l}'," for l in MAPA) + "\n].join('\\n');"
MAP2 = MAP1 + '''

export function parseMap(text, cols, rows) {
  const lines = text.split('\\n')
    .filter(l => !l.startsWith('#'));
  const grid = [];
  let start = null;
  for (let y = 0; y < rows; y++) {
    const line = lines[y] ?? '';
    const row = [];
    for (let x = 0; x < cols; x++) {
      const c = line[x] ?? ' ';
      row.push(c === 'x' || c === 'X');
      if (c === 'p' || c === 'P') start = { x, y };
    }
    grid.push(row);
  }
  return { grid, start, cols, rows };
}'''

# rng.js: mulberry32 y hashString, las de core/rng.js
RNG1 = '''export function mulberry32(seed) {
  let a = seed >>> 0;
  const next = () => {
    a = (a + 0x6D2B79F5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}'''
RNG2 = tras(RNG1, '/ 4294967296;', '''  };
  const pick = arr =>
    arr[Math.floor(next() * arr.length)];
  return { next, pick };''', quita=1)
RNG3 = RNG2 + '''

export function hashString(str) {
  let h = 0x811c9dc5;
  for (let i = 0; i < str.length; i++) {
    h ^= str.charCodeAt(i);
    h = Math.imul(h, 0x01000193);
  }
  return h >>> 0;
}'''

# audio.js: las notas de core/audio.js (Chip.note y Chip.sfx), en corto
AU1 = '''let ctx = null;

export function unlock() {
  ctx ??= new AudioContext();
  if (ctx.state === 'suspended') ctx.resume();
}'''
AU2 = AU1 + '''

function note(freq, t, dur, type, vol, slide) {
  const osc = ctx.createOscillator();
  const gain = ctx.createGain();
  osc.type = type;
  osc.frequency.setValueAtTime(freq, t);
  if (slide) osc.frequency
    .exponentialRampToValueAtTime(slide, t + dur);
  gain.gain.setValueAtTime(vol, t);
  gain.gain.exponentialRampToValueAtTime(
    0.0001, t + dur);
  osc.connect(gain).connect(ctx.destination);
  osc.start(t);
  osc.stop(t + dur);
}'''
AU3 = AU2 + '''

export function sfx(name) {
  if (!ctx) return;
  const t = ctx.currentTime;
  if (name === 'eat') {
    note(660, t, 0.06, 'square', 0.1);
    note(990, t + 0.06, 0.08, 'square', 0.1);
  } else if (name === 'die') {
    note(400, t, 0.5, 'square', 0.12, 50);
  } else if (name === 'fruta') {
    [880, 1174, 1568].forEach((f, i) =>
      note(f, t + i * 0.05, 0.07, 'triangle', 0.12));
  }
}'''

# verify.js: la de public/arcade/verify.js, sin el registro de juegos
VER = '''import { Snake } from './snake.js';

export function verifyRun(seed, mapText, opts, log) {
  const g = new Snake(seed, mapText, opts);
  let ticks = 0;
  for (const mask of log) {
    if (g.over) break;
    g.update(mask);
    ticks++;
  }
  return { score: g.score, over: g.over, ticks };
}'''

# snake.js: de la clase de la parte 1 a la de games/snake.js
SN = INICIO['snake.js']
# los mapas
SM1 = bloque(tras(SN, "import { PAL } from './renderer.js';", "import { parseMap } from './map.js';"), '  constructor() {',
             'this.dir = { x: 1, y: 0 };', '''  constructor(mapText) {
    const map = parseMap(mapText, COLS, ROWS);
    this.walls = map.grid;
    const start = map.start ?? { x: 8, y: 8 };
    const dir0 = { x: 1, y: 0 };
    const s = start, d = dir0;
    this.body = [start,
      { x: s.x - d.x, y: s.y - d.y },
      { x: s.x - 2 * d.x, y: s.y - 2 * d.y }];
    this.dir = dir0;''')
SM2 = tras(SM1, 'if (y < 0 || y >= ROWS) return false;', '    if (this.walls[y][x]) return false;')
SM3 = tras(SM2, 'r.clear(PAL.black);', '''    for (let y = 0; y < ROWS; y++)
      for (let x = 0; x < COLS; x++)
        if (this.walls[y][x]) r.rect(x * CELL,
          HUD + y * CELL, CELL, CELL, PAL.blue);''')
SM4 = cambia(SM3, '    const dir0 = { x: 1, y: 0 };', '''    const DIRS = [{ x: 1, y: 0 }, { x: -1, y: 0 },
      { x: 0, y: 1 }, { x: 0, y: -1 }];
    const libres = d => {
      let n = 0, x = start.x + d.x, y = start.y + d.y;
      while (x >= 0 && y >= 0 && x < COLS && y < ROWS
        && !this.walls[y][x]) {
        n++; x += d.x; y += d.y;
      }
      return n;
    };
    const dir0 = DIRS.reduce((best, d) =>
      libres(d) > libres(best) ? d : best, DIRS[0]);''')
# la semilla
SS1 = antes(cambia(tras(SM4, "import { parseMap } from './map.js';", "import { mulberry32 } from './rng.js';"),
                   '  constructor(mapText) {', '  constructor(seed, mapText) {'),
            '    const map = parseMap(', '    this.rng = mulberry32(seed);')
SS2 = bloque(SS1, '  spawnFood() {', 'this.food = free[Math.floor(n)];', '''  randomEmpty() {
    const free = [];
    for (let y = 0; y < ROWS; y++)
      for (let x = 0; x < COLS; x++)
        if (this.isFree(x, y)) free.push({ x, y });
    return free.length ? this.rng.pick(free) : null;
  }

  spawnFood() {
    this.food = this.randomEmpty();''')
# los muros extra del día
SW1 = tras(tras(cambia(SS2, '  constructor(seed, mapText) {', '  constructor(seed, mapText, opts = {}) {'),
                'this.rng = mulberry32(seed);', '    const extraWalls = Math.max(0, opts.param ?? 4);'),
           '{ x: s.x - 2 * d.x', '''    for (let i = 0; i < extraWalls; i++) {
      for (let intento = 0; intento < 12; intento++) {
        const c = this.randomEmpty(q =>
          Math.abs(q.x - start.x)
          + Math.abs(q.y - start.y) > 5);
        if (!c) break;
        this.walls[c.y][c.x] = true;
        if (this.arenaEntera(start)) break;
        this.walls[c.y][c.x] = false;
      }
    }''')
SW2 = bloque(SW1, '  randomEmpty() {', 'if (this.isFree(x, y)) free.push({ x, y });', '''  randomEmpty(filter = () => true) {
    const free = [];
    for (let y = 0; y < ROWS; y++)
      for (let x = 0; x < COLS; x++)
        if (this.isFree(x, y) && filter({ x, y }))
          free.push({ x, y });''')
SW3 = antes(tras(SW2, 'export const HUD = 16;', 'const PASOS = [[0, -1], [0, 1], [-1, 0], [1, 0]];'), '  isFree(x, y) {', '''  arenaEntera(start) {
    const visto = new Set([start.y * COLS + start.x]);
    const cola = [start];
    let libres = 0;
    for (let y = 0; y < ROWS; y++)
      for (let x = 0; x < COLS; x++)
        if (!this.walls[y][x]) libres++;
    while (cola.length) {
      const { x, y } = cola.pop();
      for (const [dx, dy] of PASOS) {
        const nx = x + dx, ny = y + dy;
        const k = ny * COLS + nx;
        if (nx < 0 || nx >= COLS) continue;
        if (ny < 0 || ny >= ROWS) continue;
        if (this.walls[ny][nx]) continue;
        if (visto.has(k)) continue;
        visto.add(k);
        cola.push({ x: nx, y: ny });
      }
    }
    return visto.size === libres;
  }
''')
# el bicho
BICHO = ['.1......1.', '..1....1..', '...1111...', '..111111..', '.11.11.11.', '.11111111.', '..111111..', '.1.1..1.1.',
         '1..1..1..1', '..........']
SB1 = tras(SW3, 'const PASOS = ', 'const BICHO_CADA = 5, BICHO_DURA = 150;\nconst BICHO = [\n'
           + '\n'.join(f"  '{l}'," for l in BICHO) + '\n];')
SB2 = tras(antes(bloque(SB1, '  spawnFood() {', 'this.food = this.randomEmpty();', '''  spawnFood() {
    const bi = this.bicho;
    this.food = this.randomEmpty(q =>
      !(bi && q.x === bi.x && q.y === bi.y));'''), '    this.spawnFood();', '    this.bicho = null;'),
           '!(bi && q.x === bi.x && q.y === bi.y));', '''  }

  spawnBicho() {
    const h = this.body[0], f = this.food;
    const c = this.randomEmpty(q =>
      Math.abs(q.x - h.x) + Math.abs(q.y - h.y) > 3
      && !(f && q.x === f.x && q.y === f.y));
    this.bicho = c && { ...c, vida: BICHO_DURA };''')
SB3 = tras(SB2, '    this.tick++;', '''    if (this.bicho && --this.bicho.vida <= 0)
      this.bicho = null;''')
SB4 = tras(SB3, '    this.body.unshift(head);', '''    const bi = this.bicho;
    if (bi && head.x === bi.x && head.y === bi.y) {
      this.score += 50 + 5 * Math.ceil(bi.vida / 30);
      this.bicho = null;
    }''')
SB4 = tras(SB4, '8 - Math.floor(this.eaten / 4));', '''      if (this.eaten % BICHO_CADA === 0)
        this.spawnBicho();''')
SB5 = tras(tras(SB4, 'CELL - 2, CELL - 2, PAL.red);', '''    const bi = this.bicho;
    if (bi && (bi.vida > 45 || this.tick % 6 < 3))
      r.sprite(BICHO, bi.x * CELL, HUD + bi.y * CELL,
        PAL.yellow);'''), "r.text('X' + this.eaten, 132, 5, PAL.yellow);", '''    if (bi) r.text(String(Math.ceil(bi.vida / 30)),
      112, 5, PAL.yellow);''')
SB6 = cambia(SB5, '      if (!this.food) this.over = true;', '''      if (!this.food) {
        this.over = true;
        this.score += 500;
      }''')
# el hambre
SH1 = tras(SB6, 'export const HUD = 16;', 'const HAMBRE = 30 * 30;')
SH1 = cambia(SH1, '    this.bicho = null;', '    this.bicho = null;\n    this.hambre = HAMBRE;')
SH1 = tras(SH1, 'if (this.bicho && --this.bicho.vida <= 0)', '''      this.bicho = null;
    if (--this.hambre <= 0) {
      this.over = true;
      return;
    }''', quita=1)
SH1 = tras(SH1, '      this.eaten++;', '      this.hambre = HAMBRE;')
SH2 = tras(SH1, '      112, 5, PAL.yellow);', '''    const apuro = this.hambre < 150;
    if (!apuro || this.tick % 10 < 6) r.rect(4, 12,
      Math.ceil(this.hambre / HAMBRE * 152), 2,
      apuro ? PAL.red : PAL.gray);''')
# el sonido: el juego sólo apunta lo que pasó
SE1 = tras(SH2, '    this.over = false;', '    this.events = [];')
SE1 = antes(SE1, '    if (this.over) return;', '    this.events.length = 0;')
SE1 = '\n'.join(l + "\n" + l[:len(l) - len(l.lstrip())] + "this.events.push('die');" if l.strip() == 'this.over = true;'
                and n.strip() == 'return;' else l for l, n in zip(SE1.split('\n'), SE1.split('\n')[1:] + ['']))
SE1 = tras(SE1, '50 + 5 * Math.ceil(bi.vida / 30);', '''      this.bicho = null;
      this.events.push('fruta');''', quita=1)
SE1 = tras(SE1, '8 - Math.floor(this.eaten / 4));', "      this.events.push('eat');")

# main.js
MA = INICIO['main.js']
MA1 = cambia(tras(MA, "import { poll } from './input.js';", "import { MAP } from './map.js';"), 'const game = new Snake();',
             'const game = new Snake(MAP);')
MA2 = cambia(tras(MA1, "import { MAP } from './map.js';", "import { hashString } from './rng.js';"), 'const game = new Snake(MAP);',
             '''const seed = hashString(new Date().toDateString());
const game = new Snake(seed, MAP);''')
MA3 = cambia(MA2, 'const game = new Snake(seed, MAP);', '''const opts = { param: 3 };
const game = new Snake(seed, MAP, opts);''')
MA4 = cambia(tras(tras(MA3, "import { hashString } from './rng.js';", "import { unlock, sfx } from './audio.js';"),
                  'const game = new Snake(seed, MAP, opts);', "addEventListener('keydown', unlock);"),
             '    game.update(poll());', '''    const mask = poll();
    game.update(mask);
    game.events.forEach(sfx);''')
MA5 = cambia(tras(tras(MA4, "import { unlock, sfx } from './audio.js';", "import { verifyRun } from './verify.js';"),
                  'const game = new Snake(seed, MAP, opts);', 'const log = [];'), '    const mask = poll();', '''    const mask = poll();
    log.push(mask);''')
MA6 = cambia(tras(MA5, '    game.events.forEach(sfx);', '''    if (game.over)
      console.log(verifyRun(seed, MAP, opts, log));'''), '  while (acc >= TICK_MS) {',
             '  while (acc >= TICK_MS && !game.over) {')

FINAL = {'index.html': INICIO['index.html'], 'renderer.js': REN3, 'input.js': INICIO['input.js'], 'rng.js': RNG3,
         'map.js': MAP2, 'audio.js': AU3, 'snake.js': SE1, 'verify.js': VER, 'main.js': MA6}
TOTAL = sum(len(v.split('\n')) for v in FINAL.values())
NUEVAS = TOTAL - TOTAL1
assert all(len(l) <= 54 for v in FINAL.values() for l in v.split('\n')), [l for v in FINAL.values() for l in v.split('\n') if len(l) > 54]

# ---------------------------------------------------------------- lo que hace falta para los dibujos y las corridas
PANELES = 'paneles2'                 # armar.py lo importa: los dibujos de esta parte
FILAS = ['# snake_01'] + MAPA        # el mapa como se ve en map.js
BASE = {(x, y) for y, f in enumerate(MAPA) for x, c in enumerate(f) if c == 'x'}
SALIDA = next((x, y) for y, f in enumerate(MAPA) for x, c in enumerate(f) if c == 'p')


def _libres(dx, dy):
    """Las casillas libres desde la salida hacia un lado, como libres() del constructor."""
    n, x, y = 0, SALIDA[0] + dx, SALIDA[1] + dy
    while 0 <= x < 16 and 0 <= y < 17 and MAPA[y][x] != 'x':
        n, x, y = n + 1, x + dx, y + dy
    return n


DIRECCIONES = [(dx, dy, f, _libres(dx, dy)) for dx, dy, f in ((1, 0, '▶'), (-1, 0, '◀'), (0, 1, '▼'), (0, -1, '▲'))]
assert [d[3] for d in DIRECCIONES] == [7, 6, 7, 7] and SALIDA == (7, 8)   # lo que dice LeIA: empate a siete, gana la derecha
DIA, MANANA = 'Sun Dec 06 2026', 'Mon Dec 07 2026'      # new Date().toDateString() el día del estreno (correr.mjs: `fecha`)
DIAS = [DIA, MANANA, 'Tue Dec 08 2026', 'Wed Dec 09 2026']
REAL = {'juego': 'snake', 'mapa': 'snake_04', 'semilla': 20261206, 'param': 3, 'saltar': 1200}
REINICIA = 'Object.assign(game, new Snake(seed, MAP));'
DIA_JS = lambda d: f"Object.assign(game, new Snake(hashString('{d}'), MAP, opts)); game.dia = '{d}'; game.render(r);"
EXTRA_MUROS = '({ muros: game.walls.flatMap((f, y) => f.flatMap((w, x) => w ? [[x, y]] : [])), dia: game.dia })'
EXTRA_LOG = "({ n: log.length, cola: log.slice(-24).map(m => String.fromCharCode(48 + m)).join('') })"
# la serpiente de cuatro que da vueltas en su cuadro de 2 x 2 (la de la parte 1), con la fruta lejos
CUADRO = ('game.body = [{ x: 8, y: 8 }, { x: 7, y: 8 }, { x: 7, y: 9 }, { x: 8, y: 9 }]; game.dir = game.nextDir = { x: 1, y: 0 };'
          ' game.food = game.randomEmpty(q => q.x > 11 && q.y > 11); game.bicho = null; game.tick = 0; game.interval = 16;')
VUELTAS = snake1.VUELTAS
PASOS_QUE_SE_OYEN = ('perro', 'cansa')
# la partida de la consola (capítulo del servidor): el bot juega HASTA segundos, suelta las teclas y choca; lo que sale
# (lo comprueba revisar(): los puntos, el log y cuándo choca)
BOCADO = 65            # lo que vale el bicho en la corrida 'bicho' (de 10 a 75 puntos; lo comprueba revisar)
HAMBRE_CANSA = 165     # lo que le queda de hambre en la corrida 'cansa': se acaba a los 5.5 s, en «…y ahora sí, se acaba»
HASTA, PUNTOS, REGISTRO = 4.2, 30, '1111888888888888800'

ARCHIVOS = {'es': [('index.html', 'LA PÁGINA', False), ('renderer.js', 'PINTA', False), ('input.js', 'LEE LAS TECLAS', False),
                   ('rng.js', 'EL AZAR CON SEMILLA', True), ('map.js', 'EL MAPA', True), ('audio.js', 'LOS SONIDOS', True),
                   ('snake.js', 'EL JUEGO', False), ('verify.js', 'LO DEL SERVIDOR', True), ('main.js', 'LO JUNTA TODO', False)],
            'en': [('index.html', 'THE PAGE', False), ('renderer.js', 'DRAWS', False), ('input.js', 'READS THE KEYS', False),
                   ('rng.js', 'SEEDED RANDOMNESS', True), ('map.js', 'THE MAP', True), ('audio.js', 'THE SOUNDS', True),
                   ('snake.js', 'THE GAME', False), ('verify.js', "THE SERVER'S PART", True), ('main.js', 'TIES IT TOGETHER', False)]}
ROT = {'es': {'cierre': 'El servidor de verdad', 'nuestro': 'MI PARTIDA', 'dc': 'EL MOTOR DE DC'},
       'en': {'cierre': 'The real server', 'nuestro': 'MY GAME', 'dc': "DC'S ENGINE"}}

# ---------------------------------------------------------------- lo que dice LeIA y lo que se ve
assert TOTAL1 == 205
GUION = [
    # ------------------------------------------------ la entrada
    P(f'¡Hola de nuevo! Soy LeIA. En la parte 1 programamos un Snake en {TOTAL1} líneas: se mueve, come, crece y choca.',
      voz='¡Hola de nuevo! Soy Leia. En la parte uno programamos un Snake en doscientas cinco líneas: se mueve, come, crece y choca.',
      cara='feliz', vista='portada', corre={'id': 'real', 'dc': REAL}),
    P('Hoy lo convertimos en el de Daily Challenge: mapas con muros, azar con semilla, un bicho de premio, hambre y sonido.',
      vista='portada', corre='real'),
    P('Y lo mejor: un servidor que no se cree tu puntaje, y vuelve a jugar tu partida para comprobarlo.', cara='sorpresa',
      vista='portada', corre='real'),
    P('Partimos del código con que acabó la parte 1, tal cual. Si no la has visto, está en este canal.',
      voz='Partimos del código con que acabó la parte uno, tal cual. Si no la has visto, está en este canal.', cara='guino',
      vista='portada', corre='real'),

    # ------------------------------------------------ 1 los mapas
    P('A los cinco archivos de la parte 1 se suman cuatro. El primero, map.js: el mapa.',
      voz='A los cinco archivos de la parte uno se suman cuatro. El primero, map punto jota ese: el mapa.',
      cap=0, ed=('map.js', MAP1), panel=('archivos2', ARCHIVOS, 'map.js')),
    P('En Daily Challenge, cada mapa es un archivo de texto: x es muro, punto es piso y p, la salida. Éste es snake_01, la arena con pilares.',
      voz='En Daily Challenge, cada mapa es un archivo de texto: equis es muro, punto es piso y pe, la salida. Éste es snake cero uno, la arena con pilares.',
      panel=('mapa', FILAS, 'texto'), resalta=[("'x......p.......x',", 0.4)]),
    P('Aquí va pegado renglón por renglón, y join lo junta en un solo texto, como si viniera del archivo.',
      voz='Aquí va pegado renglón por renglón, y yoin lo junta en un solo texto, como si viniera del archivo.',
      panel=('mapa', FILAS, 'texto'), resalta=[(".join('\\n');", 0.3)]),
    P('parseMap lo lee: se salta los renglones que empiezan con gato, que son comentarios…',
      voz='Pars map lo lee: se salta los renglones que empiezan con gato, que son comentarios…',
      ed=('map.js', MAP2), panel=('mapa', FILAS, 'texto')),
    P('…y recorre letra por letra. Sale una rejilla: true donde hay muro y false donde no. Y apunta la casilla de la p.',
      voz='…y recorre letra por letra. Sale una rejilla: tru donde hay muro y fols donde no. Y apunta la casilla de la pe.',
      panel=('mapa', FILAS, 'rejilla'), resalta=[("row.push(c === 'x'", 0.0), ('start = { x, y };', 0.72)]),
    P('En snake.js, el constructor recibe ese texto, guarda los muros y pone la cabeza en la salida.',
      voz='En snake punto jota ese, el constructor recibe ese texto, guarda los muros y pone la cabeza en la salida.',
      ed=[('snake.js', SM1), ('main.js', MA1)], panel=('mapa', FILAS, 'hecho')),
    P('isFree ya revisaba el tablero y el cuerpo. Ahora, también los muros: un renglón y listo.',
      voz='Is fri ya revisaba el tablero y el cuerpo. Ahora, también los muros: un renglón y listo.',
      ed=('snake.js', SM2), panel=('mapa', FILAS, 'hecho')),
    P('Y render pinta cada muro como una casilla azul: un color más en la paleta.',
      ed=[('renderer.js', REN1), ('snake.js', SM3)], corre={'id': 'mapa', 'bot': True, 'semilla': 5, 'desde': 0.78}),
    P('¡Ya hay arena! Y los pilares no son de adorno: chocar con uno es perder.', cara='feliz', corre='mapa'),
    P('¿Hacia dónde arranca? Hacia donde haya más camino libre, contando casillas hasta topar con un muro.', cara='pensando',
      ed=('snake.js', SM4), panel=('direccion', SALIDA, DIRECCIONES, 'cuenta'),
      corre={'id': 'arranque', 'quieto': True, 'manual': [(0, 'game.render(r);')]}),
    P('Así nadie empieza mirando la pared. Aquí hay empate a siete, y gana la derecha, que va primero en la lista.',
      panel=('direccion', SALIDA, DIRECCIONES, 'gana'), corre='arranque', resalta=[('libres(d) > libres(best)', 0.3)]),

    # ------------------------------------------------ 2 la semilla
    P('Ahora, el azar. En la parte 1, la fruta salía con Math.random: cada partida, distinta.',
      voz='Ahora, el azar. En la parte uno, la fruta salía con mat rándom: cada partida, distinta.',
      cap=1, ve='snake.js', resalta=[('Math.random()', 0.45)], corre='mapa'),
    P('Pero el reto de Daily Challenge es igual para todos: la misma fruta, en el mismo lugar, el mismo día.', corre='mapa'),
    P('Hace falta un azar que se pueda repetir: un generador con semilla. Daily Challenge usa mulberry32.',
      voz='Hace falta un azar que se pueda repetir: un generador con semilla. Daily Challenge usa málberri treinta y dos.',
      ed=('rng.js', RNG1), panel=('archivos2', ARCHIVOS, 'rng.js')),
    P('¿Qué hace cada renglón? Revuelve los bits de un número de 32 bits, una y otra vez. Ni yo lo entiendo, y eso que soy puro bit.',
      voz='¿Qué hace cada renglón? Revuelve los bits de un número de treinta y dos bits, una y otra vez. Ni yo lo entiendo, y eso que soy puro bit.',
      cara='guino', resalta=[(('t = Math.imul(t ^ (t >>> 15)', 'return ((t ^'), 0.1)], panel=('semilla', [7, 7, 8])),
    P('Lo importante: no tiene nada de azar. Con la misma semilla sale la misma lista de números, en cualquier computadora.',
      panel=('semilla', [7, 7, 8], True)),
    P('pick toma uno de una lista, con el siguiente número.', voz='Pik toma uno de una lista, con el siguiente número.',
      ed=('rng.js', RNG2), panel=('semilla', [7, 7, 8], True)),
    P('El juego crea su generador con la semilla. Y para la fruta, randomEmpty elige una casilla libre con pick.',
      voz='El juego crea su generador con la semilla. Y para la fruta, rándom émpti elige una casilla libre con pik.',
      ed=('snake.js', SS2), panel=('archivos2', ARCHIVOS, 'snake.js')),
    P('¿Y la semilla? En Daily Challenge sale de la fecha: hashString convierte el día en un número.',
      voz='¿Y la semilla? En Daily Challenge sale de la fecha: jash string convierte el día en un número.',
      ed=[('rng.js', RNG3), ('main.js', MA2)], panel=('hash', [DIA, MANANA])),
    P('Así, todos los que juegan hoy tienen la misma partida. Y mañana, otra.', cara='feliz', panel=('hash', [DIA, MANANA], True),
      resalta=[('const seed = hashString', 0.0)]),
    P('Mira: la reinicio con la misma semilla… y todo vuelve a pasar igual.', cara='guino',
      corre={'id': 'otra', 'bot': True, 'manual': [(s, REINICIA) for s in (3.2, 6.4, 9.6, 12.8)]}),
    P('La misma fruta, en el mismo lugar, y las mismas vueltas. Así de aburrido es el determinismo, y así de útil.', corre='otra'),

    # ------------------------------------------------ 3 los muros del día
    P('Con un azar que se repite, cada día puede traer su sorpresa: muros extra, puestos al azar.', cap=2, ed=('snake.js', SW1)),
    P('Siempre a más de cinco pasos de la salida, para que nadie choque nada más arrancar.',
      resalta=[(('Math.abs(q.x - start.x)', '+ Math.abs(q.y - start.y) > 5);'), 0.1)]),
    P('randomEmpty ahora acepta un filtro: una función que dice sí o no a cada casilla.',
      voz='Rándom émpti ahora acepta un filtro: una función que dice sí o no a cada casilla.', ed=('snake.js', SW2)),
    P('Pero un muro mal puesto puede partir la arena en dos, y la fruta podría salir del otro lado, donde no llegas.',
      cara='pensando', panel=('relleno', 'parte')),
    P('arenaEntera lo revisa con un relleno, como la cubeta de pintura: desde la salida, marca todo lo que alcanza…',
      voz='Arena entera lo revisa con un relleno, como la cubeta de pintura: desde la salida, marca todo lo que alcanza…',
      ed=('snake.js', SW3), panel=('relleno', 'rellena')),
    P('…y si no llegó a todas las casillas libres, quita ese muro y lo prueba en otro lugar. Hasta doce veces.',
      ve='snake.js', resalta=[('this.walls[c.y][c.x] = false;', 0.25)], panel=('relleno', 'quita')),
    P('En main.js le pedimos tres. Y cada día caen en otro lugar.', voz='En main le pedimos tres. Y cada día caen en otro lugar.',
      ed=('main.js', MA3), panel=('muros', BASE),
      corre={'id': 'muros', 'quieto': True, 'desde': 0.45, 'extra': EXTRA_MUROS, 'manual': [(0, DIA_JS(DIAS[0]))]}),
    P('Hoy, mañana, pasado… El mapa es el mismo, pero cada día se juega distinto.', panel=('muros', BASE),
      corre={'id': 'muros', 'manual': [(t, DIA_JS(d)) for t, d in zip((0.85, 1.7, 3.6), DIAS[1:])]}),

    # ------------------------------------------------ 4 el bicho
    P('Ahora, el bicho de premio. Viene del Snake II de los teléfonos Nokia. Aquí sale uno cada cinco frutas, por cinco segundos.',
      voz='Ahora, el bicho de premio. Viene del Snake dos de los teléfonos Nokia. Aquí sale uno cada cinco frutas, por cinco segundos.',
      cap=3, ed=('snake.js', SB1)),
    P('Se dibuja como las letras del marcador: unos y puntos, de diez por diez. Y el pincel aprende a pintarlo: sprite.',
      voz='Se dibuja como las letras del marcador: unos y puntos, de diez por diez. Y el pincel aprende a pintarlo: sprait.',
      ed=('renderer.js', REN2), panel=('bicho', BICHO)),
    P('Sale lejos de la cabeza, a más de tres pasos, y nunca encima de la fruta. Ni la fruta encima de él.', ed=('snake.js', SB2)),
    P('Su vida es una cuenta atrás de 150 ticks: cinco segundos.',
      voz='Su vida es una cuenta atrás de ciento cincuenta tics: cinco segundos.', ed=('snake.js', SB3)),
    P('Si te lo comes, 50 puntos y 5 más por cada segundo que le quedaba: entre 55 y 75.',
      voz='Si te lo comes, cincuenta puntos y cinco más por cada segundo que le quedaba: entre cincuenta y cinco y setenta y cinco.',
      ed=('snake.js', SB4), panel=('vida',)),
    P('No te alarga ni te acelera: es puntaje puro. Desviarte por él es la apuesta.', cara='guino', panel=('vida',)),
    P('render lo pinta, y parpadea en su último segundo y medio. Arriba va su cuenta.', ed=('snake.js', SB5),
      resalta=[('bi.vida > 45', 0.55)]),
    P('Me doy cuatro frutas de ventaja, para no esperar. A la quinta…',
      corre={'id': 'bicho', 'bot': True, 'desde': 0.6, 'manual': [(0, 'game.eaten = 4;')]}),
    P('¡Ahí está! Voy por él…', cara='sorpresa', corre='bicho'),
    P(f'¡Bocado! {BOCADO} puntos: cincuenta, y {BOCADO - 50} más por los segundos que le quedaban.', cara='feliz', corre='bicho',
      voz='¡Bocado! Sesenta y cinco puntos: cincuenta, y quince más por los segundos que le quedaban.'),
    P('Y ya que hablamos de premios: si llenas el tablero, ahora son 500 puntos más.',
      voz='Y ya que hablamos de premios: si llenas el tablero, ahora son quinientos puntos más.', cara='feliz', ed=('snake.js', SB6)),

    # ------------------------------------------------ 5 el hambre
    P('¿Te acuerdas de la serpiente que se perseguía la cola? Así podía dar vueltas para siempre.', cap=4, cara='pensando',
      panel=('cuadro', 'vive'), corre={'id': 'perro', 'manual': [(0, CUADRO)], 'teclas': VUELTAS}),
    P('Cuando lo revisamos, 48 de 54 partidas seguían vivas a los diez minutos. Hacía falta algo más.',
      voz='Cuando lo revisamos, cuarenta y ocho de cincuenta y cuatro partidas seguían vivas a los diez minutos. Hacía falta algo más.',
      panel=('cuadro', 'vive'), corre='perro'),
    P('El hambre: treinta segundos sin comer, y se acaba. Cada fruta te llena otra vez.', ed=('snake.js', SH1)),
    P('Una barrita bajo el marcador se va vaciando. Los últimos cinco segundos, parpadea en rojo.',
      ed=[('renderer.js', REN3), ('snake.js', SH2)]),
    P('Para no esperar medio minuto, le dejo poquito tiempo…', panel=('hambre',),
      corre={'id': 'cansa', 'manual': [(0, CUADRO + f' game.hambre = {HAMBRE_CANSA};')], 'teclas': VUELTAS}),
    P('…y ahora sí, se acaba. Sigue siendo un perro, pero ya con horario de comida.', cara='guino', panel=('hambre',), corre='cansa'),

    # ------------------------------------------------ 6 el sonido
    P('Ahora, el sonido. Pero el juego no toca bocinas: sólo apunta lo que pasó, en una lista de eventos.', cap=5,
      ed=('snake.js', SE1)),
    P('¿Por qué? Porque el servidor también corre este código, y un servidor no tiene bocinas. Ni sentimientos. Como yo.',
      cara='guino', ve='snake.js', resalta=[("this.events.push('eat');", 0.0)]),
    P('Los suena audio.js, con Web Audio. Ojo: el navegador no deja sonar nada hasta que tocas una tecla.',
      voz='Los suena audio punto jota ese, con Web Audio. Ojo: el navegador no deja sonar nada hasta que tocas una tecla.',
      ed=('audio.js', AU1), panel=('archivos2', ARCHIVOS, 'audio.js')),
    P('note toca una nota: un oscilador, de onda cuadrada o triangular, como los chips de los ochenta, que se apaga solito.',
      voz='Nout toca una nota: un oscilador, de onda cuadrada o triangular, como los chips de los ochenta, que se apaga solito.',
      ed=('audio.js', AU2), panel=('eventos',)),
    P('Comer son dos notas, de 660 y 990 hercios. Morir, un tono que cae de 400 a 50. Y el bicho, tres notas que suben.',
      voz='Comer son dos notas, de seiscientos sesenta y novecientos noventa hercios. Morir, un tono que cae de cuatrocientos a cincuenta. Y el bicho, tres notas que suben.',
      ed=('audio.js', AU3), panel=('eventos',)),
    P('En main, el audio despierta con la primera tecla, y después de cada tick suena lo que haya en la lista. ¡Escucha!',
      voz='En main, el audio despierta con la primera tecla, y después de cada tic suena lo que haya en la lista. ¡Escucha!',
      ed=('main.js', MA4), panel=('eventos',),
      corre={'id': 'suena', 'bot': True, 'desde': 0.8, 'manual': [(0, f"Object.assign(game, new Snake(hashString('{MANANA}'), MAP, opts));")]}),
    P('Cada fruta, su sonido. Como en las maquinitas, pero sin echarle monedas.', cara='feliz', panel=('eventos',), corre='suena'),

    # ------------------------------------------------ 7 el servidor
    P('Y ahora, lo mejor. Si el navegador mandara tu puntaje, cualquiera podría abrir la consola y mandar un millón.', cap=6,
      cara='enojo', panel=('servidor', 'trampa', REGISTRO, PUNTOS)),
    P('Por eso Daily Challenge no manda el puntaje: manda tus teclas. En main, cada tick apunta su máscara en el log.',
      voz='Por eso Daily Challenge no manda el puntaje: manda tus teclas. En main, cada tic apunta su máscara en el log.',
      ed=('main.js', MA5), panel=('servidor', 'teclas', REGISTRO, PUNTOS)),
    P('Viajan como texto, un carácter por tick: el 48 más la máscara. Sin teclas, un cero; con la derecha, un ocho.',
      voz='Viajan como texto, un carácter por tic: el cuarenta y ocho más la máscara. Sin teclas, un cero; con la derecha, un ocho.',
      panel=('servidor', 'teclas', REGISTRO, PUNTOS)),
    P('verifyRun es lo que corre el servidor: crea el mismo juego, con la misma semilla y el mismo mapa, y le pasa tus teclas, una por una.',
      voz='Vérifai ran es lo que corre el servidor: crea el mismo juego, con la misma semilla y el mismo mapa, y le pasa tus teclas, una por una.',
      ed=('verify.js', VER), panel=('servidor', 'verifica', REGISTRO, PUNTOS)),
    P('Como no queda nada de azar suelto, sale la misma partida, y el puntaje lo calcula él. El tuyo ni lo mira.',
      panel=('servidor', 'verifica', REGISTRO, PUNTOS)),
    P('Por eso update sólo recibe la máscara, y el log va por tick, no por cuadro: da igual si tu pantalla es de 60 o de 120 hercios.',
      voz='Por eso apdeit sólo recibe la máscara, y el log va por tic, no por cuadro: da igual si tu pantalla es de sesenta o de ciento veinte hercios.',
      ve='snake.js', resalta=[('update(mask) {', 0.0)]),
    P('Para verlo sin servidor: cuando la partida acaba, main la vuelve a jugar con verifyRun y escribe lo que sale en la consola.',
      voz='Para verlo sin servidor: cuando la partida acaba, main la vuelve a jugar con vérifai ran y escribe lo que sale en la consola.',
      ed=('main.js', MA6), panel=('log',), corre={'id': 'consola', 'bot': True, 'hasta': HASTA, 'desde': 0.86, 'extra': EXTRA_LOG}),
    P('A ver. Juego unos segundos…', panel=('log',), corre='consola'),
    P(f'…me distraigo… ¡y choco! La consola dice {PUNTOS} puntos, lo mismo que el marcador.', cara='sorpresa', panel=('log',),
      corre='consola'),
    P('El servidor de verdad revisa más: que la partida haya durado lo que dicen sus ticks, y que el log no sea copia del de otra persona.',
      voz='El servidor de verdad revisa más: que la partida haya durado lo que dicen sus tics, y que el log no sea copia del de otra persona.',
      panel=('log',), corre='consola'),

    # ------------------------------------------------ 8 a jugar
    P(f'Y es todo: {TOTAL} líneas en nueve archivos, {NUEVAS} más que en la parte 1. Vamos a jugarlo.', cap=7, cara='feliz', vista='juego',
      voz=f'Y es todo: {TOTAL} líneas en nueve archivos, {NUEVAS} más que en la parte uno. Vamos a jugarlo.',
      corre={'id': 'partida', 'bot': True, 'desde': 0.78}),
    P('Juego yo: el camino más corto a la fruta, sin encerrarme. Y si sale el bicho, voy por él si llego antes de que se vaya.',
      vista='juego', corre='partida'),
    P('Fíjate en la barrita del hambre: cada fruta la vuelve a llenar.', vista='juego', corre='partida'),
    P('En la parte 1 dije que Snake es un problema de estacionamiento. Ahora el estacionamiento tiene columnas.',
      voz='En la parte uno dije que Snake es un problema de estacionamiento. Ahora el estacionamiento tiene columnas.',
      cara='guino', vista='juego', corre='partida'),

    # ------------------------------------------------ el cierre
    P('A la izquierda, mi partida. A la derecha no juega nadie: es el motor de Daily Challenge, leyendo mi log tecla por tecla.',
      vista='dos', corre='partida', corre2={'id': 'replay', 'dc': {'juego': 'snake', 'mapa': 'snake_01', 'log_de': 'partida'}}),
    P('Van idénticas, píxel por píxel. Eso hace el servidor con cada partida del reto.', cara='feliz', vista='dos', corre='partida',
      corre2='replay'),
    P('El código de las dos partes está en ayotl.dev/aprende, para copiarlo y jugarlo. Y el curso de Snake, con ejercicios, también es gratis.',
      voz='El código de las dos partes está en áyotl punto dev, diagonal aprende, para copiarlo y jugarlo. Y el curso de Snake, con ejercicios, también es gratis.',
      cara='feliz', vista='dos', corre='partida', corre2='replay'),
    P('¿Ya estás suscrito? Síguenos, y nos vemos en el próximo vídeo.', cara='guino', final=True),
]

# ---------------------------------------------------------------- el inglés, renglón por renglón: (lo que se lee, lo que se pronuncia)
EN = [
    (f"Hi again! I'm LeIA. In part 1 we coded a Snake in {TOTAL1} lines: it moves, eats, grows and crashes.",
     "Hi again! I'm Leia. In part one we coded a Snake in two hundred and five lines: it moves, eats, grows and crashes."),
    ("Today we turn it into Daily Challenge's: maps with walls, seeded randomness, a bonus bug, hunger and sound.", None),
    ("And the best part: a server that doesn't believe your score, and replays your game to check it.", None),
    ("We start from the code part 1 ended with, as is. If you haven't seen it, it's on this channel.",
     "We start from the code part one ended with, as is. If you haven't seen it, it's on this channel."),
    ("Four files join the five from part 1. The first one, map.js: the map.",
     "Four files join the five from part one. The first one, map dot J S: the map."),
    ("In Daily Challenge, each map is a text file: x is a wall, a dot is floor and p is the start. This is snake_01, the arena with pillars.",
     "In Daily Challenge, each map is a text file: x is a wall, a dot is floor and p is the start. This is snake zero one, the arena with pillars."),
    ("Here it's pasted in row by row, and join puts it together into one text, as if it came from the file.", None),
    ("parseMap reads it: it skips the lines that start with a hash sign, which are comments…",
     "Parse map reads it: it skips the lines that start with a hash sign, which are comments…"),
    ("…and goes letter by letter. Out comes a grid: true where there's a wall, false where there isn't. And it notes where the p is.", None),
    ("In snake.js, the constructor takes that text, keeps the walls and puts the head on the start.",
     "In snake dot J S, the constructor takes that text, keeps the walls and puts the head on the start."),
    ("isFree already checked the board and the body. Now the walls too: one line and done.",
     "Is free already checked the board and the body. Now the walls too: one line and done."),
    ("And render paints each wall as a blue cell: one more color in the palette.", None),
    ("There's the arena! And the pillars aren't decoration: hit one and you lose.", None),
    ("Which way does it start? Wherever there's the most free path, counting cells until it hits a wall.", None),
    ("That way nobody starts out staring at a wall. Here it's a tie at seven, and right wins, because it's first on the list.", None),
    ("Now, randomness. In part 1, the fruit came from Math.random: every game, a different one.",
     "Now, randomness. In part one, the fruit came from math dot random: every game, a different one."),
    ("But Daily Challenge's challenge is the same for everyone: the same fruit, in the same place, on the same day.", None),
    ("We need randomness we can repeat: a seeded generator. Daily Challenge uses mulberry32.",
     "We need randomness we can repeat: a seeded generator. Daily Challenge uses mulberry thirty-two."),
    ("What does each line do? It scrambles the bits of a 32-bit number, over and over. Even I don't get it, and I'm made of bits.",
     "What does each line do? It scrambles the bits of a thirty-two bit number, over and over. Even I don't get it, and I'm made of bits."),
    ("What matters: there's nothing random about it. The same seed gives the same list of numbers, on any computer.", None),
    ("pick takes one from a list, with the next number.", "Pick takes one from a list, with the next number."),
    ("The game builds its generator from the seed. And for the fruit, randomEmpty picks a free cell with pick.",
     "The game builds its generator from the seed. And for the fruit, random empty picks a free cell with pick."),
    ("And the seed? In Daily Challenge it comes from the date: hashString turns the day into a number.",
     "And the seed? In Daily Challenge it comes from the date: hash string turns the day into a number."),
    ("So everyone who plays today gets the same game. And tomorrow, another one.", None),
    ("Look: I restart it with the same seed… and everything happens the same way again.", None),
    ("The same fruit, in the same place, and the same turns. That's how boring determinism is, and how useful.", None),
    ("With randomness that repeats, each day can bring a surprise: extra walls, placed at random.", None),
    ("Always more than five steps from the start, so nobody crashes right off the bat.", None),
    ("randomEmpty now takes a filter: a function that says yes or no to each cell.",
     "Random empty now takes a filter: a function that says yes or no to each cell."),
    ("But a badly placed wall can split the arena in two, and the fruit could show up on the other side, where you can't get.", None),
    ("arenaEntera, whole arena in Spanish, checks it with a fill, like the paint bucket: from the start, it marks everything it reaches…",
     "Arena entera, whole arena in Spanish, checks it with a fill, like the paint bucket: from the start, it marks everything it reaches…"),
    ("…and if it didn't get to every free cell, it takes that wall out and tries it somewhere else. Up to twelve times.", None),
    ("In main.js we ask for three. And every day they land somewhere else.", "In main, we ask for three. And every day they land somewhere else."),
    ("Today, tomorrow, the day after… The map is the same, but every day plays differently.", None),
    ("Now, the bonus bug. It's from Snake II on Nokia phones. Here one shows up every five fruits, for five seconds.",
     "Now, the bonus bug. It's from Snake two on Nokia phones. Here one shows up every five fruits, for five seconds."),
    ("It's drawn like the score's letters: ones and dots, ten by ten. And the brush learns to paint it: sprite.", None),
    ("It shows up far from the head, more than three steps away, and never on top of the fruit. Nor the fruit on top of it.", None),
    ("Its life is a countdown of 150 ticks: five seconds.", "Its life is a countdown of a hundred and fifty ticks: five seconds."),
    ("If you eat it, 50 points, plus 5 for each second it had left: between 55 and 75.",
     "If you eat it, fifty points, plus five for each second it had left: between fifty-five and seventy-five."),
    ("It doesn't make you longer or faster: it's pure score. Going out of your way for it is the gamble.", None),
    ("render paints it, and it blinks for its last second and a half. Its countdown goes up top.", None),
    ("I'll give myself a four-fruit head start, so we don't have to wait. On the fifth…", None),
    ("There it is! Going for it…", None),
    (f"Got it! {BOCADO} points: fifty, plus {BOCADO - 50} for the seconds it had left.",
     "Got it! Sixty-five points: fifty, plus fifteen for the seconds it had left."),
    ("And while we're on prizes: if you fill the board, that's now 500 extra points.",
     "And while we're on prizes: if you fill the board, that's now five hundred extra points."),
    ("Remember the snake chasing its own tail? That way it could go around forever.", None),
    ("When we checked, 48 out of 54 games were still alive after ten minutes. Something more was needed.",
     "When we checked, forty-eight out of fifty-four games were still alive after ten minutes. Something more was needed."),
    ("Hunger: thirty seconds without eating, and it's over. Each fruit fills you up again.", None),
    ("A little bar under the score empties out. For the last five seconds, it blinks red.", None),
    ("So we don't wait half a minute, I'll give it very little time…", None),
    ("…and now it's over for real. Still a dog, but now with feeding times.", None),
    ("Now, the sound. But the game doesn't play anything: it just writes down what happened, in a list of events.", None),
    ("Why? Because the server runs this code too, and a server has no speakers. Or feelings. Like me.", None),
    ("audio.js plays them, with Web Audio. Heads up: the browser won't play anything until you press a key.",
     "Audio dot J S plays them, with Web Audio. Heads up: the browser won't play anything until you press a key."),
    ("note plays a note: an oscillator, square or triangle wave, like the chips of the eighties, that fades out on its own.", None),
    ("Eating is two notes, 660 and 990 hertz. Dying, a tone that drops from 400 to 50. And the bug, three notes going up.",
     "Eating is two notes, six hundred sixty and nine hundred ninety hertz. Dying, a tone that drops from four hundred to fifty. And the bug, three notes going up."),
    ("In main, the audio wakes up with the first key, and after each tick it plays whatever is on the list. Listen!", None),
    ("Each fruit, its sound. Like an arcade, but you don't need coins.", None),
    ("And now, the best part. If the browser sent your score, anyone could open the console and send a million.", None),
    ("That's why Daily Challenge doesn't send the score: it sends your keys. In main, each tick writes its mask into the log.", None),
    ("They travel as text, one character per tick: 48 plus the mask. No keys, a zero; right, an eight.",
     "They travel as text, one character per tick: forty-eight plus the mask. No keys, a zero; right, an eight."),
    ("verifyRun is what the server runs: it creates the same game, with the same seed and the same map, and feeds it your keys, one by one.",
     "Verify run is what the server runs: it creates the same game, with the same seed and the same map, and feeds it your keys, one by one."),
    ("Since there's no loose randomness left, out comes the same game, and the server works out the score. Yours, it doesn't even look at.", None),
    ("That's why update only gets the mask, and the log goes per tick, not per frame: it doesn't matter if your screen is 60 or 120 hertz.",
     "That's why update only gets the mask, and the log goes per tick, not per frame: it doesn't matter if your screen is sixty or a hundred and twenty hertz."),
    ("To see it without a server: when the game ends, main replays it with verifyRun and writes what comes out to the console.",
     "To see it without a server: when the game ends, main replays it with verify run and writes what comes out to the console."),
    ("Let's see. I play for a few seconds…", None),
    (f"…I get distracted… and crash! The console says {PUNTOS} points, same as the score bar.", None),
    ("The real server checks more: that the game lasted as long as its ticks say, and that the log isn't a copy of someone else's.", None),
    (f"And that's all: {TOTAL} lines in nine files, {NUEVAS} more than in part 1. Let's play it.",
     f"And that's all: {TOTAL} lines in nine files, {NUEVAS} more than in part one. Let's play it."),
    ("I'll play: the shortest path to the fruit, without boxing myself in. And if the bug shows up, I go for it if I can make it in time.", None),
    ("Look at the hunger bar: every fruit fills it back up.", None),
    ("In part 1 I said Snake is a parking problem. Now the parking lot has pillars.",
     "In part one I said Snake is a parking problem. Now the parking lot has pillars."),
    ("On the left, my game. On the right, nobody's playing: it's Daily Challenge's engine, reading my log key by key.", None),
    ("They're identical, pixel for pixel. That's what the server does with every game of the challenge.", None),
    ("The code for both parts is at ayotl.dev/en/learn, to copy and to play. And the Snake course, with exercises, is free too.",
     "The code for both parts is at Ah-yotl dot dev, slash E N, slash learn, to copy and to play. And the Snake course, with exercises, is free too."),
    ("Are you subscribed yet? Follow us, and see you in the next video.", None),
]
assert len(EN) == len(GUION), (len(EN), len(GUION))
for p, (dice, voz) in zip(GUION, EN):
    p['dice'], p['voz'] = {'es': p['dice'], 'en': dice}, {'es': p['voz'], 'en': voz or dice}

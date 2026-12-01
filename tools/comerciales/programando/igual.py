#!/usr/bin/env python3
"""¿El Snake del vídeo y el de Daily Challenge hacen lo mismo? (LeIA dice «los mismos nombres y la misma lógica».)

  python3 tools/comerciales/programando/igual.py snake1 [partidas]
  python3 tools/comerciales/programando/igual.py snake2 [partidas]

Corre las dos clases con la misma semilla, el mismo mapa y las mismas teclas y compara en cada tick todo su estado.
- snake1: el cuerpo, la dirección, el reloj, los puntos, la fruta y el fin. Al de DC se le quita lo que es de la parte 2
  (los muros, el bicho y el hambre). El 24-nov-2026: 400 partidas y 177 088 ticks, ninguna distinta.
- snake2: además los muros (los doce mapas de snake de content/maps y de 0 a 5 muros extra), el bicho, el hambre y los
  eventos; cada 5 ticks, la pantalla píxel por píxel (con el Renderer de cada uno); y al final, que verifyRun del vídeo y
  el verify.js de DC saquen lo mismo del log. Las teclas: casi siempre hacia el bicho o la fruta sin chocar, a veces al
  azar, y una partida de cada cinco dando vueltas en un cuadro (para que se muera de hambre).
Si cambia games/snake.js de DC, volver a correrlo.
"""
import importlib, json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
mod = importlib.import_module(sys.argv[1]); partidas = int(sys.argv[2]) if len(sys.argv) > 2 else 400
DC = '/Users/jadhasfuh/Documents/daily challenge/public/arcade'

if 'rng.js' not in mod.FINAL:   # la parte 1
    js = '\n'.join(l for n in ('renderer.js', 'input.js', 'snake.js') for l in mod.FINAL[n].split('\n') if not l.startswith('import ')).replace('export ', '')
    PRUEBA = '''
import { Snake as DC } from 'DCDIR/games/snake.js';
import { mulberry32 } from 'DCDIR/core/rng.js';
const M = Object.create(Math);
const { Snake } = new Function('addEventListener', 'Math', CODIGO + ';return { Snake };')(() => {}, M);
let ticks = 0, frutas = 0, distintas = 0;
for (let semilla = 1; semilla <= PARTIDAS; semilla++) {
  const az = mulberry32(semilla * 7919);
  M.random = mulberry32(semilla).next;
  const n = new Snake(), d = new DC(1, '', { param: 0 });
  d.body = n.body.map(c => ({ ...c })); d.dir = { x: 1, y: 0 }; d.nextDir = d.dir; d.rng = mulberry32(semilla); d.spawnBicho = () => {}; d.spawnFood();
  let mask = 0;
  for (let t = 0; t < 3000 && !n.over && !d.over; t++) {
    if (t % 4 === 0) {   // casi siempre hacia la fruta, para que coma y crezca; a veces, cualquier tecla
      const h = n.body[0], f = n.food, r = az.next();
      if (r < 0.12) mask = 1 << Math.floor(az.next() * 4);
      else if (f && r < 0.6) mask = f.x > h.x ? 8 : f.x < h.x ? 4 : f.y > h.y ? 2 : 1;
      else if (f) mask = f.y > h.y ? 2 : f.y < h.y ? 1 : f.x > h.x ? 8 : 4;
    }
    d.hambre = 1e9; n.update(mask); d.update(mask); ticks++;
    const ver = g => JSON.stringify([g.body, g.dir, g.nextDir, g.tick, g.interval, g.eaten, g.score, g.over, g.food]);
    if (ver(n) !== ver(d)) { if (++distintas < 3) console.log(`semilla ${semilla}, tick ${t}:\\n  ${ver(n)}\\n  ${ver(d)}`); break; }
  }
  frutas += n.eaten;
}
console.log({ partidas: PARTIDAS, ticks, frutas, distintas });
process.exit(distintas ? 1 : 0);
'''
else:   # la parte 2: el código entero, como lo pega correr.mjs (sin main.js, que arranca el juego)
    js = '\n'.join(l for n in mod.ORDEN if n.endswith('.js') and n != 'main.js' for l in mod.FINAL[n].split('\n')
                   if not l.startswith('import ')).replace('\nexport ', '\n').removeprefix('export ')
    PRUEBA = '''
import { readFileSync, readdirSync } from 'node:fs';
import { Snake as DC } from 'DCDIR/games/snake.js';
import { Renderer as RenDC } from 'DCDIR/core/renderer.js';
import { mulberry32 } from 'DCDIR/core/rng.js';
import { verifyRun as verifyDC } from 'DCDIR/verify.js';
const { Snake, Renderer, verifyRun } = new Function('addEventListener', 'AudioContext', CODIGO + ';return { Snake, Renderer, verifyRun };')(() => {}, class {});
const CARPETA = 'DCDIR/../content/maps';
const MAPAS = readdirSync(CARPETA).filter(f => /^snake_\\d+\\.txt$/.test(f)).sort().map(f => [f, readFileSync(CARPETA + '/' + f, 'utf8')]);

// un canvas de mentira que sólo sabe fillStyle y fillRect: lo que pinta, en una cadena por píxel
function lienzo() {
  const px = new Array(160 * 192).fill('');
  const ctx = { fillStyle: '', imageSmoothingEnabled: true, fillRect(x, y, w, h) {
    for (let j = Math.max(0, y); j < Math.min(192, y + h); j++) for (let i = Math.max(0, x); i < Math.min(160, x + w); i++) px[j * 160 + i] = this.fillStyle;
  } };
  return { canvas: { getContext: () => ctx, width: 0, height: 0 }, px };
}
const DIRS = [[0, -1, 1], [0, 1, 2], [-1, 0, 4], [1, 0, 8]];
const ver = g => JSON.stringify([g.body, g.dir, g.nextDir, g.tick, g.interval, g.eaten, g.score, g.over, g.food, g.bicho, g.hambre, g.events]);
let ticks = 0, frutas = 0, bichos = 0, hambre = 0, choques = 0, ganadas = 0, pantallas = 0, distintas = 0;
const cuenta = { muros: 0 };
for (let p = 1; p <= PARTIDAS; p++) {
  const [nombre, mapa] = MAPAS[p % MAPAS.length], param = p % 6, semilla = (p * 2654435761) >>> 0;
  const az = mulberry32(p * 7919), vueltas = p % 5 === 0;
  const n = new Snake(semilla, mapa, { param }), d = new DC(semilla, mapa, { param });
  if (JSON.stringify(n.walls) !== JSON.stringify(d.walls)) { if (++distintas < 4) console.log(`${nombre} semilla ${semilla}: los muros`); continue; }
  cuenta.muros += n.walls.flat().filter(Boolean).length;
  const ln = lienzo(), ld = lienzo(), rn = new Renderer(ln.canvas), rd = new RenDC(ld.canvas);
  const log = []; let mask = 0, giro = 0, bichoVisto = null;
  for (let t = 0; t < 9000 && !n.over && !d.over; t++) {
    const h = n.body[0];
    if (vueltas) {   // abajo, izquierda, arriba, derecha: un cuadro de 2x2 hasta que el hambre lo mata
      if (n.tick % n.interval === n.interval - 1) mask = [2, 4, 1, 8][giro++ % 4];
    } else if (t % 2 === 0) {
      const meta = n.bicho ?? n.food, r = az.next(), cola = n.body[n.body.length - 1];
      const libre = (x, y) => n.isFree(x, y) || (x === cola.x && y === cola.y);
      const op = DIRS.filter(([dx, dy]) => !(dx === -n.dir.x && dy === -n.dir.y) && libre(h.x + dx, h.y + dy));
      if (r < 0.08 || !op.length || !meta) mask = 1 << Math.floor(az.next() * 4);
      else {
        op.sort((a, b) => (Math.abs(h.x + a[0] - meta.x) + Math.abs(h.y + a[1] - meta.y)) - (Math.abs(h.x + b[0] - meta.x) + Math.abs(h.y + b[1] - meta.y)));
        mask = op[r < 0.85 ? 0 : op.length - 1][2];
      }
    }
    if (n.bicho) bichoVisto = n.bicho;
    log.push(mask); n.update(mask); d.update(mask); ticks++;
    if (n.events.includes('fruta')) bichos++;
    if (ver(n) !== ver(d)) { if (++distintas < 4) console.log(`${nombre} semilla ${semilla}, tick ${t}:\\n  ${ver(n)}\\n  ${ver(d)}`); break; }
    if (t % 5 === 0 || n.over) {
      n.render(rn); d.render(rd); pantallas++;
      const k = ln.px.findIndex((c, i) => c !== ld.px[i]);   // el mismo color, escrito igual
      if (k >= 0) { if (++distintas < 4) console.log(`${nombre} semilla ${semilla}, tick ${t}: la pantalla, píxel ${k % 160},${Math.floor(k / 160)}: ${ln.px[k]} contra ${ld.px[k]}`); break; }
    }
  }
  if (n.over) { if (n.hambre <= 0) hambre++; else if (n.food) choques++; else ganadas++; }
  frutas += n.eaten;
  const a = verifyRun(semilla, mapa, { param }, log), b = verifyDC('snake', semilla, mapa, { param }, log);
  if (JSON.stringify(a) !== JSON.stringify(b) || a.score !== n.score) { if (++distintas < 4) console.log(`${nombre} semilla ${semilla}: verifyRun ${JSON.stringify(a)} contra ${JSON.stringify(b)}`); }
}
console.log({ partidas: PARTIDAS, mapas: MAPAS.length, ticks, frutas, bichos, muertasDeHambre: hambre, choques, ganadas, pantallas, distintas });
process.exit(distintas ? 1 : 0);
'''
PRUEBA = PRUEBA.replace('CODIGO', json.dumps(js)).replace('PARTIDAS', str(partidas)).replace('DCDIR', DC)
with tempfile.TemporaryDirectory() as tmp:
    ruta = os.path.join(tmp, 'igual.mjs'); open(ruta, 'w', encoding='utf-8').write(PRUEBA)
    sys.exit(subprocess.run(['node', ruta]).returncode)

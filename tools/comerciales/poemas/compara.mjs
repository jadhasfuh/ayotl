#!/usr/bin/env node
// Compara, cuadro por cuadro, cada programa de Python de los poemas con su gemelo en TypeScript de la página
// (src/lib/poemas/<id>.ts), en español y en inglés: tienen que dar exactamente las mismas letras.
//
//   node tools/comerciales/poemas/compara.mjs              → los cuatro
//   node tools/comerciales/poemas/compara.mjs sol rosa     → sólo esos
//
// Usa el Python de ~/Documents/code challenge/.venv (o el de $PY) y el quitado de tipos de Node 24.
import { execFileSync } from "node:child_process";
import { register } from "node:module";
import { homedir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

// los gemelos importan "./comun" sin extensión, como en Next
register("data:text/javascript," + encodeURIComponent(`
export async function resolve(s, c, n) {
  try { return await n(s, c); } catch (e) { if (s.startsWith(".") && !s.endsWith(".ts")) return n(s + ".ts", c); throw e; }
}`));

const AQUI = dirname(fileURLToPath(import.meta.url));
const SRC = join(AQUI, "..", "..", "..", "src", "lib", "poemas");
const PY = process.env.PY || join(homedir(), "Documents", "code challenge", ".venv", "bin", "python");
// el programa en inglés de cada uno y cómo se llaman ahí cuadro() y POEMA
const INGLES = { luna: "moon", sol: "sun", rosa: "rose", nieve: "snow" };
const PASOS = 600;

let fallos = 0;
for (const id of process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(INGLES)) {
  const ts = await import(pathToFileURL(join(SRC, id + ".ts")).href);
  for (const [modulo, cuadro, lista] of [[id, "cuadro", "POEMA"], [INGLES[id], "frame", "POEM"]]) {
    const codigo = `import sys, json\nsys.path.insert(0, ${JSON.stringify(AQUI)})\nm = __import__(${JSON.stringify(modulo)})\n` +
      `print(json.dumps({"poema": m.${lista}, "cuadros": [m.${cuadro}(p / ${PASOS}) for p in range(${PASOS + 1})]}))`;
    const py = JSON.parse(execFileSync(PY, ["-c", codigo], { maxBuffer: 1 << 28 }).toString());
    let malos = 0;
    py.cuadros.forEach((filas, p) => {
      const otro = ts.cuadro(p / PASOS, py.poema);
      if (JSON.stringify(otro) !== JSON.stringify(filas)) {
        if (malos++ === 0) {
          const y = filas.findIndex((f, i) => f !== otro[i]);
          console.log(`  ${modulo}.py, t = ${p}/${PASOS}, fila ${y}:\n    py: ${filas[y]}\n    ts: ${otro[y]}`);
        }
      }
    });
    console.log(`${modulo}.py ↔ ${id}.ts: ${malos ? `${malos} cuadros distintos de ${PASOS + 1}` : `los ${PASOS + 1} cuadros iguales`}`);
    fallos += malos;
  }
}
process.exit(fallos ? 1 : 0);

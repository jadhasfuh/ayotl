import type { Dibujo } from "./comun";
import { dibujo as luna } from "./luna";
import { dibujo as nieve } from "./nieve";
import { dibujo as rosa } from "./rosa";
import { dibujo as sol } from "./sol";

/** El dibujo de cada poema, por su id: el gemelo en TypeScript de su programa de Python y sus colores. */
export const DIBUJOS: Record<string, Dibujo> = { luna, sol, rosa, nieve };

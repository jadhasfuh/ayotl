#!/usr/bin/env python3
"""Arma un Short de «Algoritmos en pixel» (9-nov-2026): un algoritmo con su código, su animación y LeIA.

  "/Users/jadhasfuh/Documents/code challenge/.venv/bin/python" tools/comerciales/algoritmos/armar.py burbuja
      [--idioma es|en] [--cuadros 3,9.5]

Aprobado por Adrián el 9-nov-2026: en español e inglés («Algoritmos en pixel» / «Algorithms in pixels»), Shorts de
hasta ~60 s; el inglés manda a la lección en inglés (ayotl.dev/en/learn).

1. Lee algoritmos/<nombre>.py: el código (el mismo de la lección de ayotl.dev/aprende), el arreglo, pasos() y
   el guion de LeIA (ver burbuja.py, que es el modelo).
2. Mide cuánto tarda la voz de cada renglón (comercial.narrar: la misma voz y la misma caché que el vídeo, en
   ~/Documents/ayotl-voces). Cada escena dura su voz más el respiro de comercial.py, en cuadros enteros, o más si
   sus pasos no caben a buen ritmo; los pasos se reparten en ese tiempo según PESO. Así lo que se ve va con lo
   que dice: «¿5 es mayor que 2?» sale mientras esas dos barras están en amarillo.
3. renderizador.Fondo saca el vídeo mudo (fondo.mp4) y su sonido (fondo.wav), y el logo de la tarjeta final, en
   algoritmos/<nombre>/ (fuera de git).
4. Escribe el guion de comercial.py (escenas `completo` seguidas, con `continua`, y la tarjeta final) y lo arma
   en salida/algoritmos-<nombre>[-<idioma>].mp4.
5. Revisa que el audio y el vídeo duren lo mismo y saca la hoja de seis cuadros (…-hoja.png, a la mitad).
Con --cuadros sólo guarda esos segundos del fondo en PNG, sin armar nada (para probar el dibujo).

Para el siguiente algoritmo: copia burbuja.py con otro nombre, cambia CODIGO (y su lección), ARREGLO, pasos() y
GUION, y corre armar.py con ese nombre. Si necesita algo que las barras no tienen (un árbol, dos arreglos), se
agrega su vista o su tipo de paso en renderizador.py.

Las estructuras que no son barras (16-nov-2026: la pila y la cola) usan la vista de cajas.py: su archivo dice
VISTA = 'cajas' (pila.py y cola.py son los modelos) y aquí cambia sólo la hoja, que trae un cuadro por renglón
del guion.
"""
import argparse, importlib, json, math, os, re, subprocess, sys, tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
COMERCIALES = os.path.dirname(AQUI)
sys.path.insert(0, COMERCIALES); sys.path.insert(0, AQUI)
import comercial   # noqa: E402  narrar() y RESPIRO: los mismos que usará el vídeo
import renderizador as R   # noqa: E402
import cajas   # noqa: E402
import punteros   # noqa: E402
import rejilla   # noqa: E402
import pintura   # noqa: E402
import celulas   # noqa: E402
import torres   # noqa: E402
import numeros   # noqa: E402
import arbol   # noqa: E402
import monton   # noqa: E402

# la vista de cada algoritmo: las barras de siempre; con VISTA = 'cajas' en su archivo, la pila y la cola; con
# VISTA = 'punteros', las barras de un arreglo ordenado con izq, der y medio (la búsqueda binaria); con
# VISTA = 'rejilla', un laberinto que se recorre con su cola al lado (la BFS); con VISTA = 'pintura', un lienzo que se
# rellena con su pila al lado (el flood fill); con VISTA = 'celulas', un tablero de casillas vivas y muertas (el Juego de
# la vida); con VISTA = 'torres', tres postes con discos y la pila de llamadas al lado (las Torres de Hanói); con
# VISTA = 'numeros', la cuadrícula del 1 al N que se va tachando (la criba de Eratóstenes); con VISTA = 'arbol', un árbol
# binario que se dibuja nodo a nodo, con el código en piezas (el árbol binario de búsqueda); con VISTA = 'monton', un arreglo
# y el árbol que guarda, los dos a la vez, con el código en piezas que se llaman entre sí (el montículo)
FONDOS = {'barras': R.Fondo, 'cajas': cajas.FondoCajas, 'punteros': punteros.FondoPunteros,
          'rejilla': rejilla.FondoRejilla, 'pintura': pintura.FondoPintura, 'celulas': celulas.FondoCelulas,
          'torres': torres.FondoTorres, 'numeros': numeros.FondoNumeros, 'arbol': arbol.FondoArbol,
          'monton': monton.FondoMonton}

PY = os.path.expanduser('~/Documents/code challenge/.venv/bin/python')
VOZ = {'es': ('es-US-Chirp3-HD-Achernar', 'es-US'), 'en': ('en-US-Chirp3-HD-Achernar', 'en-US'), 'ja': ('ja-JP-Chirp3-HD-Achernar', 'ja-JP')}
SUF = {'es': '', 'en': '-en', 'ja': '-ja'}
# cuánto pesa cada tipo de paso al repartir el tiempo de una escena, y lo menos que puede durar para que se vea
PESO = {'pasada': 0.35, 'compara': 1.0, 'cambia': 1.0, 'mueve': 1.0, 'coloca': 0.6, 'fija': 0.7, 'marca': 0.6,
        'linea': 0.5, 'rango': 0.5, 'fin': 3.0,
        'caso': 1.0, 'lee': 0.5, 'mete': 1.0, 'saca': 1.6, 'resultado': 1.6, 'imprime': 1.0,
        'empieza': 1.2, 'sale': 0.7, 'entra': 1.0, 'ya': 0.45, 'llega': 2.0, 'camino': 0.5, 'devuelve': 1.5,
        'dfs': 0.4,   # los de rejilla.py
        'clic': 2.0, 'onda': 0.6, 'termina': 2.0,   # los de pintura.py
        'mira': 1.6, 'dice': 0.8, 'genera': 1.0, 'pone': 1.2,   # los de celulas.py
        'torre': 1.0, 'disco': 1.6, 'prohibe': 4.0, 'bloque': 2.0, 'llama': 0.8, 'base': 1.0, 'vuelve': 0.6,   # torres.py
        'examina': 1.0, 'salta': 0.8, 'primo': 1.2, 'tacha': 1.0, 'excede': 2.5, 'pasa': 0.1, 'ola': 1.0,   # numeros.py
        'arbol': 0.3, 'brota': 3.0, 'inserta': 0.6, 'baja': 1.0, 'cuelga': 1.0, 'sube': 0.3, 'busca': 0.6, 'visita': 0.5,
        'gira': 1.0, 'halla': 1.6, 'nulo': 1.8, 'recorre': 0.5, 'vacio': 0.25, 'anota': 0.8, 'entrega': 1.6,   # arbol.py
        'monton': 0.3, 'aparece': 3.0, 'regla': 0.6, 'pisos': 2.4, 'hijos': 1.5, 'padre_de': 1.5, 'push': 1.0, 'invoca': 0.4,
        'subir': 0.5, 'padre': 0.6, 'cotejo': 1.0, 'trueque': 1.0, 'avanza': 0.4, 'queda': 0.9, 'minimo': 0.8, 'quita': 0.9,
        'raiz': 1.1, 'agota': 0.4, 'bajar': 0.5, 'izqder': 0.7, 'elige': 0.8, 'regresa': 0.8, 'ordena': 0.4}   # monton.py
MINIMO = {'pasada': 0.08, 'compara': 0.1, 'cambia': 0.12, 'mueve': 0.12, 'coloca': 0.08, 'fija': 0.12, 'marca': 0.1,
          'linea': 0.08, 'rango': 0.1, 'fin': 1.3,
          'caso': 0.3, 'lee': 0.15, 'mete': 0.3, 'saca': 0.6, 'resultado': 0.6, 'imprime': 0.4,
          'empieza': 0.3, 'sale': 0.06, 'entra': 0.06, 'ya': 0.04, 'llega': 1.0, 'camino': 0.08, 'devuelve': 0.5,
          'dfs': 0.06, 'clic': 0.5, 'onda': 0.06, 'termina': 0.5, 'mira': 0.5, 'dice': 0.3, 'genera': 0.06, 'pone': 0.3,
          'torre': 0.3, 'disco': 0.15, 'prohibe': 1.5, 'bloque': 0.6, 'llama': 0.08, 'base': 0.15, 'vuelve': 0.06,
          'examina': 0.1, 'salta': 0.1, 'primo': 0.12, 'tacha': 0.04, 'excede': 1.0, 'pasa': 0.03, 'ola': 0.3,
          'arbol': 0.1, 'brota': 1.2, 'inserta': 0.08, 'baja': 0.12, 'cuelga': 0.15, 'sube': 0.05, 'busca': 0.1, 'visita': 0.08,
          'gira': 0.12, 'halla': 0.4, 'nulo': 0.5, 'recorre': 0.06, 'vacio': 0.04, 'anota': 0.12, 'entrega': 0.5,
          'monton': 0.1, 'aparece': 1.0, 'regla': 0.12, 'pisos': 0.9, 'hijos': 0.4, 'padre_de': 0.4, 'push': 0.12, 'invoca': 0.04,
          'subir': 0.05, 'padre': 0.06, 'cotejo': 0.1, 'trueque': 0.12, 'avanza': 0.04, 'queda': 0.1, 'minimo': 0.08,
          'quita': 0.1, 'raiz': 0.14, 'agota': 0.04, 'bajar': 0.05, 'izqder': 0.06, 'elige': 0.08, 'regresa': 0.1, 'ordena': 0.1}
# la tarjeta final (la de comercial.py): la serie y la dirección de las lecciones
MARCA = {'es': {'sitio': 'ayotl.dev/aprende', 'pie': 'Gratis, sin cuenta y en el navegador'},
         'en': {'sitio': 'ayotl.dev/en/learn', 'pie': 'Free, no account, in your browser'}}
COLORES = {'fondo': '#000000', 'acento': '#93e2dd', 'texto': '#ffffff', 'tenue': '#9a9aa8', 'sobre_acento': '#000000',
           'borde': '#3a3a48'}   # los de Daily Challenge (dc-semana-short.json)


def cuadros_enteros(s):
    return math.ceil(s * R.FPS - 1e-6) / R.FPS


def linea_de_tiempo(alg, lang, medir):
    """Las escenas del fondo (con sus pasos ya en el tiempo) y el renglón de la tarjeta final."""
    cola = list(alg.pasos(alg.ARREGLO)); escenas, final, t = [], None, 0.0
    for r in alg.GUION[lang]:
        voz = r.get('voz', r['dice'])
        dura = medir(voz)
        if r.get('final'):
            final = dict(r, voz=voz, voz_dur=dura); continue
        k = r.get('pasos', 0)
        k = len(cola) if k == 'resto' else (len(cola) + k if k < 0 else k)
        tomados, cola = cola[:k], cola[k:]
        minimo = sum(MINIMO[e['tipo']] for e in tomados)
        dur = cuadros_enteros(max(dura + comercial.RESPIRO + 0.004, minimo, r.get('dur', 0)))
        if tomados:   # los pasos, repartidos en lo que dura la escena
            peso = lambda e: e.get('peso', PESO[e['tipo']])   # `peso` en un paso: si ése necesita más (o menos) tiempo
            total = sum(peso(e) for e in tomados); x = t
            for e in tomados:
                e['t0'] = x; e['dur'] = dur * peso(e) / total; x += e['dur']
        escenas.append({'t0': t, 'dur': dur, 'vista': r.get('vista', 'pasos' if tomados else 'codigo'),
                        'eventos': tomados, 'resalta': r.get('resalta', []), 'filas': r.get('filas', []),
                        'usos': r.get('usos', []), 'guion': r,   # `guion`: el renglón entero, por si la vista trae lo suyo
                        'complejidad': r.get('complejidad'), 'cara': r.get('cara', 'normal'), 'voz': voz,
                        'dice': r['dice'], 'voz_dur': dura})
        t += dur
    if cola:
        sys.exit(f'al guion le faltan {len(cola)} pasos por repartir (el último renglón con pasos puede ser «resto»)')
    return escenas, final


def guion(alg, lang, escenas, final, video, wav, rms, logo, salida):
    m = MARCA[lang]
    escenas_g = []
    for i, s in enumerate(escenas):
        e = {'video': video, 'desde': s['t0'], 'completo': True, 'pixel': True, 'dur': s['dur'], 'cara': s['cara'], 'voz': s['voz']}
        if s['dice'] != s['voz']:
            e['dice'] = s['dice']
        if i:
            e['continua'] = True   # el mismo vídeo, sin cruce
        escenas_g.append(e)
    e = {'final': True, 'cara': final.get('cara', 'guino'), 'voz': final['voz']}
    if final['dice'] != final['voz']:
        e['dice'] = final['dice']
    escenas_g.append(e)
    return {
        'fuente': 'pixel', 'salida': salida, 'voz': VOZ[lang][0], 'idioma': VOZ[lang][1],
        'presentadora': {'nombre': 'LeIA', 'caras': os.path.join(COMERCIALES, 'avatar')},
        'colores': COLORES, 'acercamiento': False,
        'marca': {'logo': logo, 'logo_ancho': 720, 'lema': alg.EPISODIO[lang], 'sitio': m['sitio'], 'pie': m['pie']},
        # los blips y la chiptune del fondo, tal como salen del renderizador (`volumen` = su RMS: comercial.py no
        # los reescala); con `agacha` 0.4 los blips se siguen oyendo mientras habla LeIA
        'musica': {'archivo': wav, 'desde': 0, 'volumen': round(rms, 6), 'agacha': 0.4},
        'escenas': escenas_g,
    }


def medir_salida(mp4):
    """(segundos de vídeo, segundos de audio) del mp4 armado: los cuadros y las muestras, contados."""
    r = subprocess.run([R.FF, '-i', mp4, '-map', '0:v:0', '-f', 'null', '-'], capture_output=True, text=True)
    cuadros = int(re.findall(r'frame=\s*(\d+)', r.stderr)[-1])
    crudo = subprocess.run([R.FF, '-loglevel', 'error', '-i', mp4, '-map', '0:a:0', '-f', 's16le', '-ac', '1', '-ar', '48000', '-'],
                           capture_output=True, check=True).stdout
    return cuadros / R.FPS, len(crudo) / 2 / 48000


def hoja(mp4, momentos, ruta):
    """Cuadros del vídeo armado, a la mitad (540x960), en una hoja de tres por renglón (seis: 3 x 2) con el
    segundo de cada uno."""
    from PIL import Image
    ims = []
    with tempfile.TemporaryDirectory() as tmp:
        for i, (t, _) in enumerate(momentos):
            png = os.path.join(tmp, f'{i}.png')
            subprocess.run([R.FF, '-loglevel', 'error', '-y', '-ss', f'{t:.3f}', '-i', mp4, '-frames:v', '1', png], check=True)
            ims.append(Image.open(png).convert('RGB').resize((540, 960), Image.LANCZOS))
    filas = math.ceil(len(ims) / 3)
    h = Image.new('RGB', (540 * 3 + 40, 1014 * filas + 10), (24, 24, 32))
    for i, (im, (t, nota)) in enumerate(zip(ims, momentos)):
        x, y = 10 + (i % 3) * 550, 10 + (i // 3) * (960 + 54)
        R.texto(h, x + 4, y + 8, f'{t:.1f} s  {nota}', (230, 230, 240), 2)
        h.paste(im, (x, y + 34))
    h.save(ruta)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('algoritmo')
    ap.add_argument('--idioma', default='es')
    ap.add_argument('--cuadros', help='segundos del fondo a guardar en PNG, sin armar el vídeo (p. ej. 2,9.5)')
    ap.add_argument('--solo-hoja', action='store_true', help='rehace la hoja de cuadros del vídeo ya armado')
    a = ap.parse_args()
    alg = importlib.import_module(a.algoritmo); lang = a.idioma
    vista = getattr(alg, 'VISTA', 'barras')
    if vista not in FONDOS:   # una vista que trae lo suyo (4-dic-2026, cubetas.py y grafo.py): su FONDO, su PESO y su MINIMO
        mod = importlib.import_module(vista)
        FONDOS[vista] = mod.FONDO; PESO.update(mod.PESO); MINIMO.update(mod.MINIMO)
    trabajo = os.path.join(AQUI, alg.CLAVE); os.makedirs(trabajo, exist_ok=True)
    voz, idioma = VOZ[lang]
    with tempfile.TemporaryDirectory() as tmp:
        os.chmod(tmp, 0o700)
        cab = os.path.join(tmp, 'h.txt')
        with open(cab, 'w') as h:
            h.write(f'X-Goog-Api-Key: {comercial.clave()}\n')   # la llave nunca se imprime
        os.chmod(cab, 0o600)
        medir = lambda texto: len(comercial.narrar(texto, voz, idioma, cab)) / comercial.SR
        escenas, final = linea_de_tiempo(alg, lang, medir)
    fondo_dur = escenas[-1]['t0'] + escenas[-1]['dur']
    final_dur = max(4.0, final['voz_dur'] + comercial.RESPIRO + 1.2)   # la cuenta de comercial.py para la última
    print(f'{alg.CLAVE} ({lang}): {len(escenas)} escenas, {fondo_dur:.1f} s de fondo + {final_dur:.1f} s de tarjeta '
          f'= {0.5 + fondo_dur + final_dur:.1f} s')
    for s in escenas:
        print(f"  {s['t0']:5.1f} +{s['dur']:4.1f}  voz {s['voz_dur']:4.1f}  {s['vista']:7} {len(s['eventos']):2} pasos  {s['dice']}")
    fondo = FONDOS[getattr(alg, 'VISTA', 'barras')](alg, lang, escenas, cola=final_dur + 0.5)
    suf = SUF[lang]
    if a.cuadros:
        for t, im in fondo.cuadros_sueltos([float(x) for x in a.cuadros.split(',')]):
            ruta = os.path.join(trabajo, f'cuadro-{t:05.1f}{suf}.png'); im.save(ruta); print(' ', ruta)
        return
    video, wav, logo = (os.path.join(trabajo, n) for n in (f'fondo{suf}.mp4', f'fondo{suf}.wav', f'logo{suf}.png'))
    salida = os.path.join(COMERCIALES, 'salida', f'algoritmos-{alg.CLAVE}{suf}.mp4')
    if a.solo_hoja:
        return revisar(salida, escenas, fondo_dur)
    R.logo(logo, lang)
    rms = fondo.guardar(video, wav)
    g = guion(alg, lang, escenas, final, video, wav, rms, logo, salida)
    ruta_g = os.path.join(trabajo, f'algoritmos-{alg.CLAVE}{suf}.json')
    json.dump(g, open(ruta_g, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    r = subprocess.run([PY, os.path.join(COMERCIALES, 'comercial.py'), ruta_g], capture_output=True, text=True)
    print(' ', (r.stdout + r.stderr).strip().replace('\n', '\n  '))
    if r.returncode:
        sys.exit('comercial.py falló')
    if 'ojo' in r.stdout:
        print('  AVISO: alguna voz no cupo en su escena: el fondo y la voz se desfasan')
    revisar(salida, escenas, fondo_dur)


def revisar(salida, escenas, fondo_dur):
    """Que el audio y el vídeo midan lo mismo, y la hoja de seis cuadros."""
    sv, sa = medir_salida(salida)
    print(f'  vídeo {sv:.3f} s, audio {sa:.3f} s ({"iguales" if abs(sv - sa) < 0.05 else "DISTINTOS"})')
    # la hoja: el gancho, la idea, una comparación, un intercambio, la O grande y la lección
    t = lambda i, f: 0.5 + escenas[i]['t0'] + f * escenas[i]['dur']
    if not any(e['tipo'] == 'compara' for s in escenas for e in s['eventos']) or \
            not any(e['tipo'] == 'mueve' or (e['tipo'] == 'cambia' and e['j'] != e['k']) for s in escenas for e in s['eventos']):
        # otra vista (las cajas, o una búsqueda, que no mueve nada): un cuadro de cada renglón del guion, ya
        # avanzado, y la tarjeta final
        momentos = [(t(i, 0.8), s['vista']) for i, s in enumerate(escenas)] + [(0.5 + fondo_dur + 2, 'tarjeta')]
        hoja(salida, momentos, salida[:-4] + '-hoja.png')
        print(' ', salida[:-4] + '-hoja.png')
        return
    pasos_i = [i for i, s in enumerate(escenas) if s['vista'] == 'pasos']
    compara = next(e for s in escenas for e in s['eventos'] if e['tipo'] == 'compara')
    cambia = next(e for s in escenas for e in s['eventos'] if e['tipo'] == 'mueve' or (e['tipo'] == 'cambia' and e['j'] != e['k']))
    cuenta_i = [i for i, s in enumerate(escenas) if s['vista'] == 'cuenta']
    enlace_i = [i for i, s in enumerate(escenas) if s['vista'] == 'enlace']
    momentos = [(t(0, 0.7), 'gancho'), (t(1, 0.75), 'idea'),
                (0.5 + compara['t0'] + 0.6 * compara['dur'], 'compara'),
                (0.5 + cambia['t0'] + 0.3 * cambia['dur'], 'mueve'),
                (t(cuenta_i[-1], 0.9) if cuenta_i else t(pasos_i[-1], 0.9), 'O grande'),
                (t(enlace_i[0], 0.6) if enlace_i else 0.5 + fondo_dur + 2, 'la leccion')]
    hoja(salida, momentos, salida[:-4] + '-hoja.png')
    print(' ', salida[:-4] + '-hoja.png')


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""La partida larga de PanPam! para YouTube (18/19-dic-2026): una partida entera del modo libre jugada por el bot de
ayotl-drop (tools/bot.mjs), narrada por LeIA, en VERTICAL (1080x1920), en es/en/ja.

Adrián, 18-dic-2026: «prepara gameplays [de PanPam!] para el futuro como los de Kazan y War Zone». Está hecha a imagen de
zanei-larga.py y kazan-larga.py, con dos diferencias: el vídeo es vertical (PanPam! es un juego vertical) y LeIA va en un
cuadro pegado abajo, debajo del juego, sin taparlo (feedback-leia-dialogo-abajo). El juego, a 720x1456 (el lienzo de
360x728 a 2x), arriba y en medio; a los lados, el marcador (comercial.py: escenas `arriba` en vertical, marcador_panpam).

  PY="$HOME/Documents/code challenge/.venv/bin/python"
  "$PY" tools/comerciales/panpam-larga.py [--semilla 10 --titular kawaii] [--idiomas es,en,ja] [--clave panpam-larga]
        [--seco] [--publicar 2026-12-27] [--solo-plan] [--hoja]

Para escoger la partida, en ayotl-drop: node tools/partida-larga.mjs buscar --semillas 1-24 (unos 20 s por semilla; dice
cuánto dura, los puntos, el pan más grande y cuándo llegó a cada uno). La del 18-dic: semilla 10, 4:06 de partida, 5 235
puntos, la Ayotl dorada a los 2:22.

1. La partida: ayotl-drop/tools/partida-larga.mjs grabar la graba cuadro a cuadro, sin tiempo real, en <carpeta>/<idioma>/
   (largo.mp4 a 720x1456 sin sonido, sonido.wav con la música y los efectos del juego, escaleta.json y plan.json), una vez
   por idioma: los letreros y los globos de Momo y Kai salen en el idioma del vídeo y la partida es la misma paso por paso
   (se comprueba). Primero la portada (7 s), luego toca MODO LIBRE, juega y se queda 14 s en la pantalla del final. Si ya
   está grabada, no se graba. Las carpetas panpam-larga*/ no entran a git.
2. El marcador de los lados (<carpeta>/marcador-<idioma>.json): la cadena de los diez panes con cuántos se hicieron de cada
   uno, y la cuenta de la partida (soltados, fusiones, combo, quién carga, tiempo).
3. Lo que dice LeIA (Adrián, 1-nov: «que hable casi todo el tiempo»): cada pan nuevo de la cadena, las cadenas de combo, los
   panes grandes, los sustos con la línea, los relevos de Momo y Kai, cada pieza de música nueva, cómo va cada tanto y el
   final; en los huecos, datos de cada pan (panpam/datos-panes.json: cada uno con dos fuentes o más), cosas del juego y
   chistes malos escritos aquí (sin la API). Los datos de un pan se cuentan después de que ese pan sale en el vaso.
4. comercial.py arma salida/<clave>[-en|-ja].mp4 (con capítulos); la miniatura (1280x720) sale de miniaturas.juego().
   --publicar AAAA-MM-DD NO toca youtube.json (otra tarea lo edita cada mañana): escribe las entradas en
   panpam-larga-entradas.json (18:00 es, 18:20 en, 18:40 ja) para pasarlas a mano.
--seco escribe los guiones y dice cuánto habla LeIA, el guion en español (tiempo | frase) y el título, sin armar vídeos;
--solo-plan --publicar sólo escribe las entradas (con los vídeos ya armados); --hoja hace la hoja de contacto de cada
idioma (salida/<clave>[-en|-ja].hoja.png) con los vídeos ya armados. Un idioma a la vez: el montaje de uno se hace y se
comprueba (moov y duración) antes de empezar el siguiente (registro-publicado-y-disco: el 23-nov la Mac se reinició sola).
"""
import argparse, bisect, importlib.util, json, os, re, subprocess, sys, tempfile, time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import comercial   # narrar(): la misma voz y la misma caché que el vídeo, para medir cuánto dura cada frase

_spec = importlib.util.spec_from_file_location('warzone_4cpu', os.path.join(AQUI, 'warzone-4cpu.py'))
wz = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(wz)
marcas, par, marcar, trozos = wz.marcas, wz.par, wz.marcar, wz.trozos


def marcar(plantilla, valores):
    """wz.marcar, pero las marcas {se lee|se dice} escritas en la propia plantilla (金色のアヨトル, Google Play…) pasan tal cual."""
    return wz.marcar(re.sub(r'\{([^{}|]*\|[^{}]*)\}', r'{{\1}}', plantilla), valores)
PY, SUF, HORA, VOZ, NUM = wz.PY, wz.SUF, wz.HORA, wz.VOZ, wz.NUM

DROP = os.path.expanduser('~/Documents/ayotl-drop')
CARPETA = 'panpam-larga'
CLAVE = 'panpam-larga'
PAUSA = 0.25            # s de silencio extra después de un dato o un chiste (además de comercial.RESPIRO)
CADA = 55               # s: cada cuánto dice cómo va
ACENTO = '#ff5fa2'      # el rosa de PanPam! (www/core/paleta.js)
ANCHO = 720             # el juego en el vídeo: 360x728 a 2x
PANES = ['dango', 'polvoron', 'daifuku', 'dona', 'dorayaki', 'concha', 'melonpan', 'muerto', 'rosca', 'ayotl']   # config.js, CADENA
PUNTOS = [1, 3, 6, 10, 15, 21, 28, 36, 45, 55]
T3 = lambda es, en, ja: {'es': es, 'en': en, 'ja': ja}

# los panes como se leen (los nombres del juego, textos.js) y, si hace falta, como se dicen
NOMBRE = {
    'es': ['dango', 'polvorón', 'daifuku de fresa', 'dona', 'dorayaki', 'concha', 'melonpan', 'pan de muerto', 'rosca de Reyes', 'Ayotl dorada'],
    'en': ['dango', '{polvorón|polvoron}', 'strawberry daifuku', 'donut', 'dorayaki', 'concha', 'melon pan', 'pan de muerto', 'rosca de Reyes', 'Golden Ayotl'],
    'ja': ['だんご', 'ポルボロン', 'いちごだいふく', 'ドーナツ', 'どらやき', 'コンチャ', 'メロンパン', 'パン・デ・ムエルト', 'ロスカ・デ・レジェス', '{金色のアヨトル|きんいろのアヨトル}'],
}
ART = {'def': ['el', 'el', 'el', 'la', 'el', 'la', 'el', 'el', 'la', 'la'], 'ind': ['un', 'un', 'un', 'una', 'un', 'una', 'un', 'un', 'una', 'una']}
# lo que suena (docs/MUSICA.md de ayotl-drop)
MUSICA = {
    'menu': T3('el Pasacalle en do menor de {Bach|Baj}', "Bach's Passacaglia in C minor", 'バッハの「パッサカリア ハ短調」'),
    'juego': T3('la Invención número 13 de {Bach|Baj}', "Bach's Invention number 13", 'バッハの「インベンション第13番」'),
    'juego-preludio': T3('el Preludio en do menor de {Bach|Baj}', "Bach's Prelude in C minor", 'バッハの「前奏曲 ハ短調」'),
    'juego-allegretto': T3('el Allegretto de la Séptima sinfonía de Beethoven', "the Allegretto from Beethoven's Seventh Symphony", 'ベートーヴェン「交響曲第7番」のアレグレット'),
    'juego-claro': T3('el Claro de luna de Beethoven', "Beethoven's Moonlight Sonata", 'ベートーヴェンの「月光」'),
    'juego-revolucionario': T3('el estudio Revolucionario de {Chopin|Chopén}', "Chopin's Revolutionary Étude", 'ショパンの「革命のエチュード」'),
    'final': T3('la Tocata en re menor, atribuida a {Bach|Baj}', 'the Toccata in D minor attributed to Bach', 'バッハ作とされる「トッカータ ニ短調」'),
}
QUIEN = {'es': {'kawaii': 'Momo', 'cool': 'Kai'}, 'en': {'kawaii': 'Momo', 'cool': 'Kai'}, 'ja': {'kawaii': 'モモ', 'cool': 'カイ'}}

# ---------------------------------------------------------------------------------------------------- lo que dice
TX = {
    'es': {
        'leia': ('LeIA', 'Leia'), 'pp': ('PanPam!', 'Pan Pam'), 'sitio': ('dailychallenge.click/panpam', 'Daily Challenge punto click, diagonal, Pan Pam'),
        'intro': '¡Hola! Soy {leia}. Hoy, en {pp}: una partida completa, jugada por la computadora.',
        'intro2': 'Modo libre: dos panes iguales se juntan y crecen al siguiente. Si la pila pasa la línea, se acabó.',
        'lados': 'A la izquierda, la cadena de los diez panes y cuántos van de cada uno; a la derecha, la cuenta de la partida.',
        'pieza0': 'La música de esta partida: {pieza}.',
        'nuevo': {2: '¡El primer polvorón!', 3: '¡Primer daifuku de fresa!', 4: '¡Ya hay dona!', 5: '¡El primer dorayaki!', 6: '¡La primera concha de la partida!',
                  7: '¡Melonpan! El séptimo pan de diez.', 8: '¡Pan de muerto! Ya va en el octavo.', 9: '¡La rosca de Reyes! Sólo falta uno.',
                  10: '¡La Ayotl dorada! ¡El pan más grande del juego!'},
        'nuevo_corto': {10: '¡La Ayotl dorada!'},
        'otra': {7: ['¡Otro melonpan!', '¡Melonpan de nuevo!', '¡Uno más de melonpan!'], 8: ['¡Otro pan de muerto!', '¡Y otro pan de muerto!'], 9: ['¡Otra rosca de Reyes!'],
                 10: ['¡Otra Ayotl dorada!']},
        'palabra': ['¡Rico!', '¡Dulce!', '¡Delicioso!', '¡Pan pam!'],
        'cadena': ['¡Combo por {k}! {palabra}', '¡Cadena por {k}, y sale {art} {pan}!', '¡Una tras otra: combo por {k}!'],
        'peligro': ['¡Uy! La pila ya llega a la línea.', '¡Cuidado: otra vez cerca de la línea!', '¡La línea, la línea!',
                    '¡Peligro! Si un pan se queda arriba dos segundos, se acaba.', '¡Ay, ay, ay! ¡Muy arriba!'],
        'calma': ['¡Uf! Ya bajó.', 'Fiu… se salvó.', 'Respira: la pila volvió a bajar.'],
        'relevo': ['Relevo: ahora carga {quien}.', 'Le toca a {quien}.', 'Cambio: {quien} toma el pan.', 'Vuelve {quien}.'],
        'musica': ['Ahora suena {pieza}.', 'Cambia la música: {pieza}.'],
        'estado': ['Van {p} puntos; el pan más grande, {def} {pan}.', 'Lleva {s} panes soltados y {p} puntos.'],
        'hito': '¡Ya pasa de los {p} puntos!',
        'derrota': '¡Y se acabó! Un pan se quedó arriba de la línea.',
        'fin': '¡{p} puntos! En {m} minutos soltó {s} panes, hizo {f} fusiones y llegó hasta {def} {pan}.',
        'fin2': 'Y en esta sola partida ganó {n} de los 38 premios del vestidor, como la corona de Reyes y la tortuguita dorada.',
        'fin2_corto': 'Y en esta sola partida ganó {n} de los 38 premios del vestidor.',
        'cierre': ['¿Hasta qué pan llegarías tú?', '{pp} es gratis: en el navegador, en {sitio}, y en Android, en Google Play.',
                   '¿Ya estás suscrito? Síguenos para más partidas como esta.'],
        'animo': ['¡Eso!', '¡Bien!', '¡Uy!', '¡Ahí va!', '¡Ñam!', '¡Cuidado!', '¡Vamos!', '¡Qué rico!'],
        'cap': {'inicio': 'La partida', 6: 'La primera concha', 8: 'El pan de muerto', 9: 'La rosca de Reyes', 10: '¡La Ayotl dorada!', 'fin': 'El final', 'final': 'Juega gratis'},
        'marcador': {'cadena': 'PANES', 'soltados': 'SOLTADOS', 'fusiones': 'FUSIONES', 'combo': 'COMBO MÁX', 'carga': 'CARGA', 'tiempo': 'TIEMPO'},
        'marca': ('Suelta · junta · ¡pam!', 'Gratis en el navegador y en Android'),
    },
    'en': {
        'leia': ('LeIA', 'Leia'), 'pp': ('PanPam!', 'Pan Pam'), 'sitio': ('dailychallenge.click/panpam', 'daily challenge dot click slash pan pam'),
        'intro': "Hi! I'm {leia}. Today in {pp}: a full game, played by the computer.",
        'intro2': 'Free play: two of a kind merge and grow into the next bread. If the pile crosses the line, game over.',
        'lados': 'On the left, the chain of ten breads and how many of each so far; on the right, the game stats.',
        'pieza0': 'The music for this game: {pieza}.',
        'nuevo': {2: 'The first polvorón!', 3: 'First strawberry daifuku!', 4: "Here's a donut!", 5: 'The first dorayaki!', 6: "The game's first concha!",
                  7: 'Melon pan! Bread seven of ten.', 8: 'Pan de muerto! Up to number eight.', 9: 'The rosca de Reyes! Just one to go.',
                  10: 'The Golden Ayotl! The biggest bread in the game!'},
        'nuevo_corto': {10: 'The Golden Ayotl!'},
        'otra': {7: ['Another melon pan!', 'Melon pan again!', 'One more melon pan!'], 8: ['Another pan de muerto!', 'And another pan de muerto!'], 9: ['Another rosca de Reyes!'],
                 10: ['Another Golden Ayotl!']},
        'palabra': ['Nice!', 'Sweet!', 'Delicious!', 'Pan pam!'],
        'cadena': ['Combo times {k}! {palabra}', 'A chain of {k}, and out comes {art} {pan}!', 'One after another: combo times {k}!'],
        'peligro': ['Uh-oh! The pile is reaching the line.', 'Careful: close to the line again!', 'The line, the line!',
                    "Danger! If a bread stays above it for two seconds, it's over.", 'Oh no! Way too high!'],
        'calma': ['Phew! It went down.', 'Whew… saved.', 'Breathe: the pile is back down.'],
        'relevo': ['Switch: now {quien} is carrying.', "{quien}'s turn.", '{quien} takes the bread.', '{quien} is back.'],
        'musica': ['Now playing {pieza}.', 'New music: {pieza}.'],
        'estado': ['{p} points so far; the biggest bread: the {pan}.', '{s} breads dropped and {p} points.'],
        'hito': 'Past {p} points already!',
        'derrota': "And that's it! A bread stayed above the line.",
        'fin': '{p} points! In {m} minutes it dropped {s} breads, made {f} merges and reached the {pan}.',
        'fin2': "And in this one game it won {n} of the 38 dressing-room prizes, like the King's crown and the golden turtle.",
        'fin2_corto': 'And in this one game it won {n} of the 38 dressing-room prizes.',
        'cierre': ['How far up the chain would you get?', '{pp} is free: in your browser at {sitio}, and on Android, on Google Play.',
                   'Subscribed yet? Follow us for more games like this one.'],
        'animo': ['Yes!', 'Nice!', 'Oops!', 'There it goes!', 'Yum!', 'Careful!', 'Come on!', 'Tasty!'],
        'cap': {'inicio': 'The game', 6: 'The first concha', 8: 'Pan de muerto', 9: 'Rosca de Reyes', 10: 'The Golden Ayotl!', 'fin': 'The end', 'final': 'Play free'},
        'marcador': {'cadena': 'BREADS', 'soltados': 'DROPPED', 'fusiones': 'MERGES', 'combo': 'BEST COMBO', 'carga': 'CARRYING', 'tiempo': 'TIME'},
        'marca': ('Drop · merge · pam!', 'Free in the browser and on Android'),
    },
    'ja': {
        'leia': ('LeIA', 'レイア'), 'pp': ('PanPam!', 'パンパム'), 'sitio': ('dailychallenge.click/panpam', 'デイリーチャレンジ・ドット・クリック・スラッシュ・パンパム'),
        'intro': 'こんにちは！{leia}です。今日は{pp}を、コンピューターが最初から最後までプレイします。',
        'intro2': 'フリーモード。同じパンはくっついて、次のパンに大きくなります。ラインをこえたらおしまい。',
        'lados': '左は10種類のパンと、それぞれ作った数。右はゲームの記録です。',
        'pieza0': 'このゲームのBGMは、{pieza}。',
        'nuevo': {2: '最初のポルボロン！', 3: 'いちごだいふく、できた！', 4: 'ドーナツが来た！', 5: 'はじめてのどらやき！', 6: 'このゲーム最初のコンチャ！',
                  7: 'メロンパン！10個中の7つ目。', 8: 'パン・デ・ムエルト！8つ目まで来ました。', 9: 'ロスカ・デ・レジェス！あと1つ！',
                  10: '{金色のアヨトル|きんいろのアヨトル}！ゲームでいちばん大きなパン！'},
        'nuevo_corto': {10: '{金色のアヨトル|きんいろのアヨトル}！'},
        'otra': {7: ['またメロンパン！', 'メロンパン、もう1つ！', 'メロンパン、また来た！'], 8: ['またパン・デ・ムエルト！', 'パン・デ・ムエルト、もう1つ！'], 9: ['またロスカ・デ・レジェス！'],
                 10: ['また{金色のアヨトル|きんいろのアヨトル}！']},
        'palabra': ['いいね！', 'あまーい！', 'おいしい！', 'パンパン！'],
        'cadena': ['コンボ x{k}！{palabra}', '{k}連続で、{pan}ができた！', 'つぎつぎにくっついて、コンボ x{k}！'],
        'peligro': ['あっ！ラインまで積みあがってる。', '気をつけて、またラインの近く！', 'ライン、ライン！', 'あぶない！2秒ラインの上にいたら終わり。', 'わわわ、高すぎ！'],
        'calma': ['ふう、下がった。', 'セーフ！', 'ひと安心。また低くなりました。'],
        'relevo': ['交代！今度は{quien}が運びます。', '{quien}の番。', '{quien}にバトンタッチ。', '{quien}がもどってきた。'],
        'musica': ['BGMが{pieza}に変わりました。', '曲が変わりました。{pieza}。'],
        'estado': ['いま{p}点。いちばん大きいパンは{pan}。', '落としたパンは{s}個、{p}点。'],
        'hito': 'スコアが{p}点をこえた！',
        'derrota': 'ゲームオーバー！パンがラインの上に残りました。',
        'fin': '{p}点！{m}分で{s}個のパンを落として、{f}回くっつけて、{pan}まで行きました。',
        'fin2': 'この1回で、きせかえのごほうび38個のうち{n}個をゲット。おうさまのかんむりや、{金色のカメ|きんいろのカメ}も。',
        'fin2_corto': 'この1回で、きせかえのごほうび38個のうち{n}個をゲット。',
        'cierre': ['あなたはどのパンまで行ける？', '{pp}は無料。ブラウザなら{sitio}、Androidは{Google Play|グーグルプレイ}で。',
                   'チャンネル登録はもうした？こういうプレイをもっと見たいなら、フォローしてね！'],
        'animo': ['よし！', 'いいね！', 'おっと！', 'それっ！', 'おいしそう！', '気をつけて！', 'がんばれ！', 'ナイス！'],
        'cap': {'inicio': 'ゲーム開始', 6: '最初のコンチャ', 8: 'パン・デ・ムエルト', 9: 'ロスカ・デ・レジェス', 10: '金色のアヨトル！', 'fin': 'ゲームオーバー', 'final': '無料で遊ぶ'},
        'marcador': {'cadena': 'パン', 'soltados': '落とした', 'fusiones': 'くっつけた', 'combo': '最大コンボ', 'carga': '運んでる', 'tiempo': 'タイム'},
        'marca': ('落とす・くっつける・パン！', 'ブラウザとAndroidで無料'),
    },
}

# Lo que dice en los huecos, sin repetir: cosas del juego (comprobadas contra ayotl-drop el 18-dic-2026: www/game/config.js,
# personaje.js, premios.js, main.js, core/musica.js, docs/MUSICA.md; si algo cambia allá, cambiarlo aquí) y chistes malos
# escritos aquí (cada idioma los suyos: un juego de palabras no se traduce). `tras`: sólo después del primer suceso de ese
# tipo (pan_N: ese pan ya salió en el vaso); `antes`: sólo antes.
JUEGO = [
    {'cara': 'normal', 'es': 'Momo y Kai se turnan para cargar el pan: cada cinco a ocho panes, cambian.', 'en': 'Momo and Kai take turns carrying the bread: they switch every five to eight breads.',
     'ja': 'モモとカイは交代でパンを運びます。5個から8個ごとに交代。'},
    {'cara': 'pensando', 'es': 'A Momo los panes le empiezan a pesar desde el daifuku; a Kai, desde la dona. Fíjate en su cara de esfuerzo.',
     'en': 'Breads start feeling heavy to Momo from the daifuku up; to Kai, from the donut. Look at their straining faces.',
     'ja': 'モモはいちごだいふくから、カイはドーナツから、パンが重くなります。がんばってる顔に注目。'},
    {'cara': 'feliz', 'es': 'Cuando sueltan el pan, comentan lo que pasó en el vaso: una fusión grande, una cadena o un susto.',
     'en': 'When they drop the bread, they comment on what just happened: a big merge, a chain or a scare.', 'ja': 'パンを落とすと、二人がびんの中の出来事にひとこと。大きな合体、コンボ、ピンチ。'},
    {'cara': 'normal', 'es': 'La cadena tiene diez panes, del dango a la Ayotl dorada. Cada uno sale de juntar dos del anterior.',
     'en': 'The chain has ten breads, from dango to the Golden Ayotl. Each one comes from merging two of the one before.',
     'ja': 'パンは全部で10種類。だんごから{金色のアヨトル|きんいろのアヨトル}まで。同じパン2つで、次のパンになります。'},
    {'cara': 'pensando', 'es': 'Arriba a la derecha está el pan que SIGUE. La computadora lo mira antes de soltar el de ahora.',
     'en': 'Top right is the NEXT bread. The computer checks it before dropping the current one.', 'ja': '右上には「次」のパン。コンピューターは、それも見てから落とします。'},
    {'cara': 'normal', 'es': 'Las semillitas de ajonjolí que bajan marcan dónde caería el pan.', 'en': 'The little sesame seeds trickling down show where the bread would land.',
     'ja': '下に流れるゴマのつぶが、パンの落ちる場所を教えてくれます。'},
    {'cara': 'feliz', 'es': 'Cada fusión da puntos según el pan que sale: una concha da veintiuno, y una rosca, cuarenta y cinco.',
     'en': 'Each merge scores by the bread it makes: a concha is worth twenty-one, a rosca forty-five.', 'ja': 'くっつけると、できたパンで点数が決まります。コンチャは21点、ロスカは45点。'},
    {'cara': 'sorpresa', 'es': 'Si una fusión provoca otra, sube el combo, hasta por cinco, y multiplica los puntos. Soltar otro pan lo corta.',
     'en': 'If one merge sets off another, the combo goes up, to five times, and multiplies the points. Dropping another bread ends it.',
     'ja': '合体がつぎの合体を呼ぶとコンボ。最大5倍で、点数もかけ算。次のパンを落とすと、そこで終わり。'},
    {'cara': 'normal', 'es': 'Si un pan se queda arriba de la línea dos segundos seguidos, la partida se acaba.',
     'en': 'If a bread stays above the line for two seconds straight, the game ends.', 'ja': 'パンが2秒続けてラインの上にあると、ゲームオーバー。'},
    {'cara': 'pensando', 'es': 'Aquí juega la computadora: antes de soltar, prueba cada sitio y escoge el que deja la pila más baja y los panes iguales juntos.',
     'en': 'The computer is playing here: before each drop it tries every spot and picks the one that keeps the pile low and twins together.',
     'ja': 'プレイしているのはコンピューター。落とす前に全部の場所をためして、山が低く、同じパンがとなりになる場所を選びます。'},
    {'cara': 'normal', 'es': 'El vídeo va a velocidad real: así se juega.', 'en': 'The video runs at real speed: this is how it plays.', 'ja': 'この動画は等速。実際にこの速さで遊びます。'},
    {'cara': 'feliz', 'es': 'Cada día hay un reto: las mismas piezas, en el mismo orden, para todo el mundo, con su tabla de récords.',
     'en': "There's a challenge every day: the same pieces, in the same order, for everyone, with its own leaderboard.",
     'ja': '毎日の「今日のチャレンジ」は、世界中のみんなが同じ順番の同じパンで遊びます。ランキングつき。'},
    {'cara': 'normal', 'es': 'Los récords se firman con tres iniciales, como en las recreativas. No hace falta cuenta.',
     'en': 'Records are signed with three initials, like in the arcades. No account needed.', 'ja': '記録は、ゲームセンターみたいにイニシャル3文字で。アカウントはいりません。'},
    {'cara': 'feliz', 'es': 'Jugando se ganan treinta y ocho premios para el vestidor: sombreros, colores de pelo y de ropa para Momo y Kai.',
     'en': 'Playing wins you thirty-eight prizes for the dressing room: hats, hair colors and outfit colors for Momo and Kai.',
     'ja': '遊ぶと、きせかえのごほうびが38個。モモとカイのぼうし、かみの色、ふくの色。'},
    {'cara': 'guino', 'es': 'Por ejemplo: llegar a la rosca da la corona de Reyes, y a la Ayotl dorada, la tortuguita dorada.',
     'en': "For example: reaching the rosca gets you the King's crown, and the Golden Ayotl, the golden turtle.",
     'ja': 'たとえば、ロスカまで行くと「おうさまのかんむり」、{金色のアヨトル|きんいろのアヨトル}までで「{金色のカメ|きんいろのカメ}」。', 'antes': 'pan_9'},
    {'cara': 'normal', 'es': 'Cada pan nuevo que haces entra a tu colección, el álbum de los diez.', 'en': 'Every new bread you make goes into your collection, the album of ten.',
     'ja': '新しいパンを作ると、10種類のコレクションに入ります。'},
    {'cara': 'feliz', 'es': 'La música es de partitura: {Bach|Baj}, Beethoven y {Chopin|Chopén}, de dominio público, en clavecín, órgano y caja de música.',
     'en': 'The music comes straight from the scores: Bach, Beethoven and Chopin, public domain, on harpsichord, organ and music box.',
     'ja': '音楽は楽譜から。著作権の切れたバッハ、ベートーヴェン、ショパンを、チェンバロとオルガンとオルゴールで。'},
    {'cara': 'pensando', 'es': 'Y no hay archivos de música: el juego la toca con osciladores, nota por nota, a partir de recetas de texto.',
     'en': 'And there are no music files: the game plays it with oscillators, note by note, from text recipes.', 'ja': 'しかも音楽ファイルはなし。ゲームがテキストの楽譜から、1音ずつ演奏しています。'},
    {'cara': 'sorpresa', 'es': 'Cuando la pila se acerca a la línea, la música aprieta: sube el tempo y entra otra capa.',
     'en': 'When the pile nears the line, the music tightens: the tempo rises and another layer comes in.', 'ja': '山がラインに近づくと、音楽もあせります。テンポが上がって、音が重なります。', 'tras': 'peligro'},
    {'cara': 'normal', 'es': 'Cuando acaba una pieza, empieza otra al azar, sin repetir.', 'en': 'When one piece ends, another starts at random, with no repeats.',
     'ja': '1曲終わると、別の曲がランダムに始まります。同じ曲は続きません。'},
    {'cara': 'normal', 'es': 'Está en español, inglés y japonés.', 'en': "It's in Spanish, English and Japanese.", 'ja': 'スペイン語、英語、日本語に対応しています。'},
    {'cara': 'feliz', 'es': 'No pide cuenta ni tiene compras. Los anuncios salen sólo entre partidas, nunca a media partida.',
     'en': 'No account, no purchases. Ads only show between games, never mid-game.', 'ja': 'アカウントも課金もなし。広告はゲームとゲームのあいだだけで、プレイ中には出ません。'},
    {'cara': 'normal', 'es': 'Se juega en vertical y con un dedo: arrastras y sueltas.', 'en': 'You play it upright, with one finger: drag and release.', 'ja': '縦画面で、指1本。ドラッグして、はなすだけ。'},
    {'cara': 'pensando', 'es': 'Esta partida es una simulación: con la misma semilla y los mismos toques, sale exactamente igual.',
     'en': 'This game is a simulation: with the same seed and the same moves, it plays out exactly the same.', 'ja': 'このプレイはシミュレーション。同じシードと同じ操作なら、まったく同じ展開になります。'},
    {'cara': 'feliz', 'es': '{PanPam!|Pan Pam} se llama así por el pan… y por el ¡pam! de cada fusión.', 'en': '{PanPam!|Pan Pam} is named for the bread… and the pam! of every merge.',
     'ja': '{PanPam!|パンパム}という名前は、パンと、くっつくときの「パン！」から。'},
    {'cara': 'normal', 'es': 'Momo y Kai visten de negro, al estilo gótico lolita; con los premios se les cambia el color del pelo y de la ropa.',
     'en': 'Momo and Kai dress in black, gothic lolita style; prizes change their hair and outfit colors.', 'ja': 'モモとカイは黒いゴスロリ風の服。ごほうびで、かみやふくの色を変えられます。'},
    {'cara': 'normal', 'es': 'Lo hace Ayotl, un estudio de una sola persona.', 'en': "It's made by Ayotl, a one-person studio.", 'ja': '作っているのはAyotl。ひとりだけのスタジオです。'},
]
# los cortos, para los huecos chicos (config.js: CADENA y REGLAS; el arte de Momo y Kai)
CORTOS = [
    dict(T3('Un melonpan vale veintiocho puntos.', 'A melon pan is worth twenty-eight points.', 'メロンパンは28点。'), tras='pan_7'),
    dict(T3('Un pan de muerto, treinta y seis.', 'A pan de muerto, thirty-six.', 'パン・デ・ムエルトは36点。'), tras='pan_8'),
    dict(T3('Y la Ayotl dorada, cincuenta y cinco.', 'And the Golden Ayotl, fifty-five.', '{金色のアヨトル|きんいろのアヨトル}は55点。'), tras='pan_10'),
    T3('Kai siempre lleva la bufanda tapándole la cara.', 'Kai always wears his scarf over his face.', 'カイはいつもマフラーで顔をかくしています。'),
    T3('Momo tiene el pelo largo y los ojos rojos.', 'Momo has long hair and red eyes.', 'モモは長いかみに、赤い目。'),
    T3('Los combos llegan hasta por cinco.', 'Combos go up to times five.', 'コンボは最大5倍。'),
    T3('Entre pan y pan, medio segundo de espera.', 'Half a second between one drop and the next.', 'パンとパンのあいだは0.5秒。'),
    T3('El vaso mide lo mismo en todos los teléfonos.', 'The jar is the same size on every phone.', 'びんの大きさは、どのスマホでも同じ。'),
    T3('Para soltar sólo salen los cinco primeros panes.', 'Only the first five breads come up to drop.', '落とせるのは、最初の5種類だけ。'),
    T3('Los más chicos salen más seguido.', 'The small ones come up more often.', '小さいパンほど、よく出ます。'),
]
CHISTES = {
    'es': ['¿Cuál es el pan favorito de una IA? El pan-talla.',
           '¿Sabes por qué la computadora juega tan bien? Porque tiene mucha experiencia con las pilas.',
           'Mi médico me dijo que dejara el pan. Y aquí estoy: dejándolo caer.',
           '¿Por qué el pan va al gimnasio? Para levantar masa.',
           'Si juntas dos IA, ¿sale una IA más grande? No: sale una reunión que pudo ser un correo.',
           '¿Por qué los panes de este juego nunca se pelean? Porque cuando chocan, se juntan.',
           '¿Qué le dijo la concha al bolillo? Tú tan salado y yo tan dulce.'],
    'en': ["What's an AI's favorite snack? Microchips.",
           'Why does the computer play so well? It has tons of experience with stacks.',
           'My doctor told me to drop bread. So that is exactly what I am doing.',
           'Why did the bread go to the gym? To get buns of steel.',
           'If you merge two AIs, do you get a bigger AI? No. You get a meeting that could have been an email.',
           "Why don't the breads in this game ever fight? Because when they bump into each other, they merge.",
           "I'd tell you a joke about bread, but it's a little too crumby."],
    'ja': ['パンはパンでも、食べられないパンは？…フライパン！',
           'このびん、もうパンパン！…パンだけに。',
           'コンピューターがうまいのはなぜ？「スタック」、つまり積みかさねに慣れてるから。',
           'AIを2つくっつけたら、大きいAIになる？いいえ。メールで済んだ会議になります。',
           'ここのパンは、ぶつかってもケンカしません。くっつくだけ。',
           'どらやきが好きなのは、ドラマーかな？…どら、だけに。'],
}


def cargar(ruta):
    return json.load(open(ruta, encoding='utf-8'))


def miles(p, lang):
    """Los puntos como se leen en pantalla: 5 235 / 5,235 / 5235."""
    s = str(p)
    if lang == 'ja' or p < 1000:
        return s
    return re.sub(r'\B(?=(\d{3})+$)', ' ' if lang == 'es' else ',', s)


# ---------------------------------------------------------------------------------------------------- la partida
class Partida:
    """La escaleta de ayotl-drop/tools/partida-larga.mjs; los tiempos, en segundos del vídeo del juego (cuadro / 30)."""

    def __init__(self, esc):
        self.esc = esc; self.fps = esc['fps']
        self.T = esc['segundos']; self.inicio = esc['inicio_s']; self.fin_t = esc['fin_s']; self.fin = esc['fin']
        self.S = [dict(s, t=s['f'] / self.fps) for s in esc['sucesos']]
        self.estados = [dict(x, t=x['f'] / self.fps) for x in esc['estados']]
        self.ts = [x['t'] for x in self.estados]
        self.relevos = [dict(x, t=x['f'] / self.fps) for x in esc['relevos']]
        self.musica = [dict(x, t=x['f'] / self.fps) for x in esc['musica']]
        self.fusiones = [s for s in self.S if s['tipo'] == 'fusion']
        # cuándo sale cada pan por primera vez (soltado o hecho)
        self.primero = {1: self.inicio}
        for s in self.S:
            if s['tipo'] in ('fusion', 'suelta'):
                self.primero.setdefault(s['nivel'], s['t'])
        # las cadenas: las fusiones de un mismo pan soltado (soltar otro corta el combo)
        self.cadenas, actual = [], []
        for s in self.S:
            if s['tipo'] == 'suelta':
                if actual: self.cadenas.append(actual)
                actual = []
            elif s['tipo'] == 'fusion':
                actual.append(s)
        if actual: self.cadenas.append(actual)

    def estado(self, t):
        return self.estados[max(0, bisect.bisect_right(self.ts, t + 1e-6) - 1)]


def marcador(p, lang):
    """Los lados para comercial.py (marcador_panpam): un estado por cada medio segundo de la escaleta, más el de la portada y el final."""
    hechos, cmb, fus_i, estados = [0] * 10, 0, 0, []
    tit0 = p.relevos[0]['titular'] if p.relevos else 'kawaii'
    estados.append({'t': 0, 'hechos': [0] * 10, 'max': 0, 'sol': 0, 'fus': 0, 'cmb': 0, 'tit': tit0, 'seg': 0})
    for x in p.estados:
        while fus_i < len(p.fusiones) and p.fusiones[fus_i]['t'] <= x['t'] + 1e-6:
            f = p.fusiones[fus_i]; hechos[min(10, f['nivel']) - 1] += 1; cmb = max(cmb, f['combo']); fus_i += 1
        estados.append({'t': round(x['t'], 3), 'hechos': list(hechos), 'max': x['max'], 'sol': x['soltadas'], 'fus': x['fusiones'], 'cmb': cmb, 'tit': x['titular'],
                        'seg': max(0, int(x['t'] - p.inicio))})
    for f in p.fusiones[fus_i:]:
        hechos[min(10, f['nivel']) - 1] += 1; cmb = max(cmb, f['combo'])
    fi = p.fin; u = p.estados[-1]
    estados.append({'t': round(p.fin_t, 3), 'hechos': hechos, 'max': fi['max'], 'sol': fi['soltadas'], 'fus': fi['fusiones'], 'cmb': cmb, 'tit': u['titular'],
                    'seg': int(p.fin_t - p.inicio)})
    tx = TX[lang]
    return {'tipo': 'panpam', 'piezas': [os.path.join(DROP, 'www', 'assets', 'piezas', f'{i:02d}.png') for i in range(1, 11)], 'logo': os.path.join(AQUI, 'panpam', 'logo.png'),
            'rotulos': tx['marcador'], 'nombres': {'kawaii': 'MOMO' if lang != 'ja' else 'モモ', 'cool': 'KAI' if lang != 'ja' else 'カイ'},
            'colores': {'kawaii': '#ff9cc4', 'cool': '#9be3d3'}, 'estados': estados}


# ---------------------------------------------------------------------------------------------------- páginas
def renglones(texto, lang):
    """¿Cabe `texto` en el cuadro de abajo (comercial.ABAJO_JUEGO), partido igual que en comercial.dialogo()?"""
    from PIL import Image, ImageDraw
    comercial.TODO_PIXEL = True; comercial.JAPONES = comercial.JAPONES_K8 = lang == 'ja'; comercial.JAPONES_12 = False
    x0, y0, x1, y1 = comercial.ABAJO_JUEGO
    ft = comercial.pixel(24, texto); d = ImageDraw.Draw(Image.new('RGB', (8, 8)))
    tx = x0 + 22 + 256 + 40; ancho = x1 - 40 - tx
    ja = any(ord(ch) > 0x2E7F for ch in texto)
    texto = re.sub(r'(?<=\d) (?=\d{3}(?!\d))', ' ', texto)
    partes, sep = (re.findall(r'[A-Za-z0-9.:/]+|.', texto), '') if ja else (re.split('[ \n\t]+', texto.strip()), ' ')
    n, actual = 1, ''
    for pz in partes:
        prueba = (actual + sep + pz) if actual else pz
        if d.textlength(prueba.replace(' ', ' '), font=ft) > ancho and actual and pz not in '。、！？）」・':
            n += 1; actual = pz
        else:
            actual = prueba
    return n <= (4 if ja else 5)


def paginas(marcado, lang):
    """El texto en páginas que caben en el cuadro: por frases y, si una frase sola no cabe, por comas."""
    sep = '' if lang == 'ja' else ' '
    cabe = lambda m: renglones(marcas(m)[0], lang)
    piezas = []
    for frase in trozos(marcado, r'(?<=[.!?…])\s+|(?<=[。！？])'):
        piezas += [frase] if cabe(frase) else trozos(frase, r'(?<=[,;:])\s+|(?<=[、：])')
    pags = []
    for pz in piezas:
        if pags and cabe(pags[-1] + sep + pz):
            pags[-1] += sep + pz
        else:
            pags.append(pz)
    return pags


# ---------------------------------------------------------------------------------------------------- el guion
def rellenos_de(lang, base, datos_panes, pieza0, excluir=()):
    """Los huecos, en orden: lo de arriba, y luego datos de los panes, del juego y chistes, entreverados."""
    tx = TX[lang]
    r = [{'m': marcar(tx['lados'], base), 'cara': 'normal', 'tras': 'inicio', 'antes': 'pan_8', 'clase': 'juego'}]
    if pieza0:
        r.append({'m': marcar(tx['pieza0'], {'pieza': marcas(MUSICA[pieza0][lang])}), 'cara': 'feliz', 'tras': 'inicio', 'antes': None, 'clase': 'juego'})
    # los datos de los panes por rondas: el primero de cada pan, luego el segundo… (cada uno, cuando su pan ya salió)
    P = []
    for ronda in range(4):
        for n, clave in enumerate(PANES, 1):
            lista = datos_panes.get(clave, [])
            if ronda < len(lista) and (clave, ronda) not in excluir:
                P.append({'m': lista[ronda][lang], 'cara': ['normal', 'pensando', 'feliz', 'sorpresa'][ronda % 4], 'tras': f'pan_{n}', 'antes': None, 'clase': 'pan', 'pan': clave, 'i': ronda})
    G = [{'m': d[lang], 'cara': d['cara'], 'tras': d.get('tras') or 'inicio', 'antes': d.get('antes'), 'clase': 'juego'} for d in JUEGO]
    J = [{'m': c, 'cara': 'guino', 'tras': 'inicio', 'antes': None, 'clase': 'chiste'} for c in CHISTES[lang]]
    while P or G or J:
        for fuente in (P, G, P, G, J):
            if fuente:
                r.append(fuente.pop(0))
    return r + [{'m': c[lang], 'cara': 'normal', 'tras': c.get('tras', 'inicio'), 'antes': None, 'clase': 'corto'} for c in CORTOS]


def guion(p, lang, medir, datos_panes):
    tx = TX[lang]; ja = lang == 'ja'
    video = f'{CARPETA}/{lang}/largo.mp4'
    num = lambda k: (NUM[lang][k] if not ja and k < len(NUM[lang]) else str(k),) * 2
    pts = lambda v: (miles(v, lang), str(v))
    base = {'leia': tx['leia'], 'pp': tx['pp'], 'sitio': tx['sitio']}
    pan = lambda n: marcas(NOMBRE[lang][n - 1])
    giro = {}

    def variante(lista, clave):
        i = giro.get(clave, 0); giro[clave] = i + 1
        return lista[i % len(lista)]

    sucesos, dichas = [], {}

    def rota(lista, clave, valores):
        """La variante que toca, escogida al decirla (por cuántas se han dicho)."""
        return lambda t: marcar(lista[dichas.get(clave, 0) % len(lista)], valores)

    def suceso(t, prio, ventana, cara, texto, corta=None, capitulo=None, tipo='', valido=None, gira=None):
        sucesos.append({'t': t, 'prio': prio, 'ventana': ventana, 'cara': cara, 'texto': texto, 'corta': corta, 'capitulo': capitulo, 'tipo': tipo, 'valido': valido, 'gira': gira})

    # las reglas, en cuanto empieza la partida
    suceso(p.inicio + 0.4, 8, 6, 'feliz', marcar(tx['intro2'], base), tipo='reglas')
    # los panes nuevos, los grandes otra vez y las cadenas
    nuevos = {}   # la primera fusión que hace cada pan (los cinco primeros también salen soltados: ésos, sólo si la fusión llega antes)
    for f in p.fusiones:
        n = min(10, f['nivel'])
        if n not in nuevos:
            nuevos[n] = f
    for n, f in sorted(nuevos.items()):
        if n < 4 and f['t'] - p.inicio < 6:   # los chicos del arranque se los come la presentación
            continue
        if p.primero.get(n, 1e9) < f['t'] - 0.5:   # ya había salido soltado
            continue
        prio = 7 if n >= 8 else 6 if n >= 6 else 3 if n == 5 else 2
        cap = tx['cap'].get(n)
        corto = tx.get('nuevo_corto', {}).get(n)
        suceso(f['t'] + 0.25, prio, 7 if n >= 6 else 4, 'sorpresa' if n >= 9 else 'feliz', marcar(tx['nuevo'][n], base), marcar(corto, base) if corto else None, cap, 'nuevo')
    # el primer dato de cada pan del dorayaki para arriba, poco después de que sale por primera vez de una fusión (para la Ayotl
    # dorada: qué quiere decir su nombre); los de los cuatro primeros, que salen desde el principio, van en los huecos
    atados = set()
    for n in range(5, 11):
        lista = datos_panes.get(PANES[n - 1], [])
        if n in nuevos and lista:
            atados.add((PANES[n - 1], 0))
            suceso(max(nuevos[n]['t'], p.inicio + 8) + 2.0, 5, 45, 'pensando' if n < 10 else 'guino', lista[0][lang], tipo='dato')
    for f in p.fusiones:
        n = min(10, f['nivel'])
        if n >= 7 and nuevos.get(n) is not f:
            suceso(f['t'] + 0.2, {10: 6, 9: 5, 8: 3}.get(n, 1), 4, 'feliz', rota(tx['otra'][n], f'otra{n}', base), tipo=f'otra{n}', gira=f'otra{n}')
    for c in p.cadenas:
        k = max(x['combo'] for x in c)
        if k < 3:
            continue
        f = next(x for x in c if x['combo'] == k); n = min(10, max(x['nivel'] for x in c))
        valores = {'k': num(k), 'palabra': (tx['palabra'][min(k, 5) - 2],) * 2, 'pan': pan(n)}
        if not ja:
            valores['art'] = (ART['ind'][n - 1] if lang == 'es' else ('an' if NOMBRE['en'][n - 1][0] in 'aeiouAEIOU' else 'a'),) * 2
        suceso(f['t'] + 0.2, {5: 5, 4: 3}.get(k, 2), 4, 'sorpresa' if k >= 4 else 'feliz', rota(tx['cadena'], 'cadena', valores), tipo='cadena', gira='cadena')
    # los sustos: cada vez que la pila llega a la línea (y el alivio, si duró)
    ult = None
    for s in p.S:
        if s['tipo'] == 'peligro':
            ult = s['t']
            suceso(s['t'], 5, 3, 'sorpresa', rota(tx['peligro'], 'peligro', base), tipo='peligro', gira='peligro', valido=lambda t: p.estado(t)['peligro'] or t > p.fin_t - 15)
        elif s['tipo'] == 'calma' and ult is not None and s['t'] - ult >= 1.5:
            suceso(s['t'], 2, 3, 'feliz', rota(tx['calma'], 'calma', base), tipo='calma', gira='calma', valido=lambda t: not p.estado(t)['peligro'])
    # los relevos (el primero es quien empieza)
    for x in p.relevos[1:]:
        if x['t'] < p.fin_t - 2:
            quien = QUIEN[lang][x['titular']]
            suceso(x['t'] + 0.3, 1, 3, 'normal', rota(tx['relevo'], 'relevo', {'quien': (quien, quien)}), tipo='relevo', gira='relevo')
    # la música: cada pieza nueva de la partida (la primera la dice un relleno)
    piezas = [x for x in p.musica if x['sonando'] == 'juego' and x['t'] >= p.inicio - 0.1]
    pieza0 = piezas[0]['pieza'] if piezas else None
    for x in piezas[1:]:
        if x['pieza'] in MUSICA and x['t'] < p.fin_t - 3:
            suceso(x['t'] + 0.5, 4, 12, 'feliz', rota(tx['musica'], 'musica', {'pieza': marcas(MUSICA[x['pieza']][lang])}), tipo='musica', gira='musica')
    # los puntos: cada mil, y cómo va cada tanto
    hitos = [1000, 2000, 3000, 4000, 5000, 6000]
    for x in p.estados:
        while hitos and x['puntos'] >= hitos[0]:
            suceso(x['t'], 3, 6, 'feliz', marcar(tx['hito'], {'p': pts(hitos[0])}), tipo='hito'); hitos.pop(0)

    def estado(t):
        e = p.estado(t); n = max(1, min(10, e['max']))
        v = {'p': pts(e['puntos']), 'pan': pan(n), 's': (str(e['soltadas']),) * 2}
        if lang == 'es':
            v['def'] = (ART['def'][n - 1],) * 2
        return marcar(variante(tx['estado'], 'estado'), v)
    for t0 in range(int(p.inicio) + CADA, int(p.fin_t - 20), CADA):
        suceso(t0, 1, 40, 'normal', estado, tipo='estado', valido=lambda t: not p.estado(t)['peligro'])
    sucesos.sort(key=lambda s: s['t'])

    rellenos = rellenos_de(lang, base, datos_panes, pieza0, atados)
    primero = {'inicio': p.inicio + 1.5, 'peligro': next((s['t'] for s in p.S if s['tipo'] == 'peligro'), 1e9)}
    for n, t in p.primero.items():
        primero[f'pan_{n}'] = max(t, p.inicio + 1.5)

    # --- el tiempo
    escenas, t = [], 0.0
    medidas = {}

    def cuanto(m):
        if m not in medidas:
            medidas[m] = sum(medir(marcas(x)[1]) + comercial.RESPIRO + 0.02 for x in paginas(m, lang))
        return medidas[m]

    def tramo(dur, cara=None, frase=None, capitulo=None):
        nonlocal t
        if frase:
            dur = max(dur, medir(frase[1]) + comercial.RESPIRO + 0.02)
        e = {'video': video, 'arriba': True, 'ancho': ANCHO, 'desde': round(t, 3), 'dur': round(dur, 3)}
        if escenas:
            e['continua'] = True
        if frase:
            e.update(cara=cara, voz=frase[1])
            if frase[0] != frase[1]:
                e['dice'] = frase[0]
        if capitulo:
            e['capitulo'] = capitulo
        escenas.append(e); t += round(dur, 3)

    def decir(cara, marcado, capitulo=None):
        for i, pg in enumerate(paginas(marcado, lang)):
            tramo(0, cara, marcas(pg), capitulo if i == 0 else None)

    tramo(0.3, capitulo=tx['cap']['inicio'])
    decir('feliz', marcar(tx['intro'], base))
    fin_voz = p.fin_t - 0.2
    ESPERA = {'peligro': 7, 'calma': 12, 'relevo': 25, 'otra7': 30, 'otra8': 12, 'cadena': 10, 'estado': 30, 'musica': 5}
    vivas, ev, animo, dichos, caps = [], list(sucesos), -99.0, {}, [0.0]
    while t < fin_voz - 0.3:
        vivas += [s for s in ev if s['t'] <= t + 0.05]; ev = [s for s in ev if s['t'] > t + 0.05]
        vivas = [s for s in vivas if t - s['t'] <= s['ventana'] and (not s['valido'] or s['valido'](t))]
        dicha = False
        for s in sorted(vivas, key=lambda s: (s['prio'], -s['t']), reverse=True):
            m = s['texto'](t) if callable(s['texto']) else s['texto']
            alto = min([x['t'] for x in ev if x['prio'] > s['prio'] or (x['prio'] == s['prio'] >= 6)] + [fin_voz])
            tope = min(alto + 0.6, fin_voz + 0.3)
            if t + cuanto(m) > tope and s['corta']:
                m = s['corta']
            espera = 3 if t > p.fin_t - 15 else ESPERA.get(s['tipo'], 0)   # los últimos segundos, con la pila en la línea, se dice todo
            if s['tipo'] in ESPERA and t - dichos.get(s['tipo'], -99) < espera and s['prio'] < 5:
                vivas.remove(s); dicha = True; break
            if t + cuanto(m) <= tope or s['prio'] >= 5:
                cap = s['capitulo'] if s['capitulo'] and all(abs(t - c) >= 11 for c in caps) else None
                if cap:
                    caps.append(t)
                decir(s['cara'], m, cap); dichos[s['tipo']] = t; vivas.remove(s); dicha = True
                if s['gira']:
                    dichas[s['gira']] = dichas.get(s['gira'], 0) + 1
                break
        if dicha:
            continue
        hueco = min([x['t'] for x in ev if x['prio'] >= 5] + [fin_voz]) - t
        k = None
        if hueco >= 1.8:
            k = next((k for k, r in enumerate(rellenos) if primero.get(r['tras'], 1e9) < t and (not r['antes'] or primero.get(r['antes'], 1e9) > t + cuanto(r['m']))
                      and cuanto(r['m']) + PAUSA <= hueco), None)
        if k is not None:
            r = rellenos.pop(k)
            decir(r['cara'], r['m']); tramo(PAUSA)
            continue
        if hueco >= 1.2 and t - animo >= (4 if t > p.fin_t - 15 else 12) and t > p.inicio + 1 and (fin_voz - t <= hueco + 0.01 or hueco >= 1.8 or any(x['prio'] >= 5 and x['t'] - t <= hueco + 0.01 for x in ev)):
            m = next((x for x in tx['animo'][giro.get('animo', 0) % len(tx['animo']):] + tx['animo'] if cuanto(x) <= hueco), None)
            if m:
                giro['animo'] = tx['animo'].index(m) + 1
                decir('feliz', m); animo = t
                continue
        sig = min([x['t'] for x in ev] + [fin_voz])
        tramo(max(0.1, sig - t)) if sig - t > 0.05 else tramo(0.1)
    if p.fin_t - t > 0.05:
        tramo(p.fin_t - t)
    # el final: la derrota y la cuenta, mientras sale la pantalla del final
    fi = p.fin; n = max(1, min(10, fi['max']))
    decir('sorpresa', marcar(tx['derrota'], base), tx['cap']['fin'])
    v = {'p': pts(fi['puntos']), 'm': (str(round((p.fin_t - p.inicio) / 60)),) * 2, 's': (str(fi['soltadas']),) * 2, 'f': (str(fi['fusiones']),) * 2, 'pan': pan(n)}
    if lang == 'es':
        v['def'] = (ART['def'][n - 1],) * 2
    decir('feliz', marcar(tx['fin'], v))
    premios = len(fi.get('premios') or [])
    if premios:
        clave = 'fin2' if {'corona', 'tortuga'} <= set(fi['premios']) else 'fin2_corto'
        decir('guino', marcar(tx[clave], {'n': (str(premios),) * 2}))
    if p.T - 0.1 - t > 0.3:
        tramo(p.T - 0.1 - t)
    # la tarjeta
    partes = [marcar(x, base) for x in tx['cierre']]
    for i, pg in enumerate(pg for parte in partes for pg in paginas(parte, lang)):
        dice, voz = marcas(pg)
        e = {'final': True, 'cara': 'guino', 'voz': voz}
        if dice != voz:
            e['dice'] = dice
        if i == 0:
            e['capitulo'] = tx['cap']['final']
        else:
            e['continua'] = True
        escenas.append(e)
    return escenas, t, rellenos


def silencios(escenas, medir):
    t, habla, ultimo, peor = 0.0, 0.0, 0.0, 0.0
    for e in escenas:
        if e.get('final'):
            break
        if e.get('voz'):
            d = medir(e['voz']); peor = max(peor, t - ultimo); habla += d; ultimo = t + d
        t += e['dur']
    return habla, t, max(peor, t - ultimo)


def volumen(ruta, rms=0.055):
    """El `volumen` de comercial.py es el RMS al que deja la pista: el juego, bajito (lo dicho para Kazan: que no tape a LeIA)."""
    return rms


def guion_completo(lang, escenas, clave, vol):
    tx = TX[lang]
    return {
        # el japonés en k8x12, la letra japonesa de los juegos pixel (no Misaki): comercial.pixel()
        'fuente': 'pixel-k8x12' if lang == 'ja' else 'pixel', 'voz': VOZ[lang][0], 'idioma': VOZ[lang][1],
        'presentadora': {'nombre': 'LeIA', 'caras': 'avatar'},
        'colores': {'fondo': '#0d0a10', 'acento': ACENTO, 'texto': '#fff1dc', 'tenue': '#ff9cc4', 'sobre_acento': '#0d0a10', 'borde': '#6b2f5b'},
        'marca': {'logo': 'panpam/logo.png', 'logo_ancho': 882, 'lema': tx['marca'][0], 'sitio': 'dailychallenge.click/panpam', 'pie': tx['marca'][1]},
        'acercamiento': False,
        'salida': f'~/Documents/ayotl/tools/comerciales/salida/{clave}.mp4',
        # el sonido del juego (su música y sus efectos), bajito, que baja más cuando habla LeIA
        'musica': {'archivo': f'{CARPETA}/es/sonido.wav', 'desde': 0, 'volumen': vol, 'agacha': 0.55},
        'marcador': f'{CARPETA}/marcador-{lang}.json',
        'escenas': escenas,
    }


# ---------------------------------------------------------------------------------------------------- YouTube
def fuentes_dichas(escenas, datos_panes, lang):
    """Las fuentes de los datos de los panes que salen en el guion (una vez cada url, en orden)."""
    dicho = '\n'.join(marcas(e.get('dice') or e.get('voz') or '')[0] for e in escenas)
    urls = []
    for clave in PANES:
        for d in datos_panes.get(clave, []):
            primera = marcas(paginas(d[lang], lang)[0])[0]
            if primera in dicho:
                for f in d['fuentes']:
                    if f['url'] not in urls:
                        urls.append(f['url'])
    return urls


def entrada(p, lang, clave, publicar, urls):
    fi = p.fin; n = max(1, min(10, fi['max'])); cmb = max((f['combo'] for f in p.fusiones), default=1)
    mins = round((p.fin_t - p.inicio) / 60)
    if lang == 'es':
        titulo = 'PANPAM!: la computadora llega a la Ayotl dorada, el pan más grande (partida completa)'
        desc = (f'Una partida completa de PanPam! en el modo libre, jugada por la computadora de principio a fin: {fi["soltadas"]} panes soltados, {fi["fusiones"]} fusiones, '
                f'un combo máximo de x{cmb} y {miles(fi["puntos"], "es")} puntos en {mins} minutos, hasta llegar a la Ayotl dorada, el pan más grande de la cadena. '
                'LeIA la comenta y, de paso, cuenta de dónde viene cada pan: el dango, el polvorón, el daifuku, la dona, el dorayaki, la concha, el melonpan, el pan de muerto y la rosca de Reyes. '
                'A la izquierda va la cadena de los diez panes; a la derecha, la cuenta de la partida. '
                'El sonido es el del juego: sus efectos y su música, clásicos de dominio público (Bach, Beethoven y Chopin, de partitura) en clavecín, órgano y caja de música.\n\n'
                'PanPam! es un juego de soltar panes: dos iguales se juntan y crecen, del dango a la Ayotl dorada. Momo y Kai cargan el pan, hay un reto del día igual para todos con su '
                'tabla de récords y un vestidor con 38 premios. En español, inglés y japonés, sin cuenta y sin compras.\n\n'
                'LeIA es la presentadora de los juegos de Ayotl.')
        etiquetas = ['PanPam!', 'pan dulce', 'juego de soltar y juntar', 'juego de puzles', 'pixel art', 'partida completa', 'gameplay', 'concha', 'rosca de Reyes', 'juego gratis', 'Daily Challenge']
        cierre = '#PanPam #PanDulce #JuegosDePuzles #PixelArt #IndieGame'
        rotulo = 'Fuentes de los datos de los panes'
    elif lang == 'en':
        titulo = 'PANPAM!: the computer reaches the Golden Ayotl, the biggest bread (full game)'
        desc = (f'A full game of PanPam! in free play, played start to finish by the computer: {fi["soltadas"]} breads dropped, {fi["fusiones"]} merges, '
                f'a best combo of x{cmb} and {miles(fi["puntos"], "en")} points in {mins} minutes, all the way to the Golden Ayotl, the biggest bread in the chain. '
                'LeIA comments on it and tells where each bread comes from: dango, polvorón, daifuku, donut, dorayaki, concha, melon pan, pan de muerto and rosca de Reyes. '
                'The chain of ten breads is on the left; the game stats, on the right. '
                "The sound is the game's own: its effects and its music, public-domain classics (Bach, Beethoven and Chopin, from the scores) on harpsichord, organ and music box.\n\n"
                'PanPam! is a drop-and-merge bread game: two of a kind merge and grow, from dango to the Golden Ayotl. Momo and Kai carry the bread, there is a daily challenge, '
                'the same for everyone, with its leaderboard, and a dressing room with 38 prizes. In Spanish, English and Japanese, no account, no purchases.\n\n'
                "LeIA is the host of Ayotl's games.")
        etiquetas = ['PanPam!', 'merge game', 'drop and merge', 'puzzle game', 'pixel art', 'full game', 'gameplay', 'Mexican sweet bread', 'Japanese sweets', 'indie game']
        cierre = '#PanPam #PuzzleGame #PixelArt #IndieGame'
        rotulo = 'Sources for the bread facts'
    else:
        titulo = 'PANPAM!: コンピューターが最大のパン「金色のアヨトル」に到達（フルプレイ）'
        desc = (f'PanPam!のフリーモードを、コンピューターが最初から最後までプレイ。落としたパン{fi["soltadas"]}個、くっつけた回数{fi["fusiones"]}回、'
                f'最大コンボ x{cmb}、{mins}分で{fi["puntos"]}点。いちばん大きなパン「金色のアヨトル」まで行きました。'
                'LeIAが実況しながら、だんご、ポルボロン、いちごだいふく、ドーナツ、どらやき、コンチャ、メロンパン、パン・デ・ムエルト、ロスカ・デ・レジェスの由来も紹介します。'
                '左は10種類のパン、右はゲームの記録。音はゲームそのもの。効果音と、著作権の切れたクラシック（バッハ、ベートーヴェン、ショパン。楽譜から）を'
                'チェンバロ、オルガン、オルゴールで。\n\n'
                'PanPam!は、パンを落としてくっつけるゲーム。同じパン2つで大きくなり、だんごから金色のアヨトルへ。モモとカイがパンを運び、'
                '世界中で同じ「今日のチャレンジ」とランキング、ごほうび38個のきせかえも。日本語・英語・スペイン語、アカウントも課金もなし。\n\n'
                'LeIAはAyotlのゲームの案内役です。')
        etiquetas = ['PanPam!', 'パンパム', 'パズルゲーム', '落ちものパズル', 'ドット絵', 'フルプレイ', 'メロンパン', 'どら焼き', 'インディーゲーム']
        cierre = '#PanPam #パズルゲーム #ドット絵 #インディーゲーム'
        rotulo = 'パンの話の出典'
    if urls:
        desc += f'\n\n{rotulo}:\n' + '\n'.join(urls)
    v = {'clave': clave, 'app': 'panpam', 'video': f'salida/{clave}.mp4', 'miniatura': f'salida/{clave}.jpg', 'categoria': '20',
         'publicar': f'{publicar}T{HORA[lang]}:00-06:00', 'titulo': titulo, 'descripcion': desc, 'cierre': cierre, 'etiquetas': etiquetas}
    if lang != 'es':
        v['idioma'] = lang
    assert len(titulo) < 100, titulo
    return v


def miniatura(p, lang, clave):
    """1280x720: el vaso con la Ayotl dorada de fondo, de cerca (el pixel art se agranda sin suavizar), el título y LeIA."""
    import miniaturas
    from PIL import Image, ImageFont
    if lang == 'ja':   # el japonés en k8x12, como en el vídeo; sólo en este proceso
        latina = miniaturas.pixel
        miniaturas.pixel = lambda tam, texto: (ImageFont.truetype(comercial.K8X12, max(12, round(tam * 1.5 / 12) * 12))
                                               if any(ord(ch) > 0x2E7F for ch in texto) else latina(tam, texto))
    f10 = next((f for f in p.fusiones if f['nivel'] >= 10), None) or max(p.fusiones, key=lambda f: f['nivel'])
    im = miniaturas.cuadro(os.path.join(AQUI, CARPETA, lang, 'largo.mp4'), f10['t'] + 3.0)
    # un 16:9 con todo el ancho del vaso, abajo, donde ya se asentó la Ayotl: el lienzo es de 360x728 a 2x y el vaso empieza
    # 88 px lógicos más abajo
    w, h = 720, 405
    cx = 360; cy = 1222   # abajo del vaso (el suelo cae en y = 1424): ahí se asientan los panes grandes
    fondo = im.crop((cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2))
    titulo = {'es': 'LA AYOTL\nDORADA', 'en': 'THE GOLDEN\nAYOTL', 'ja': '金色の\nアヨトル'}[lang]
    sub = {'es': f'partida completa · {miles(p.fin["puntos"], "es")} puntos', 'en': f'full game · {miles(p.fin["puntos"], "en")} points', 'ja': f'フルプレイ・{p.fin["puntos"]}点'}[lang]
    miniaturas.juego(clave, fondo, titulo, sub, 'sorpresa', comercial.color(ACENTO), logo='panpam/logo.png')


# ---------------------------------------------------------------------------------------------------- la hoja de contacto
def hoja(lang, clave, escenas, momentos):
    """Ocho cuadros del vídeo armado, cada uno con lo que dice LeIA en ese momento (salida/<clave>.hoja.png)."""
    from PIL import Image, ImageDraw, ImageFont
    import miniaturas
    mp4 = os.path.join(AQUI, 'salida', f'{clave}.mp4')
    t, inicios = 0.5, []
    for e in escenas:
        inicios.append(t); t += e.get('dur', 0) if not e.get('final') else 0
    letra = ImageFont.truetype(comercial.JAPONESA if lang == 'ja' else comercial.AVENIR, 22)
    W_, H_ = 270, 480
    im = Image.new('RGB', (4 * (W_ + 20) + 20, 2 * (H_ + 190) + 20), (13, 10, 16)); d = ImageDraw.Draw(im)
    for i, tv in enumerate(momentos[:8]):
        c = miniaturas.cuadro(mp4, tv).resize((W_, H_), Image.LANCZOS)
        x, y = 20 + (i % 4) * (W_ + 20), 20 + (i // 4) * (H_ + 190)
        im.paste(c, (x, y))
        k = max((j for j, t0 in enumerate(inicios) if t0 <= tv + 1e-6), default=0)
        dicho = next((escenas[j].get('dice') or escenas[j].get('voz') for j in range(k, -1, -1) if escenas[j].get('voz') and tv - inicios[j] < 6), '') or '(sin voz)'
        if tv >= t:   # la tarjeta del final: todo lo que dice ahí
            dicho = ' '.join(e.get('dice') or e['voz'] for e in escenas if e.get('final'))
        texto = f'{int(tv // 60)}:{int(tv % 60):02d}  {dicho}'
        lineas, actual = [], ''
        for ch in (list(texto) if lang == 'ja' else texto.split(' ')):
            prueba = actual + ('' if lang == 'ja' else ' ') + ch if actual else ch
            if d.textlength(prueba, font=letra) > W_ and actual:
                lineas.append(actual); actual = ch
            else:
                actual = prueba
        lineas.append(actual)
        for j, l in enumerate(lineas[:6]):
            d.text((x, y + H_ + 8 + j * 29), l, font=letra, fill=(255, 241, 220))
    ruta = os.path.join(AQUI, 'salida', f'{clave}.hoja.png'); im.save(ruta)
    return ruta


# ---------------------------------------------------------------------------------------------------- main
def grabar(a, lang, dir_):
    print(f'  grabando la partida en {lang} (ayotl-drop/tools/partida-larga.mjs)…', flush=True)
    r = subprocess.run(['caffeinate', '-i', 'node', 'tools/partida-larga.mjs', 'grabar', '--semilla', str(a.semilla), '--idioma', lang, '--titular', a.titular,
                        '--intro', '7', '--final', '14', '--fecha', a.publicar or '2026-12-27', '--salida', dir_], cwd=DROP, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f'la grabación falló:\n{(r.stdout + r.stderr)[-1500:]}')


def comprueba(mp4, esperado):
    """Que el mp4 esté entero (con moov) y dure lo esperado: un montaje cortado no lo tiene (23-nov)."""
    r = subprocess.run([comercial.FF, '-i', mp4], capture_output=True, text=True).stderr
    m = re.search(r'Duration: (\d+):(\d+):([\d.]+)', r)
    if 'moov atom not found' in r or not m:
        sys.exit(f'{mp4}: sin moov o ilegible')
    dur = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
    if abs(dur - esperado) > 1.5:
        sys.exit(f'{mp4}: dura {dur:.1f} s y se esperaban {esperado:.1f}')
    return dur


def main():
    global CARPETA, CLAVE
    ap = argparse.ArgumentParser()
    ap.add_argument('--semilla', type=int, default=10); ap.add_argument('--titular', default='kawaii')
    ap.add_argument('--clave', default=CLAVE); ap.add_argument('--carpeta')
    ap.add_argument('--publicar')
    ap.add_argument('--idiomas', default='es,en,ja')
    ap.add_argument('--seco', action='store_true')
    ap.add_argument('--solo-plan', action='store_true', help='no arma los vídeos (ya están en salida/): sólo escribe las entradas')
    ap.add_argument('--hoja', action='store_true', help='con los vídeos ya armados: la hoja de contacto de cada idioma')
    a = ap.parse_args()
    CLAVE = a.clave; CARPETA = a.carpeta or a.clave
    idiomas = a.idiomas.split(',')
    base = os.path.join(AQUI, CARPETA)
    datos_panes = {k: v for k, v in cargar(os.path.join(AQUI, 'panpam', 'datos-panes.json')).items() if not k.startswith('_')}
    for lang in ['es'] + [l for l in idiomas if l != 'es']:   # la española siempre: de ahí sale el sonido
        dir_ = os.path.join(base, lang)
        hace_falta = ['escaleta.json'] if a.seco or a.solo_plan or a.hoja or lang not in idiomas else ['largo.mp4', 'escaleta.json'] + (['sonido.wav'] if lang == 'es' else [])
        if not all(os.path.exists(os.path.join(dir_, x)) for x in hace_falta):
            grabar(a, lang, dir_)
    esc = cargar(os.path.join(base, 'es', 'escaleta.json'))
    if (esc['semilla'], esc['titular']) != (a.semilla, a.titular):
        sys.exit(f"la grabación de {CARPETA}/ es otra partida (semilla {esc['semilla']}, empieza {esc['titular']}): bórrala o cambia los parámetros")
    p = Partida(esc)
    print(f"semilla {esc['semilla']}: {p.T:.1f} s de vídeo del juego; la partida va de {p.inicio:.1f} a {p.fin_t:.1f} s; {p.fin['puntos']} puntos, pan {p.fin['max']}, "
          f"{p.fin['soltadas']} panes, {p.fin['fusiones']} fusiones, {len(p.fin.get('premios') or [])} premios")
    entradas_ruta = os.path.join(AQUI, 'panpam-larga-entradas.json')
    with tempfile.TemporaryDirectory() as tmp:
        os.chmod(tmp, 0o700)
        cab = os.path.join(tmp, 'h.txt')
        with open(cab, 'w') as h:
            h.write(f'X-Goog-Api-Key: {comercial.clave()}\n')
        os.chmod(cab, 0o600)
        for lang in idiomas:
            esc_l = cargar(os.path.join(base, lang, 'escaleta.json'))
            if [(s['f'], s['tipo']) for s in esc_l['sucesos']] != [(s['f'], s['tipo']) for s in esc['sucesos']] or esc_l['cuadros'] != esc['cuadros'] \
                    or [r['titular'] for r in esc_l['relevos']] != [r['titular'] for r in esc['relevos']]:
                sys.exit(f'la grabación en {lang} no es la misma partida que la española')
            json.dump(marcador(p, lang), open(os.path.join(base, f'marcador-{lang}.json'), 'w', encoding='utf-8'), ensure_ascii=False)
            voz, idioma = VOZ[lang]

            def medir(texto, voz=voz, idioma=idioma):
                for intento in range(4):
                    try:
                        return len(comercial.narrar(texto, voz, idioma, cab)) / comercial.SR
                    except SystemExit as e:
                        if intento == 3 or not any(x in str(e) for x in ('503', 'UNAVAILABLE', '429', '500')):
                            raise
                        time.sleep(15 * (intento + 1))
            clave = f'{CLAVE}{SUF[lang]}'
            escenas, usa, sobran = guion(p, lang, medir, datos_panes)
            g = guion_completo(lang, escenas, clave, volumen(os.path.join(base, 'es', 'sonido.wav')))
            ruta = os.path.join(AQUI, f'{clave}.json')
            json.dump(g, open(ruta, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            habla, dura, peor = silencios(escenas, medir)
            total = 0.5 + sum(e['dur'] for e in escenas if not e.get('final')) + sum(medir(e['voz']) + comercial.RESPIRO + 1.2 for e in escenas if e.get('final'))
            dichos_panes = sum(1 for r in sobran if r['clase'] == 'pan')
            print(f'  {lang}: {len(escenas)} escenas, ~{total:.0f} s de vídeo; LeIA habla {habla:.0f} de {dura:.0f} s ({100 * habla / max(1, dura):.0f} %), '
                  f'el silencio más largo {peor:.1f} s; quedan sin decir {len(sobran)} rellenos ({dichos_panes} de panes) -> {os.path.relpath(ruta, AQUI)}', flush=True)
            urls = fuentes_dichas(escenas, datos_panes, lang)
            if a.seco:
                v = entrada(p, lang, clave, a.publicar or 'AAAA-MM-DD', urls)
                print(f"    título ({len(v['titulo'])}): {v['titulo']}")
                if lang == 'es':
                    t = 0.5
                    for e in escenas:
                        if e.get('voz'):
                            print(f"    {int(t // 60)}:{t % 60:05.2f} | {e.get('dice') or e['voz']}")
                        t += e.get('dur', 0)
                continue
            if a.hoja:
                d = guion_completo(lang, escenas, clave, 0)
                primera = lambda n: next(x['t'] for x in p.fusiones if x['nivel'] == n)
                tiempos = [3.0, 0.5 + p.inicio + 2.0, 0.5 + primera(6) + 1.5, 0.5 + primera(9) + 1.5, 0.5 + primera(10) + 3.0,
                           0.5 + p.fin_t - 8, 0.5 + p.fin_t + 6, total - 3]
                print('  hoja:', hoja(lang, clave, escenas, tiempos))
                continue
            if not a.solo_plan:
                if subprocess.run(['pgrep', '-f', 'leia-mejor-del-dia.py'], capture_output=True).returncode == 0:
                    sys.exit('está corriendo leia-mejor-del-dia.py: espera a que acabe')
                r = subprocess.run(['caffeinate', '-i', PY, os.path.join(AQUI, 'comercial.py'), ruta], capture_output=True, text=True)
                print(' ', (r.stdout + r.stderr).strip().replace('\n', '\n  '), flush=True)
                if r.returncode:
                    sys.exit(f'comercial.py falló en {lang}')
                mp4 = os.path.join(AQUI, 'salida', f'{clave}.mp4')
                print(f'  {clave}.mp4: {comprueba(mp4, total):.1f} s, entero')
                miniatura(p, lang, clave)
            elif not os.path.exists(os.path.join(AQUI, 'salida', f'{clave}.mp4')):
                sys.exit(f'falta salida/{clave}.mp4: ármalo antes de --solo-plan')
            if not a.publicar:
                continue
            v = entrada(p, lang, clave, a.publicar, urls)
            plan = cargar(entradas_ruta) if os.path.exists(entradas_ruta) else []
            plan = [x for x in plan if x['clave'] != clave] + [v]
            json.dump(plan, open(entradas_ruta, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            print(f"  entradas: {clave} sale el {v['publicar']} (en panpam-larga-entradas.json, no en youtube.json)")


if __name__ == '__main__':
    main()

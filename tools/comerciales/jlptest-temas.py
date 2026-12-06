#!/usr/bin/env python3
"""Dos series de reels diarios para el IG/FB de jlptest, después del JLPT (4/5-dic-2026).

Adrián se va del 7 al 17-dic y la cuenta regresiva acaba el 6 (día del examen): «agreguemos más videos diarios,
1 o 2 de otras temáticas que funcionen para reel». Lo que da «me gusta» en la cuenta son los reels de nivel
principiante, así que las dos series van de N5-N4, una al día cada una, del 7 al 24-dic:

- «¿Cuál es la diferencia?» (14:00 MX): un par que confunde a los principiantes (に/で, 見る/見える…). Las dos
  opciones, cada una con su frase de ejemplo (con furigana) y su traducción; la voz japonesa lee el ejemplo y
  dice la forma, la narradora explica la diferencia en una frase; resumen «guárdalo para repasar» y la tarjeta
  de jlptest. Sale de lo ya escrito en jlptest: los «no confundir con» de las fichas de gramática
  (jlptest/data/dist/gramatica_fichas.json, `contrastes`) y los pares del banco de vocabulario.
- «Kanji con historia» (20:00 MX, el hueco de la cuenta regresiva): un kanji con origen documentado. Un dibujo
  de colores se vuelve líneas y las líneas se mueven hasta formar el kanji; luego sus lecturas y dos palabras del
  banco con la voz japonesa, y el cierre. Cada origen lleva su fuente (`fuentes`); cuando lo que circula no es el
  origen (人, 休, 男, 東), la narradora lo dice: «se suele contar que…, pero…».

  python3 tools/comerciales/jlptest-temas.py                 # escribe los guiones en temas/<serie>-NN.json
  python3 tools/comerciales/jlptest-temas.py --render [claves]   # y arma los mp4 que falten en temas/mp4/
  python3 tools/comerciales/jlptest-temas.py --hoja <clave> <png>   # hoja de cuadros de un mp4, para revisarlo

El armado lo hace comercial.py (voz Aoede en español y ja-JP-Neural2-B leyendo el kana, sin LeIA, fuente normal,
`recortar` para quitar el silencio de los bordes de cada frase); las escenas propias son `lamina` y las dibuja
dibujar() de este mismo archivo (`laminas` en el guion). Cada guion lleva su `pie` (el texto de la publicación),
su `fecha` y su `hora`. TODO el texto está escrito a mano aquí, nada con la API de Claude (regla de Adrián para
jlptest); el español se escribe desde el japonés. Los dos pilotos del 7-dic (diferencias-01, kanji-01) ya están
armados y no se rehacen: render() sólo arma los mp4 que faltan.
"""
import json, math, os, re, subprocess, sys
from datetime import date, timedelta

AQUI = os.path.dirname(os.path.abspath(__file__))
SAL = os.path.join(AQUI, 'temas')
MP4 = os.path.join(SAL, 'mp4')
PRIMERO = date(2026, 12, 7)       # el primer día de las dos series
JA = {'voz': 'ja-JP-Neural2-B', 'idioma': 'ja-JP'}
GOTICA = os.path.expanduser('~/Documents/jlptest/fuentes/ipaexg.ttf')
MINCHO = os.path.expanduser('~/Documents/jlptest/fuentes/ipaexm.ttf')
AVENIR = '/System/Library/Fonts/Avenir Next.ttc'
PY = os.path.expanduser('~/Documents/code challenge/.venv/bin/python')

# la piel Nocturne de jlptest (src/app/globals.css)
P = {'fondo': '#161826', 'tarjeta': '#232532', 'tarjeta_off': '#1c1e2b', 'tinta': '#e9e9ed', 'tinta2': '#b2b6ca',
     'tinta3': '#9397ab', 'tinta4': '#75798c', 'acento': '#9184d9', 'acento300': '#d2cefd', 'n5': '#b5abfc',
     'rojo': '#e2445c', 'rojo_claro': '#f4a3b0', 'linea': '#3a3c4a'}
COLORES = {'fondo': P['fondo'], 'acento': P['acento'], 'texto': '#ffffff', 'tenue': '#8a8aa0'}
SERIES = {'diferencias': {'hora': '14:00'}, 'kanji': {'hora': '20:00'}}

# ------------------------------------------------------------------------------------------------ contenido
# Los ejemplos van con furigana así: 猫[ねこ]が 部屋[へや]{に} います。 (kanji[lectura]; {…} va resaltado con el color de
# la opción; los espacios sólo dicen dónde se puede partir el renglón y no se dibujan; は<わ> se ve は y la voz dice
# わ, para que la partícula no se lea «ha»). La voz japonesa lee el kana que sale de ahí.
# Cada par: `a` y `b` con forma (la chapa; puede llevar furigana), forma_voz (lo que dice la voz japonesa antes de
# la explicación), regla y nota (en la tarjeta), ej y es (el ejemplo y su traducción), explica (lo que dice la
# narradora después de la forma) y pie (su renglón en el texto de la publicación).
DIFERENCIAS = [
    {
        'clave': 'diferencias-01', 'nivel': 'N5', 'tema': 'Partículas',
        'fuente': 'jlptest, fichas de gramática n5-ni y n5-de («no confundir con»)',
        'gancho': {'linea1': 'Las dos se traducen «en»', 'linea2': 'pero no son lo mismo',
                   'voz': 'Las dos se traducen como «en», pero no son lo mismo.'},
        'a': {'forma': 'に', 'regla': 'Dónde está algo', 'nota': 'con いる y ある',
              'ej': '猫[ねこ]が 部屋[へや]{に} います。', 'es': 'El gato está en el cuarto.',
              'explica': 'marca dónde está algo. Va con iru y aru.'},
        'b': {'forma': 'で', 'regla': 'Dónde pasa una acción', 'nota': 'dormir, comer, estudiar…',
              'ej': '猫[ねこ]が 部屋[へや]{で} 寝[ね]て います。', 'es': 'El gato está durmiendo en el cuarto.',
              'explica': 'marca dónde pasa una acción: dormir, comer, estudiar.'},
        # el resumen, a dos voces: la japonesa dice la partícula
        'resumen': [{'texto': 'Si sólo está ahí:', 'despues': 0.15}, {'texto': 'に。', **JA, 'despues': 0.4},
                    {'texto': 'si hace algo:', 'despues': 0.15}, {'texto': 'で。', **JA, 'despues': 0.5},
                    {'texto': 'Guárdalo para repasar.'}],
        'final': 'Más gramática en jota ele pe test punto org.',
        'pie': ('¿に o で? Las dos se traducen «en», pero no son lo mismo.\n\n'
                'に dice dónde está algo (va con いる y ある):\n猫(ねこ)が部屋(へや)にいます。 El gato está en el cuarto.\n\n'
                'で dice dónde pasa una acción:\n猫(ねこ)が部屋(へや)で寝(ね)ています。 El gato está durmiendo en el cuarto.\n\n'
                'Guárdalo para repasar. Las fichas de に y で, con sus otros usos y más ejemplos, en jlptest.org\n\n'
                '#JLPT #N5 #japonés #日本語 #nihongo #gramática #jlptest'),
    },
    {
        'clave': 'diferencias-02', 'nivel': 'N5·N4', 'tema': 'Vocabulario', 'tag': 'vocabulario',
        'fuente': 'banco de jlptest: 見る (4475, N5) y 見える (4415, N4)',
        'gancho': {'linea1': 'Los dos son «ver»', 'linea2': 'pero no es lo mismo', 'voz': 'Los dos se traducen «ver», pero no es lo mismo.'},
        'a': {'forma': '見る', 'forma_voz': 'みる。', 'regla': 'Mirar a propósito', 'nota': 'tú decides ver: を',
              'ej': '毎晩[まいばん] テレビを {見[み]ます}。', 'es': 'Veo la tele todas las noches.',
              'explica': 'es mirar a propósito: tú decides ver algo.', 'pie': '見る es mirar a propósito, porque tú quieres (va con を):'},
        'b': {'forma': '見える', 'forma_voz': 'みえる。', 'regla': 'Verse, estar a la vista', 'nota': 'llega solo a tus ojos: が',
              'ej': '窓[まど]から 富士山[ふじさん]が {見[み]えます}。', 'es': 'Desde la ventana se ve el monte Fuji.',
              'explica': 'es que algo se ve solo, sin buscarlo. Por eso va con ga.', 'pie': '見える es que algo se ve solo, sin buscarlo (va con が):'},
        'resumen': [{'texto': 'Si tú decides mirar:', 'despues': 0.15}, {'texto': 'みる。', **JA, 'despues': 0.4},
                    {'texto': 'si se ve solo:', 'despues': 0.15}, {'texto': 'みえる。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿見る o 見える? Los dos se traducen «ver», pero no es lo mismo.',
        'pie_cta': 'Lo mismo pasa con 聞く y 聞こえる. Más vocabulario, con ejemplos, en jlptest.org',
    },
    {
        'clave': 'diferencias-03', 'nivel': 'N5', 'tema': 'Partículas',
        'fuente': 'jlptest, ficha n5-ga, contraste con は («だれが来ましたか»)',
        'gancho': {'linea1': 'La pareja más famosa', 'linea2': 'del japonés', 'voz': 'Es la pareja más famosa del japonés. Vamos con lo básico.'},
        'a': {'forma': 'は', 'forma_voz': 'わ。', 'regla': 'El tema: de qué hablas', 'nota': 'lo importante va después',
              'ej': '私[わたし]{は<わ>} 学生[がくせい]です。', 'es': 'Yo soy estudiante.',
              'explica': 'presenta el tema, de qué hablas. Lo importante viene después.', 'pie': 'は presenta el tema, algo ya conocido; lo importante va después:'},
        'b': {'forma': 'が', 'forma_voz': 'が。', 'regla': 'Quién o qué: lo nuevo', 'nota': 'だれ y なに de sujeto: が',
              'ej': 'だれ{が} 来[き]ましたか。', 'es': '¿Quién vino?',
              'explica': 'señala quién o qué: la información nueva. Por eso, con dare, quién, se usa ga.', 'pie': 'が señala quién o qué, la información nueva; por eso だれ y なに de sujeto llevan が:'},
        'resumen': [{'texto': 'El tema:', 'despues': 0.15}, {'texto': 'わ。', **JA, 'despues': 0.4},
                    {'texto': 'lo nuevo:', 'despues': 0.15}, {'texto': 'が。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿は o が? La pareja más famosa del japonés, en lo básico.',
        'pie_cta': 'Las fichas de は y が, con más usos y ejemplos, en jlptest.org',
    },
    {
        'clave': 'diferencias-04', 'nivel': 'N5', 'tema': 'Vocabulario', 'tag': 'vocabulario',
        'fuente': 'banco de jlptest: 暑い (85) y 熱い (86), los dos N5',
        'gancho': {'linea1': 'Las dos se leen あつい', 'linea2': 'pero no son lo mismo', 'voz': 'Las dos se leen igual, pero no significan lo mismo.'},
        'a': {'forma': '暑い', 'forma_voz': '暑い。', 'regla': 'Calor del aire', 'nota': 'el clima, un cuarto',
              'ej': '{暑[あつ]い} 日[ひ]ですね。', 'es': 'Qué día tan caluroso.',
              'explica': 'es el calor del aire: el clima, un cuarto.', 'pie': '暑い es el calor del aire (el clima, un cuarto):'},
        'b': {'forma': '熱い', 'forma_voz': '熱い。', 'regla': 'Caliente al tocarlo', 'nota': 'comida, agua, cosas',
              'ej': 'この お茶[ちゃ]、 {熱[あつ]い}ですよ。', 'es': 'Ojo, este té está caliente.',
              'explica': 'es algo caliente al tocarlo: la comida, el agua.', 'pie': '熱い es algo caliente al tocarlo (comida, agua, cosas):'},
        'resumen': [{'texto': 'Las dos suenan', 'despues': 0.15}, {'texto': 'あつい。', **JA, 'despues': 0.4},
                    {'texto': 'pero el kanji cambia. Guárdalo para repasar.'}],
        'pie_intro': '¿暑い o 熱い? Las dos se leen あつい, pero no son lo mismo.',
        'pie_cta': 'Pasa igual con 寒い y 冷たい. Más vocabulario, con ejemplos, en jlptest.org',
    },
    {
        'clave': 'diferencias-05', 'nivel': 'N5', 'tema': 'Vocabulario', 'tag': 'vocabulario',
        'fuente': 'banco de jlptest: 知る (2278) y 分かる (4924), los dos N5',
        'gancho': {'linea1': 'Saber y entender', 'linea2': 'son dos verbos distintos', 'voz': 'Saber y entender: en japonés son dos verbos distintos.'},
        'a': {'forma': '知る', 'forma_voz': 'しる。', 'regla': 'Saber, conocer', 'nota': 'un dato, una persona',
              'ej': '田中[たなか]さんを {知[し]って}いますか。', 'es': '¿Conoces a Tanaka?',
              'explica': 'es saber o conocer: un dato, una persona.', 'pie': '知る es saber o conocer (un dato, una persona):'},
        'b': {'forma': '分かる', 'forma_voz': 'わかる。', 'regla': 'Entender', 'nota': 'algo que te queda claro: が',
              'ej': 'この 問題[もんだい]が {分[わ]かりません}。', 'es': 'No entiendo este problema.',
              'explica': 'es entender: cuando algo te queda claro.', 'pie': '分かる es entender, cuando algo te queda claro (va con が):'},
        'resumen': [{'texto': 'Saber o conocer:', 'despues': 0.15}, {'texto': 'しる。', **JA, 'despues': 0.4},
                    {'texto': 'entender:', 'despues': 0.15}, {'texto': 'わかる。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿知る o 分かる? Saber y entender son dos verbos distintos.',
        'pie_cta': 'Más vocabulario del N5, con ejemplos, en jlptest.org',
    },
    {
        'clave': 'diferencias-06', 'nivel': 'N5', 'tema': 'Verbos', 'tag': 'gramática',
        'fuente': 'jlptest, ficha がいます / があります («no confundir con»)',
        'gancho': {'linea1': 'Las dos son «hay»', 'linea2': 'pero no son lo mismo', 'voz': 'Las dos se traducen «hay», pero no son lo mismo.'},
        'a': {'forma': 'いる', 'forma_voz': 'いる。', 'regla': 'Seres que se mueven', 'nota': 'personas y animales',
              'ej': '公園[こうえん]に 犬[いぬ]が {います}。', 'es': 'Hay un perro en el parque.',
              'explica': 'es para lo que está vivo y se mueve: personas y animales.', 'pie': 'いる es para lo que está vivo y se mueve (personas y animales):'},
        'b': {'forma': 'ある', 'forma_voz': 'ある。', 'regla': 'Cosas y plantas', 'nota': 'y también eventos',
              'ej': '公園[こうえん]に 木[き]が {あります}。', 'es': 'Hay un árbol en el parque.',
              'explica': 'es para cosas y plantas, y también para eventos.', 'pie': 'ある es para cosas, plantas y eventos:'},
        'resumen': [{'texto': 'Si se mueve solo:', 'despues': 0.15}, {'texto': 'いる。', **JA, 'despues': 0.4},
                    {'texto': 'si no:', 'despues': 0.15}, {'texto': 'ある。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿いる o ある? Las dos se traducen «hay», pero no son lo mismo.',
        'pie_cta': 'La ficha completa, con más ejemplos, en jlptest.org',
    },
    {
        'clave': 'diferencias-07', 'nivel': 'N5', 'tema': 'Vocabulario', 'tag': 'vocabulario',
        'fuente': 'banco de jlptest: 着る (102678) y 履く (3713), los dos N5',
        'gancho': {'linea1': 'Los dos son «ponerse»', 'linea2': 'depende de dónde', 'voz': 'Los dos se traducen «ponerse», pero depende de dónde va la ropa.'},
        'a': {'forma': '着る', 'forma_voz': '着る。', 'regla': 'De la cintura para arriba', 'nota': 'camisa, suéter, abrigo',
              'ej': 'コートを {着[き]ます}。', 'es': 'Me pongo el abrigo.',
              'explica': 'es ponerte ropa de la cintura para arriba.', 'pie': '着る es para la ropa de la cintura para arriba (camisa, suéter, abrigo):'},
        'b': {'forma': '履く', 'forma_voz': 'はく。', 'regla': 'De la cintura para abajo', 'nota': 'pantalón, falda, zapatos',
              'ej': '靴[くつ]を {履[は]きます}。', 'es': 'Me pongo los zapatos.',
              'explica': 'es de la cintura para abajo, y también los zapatos.', 'pie': '履く es para la cintura para abajo, zapatos incluidos:'},
        'resumen': [{'texto': 'Arriba:', 'despues': 0.15}, {'texto': '着る。', **JA, 'despues': 0.4},
                    {'texto': 'abajo:', 'despues': 0.15}, {'texto': 'はく。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿着る o 履く? Los dos se traducen «ponerse», pero depende de dónde va la ropa.',
        'pie_cta': 'Y el sombrero, otro verbo: 帽子をかぶる. Más vocabulario en jlptest.org',
    },
    {
        'clave': 'diferencias-08', 'nivel': 'N5', 'tema': 'Adverbios', 'tag': 'gramática',
        'fuente': 'jlptest, fichas n5-mou y n5-mada (opuestos; まだ＋ていません)',
        'gancho': {'linea1': '«Ya» y «todavía»', 'linea2': 'se confunden mucho', 'voz': 'Ya y todavía: dos palabras cortas que se confunden mucho.'},
        'a': {'forma': 'もう', 'forma_voz': 'もう。', 'regla': 'Ya', 'nota': 'algo que ya pasó',
              'ej': '{もう} 宿題[しゅくだい]を しました。', 'es': 'Ya hice la tarea.',
              'explica': 'es ya: algo que ya pasó.', 'pie': 'もう es «ya», algo que ya pasó:'},
        'b': {'forma': 'まだ', 'forma_voz': 'まだ。', 'regla': 'Todavía (no)', 'nota': 'con 〜ていません',
              'ej': '{まだ} 宿題[しゅくだい]を して いません。', 'es': 'Todavía no he hecho la tarea.',
              'explica': 'es todavía; y con negativo, todavía no.', 'pie': 'まだ es «todavía»; con negativo, «todavía no» (con 〜ていません):'},
        'resumen': [{'texto': 'Ya pasó:', 'despues': 0.15}, {'texto': 'もう。', **JA, 'despues': 0.4},
                    {'texto': 'aún no:', 'despues': 0.15}, {'texto': 'まだ。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿もう o まだ? «Ya» y «todavía», dos palabras cortas que se confunden mucho.',
        'pie_cta': 'Truco: a 「もう〜ましたか」 se contesta 「はい、もう〜ました」 o 「いいえ、まだです」. Más en jlptest.org',
    },
    {
        'clave': 'diferencias-09', 'nivel': 'N5', 'tema': 'Verbos', 'tag': 'gramática',
        'fuente': 'jlptest, ficha てあげる / てくれる («cambia quién recibe el favor») y banco',
        'gancho': {'linea1': 'Los dos son «dar»', 'linea2': 'depende de hacia dónde', 'voz': 'Los dos se traducen «dar», pero depende de hacia dónde va el regalo.'},
        'a': {'forma': 'あげる', 'forma_voz': 'あげる。', 'regla': 'Yo le doy a otro', 'nota': 'de mí hacia afuera',
              'ej': '私[わたし]は<わ> 妹[いもうと]に 本[ほん]を {あげました}。', 'es': 'Le di un libro a mi hermana.',
              'explica': 'es dar cuando yo le doy algo a otra persona.', 'pie': 'あげる es dar de mí hacia otra persona:'},
        'b': {'forma': 'くれる', 'forma_voz': 'くれる。', 'regla': 'Otro me da a mí', 'nota': 'de afuera hacia mí',
              'ej': '妹[いもうと]が 私[わたし]に 本[ほん]を {くれました}。', 'es': 'Mi hermana me dio un libro.',
              'explica': 'es dar cuando otra persona me da algo a mí.', 'pie': 'くれる es cuando otra persona me da algo a mí:'},
        'resumen': [{'texto': 'Hacia afuera:', 'despues': 0.15}, {'texto': 'あげる。', **JA, 'despues': 0.4},
                    {'texto': 'hacia mí:', 'despues': 0.15}, {'texto': 'くれる。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿あげる o くれる? Los dos se traducen «dar», pero depende de hacia dónde va el regalo.',
        'pie_cta': 'Lo mismo con los favores: てあげる y てくれる. Más en jlptest.org',
    },
    {
        'clave': 'diferencias-10', 'nivel': 'N5·N4', 'tema': 'Vocabulario', 'tag': 'vocabulario',
        'fuente': 'banco de jlptest: 聞く (1075, N5) y 聞こえる (1083, N4)',
        'gancho': {'linea1': 'Los dos son «oír»', 'linea2': 'pero no es lo mismo', 'voz': 'Los dos se traducen «oír», pero no es lo mismo.'},
        'a': {'forma': '聞く', 'forma_voz': 'きく。', 'regla': 'Escuchar a propósito', 'nota': 'tú decides oír: を',
              'ej': '毎朝[まいあさ] 音楽[おんがく]を {聞[き]きます}。', 'es': 'Escucho música cada mañana.',
              'explica': 'es escuchar a propósito: tú decides oír algo.', 'pie': '聞く es escuchar a propósito (va con を):'},
        'b': {'forma': '聞こえる', 'forma_voz': 'きこえる。', 'regla': 'Oírse, llegar al oído', 'nota': 'sin buscarlo: が',
              'ej': '外[そと]から 鳥[とり]の 声[こえ]が {聞[き]こえます}。', 'es': 'Desde afuera se oye cantar a los pájaros.',
              'explica': 'es que un sonido te llega solo, sin buscarlo.', 'pie': '聞こえる es que un sonido te llega solo (va con が):'},
        'resumen': [{'texto': 'Si tú decides escuchar:', 'despues': 0.15}, {'texto': 'きく。', **JA, 'despues': 0.4},
                    {'texto': 'si te llega solo:', 'despues': 0.15}, {'texto': 'きこえる。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿聞く o 聞こえる? Los dos se traducen «oír», pero no es lo mismo.',
        'pie_cta': 'Ojo: 聞く también es «preguntar». Más vocabulario en jlptest.org',
    },
    {
        'clave': 'diferencias-11', 'nivel': 'N5', 'tema': 'Verbos', 'tag': 'gramática',
        'fuente': 'banco de jlptest: 開く (37, あく) y 開ける (47), los dos N5; ficha 他動詞・自動詞',
        'gancho': {'linea1': 'Los dos son «abrir»', 'linea2': 'pero no son lo mismo', 'voz': 'Los dos se traducen «abrir», pero no son lo mismo.'},
        'a': {'forma': '開[あ]く', 'forma_voz': 'あく。', 'regla': 'Se abre', 'nota': 'sin decir quién: が',
              'ej': 'ドア{が} {開[あ]きました}。', 'es': 'La puerta se abrió.',
              'explica': 'dice que algo se abre, sin decir quién.', 'pie': '開く (あく) dice que algo se abre, sin decir quién (va con が):'},
        'b': {'forma': '開[あ]ける', 'forma_voz': 'あける。', 'regla': 'Alguien lo abre', 'nota': 'hay quien abre: を',
              'ej': 'ドア{を} {開[あ]けました}。', 'es': 'Abrí la puerta.',
              'explica': 'dice que alguien lo abre.', 'pie': '開ける dice que alguien lo abre (va con を):'},
        'resumen': [{'texto': 'Se abre:', 'despues': 0.15}, {'texto': 'あく。', **JA, 'despues': 0.4},
                    {'texto': 'lo abres:', 'despues': 0.15}, {'texto': 'あける。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿開く o 開ける? Los dos se traducen «abrir», pero no son lo mismo.',
        'pie_cta': 'Igual con 閉まる y 閉める (cerrar). Más en jlptest.org',
    },
    {
        'clave': 'diferencias-12', 'nivel': 'N5·N4', 'tema': 'Gramática',
        'fuente': 'jlptest, ficha 後で, contraste con てから («てから subraya el orden»)',
        'gancho': {'linea1': 'Las dos son «después de»', 'linea2': 'pero no son iguales', 'voz': 'Las dos se traducen «después de», pero no son iguales.'},
        'a': {'forma': '〜てから', 'forma_voz': 'てから。', 'regla': 'El orden importa', 'nota': 'con la forma て',
              'ej': '手[て]を 洗[あら]っ{てから} 食[た]べます。', 'es': 'Me lavo las manos y luego como.',
              'explica': 'subraya el orden: primero una cosa, y luego la otra.', 'pie': '〜てから subraya el orden: primero una cosa y luego la otra (con la forma て):'},
        'b': {'forma': '〜たあとで', 'forma_voz': 'あとで。', 'regla': 'Después de…', 'nota': 'con la forma た',
              'ej': '映画[えいが]を 見[み]た{あとで} 寝[ね]ました。', 'es': 'Después de ver la película, me dormí.',
              'explica': 'sólo dice que algo pasó después.', 'pie': '〜たあとで sólo dice que algo pasó después (con la forma た):'},
        'resumen': [{'texto': 'Primero esto, luego aquello:', 'despues': 0.15}, {'texto': 'てから。', **JA, 'despues': 0.4},
                    {'texto': 'simplemente después:', 'despues': 0.15}, {'texto': 'あとで。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿〜てから o 〜たあとで? Las dos se traducen «después de», pero no son iguales.',
        'pie_cta': 'Las fichas de las dos, con más ejemplos, en jlptest.org',
    },
    {
        'clave': 'diferencias-13', 'nivel': 'N5', 'tema': 'Gramática',
        'fuente': 'jlptest, fichas n5-kara y n5-node («から más directa; ので más suave y cortés»)',
        'gancho': {'linea1': 'Las dos son «porque»', 'linea2': 'pero no suenan igual', 'voz': 'Las dos se traducen «porque», pero no suenan igual.'},
        'a': {'forma': 'から', 'forma_voz': 'から。', 'regla': 'Porque, directo', 'nota': 'más personal',
              'ej': '暑[あつ]い{から}、 窓[まど]を 開[あ]けて。', 'es': 'Hace calor, abre la ventana.',
              'explica': 'da la razón de forma directa, más personal.', 'pie': 'から da la razón de forma directa, más personal:'},
        'b': {'forma': 'ので', 'forma_voz': 'ので。', 'regla': 'Porque, con suavidad', 'nota': 'más cortés',
              'ej': '頭[あたま]が 痛[いた]い{ので}、 早[はや]く 帰[かえ]ります。', 'es': 'Como me duele la cabeza, me voy temprano.',
              'explica': 'da la razón con suavidad: es más cortés.', 'pie': 'ので da la razón con suavidad; es más cortés:'},
        'resumen': [{'texto': 'Directo:', 'despues': 0.15}, {'texto': 'から。', **JA, 'despues': 0.4},
                    {'texto': 'suave y cortés:', 'despues': 0.15}, {'texto': 'ので。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿から o ので? Las dos se traducen «porque», pero no suenan igual.',
        'pie_cta': 'Con sustantivo: 雨だから, pero 雨なので. Más en jlptest.org',
    },
    {
        'clave': 'diferencias-14', 'nivel': 'N5·N4', 'tema': 'Gramática',
        'fuente': 'jlptest, ficha までに, contraste con まで («五時まで待つ / 五時までに帰る»)',
        'gancho': {'linea1': 'Sólo cambia una sílaba', 'linea2': 'pero cambia todo', 'voz': 'Sólo cambia una sílaba, pero cambia todo.'},
        'a': {'forma': 'まで', 'forma_voz': 'まで。', 'regla': 'Hasta', 'nota': 'la acción dura hasta ahí',
              'ej': '五時[ごじ]{まで} 待[ま]ちます。', 'es': 'Espero hasta las cinco.',
              'explica': 'es hasta: la acción sigue todo ese tiempo.', 'pie': 'まで es «hasta»: la acción sigue todo ese tiempo:'},
        'b': {'forma': 'までに', 'forma_voz': 'までに。', 'regla': 'Antes de', 'nota': 'una vez, como límite',
              'ej': '五時[ごじ]{までに} 帰[かえ]ります。', 'es': 'Vuelvo antes de las cinco.',
              'explica': 'es antes de: pasa una vez, como fecha límite.', 'pie': 'までに es «antes de»: pasa una vez, como fecha límite:'},
        'resumen': [{'texto': 'Sigue hasta ahí:', 'despues': 0.15}, {'texto': 'まで。', **JA, 'despues': 0.4},
                    {'texto': 'antes de esa hora:', 'despues': 0.15}, {'texto': 'までに。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿まで o までに? Sólo cambia una sílaba, pero cambia todo.',
        'pie_cta': 'Las fichas de las dos, con más ejemplos, en jlptest.org',
    },
    {
        'clave': 'diferencias-15', 'nivel': 'N5', 'tema': 'Vocabulario', 'tag': 'vocabulario',
        'fuente': 'banco de jlptest: 寒い (1817) y 冷たい (3123), los dos N5',
        'gancho': {'linea1': 'Las dos son «frío»', 'linea2': 'pero no son lo mismo', 'voz': 'Las dos se traducen «frío», pero no son lo mismo.'},
        'a': {'forma': '寒い', 'forma_voz': 'さむい。', 'regla': 'Frío del aire', 'nota': 'el clima, un cuarto',
              'ej': '今朝[けさ]は<わ> {寒[さむ]い}ですね。', 'es': 'Qué frío hace esta mañana.',
              'explica': 'es el frío del aire: el clima, un cuarto.', 'pie': '寒い es el frío del aire (el clima, un cuarto):'},
        'b': {'forma': '冷たい', 'forma_voz': 'つめたい。', 'regla': 'Frío al tocarlo', 'nota': 'agua, bebidas, manos',
              'ej': '{冷[つめ]たい} 水[みず]を ください。', 'es': 'Agua fría, por favor.',
              'explica': 'es algo frío al tocarlo: el agua, una bebida.', 'pie': '冷たい es algo frío al tocarlo (agua, bebidas, manos):'},
        'resumen': [{'texto': 'El aire:', 'despues': 0.15}, {'texto': 'さむい。', **JA, 'despues': 0.4},
                    {'texto': 'lo que tocas:', 'despues': 0.15}, {'texto': 'つめたい。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿寒い o 冷たい? Las dos se traducen «frío», pero no son lo mismo.',
        'pie_cta': 'Es la misma idea que 暑い y 熱い. Más vocabulario en jlptest.org',
    },
    {
        'clave': 'diferencias-16', 'nivel': 'N5·N4', 'tema': 'Gramática',
        'fuente': 'jlptest, fichas n5-te-aru y n5-te-iru («まどがあいています / まどが開けてある»)',
        'gancho': {'linea1': 'Las dos: «está abierta»', 'linea2': 'pero no cuentan lo mismo', 'voz': 'Las dos se traducen «está abierta», pero no cuentan lo mismo.'},
        'a': {'forma': '〜ている', 'forma_voz': 'ている。', 'regla': 'Cómo está algo', 'nota': 'verbo sin objeto',
              'ej': '窓[まど]が 開[あ]い{て います}。', 'es': 'La ventana está abierta.',
              'explica': 'describe cómo está algo, sin más.', 'pie': '〜ている (con verbo sin objeto) describe cómo está algo:'},
        'b': {'forma': '〜てある', 'forma_voz': 'てある。', 'regla': 'Alguien lo dejó así', 'nota': 'verbo con objeto',
              'ej': '窓[まど]が 開[あ]け{て あります}。', 'es': 'Alguien dejó la ventana abierta.',
              'explica': 'añade que alguien lo dejó así, a propósito.', 'pie': '〜てある (con verbo con objeto) añade que alguien lo dejó así:'},
        'resumen': [{'texto': 'Sólo cómo está:', 'despues': 0.15}, {'texto': 'ている。', **JA, 'despues': 0.4},
                    {'texto': 'alguien lo dejó así:', 'despues': 0.15}, {'texto': 'てある。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿〜ている o 〜てある? Las dos se traducen «está abierta», pero no cuentan lo mismo.',
        'pie_cta': 'Las fichas de las dos, con más ejemplos, en jlptest.org',
    },
    {
        'clave': 'diferencias-17', 'nivel': 'N4', 'tema': 'Gramática',
        'fuente': 'jlptest, ficha ことになる, contraste con ことにする («decido yo / lo deciden otros»)',
        'gancho': {'linea1': 'Las dos son «decidir»', 'linea2': '¿pero quién decide?', 'voz': 'Las dos hablan de una decisión. La pregunta es: ¿quién decide?'},
        'a': {'forma': 'ことにする', 'forma_voz': 'ことにする。', 'regla': 'Lo decido yo', 'nota': 'decisión propia',
              'ej': '日本[にほん]へ<え> 行[い]く{ことに しました}。', 'es': 'Decidí ir a Japón.',
              'explica': 'es cuando lo decides tú.', 'pie': 'ことにする es cuando lo decides tú:'},
        'b': {'forma': 'ことになる', 'forma_voz': 'ことになる。', 'regla': 'Se decidió así', 'nota': 'lo deciden otros',
              'ej': '日本[にほん]へ<え> 行[い]く{ことに なりました}。', 'es': 'Resulta que voy a ir a Japón.',
              'explica': 'es cuando lo deciden otros, o así salieron las cosas.', 'pie': 'ことになる es cuando lo deciden otros, o así salieron las cosas; suena más modesto:'},
        'resumen': [{'texto': 'Lo decido yo:', 'despues': 0.15}, {'texto': 'ことにする。', **JA, 'despues': 0.4},
                    {'texto': 'se decidió así:', 'despues': 0.15}, {'texto': 'ことになる。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿ことにする o ことになる? Las dos hablan de una decisión. La pregunta es quién decide.',
        'pie_cta': 'Las fichas de las dos, con más ejemplos, en jlptest.org',
    },
    {
        'clave': 'diferencias-18', 'nivel': 'N5·N4', 'tema': 'Gramática',
        'fuente': 'jlptest, ficha てほしい, contraste con たい («querer hacerlo uno / que lo haga otro»)',
        'gancho': {'linea1': 'Las dos son «querer»', 'linea2': 'pero ¿quién lo hace?', 'voz': 'Las dos son querer, pero cambia quién lo hace.'},
        'a': {'forma': '〜たい', 'forma_voz': 'たい。', 'regla': 'Quiero hacerlo yo', 'nota': 'con la raíz del verbo',
              'ej': '日本語[にほんご]を 勉強[べんきょう]し{たい}です。', 'es': 'Quiero estudiar japonés.',
              'explica': 'es querer hacer algo tú.', 'pie': '〜たい es querer hacer algo uno mismo:'},
        'b': {'forma': '〜てほしい', 'forma_voz': 'てほしい。', 'regla': 'Que lo haga otro', 'nota': 'a quién: に',
              'ej': '母[はは]に 来[き]て{ほしい}です。', 'es': 'Quiero que venga mi mamá.',
              'explica': 'es querer que otra persona lo haga.', 'pie': '〜てほしい es querer que lo haga otra persona (a quién, con に):'},
        'resumen': [{'texto': 'Lo hago yo:', 'despues': 0.15}, {'texto': 'たい。', **JA, 'despues': 0.4},
                    {'texto': 'que lo haga otro:', 'despues': 0.15}, {'texto': 'てほしい。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿〜たい o 〜てほしい? Las dos son «querer», pero cambia quién lo hace.',
        'pie_cta': 'Las fichas de las dos, con más ejemplos, en jlptest.org',
    },
]

# El origen: frases sueltas para que el dibujo se mueva con ellas. `parte` resalta esa parte del dibujo (y saca su
# rótulo) mientras se dice; `simplifica` arranca el cambio del dibujo al kanji.
S = {'simplifica': True}
WIKI_JA = 'ja.wiktionary.org/wiki/'
KANJI = [
    {
        'clave': 'kanji-01', 'kanji': '木', 'nivel': 'N5', 'kun': 'き', 'on': 'モク・ボク', 'significado': 'árbol, madera', 'dibujo': 'arbol',
        'fuentes': ['Shuowen Jiezi (説文解字), entrada 木: «从屮，下象其根» (arriba, el tronco y las ramas; abajo, sus raíces), citado en ja.wiktionary.org/wiki/木 (字源)',
                    'en.wiktionary.org/wiki/木, Glyph origin: «Pictogram (象形) – a tree: branches on top, roots on the bottom»',
                    'ja.wiktionary.org/wiki/林 y /森 (字源): 会意, 「木」×2 y 「木」×3'],
        'origen': [{'texto': 'Este dibujo es un árbol:', 'despues': 0.2}, {'texto': 'arriba, las ramas,', 'despues': 0.15, 'parte': 'ramas'},
                   {'texto': 'y abajo, las raíces.', 'despues': 0.4, 'parte': 'raices'},
                   {'texto': 'Con los siglos se simplificó, y quedó así.', **S}],
        'palabras': [{'id': 1052, 'jp': '木[き]', 'es': 'árbol'}, {'id': 102723, 'jp': '木曜日[もくようび]', 'es': 'jueves'}],
        'palabras_voz': [{'texto': 'Significa árbol, y se lee:', 'despues': 0.25}, {'texto': 'き。', **JA, 'despues': 0.5},
                         {'texto': 'En compuestos se lee moku, como en jueves:', 'despues': 0.25}, {'texto': 'もくようび。', **JA}],
        'remate': {'titulo': 'Y con más árboles…', 'kanji': [['木', 'き', 'árbol'], ['林', 'はやし', 'arboleda'], ['森', 'もり', 'bosque']],
                   'voz': [{'texto': 'Dos árboles:', 'despues': 0.15}, {'texto': 'はやし。', **JA, 'despues': 0.3},
                           {'texto': 'arboleda.', 'despues': 0.35}, {'texto': 'Tres:', 'despues': 0.15},
                           {'texto': 'もり。', **JA, 'despues': 0.3}, {'texto': 'bosque.'}]},
        'pie': ('Kanji con historia: 木 (き, モク), árbol.\n\n'
                'Empezó como el dibujo de un árbol, con las ramas arriba y las raíces abajo. Las dos rayas de abajo del kanji son esas raíces.\n\n'
                '木(き): árbol\n木曜日(もくようび): jueves\n\n'
                'Y con más árboles: 林(はやし), arboleda; 森(もり), bosque.\n\n'
                'Guárdalo para repasar. Los kanji del N5 al N1, con sus lecturas y palabras, en jlptest.org\n\n'
                'Origen: el Shuowen Jiezi (説文解字) y Wikcionario.\n\n'
                '#JLPT #N5 #kanji #japonés #日本語 #nihongo #jlptest'),
    },
    {
        'clave': 'kanji-02', 'kanji': '山', 'nivel': 'N5', 'kun': 'やま', 'on': 'サン', 'significado': 'montaña', 'dibujo': 'montanas',
        'fuentes': [WIKI_JA + '山 (字源): 「象形。山岳の形を象る」'],
        'origen': [{'texto': 'Este dibujo son tres montañas:', 'despues': 0.2}, {'texto': 'la del centro, más alta,', 'despues': 0.15, 'parte': 'centro'},
                   {'texto': 'y una a cada lado.', 'despues': 0.4, 'parte': 'lados'}, {'texto': 'Con los siglos se simplificó, y quedó así.', **S}],
        'palabras': [{'id': 4682, 'jp': '山[やま]', 'es': 'montaña'}, {'id': 3357, 'jp': '登山[とざん]', 'es': 'alpinismo'}],
        'palabras_voz': [{'texto': 'Significa montaña, y se lee:', 'despues': 0.25}, {'texto': 'やま。', **JA, 'despues': 0.5},
                         {'texto': 'En compuestos se lee san, o zan, como en alpinismo:', 'despues': 0.25}, {'texto': 'とざん。', **JA}],
        'historia': 'Es el dibujo de tres montañas, la del centro más alta. Con los siglos, los picos se volvieron rayas.',
        'pie_palabras': '山(やま): montaña\n登山(とざん): alpinismo',
    },
    {
        'clave': 'kanji-03', 'kanji': '人', 'nivel': 'N5', 'kun': 'ひと', 'on': 'ジン・ニン', 'significado': 'persona', 'dibujo': 'persona',
        'fuentes': [WIKI_JA + '人 (字源): 「象形。立っている人の側面を象る」', 'Shuowen Jiezi (説文解字), 人: «象臂脛之形» (el brazo y la pierna)'],
        'origen': [{'texto': 'Se suele decir que son dos personas que se apoyan.', 'despues': 0.25},
                   {'texto': 'Pero el dibujo antiguo es una sola persona,', 'despues': 0.15, 'parte': 'persona'},
                   {'texto': 'de pie, vista de lado.', 'despues': 0.4}, {'texto': 'Con los siglos se simplificó, y quedó así.', **S}],
        'palabras': [{'id': 3930, 'jp': '人[ひと]', 'es': 'persona'}, {'id': 910115, 'jp': '日本人[にほんじん]', 'es': 'japonés, japonesa'}],
        'palabras_voz': [{'texto': 'Significa persona, y se lee:', 'despues': 0.25}, {'texto': 'ひと。', **JA, 'despues': 0.5},
                         {'texto': 'Para decir de dónde es alguien se lee jin, como en japonés:', 'despues': 0.25}, {'texto': 'にほんじん。', **JA}],
        'historia': ('Se suele decir que son dos personas que se apoyan, pero el dibujo antiguo es una sola persona, de pie y vista de lado. '
                     'Lo de las dos personas es una forma de recordarlo, no su origen.'),
        'pie_palabras': '人(ひと): persona\n日本人(にほんじん): japonés, japonesa',
    },
    {
        'clave': 'kanji-04', 'kanji': '日', 'nivel': 'N5', 'kun': 'ひ', 'on': 'ニチ・ジツ', 'significado': 'sol, día', 'dibujo': 'sol',
        'fuentes': [WIKI_JA + '日 (字源): 「象形。太陽を象る」「中央の点は、区別のための筆画である」', 'ja.wikipedia.org/wiki/六書: 日 y 月 como ejemplos de 象形'],
        'origen': [{'texto': 'Este dibujo es el sol.', 'despues': 0.2}, {'texto': 'Y el punto de en medio no es una mancha:', 'despues': 0.15, 'parte': 'punto'},
                   {'texto': 'se puso para no confundirlo con otros signos.', 'despues': 0.4},
                   {'texto': 'Con los siglos, el círculo se hizo rectángulo, y quedó así.', **S}],
        'palabras': [{'id': 3865, 'jp': '日[ひ]', 'es': 'sol, día'}, {'id': 102719, 'jp': '毎日[まいにち]', 'es': 'todos los días'}],
        'palabras_voz': [{'texto': 'Significa sol, o día, y se lee:', 'despues': 0.25}, {'texto': 'ひ。', **JA, 'despues': 0.5},
                         {'texto': 'En compuestos se lee nichi, como en todos los días:', 'despues': 0.25}, {'texto': 'まいにち。', **JA}],
        'historia': ('Es el dibujo del sol. El punto de en medio no es una mancha: se puso para distinguirlo de otros signos. '
                     'Con los siglos, el círculo se hizo rectángulo.'),
        'pie_palabras': '日(ひ): sol, día\n毎日(まいにち): todos los días',
    },
    {
        'clave': 'kanji-05', 'kanji': '月', 'nivel': 'N5', 'kun': 'つき', 'on': 'ゲツ・ガツ', 'significado': 'luna, mes', 'dibujo': 'luna',
        'fuentes': [WIKI_JA + '月 (字源): 「象形。「夕」と同様、三日月を象る」', 'ja.wikipedia.org/wiki/六書: 日 y 月 como ejemplos de 象形'],
        'origen': [{'texto': 'Este dibujo es la luna,', 'despues': 0.2}, {'texto': 'pero no la luna llena:', 'despues': 0.15},
                   {'texto': 'una luna creciente.', 'despues': 0.4, 'parte': 'luna'}, {'texto': 'Con los siglos se simplificó, y quedó así.', **S}],
        'palabras': [{'id': 3064, 'jp': '月[つき]', 'es': 'luna, mes'}, {'id': 102681, 'jp': '月曜日[げつようび]', 'es': 'lunes'}],
        'palabras_voz': [{'texto': 'Significa luna, o mes, y se lee:', 'despues': 0.25}, {'texto': 'つき。', **JA, 'despues': 0.5},
                         {'texto': 'En compuestos se lee getsu, como en lunes:', 'despues': 0.25}, {'texto': 'げつようび。', **JA}],
        'historia': 'Es el dibujo de la luna, pero no llena: una luna creciente. Con los siglos se enderezó y se simplificó.',
        'pie_palabras': '月(つき): luna, mes\n月曜日(げつようび): lunes',
    },
    {
        'clave': 'kanji-06', 'kanji': '目', 'nivel': 'N4', 'kun': 'め', 'on': 'モク・ボク', 'significado': 'ojo', 'dibujo': 'ojo',
        'fuentes': ['en.wiktionary.org/wiki/目, Glyph origin: «Pictogram (象形) – human eye, now rotated 90 degrees»', WIKI_JA + '目 (字源): 「象形。人の目を象る」'],
        'origen': [{'texto': 'Este dibujo es un ojo,', 'despues': 0.2}, {'texto': 'con su pupila en medio.', 'despues': 0.4, 'parte': 'pupila'},
                   {'texto': 'Con los siglos, el ojo se puso de pie,', 'despues': 0.15, **S}, {'texto': 'y quedó así.'}],
        'palabras': [{'id': 4516, 'jp': '目[め]', 'es': 'ojo'}, {'id': 4579, 'jp': '目的[もくてき]', 'es': 'objetivo'}],
        'palabras_voz': [{'texto': 'Significa ojo, y se lee:', 'despues': 0.25}, {'texto': 'め。', **JA, 'despues': 0.5},
                         {'texto': 'En compuestos se lee moku, como en objetivo:', 'despues': 0.25}, {'texto': 'もくてき。', **JA}],
        'historia': 'Es el dibujo de un ojo. En las formas antiguas estaba acostado, como lo vemos; con el tiempo se escribió de pie, girado 90 grados.',
        'pie_palabras': '目(め): ojo\n目的(もくてき): objetivo',
    },
    {
        'clave': 'kanji-07', 'kanji': '川', 'nivel': 'N5', 'kun': 'かわ', 'on': 'セン', 'significado': 'río', 'dibujo': 'rio',
        'fuentes': [WIKI_JA + '川 (字源): 「象形。両岸の間を水が流れる様子を象る」'],
        'origen': [{'texto': 'Este dibujo es un río:', 'despues': 0.2}, {'texto': 'a los lados, las orillas,', 'despues': 0.15, 'parte': 'orillas'},
                   {'texto': 'y en medio, el agua que corre.', 'despues': 0.4, 'parte': 'agua'}, {'texto': 'Con los siglos se enderezó, y quedó así.', **S}],
        'palabras': [{'id': 976, 'jp': '川[かわ]', 'es': 'río'}, {'id': 911379, 'jp': '天[あま]の川[がわ]', 'es': 'Vía Láctea'}],
        'palabras_voz': [{'texto': 'Significa río, y se lee:', 'despues': 0.25}, {'texto': 'かわ。', **JA, 'despues': 0.5},
                         {'texto': 'Y la Vía Láctea es el río del cielo:', 'despues': 0.25}, {'texto': 'あまのがわ。', **JA}],
        'historia': 'Es el dibujo de un río: a los lados, las orillas, y en medio, el agua que corre. Con los siglos las líneas se enderezaron.',
        'pie_palabras': '川(かわ): río\n天の川(あまのがわ): la Vía Láctea, «el río del cielo»',
    },
    {
        'clave': 'kanji-08', 'kanji': '雨', 'nivel': 'N5', 'kun': 'あめ', 'on': 'ウ', 'significado': 'lluvia', 'dibujo': 'lluvia',
        'fuentes': [WIKI_JA + '雨 (字源): 「象形。空から雨の降る形」'],
        'origen': [{'texto': 'Este dibujo es la lluvia:', 'despues': 0.2}, {'texto': 'arriba, el cielo,', 'despues': 0.15, 'parte': 'cielo'},
                   {'texto': 'y abajo, las gotas que caen.', 'despues': 0.4, 'parte': 'gotas'}, {'texto': 'Con los siglos se simplificó, y quedó así.', **S}],
        'palabras': [{'id': 123, 'jp': '雨[あめ]', 'es': 'lluvia'}, {'id': 910336, 'jp': '大雨[おおあめ]', 'es': 'aguacero'}],
        'palabras_voz': [{'texto': 'Significa lluvia, y se lee:', 'despues': 0.25}, {'texto': 'あめ。', **JA, 'despues': 0.5},
                         {'texto': 'Y con grande delante, aguacero:', 'despues': 0.25}, {'texto': 'おおあめ。', **JA}],
        'historia': 'Es el dibujo de la lluvia: arriba, el cielo, y abajo, las gotas que caen. Los cuatro puntos del kanji son esas gotas.',
        'pie_palabras': '雨(あめ): lluvia\n大雨(おおあめ): aguacero',
    },
    {
        'clave': 'kanji-09', 'kanji': '口', 'nivel': 'N4', 'kun': 'くち', 'on': 'コウ・ク', 'significado': 'boca', 'dibujo': 'boca',
        'fuentes': [WIKI_JA + '口 (字源): 「象形。人の口を象る」'],
        'origen': [{'texto': 'Este dibujo es una boca,', 'despues': 0.2}, {'texto': 'con sus dos labios.', 'despues': 0.4, 'parte': 'labios'},
                   {'texto': 'Es de los kanji más sencillos:', 'despues': 0.15}, {'texto': 'con los siglos se hizo cuadrado, y quedó así.', **S}],
        'palabras': [{'id': 1276, 'jp': '口[くち]', 'es': 'boca'}, {'id': 3188, 'jp': '出口[でぐち]', 'es': 'salida'}],
        'palabras_voz': [{'texto': 'Significa boca, y se lee:', 'despues': 0.25}, {'texto': 'くち。', **JA, 'despues': 0.5},
                         {'texto': 'Y en salida suena guchi:', 'despues': 0.25}, {'texto': 'でぐち。', **JA}],
        'historia': 'Es el dibujo de una boca. Con los siglos se hizo cuadrado, y hoy aparece dentro de muchos otros kanji.',
        'pie_palabras': '口(くち): boca\n出口(でぐち): salida',
    },
    {
        'clave': 'kanji-10', 'kanji': '本', 'nivel': 'N5', 'kun': 'もと', 'on': 'ホン', 'significado': 'origen, libro', 'dibujo': 'raiz',
        'fuentes': [WIKI_JA + '本 (字源): 「指事。「木」の根の部分に印を加えたもの」'],
        'origen': [{'texto': 'Este dibujo es un árbol,', 'despues': 0.2}, {'texto': 'con una marca en la raíz.', 'despues': 0.15, 'parte': 'marca'},
                   {'texto': 'Por eso significa origen, la base de algo.', 'despues': 0.4}, {'texto': 'Con los siglos quedó así.', **S}],
        'palabras': [{'id': 4292, 'jp': '本[ほん]', 'es': 'libro'}, {'id': 3564, 'jp': '日本[にほん]', 'es': 'Japón'}],
        'palabras_voz': [{'texto': 'Hoy también significa libro, y se lee:', 'despues': 0.25}, {'texto': 'ほん。', **JA, 'despues': 0.5},
                         {'texto': 'Y Japón se escribe sol más origen:', 'despues': 0.25}, {'texto': 'にほん。', **JA}],
        'historia': 'Es un árbol, 木, con una marca en la raíz: por eso significa origen, la base de algo. Hoy también es «libro».',
        'pie_palabras': '本(ほん): libro\n日本(にほん): Japón, «el origen del sol»',
    },
    {
        'clave': 'kanji-11', 'kanji': '火', 'nivel': 'N4', 'kun': 'ひ', 'on': 'カ', 'significado': 'fuego', 'dibujo': 'fuego',
        'fuentes': [WIKI_JA + '火 (字源): 「象形。火の形を象る」'],
        'origen': [{'texto': 'Este dibujo es fuego:', 'despues': 0.2}, {'texto': 'una llama grande en medio,', 'despues': 0.15, 'parte': 'llama'},
                   {'texto': 'y dos más chicas a los lados.', 'despues': 0.4, 'parte': 'lados'}, {'texto': 'Con los siglos se simplificó, y quedó así.', **S}],
        'palabras': [{'id': 3866, 'jp': '火[ひ]', 'es': 'fuego'}, {'id': 102673, 'jp': '火曜日[かようび]', 'es': 'martes'}],
        'palabras_voz': [{'texto': 'Significa fuego, y se lee:', 'despues': 0.25}, {'texto': 'ひ。', **JA, 'despues': 0.5},
                         {'texto': 'En compuestos se lee ka, como en martes:', 'despues': 0.25}, {'texto': 'かようび。', **JA}],
        'historia': 'Es el dibujo del fuego: una llama grande en medio y dos más chicas a los lados.',
        'pie_palabras': '火(ひ): fuego\n火曜日(かようび): martes',
    },
    {
        'clave': 'kanji-12', 'kanji': '女', 'nivel': 'N5', 'kun': 'おんな', 'on': 'ジョ・ニョ', 'significado': 'mujer', 'dibujo': 'mujer',
        'fuentes': [WIKI_JA + '女 (字源): 「象形。女性がひざまずいて両手を組むさまを象る」'],
        'origen': [{'texto': 'Este dibujo es una mujer,', 'despues': 0.2}, {'texto': 'arrodillada,', 'despues': 0.15, 'parte': 'cuerpo'},
                   {'texto': 'con las manos juntas al frente.', 'despues': 0.4, 'parte': 'manos'}, {'texto': 'Con los siglos se simplificó, y quedó así.', **S}],
        'palabras': [{'id': 687, 'jp': '女[おんな]', 'es': 'mujer'}, {'id': 2256, 'jp': '女性[じょせい]', 'es': 'mujer (formal)'}],
        'palabras_voz': [{'texto': 'Significa mujer, y se lee:', 'despues': 0.25}, {'texto': 'おんな。', **JA, 'despues': 0.5},
                         {'texto': 'En compuestos se lee jo, como en la palabra formal:', 'despues': 0.25}, {'texto': 'じょせい。', **JA}],
        'historia': 'Es el dibujo de una mujer arrodillada, con las manos juntas al frente.',
        'pie_palabras': '女(おんな): mujer\n女性(じょせい): mujer (formal)',
    },
    {
        'clave': 'kanji-13', 'kanji': '子', 'nivel': 'N4', 'kun': 'こ', 'on': 'シ・ス', 'significado': 'niño', 'dibujo': 'bebe',
        'fuentes': [WIKI_JA + '子 (字源): 「象形。頭の大きい嬰児を象る」'],
        'origen': [{'texto': 'Este dibujo es un bebé:', 'despues': 0.2}, {'texto': 'la cabeza, grande,', 'despues': 0.15, 'parte': 'cabeza'},
                   {'texto': 'y los brazos, abiertos.', 'despues': 0.4, 'parte': 'brazos'}, {'texto': 'Con los siglos se simplificó, y quedó así.', **S}],
        'palabras': [{'id': 1642, 'jp': '子供[こども]', 'es': 'niño, niña'}, {'id': 4225, 'jp': '帽子[ぼうし]', 'es': 'sombrero'}],
        'palabras_voz': [{'texto': 'Significa niño, y se lee ko, como en:', 'despues': 0.25}, {'texto': 'こども。', **JA, 'despues': 0.5},
                         {'texto': 'En compuestos se lee shi, como en sombrero:', 'despues': 0.25}, {'texto': 'ぼうし。', **JA}],
        'historia': 'Es el dibujo de un bebé, con la cabeza grande y los brazos abiertos.',
        'pie_palabras': '子供(こども): niño, niña\n帽子(ぼうし): sombrero',
    },
    {
        'clave': 'kanji-14', 'kanji': '田', 'nivel': 'N4', 'kun': 'た', 'on': 'デン', 'significado': 'arrozal', 'dibujo': 'campo',
        'fuentes': [WIKI_JA + '田 (字源): 「象形。あぜ道の交差する畑を象る」'],
        'origen': [{'texto': 'Este dibujo es un campo,', 'despues': 0.2}, {'texto': 'visto desde arriba,', 'despues': 0.15},
                   {'texto': 'con caminitos que se cruzan.', 'despues': 0.4, 'parte': 'caminos'}, {'texto': 'Con los siglos se hizo más recto, y quedó así.', **S}],
        'palabras': [{'id': 2710, 'jp': '田[た]', 'es': 'arrozal'}, {'id': 294, 'jp': '田舎[いなか]', 'es': 'el campo'}],
        'palabras_voz': [{'texto': 'En japonés es el campo de arroz, y se lee:', 'despues': 0.25}, {'texto': 'た。', **JA, 'despues': 0.5},
                         {'texto': 'Y el campo, lejos de la ciudad, se dice:', 'despues': 0.25}, {'texto': 'いなか。', **JA}],
        'historia': 'Es un campo visto desde arriba, con caminitos que se cruzan entre las parcelas. La cruz del kanji son esos caminos.',
        'pie_palabras': '田(た): arrozal\n田舎(いなか): el campo, el pueblo',
    },
    {
        'clave': 'kanji-15', 'kanji': '男', 'nivel': 'N5', 'kun': 'おとこ', 'on': 'ダン・ナン', 'significado': 'hombre', 'dibujo': 'labrar',
        'fuentes': [WIKI_JA + '男 (字源): 「象形。田を鍬で耕すさまを象る」; descarta el análisis 会意形声 («根拠のない憶測»)',
                    WIKI_JA + '力 (字源): 「象形。土を掘る農具を象る」; descarta que sea un brazo'],
        'origen': [{'texto': 'Se suele contar que es arrozal más fuerza.', 'despues': 0.25},
                   {'texto': 'Pero lo de abajo no era fuerza:', 'despues': 0.15, 'parte': 'herramienta'},
                   {'texto': 'era una herramienta para labrar la tierra.', 'despues': 0.4}, {'texto': 'Con los siglos quedó así.', **S}],
        'palabras': [{'id': 599, 'jp': '男[おとこ]', 'es': 'hombre'}, {'id': 2909, 'jp': '男性[だんせい]', 'es': 'hombre (formal)'}],
        'palabras_voz': [{'texto': 'Significa hombre, y se lee:', 'despues': 0.25}, {'texto': 'おとこ。', **JA, 'despues': 0.5},
                         {'texto': 'En compuestos se lee dan, como en la palabra formal:', 'despues': 0.25}, {'texto': 'だんせい。', **JA}],
        'historia': ('Se suele contar que es arrozal (田) más fuerza (力). Pero lo de abajo no era fuerza: era una herramienta para labrar. '
                     'El dibujo antiguo es un campo que se trabaja con ella.'),
        'pie_palabras': '男(おとこ): hombre\n男性(だんせい): hombre (formal)',
    },
    {
        'clave': 'kanji-16', 'kanji': '休', 'nivel': 'N5', 'kun': 'やす(む)', 'on': 'キュウ', 'significado': 'descansar', 'dibujo': 'sombra',
        'fuentes': [WIKI_JA + '休 (字源): 「人を覆う樹木を象る」; la lectura de «una persona que descansa a la sombra de un árbol», antes la más común, '
                    'hoy se da por equivocada: en el bronce no se usa como «descansar» y en el Shijing casi siempre es «proteger» (かばう)'],
        'origen': [{'texto': 'Se suele contar que es alguien descansando junto a un árbol.', 'despues': 0.25},
                   {'texto': 'Pero en los textos más antiguos significaba proteger:', 'despues': 0.15},
                   {'texto': 'un árbol que cubre a una persona.', 'despues': 0.4, 'parte': 'arbol'}, {'texto': 'Hoy significa descansar, y se escribe así.', **S}],
        'palabras': [{'id': 4663, 'jp': '休[やす]み', 'es': 'descanso'}, {'id': 910207, 'jp': '休日[きゅうじつ]', 'es': 'día de descanso'}],
        'palabras_voz': [{'texto': 'Descanso, o vacaciones, se dice:', 'despues': 0.25}, {'texto': 'やすみ。', **JA, 'despues': 0.5},
                         {'texto': 'En compuestos se lee kyuu, como en día de descanso:', 'despues': 0.25}, {'texto': 'きゅうじつ。', **JA}],
        'historia': ('Se suele contar que es alguien descansando junto a un árbol. Pero en los textos más antiguos significaba «proteger»: '
                     'un árbol que cubre a una persona. Hoy significa descansar.'),
        'pie_palabras': '休み(やすみ): descanso, vacaciones\n休日(きゅうじつ): día de descanso',
    },
    {
        'clave': 'kanji-17', 'kanji': '車', 'nivel': 'N5', 'kun': 'くるま', 'on': 'シャ', 'significado': 'coche, rueda', 'dibujo': 'carro',
        'fuentes': ['en.wiktionary.org/wiki/車, Glyph origin: «originally a carriage seen from above»; «large wheels on both sides»', WIKI_JA + '車 (字源): 「象形。車を象る」'],
        'origen': [{'texto': 'Este dibujo es un carro, visto desde arriba:', 'despues': 0.2}, {'texto': 'una rueda a cada lado,', 'despues': 0.15, 'parte': 'ruedas'},
                   {'texto': 'y la caja en medio.', 'despues': 0.4, 'parte': 'caja'}, {'texto': 'Con los siglos se simplificó, y quedó así.', **S}],
        'palabras': [{'id': 1326, 'jp': '車[くるま]', 'es': 'coche'}, {'id': 3236, 'jp': '電車[でんしゃ]', 'es': 'tren'}],
        'palabras_voz': [{'texto': 'Hoy significa coche, y se lee:', 'despues': 0.25}, {'texto': 'くるま。', **JA, 'despues': 0.5},
                         {'texto': 'En compuestos se lee sha, como en tren:', 'despues': 0.25}, {'texto': 'でんしゃ。', **JA}],
        'historia': 'Es un carro visto desde arriba: una rueda a cada lado y la caja en medio.',
        'pie_palabras': '車(くるま): coche\n電車(でんしゃ): tren',
    },
    {
        'clave': 'kanji-18', 'kanji': '東', 'nivel': 'N5', 'kun': 'ひがし', 'on': 'トウ', 'significado': 'este', 'dibujo': 'saco',
        'fuentes': [WIKI_JA + '東 (字源): 「象形。両端を縛った袋の形を象る」, luego «仮借して「ひがし」»',
                    'en.wiktionary.org/wiki/東, Glyph origin: el Shuowen lo lee como el sol tras un árbol; «most likely a folk etymology»'],
        'origen': [{'texto': 'Se suele contar que es el sol saliendo detrás de un árbol.', 'despues': 0.25},
                   {'texto': 'Pero el dibujo antiguo es un saco,', 'despues': 0.15, 'parte': 'saco'},
                   {'texto': 'atado por los dos lados.', 'despues': 0.4, 'parte': 'nudos'},
                   {'texto': 'Se usó para decir este porque sonaba parecido, y quedó así.', **S}],
        'palabras': [{'id': 3879, 'jp': '東[ひがし]', 'es': 'este'}, {'id': 3305, 'jp': '東洋[とうよう]', 'es': 'Oriente'}],
        'palabras_voz': [{'texto': 'Significa este, el punto cardinal, y se lee:', 'despues': 0.25}, {'texto': 'ひがし。', **JA, 'despues': 0.5},
                         {'texto': 'En compuestos se lee tou, como en Oriente:', 'despues': 0.25}, {'texto': 'とうよう。', **JA}],
        'historia': ('Se suele contar que es el sol saliendo detrás de un árbol. Pero el dibujo antiguo es un saco atado por los dos lados; '
                     'se usó para decir «este» porque sonaba parecido.'),
        'pie_palabras': '東(ひがし): este\n東洋(とうよう): Oriente',
    },
]

KANJI_RE = r'([\u3400-\u9fff々〆ヶ]+)'   # la base de un furigana: sólo kanji (の de 木の下 no entra)


def kana(s):
    """El kana para la voz: 猫[ねこ]が 部屋[へや]{に} います。 → ねこがへやにいます。 (は<わ> → わ)"""
    s = re.sub(r'.<([^>]*)>', r'\1', s)
    s = re.sub(KANJI_RE + r'\[([^\]]+)\]', r'\2', s)
    return re.sub(r'[\s{}]', '', s)


def con_lectura(s):
    """Para el pie: 猫[ねこ]が 部屋[へや]{に} います。 → 猫(ねこ)が部屋(へや)にいます。"""
    s = re.sub(r'<[^>]*>', '', s)
    s = re.sub(KANJI_RE + r'\[([^\]]+)\]', r'\1(\2)', s)
    return re.sub(r'[\s{}]', '', s)


def sin_marcas(s):
    return re.sub(r'[\s{}]', '', re.sub(r'<[^>]*>', '', re.sub(r'\[[^\]]*\]', '', s)))


def etiquetas(nivel):
    return ' '.join('#' + n for n in nivel.split('·'))


def pie_diferencia(d):
    a, b = d['a'], d['b']
    return (f"{d['pie_intro']}\n\n{a['pie']}\n{con_lectura(a['ej'])} {a['es']}\n\n{b['pie']}\n{con_lectura(b['ej'])} {b['es']}\n\n"
            f"Guárdalo para repasar. {d['pie_cta']}\n\n#JLPT {etiquetas(d['nivel'])} #japonés #日本語 #nihongo #{d.get('tag', 'gramática')} #jlptest")


def pie_kanji(k):
    return (f"Kanji con historia: {k['kanji']} ({k['kun'].replace('(', '').replace(')', '')}, {k['on'].split('・')[0]}), {k['significado']}.\n\n"
            f"{k['historia']}\n\n{k['pie_palabras']}\n\n"
            f"Guárdalo para repasar. Los kanji del N5 al N1, con sus lecturas y palabras, en jlptest.org\n\n"
            f"Origen: Wikcionario.\n\n#JLPT {etiquetas(k['nivel'])} #kanji #japonés #日本語 #nihongo #jlptest")


def marca(lema, pie):
    return {'nombre': 'jlptest', 'punto': '#d7263d', 'lema': lema, 'sitio': 'jlptest.org', 'pie': pie}


def guion_diferencia(d):
    a, b = d['a'], d['b']
    def voces(o):
        return [{'texto': o.get('voz') or kana(o['ej']), **JA, 'despues': 0.3},
                {'texto': o.get('forma_voz') or (sin_marcas(o['forma']) + '。'), **JA, 'despues': 0.1}, {'texto': o['explica']}]
    escenas = [{'lamina': 'dif-gancho', 'voz': d['gancho']['voz']},
               {'lamina': 'dif', 'activo': 'a', 'voces': voces(a)},
               {'lamina': 'dif', 'activo': 'b', 'voces': voces(b)},
               {'lamina': 'dif', 'activo': 'ambos', 'voces': d['resumen']},
               {'final': True, 'voz': d.get('final', 'Más gramática en jota ele pe test punto org.')}]
    return {'serie': 'diferencias', 'par': {k: d[k] for k in ('nivel', 'tema', 'gancho', 'a', 'b')},
            'marca': marca('Prepara el JLPT', 'Gramática del N5 al N1, gratis'), 'escenas': escenas,
            'pie': d.get('pie') or pie_diferencia(d)}


def guion_kanji(k):
    escenas = [{'lamina': 'kanji-origen', 'voces': k['origen']}, {'lamina': 'kanji-palabras', 'voces': k['palabras_voz']}]
    if k.get('remate'):
        escenas.append({'lamina': 'kanji-remate', 'voces': k['remate']['voz']})
    escenas.append({'final': True, 'voz': 'Guárdalo para repasar. Hay más en jota ele pe test punto org.'})
    datos = {c: k.get(c) for c in ('kanji', 'nivel', 'kun', 'on', 'significado', 'dibujo', 'palabras', 'remate')}
    datos['pregunta'] = '¿Qué kanji salió de este dibujo?'
    return {'serie': 'kanji', 'kanji': datos, 'marca': marca('Guárdalo para repasar', 'Kanji del N5 al N1, gratis'), 'escenas': escenas,
            'pie': k.get('pie') or pie_kanji(k)}


def guiones():
    os.makedirs(MP4, exist_ok=True)
    indice = []
    for serie, lista, hacer in (('diferencias', DIFERENCIAS, guion_diferencia), ('kanji', KANJI, guion_kanji)):
        for n, item in enumerate(lista):
            g = hacer(item)
            fecha = PRIMERO + timedelta(days=n)
            g.update({'salida': os.path.join(MP4, item['clave'] + '.mp4'), 'voz': 'es-US-Chirp3-HD-Aoede', 'idioma': 'es-US',
                      'bpm': 88, 'colores': COLORES, 'laminas': os.path.abspath(__file__), 'recortar': True, 'fecha': fecha.isoformat(),
                      'hora': SERIES[serie]['hora'], 'nivel': item['nivel']})
            if item.get('fuentes'):
                g['fuentes'] = item['fuentes']
            if item.get('fuente'):
                g['fuente_contenido'] = item['fuente']
            json.dump(g, open(os.path.join(SAL, item['clave'] + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            indice.append({'archivo': item['clave'] + '.mp4', 'orden': n + 1, 'item_id': item['clave'], 'nivel': item['nivel'],
                           'tipo': serie, 'fecha': fecha.isoformat(), 'hora': SERIES[serie]['hora'], 'pie': g['pie']})
    json.dump(indice, open(os.path.join(SAL, 'indice.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # uno por serie, con las mismas fichas que la cuenta regresiva (archivo, orden, item_id, nivel, tipo, fecha, pie): lo que
    # iría a jlptest/public/social/<serie>/indice.json
    for serie in SERIES:
        fichas = [{k: x[k] for k in ('archivo', 'orden', 'item_id', 'nivel', 'tipo', 'fecha', 'pie')} for x in indice if x['tipo'] == serie]
        json.dump(fichas, open(os.path.join(SAL, f'indice-{serie}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'{len(indice)} guiones en {SAL}')


def render(solo=None, rehacer=False):
    for f in sorted(os.listdir(SAL)):
        if not f.endswith('.json') or f == 'indice.json' or (solo and f[:-5] not in solo):
            continue
        mp4 = os.path.join(MP4, f[:-5] + '.mp4')
        if os.path.exists(mp4) and not rehacer:   # los ya armados (los pilotos) no se rehacen, salvo con --rehacer y su clave
            continue
        subprocess.run([PY, os.path.join(AQUI, 'comercial.py'), os.path.join(SAL, f)], check=True)


def hoja(clave, png, paso=1.0, ancho=270):
    """Una hoja de cuadros del mp4 (uno cada `paso` s) para revisar que todo quepa y se lea."""
    from PIL import Image, ImageDraw, ImageFont
    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe(); mp4 = os.path.join(MP4, clave + '.mp4')
    dur = float(re.search(r'Duration: (\d+):(\d+):([\d.]+)', subprocess.run([ff, '-i', mp4], capture_output=True, text=True).stderr).group(3))
    alto = round(ancho * 1920 / 1080); cuadros = []
    t = 0.4
    while t < dur:
        crudo = subprocess.run([ff, '-loglevel', 'error', '-ss', f'{t:.2f}', '-i', mp4, '-frames:v', '1', '-vf', f'scale={ancho}:{alto}',
                                '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        if len(crudo) >= ancho * alto * 3:
            cuadros.append((t, Image.frombytes('RGB', (ancho, alto), crudo[:ancho * alto * 3])))
        t += paso
    cols = 8; filas = (len(cuadros) + cols - 1) // cols
    im = Image.new('RGB', (cols * (ancho + 8), filas * (alto + 34)), (40, 40, 40)); d = ImageDraw.Draw(im)
    fn = ImageFont.truetype(AVENIR, 22, index=0)
    for i, (t, c) in enumerate(cuadros):
        x, y = (i % cols) * (ancho + 8), (i // cols) * (alto + 34)
        im.paste(c, (x, y + 30)); d.text((x + 4, y + 3), f'{t:.1f} s', font=fn, fill=(255, 255, 255))
    im.save(png); print(png, f'{dur:.1f} s, {len(cuadros)} cuadros')


# ------------------------------------------------------------------------------------------------ dibujo
# (Lo llama comercial.py con el Python de ttcode: dibujar(e, g, f, dur, voz_dur, W, H) para cada cuadro.)
_F = {}


def _fuente(ruta, tam, idx=0):
    from PIL import ImageFont
    k = (ruta, tam, idx)
    if k not in _F:
        _F[k] = ImageFont.truetype(ruta, tam, index=idx)
    return _F[k]


def av(peso, tam):
    return _fuente(AVENIR, round(tam), {'heavy': 8, 'bold': 0, 'demi': 2, 'medium': 5, 'regular': 7}[peso])


def rgb(h, a=None):
    h = h.lstrip('#'); c = tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    return c if a is None else c + (round(255 * a),)


def mezcla(c1, c2, k):
    c1, c2 = rgb(c1) if isinstance(c1, str) else c1, rgb(c2) if isinstance(c2, str) else c2
    return tuple(round(c1[i] + (c2[i] - c1[i]) * k) for i in range(3))


def suave(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def cjk(ch):
    return ord(ch) > 0x2E7F


def tramos(s):
    """El texto en tramos latinos y japoneses, para dibujar cada uno con su fuente (Avenir no trae kana)."""
    out = []
    for ch in s:
        j = cjk(ch)
        if out and out[-1][1] == j:
            out[-1][0] += ch
        else:
            out.append([ch, j])
    return out


def mixto(d, xy, s, peso, tam, fill, ancho='l'):
    """Texto mezclado (latino y japonés) sobre la línea base y; `ancho` l/m/r: dónde va x."""
    fl, fj = av(peso, tam), _fuente(GOTICA, round(tam * 0.92))
    partes = [(t, fj if j else fl) for t, j in tramos(s)]
    w = sum(d.textlength(t, font=f) for t, f in partes)
    x = xy[0] - {'l': 0, 'm': w / 2, 'r': w}[ancho]
    for t, f in partes:
        d.text((x, xy[1]), t, font=f, fill=fill, anchor='ls'); x += d.textlength(t, font=f)
    return w


def ancho_mixto(d, s, peso, tam):
    fl, fj = av(peso, tam), _fuente(GOTICA, round(tam * 0.92))
    return sum(d.textlength(t, font=fj if j else fl) for t, j in tramos(s))


def partir(d, s, f, ancho):
    """Por palabras, en renglones parejos (dos como mucho)."""
    if d.textlength(s, font=f) <= ancho:
        return [s]
    p = s.split(' ')
    k = min(range(1, len(p)), key=lambda k: max(d.textlength(' '.join(p[:k]), font=f), d.textlength(' '.join(p[k:]), font=f)))
    return [' '.join(p[:k]), ' '.join(p[k:])]


def fichas_ruby(s):
    """猫[ねこ]が 部屋[へや]{に} います。 → [(base, ruby|None, resaltado, corte_antes)]"""
    s = re.sub(r'<[^>]*>', '', s)
    out = []; resalta = False; corte = False; i = 0
    while i < len(s):
        ch = s[i]
        if ch == '{':
            resalta = True; i += 1; continue
        if ch == '}':
            resalta = False; i += 1; continue
        if ch == ' ':
            corte = True; i += 1; continue
        m = re.match(KANJI_RE + r'\[([^\]]+)\]', s[i:])
        if m:
            out.append((m.group(1), m.group(2), resalta, corte)); i += m.end()
        else:
            out.append((ch, None, resalta, corte)); i += 1
        corte = False
    return out


def ancho_ficha(d, b, r, fb, fr, tam):
    """Lo que ocupa una ficha: su kanji o, si el furigana es más ancho, el furigana menos lo que puede asomar sobre los
    vecinos (medio carácter de furigana a cada lado), para que いもうと sobre 妹 no abra huecos en la frase."""
    wb = d.textlength(b, font=fb)
    return max(wb, d.textlength(r, font=fr) - tam * 0.42) if r else wb


def ancho_ruby(d, s, tam, fuente=GOTICA):
    fb, fr = _fuente(fuente, tam), _fuente(GOTICA, round(tam * 0.42))
    return sum(ancho_ficha(d, b, r, fb, fr, tam) for b, r, _, _ in fichas_ruby(s))


def frase_ruby(d, cx, y, s, tam, color, color_res, ancho_max=900, fuente=GOTICA, color_ruby=None):
    """Una frase japonesa con furigana, centrada en cx, con la línea base del renglón en y. Si no cabe, parte por
    los espacios del texto en dos renglones. Devuelve la y del último renglón."""
    fb, fr = _fuente(fuente, tam), _fuente(GOTICA, round(tam * 0.42))
    fichas = fichas_ruby(s)
    def ancho(f_):
        return sum(ancho_ficha(d, b, r, fb, fr, tam) for b, r, _, _ in f_)
    renglones = [fichas]
    if ancho(fichas) > ancho_max:
        cortes = [i for i, x in enumerate(fichas) if x[3]]
        if cortes:
            k = min(cortes, key=lambda k: max(ancho(fichas[:k]), ancho(fichas[k:])))
            renglones = [fichas[:k], fichas[k:]]
    for n, ren in enumerate(renglones):
        yy = y + n * round(tam * 1.75)
        x = cx - ancho(ren) / 2
        for b, r, res, _ in ren:
            wb = d.textlength(b, font=fb); w = ancho_ficha(d, b, r, fb, fr, tam)
            col = color_res if res else color
            d.text((x + (w - wb) / 2, yy), b, font=fb, fill=col, anchor='ls')
            if r:
                d.text((x + w / 2, yy - tam * 0.93), r, font=fr, fill=color_ruby or (mezcla(col, P['fondo'], 0.15) if not res else col), anchor='ms')
            if res:
                d.rounded_rectangle([x + 2, yy + tam * 0.16, x + w - 2, yy + tam * 0.16 + 8], 4, fill=col)
            x += w
    return y + (len(renglones) - 1) * round(tam * 1.75)


def cabecera(d, W, titulo, nivel, color=None, icono=False):
    """La línea de arriba: el nombre de la serie y la chapa del nivel (debajo de la barra de Instagram)."""
    y = 236
    wt = ancho_mixto(d, titulo, 'bold', 50)
    wn = d.textlength(nivel, font=av('bold', 38)) + 40
    extra = 70 if icono else 0
    x0 = (W - (wt + 28 + wn + extra)) / 2
    if icono:   # el marcador de «guardar» de Instagram
        bx, by = x0 + 6, y - 48
        d.polygon([(bx, by), (bx + 40, by), (bx + 40, by + 54), (bx + 20, by + 38), (bx, by + 54)], fill=rgb(color or P['acento300']))
        x0 += extra
    mixto(d, (x0, y), titulo, 'bold', 50, rgb(color or P['tinta']))
    cx = x0 + wt + 28
    d.rounded_rectangle([cx, y - 44, cx + wn, y + 10], 27, outline=rgb(P['acento']), width=3)
    d.text((cx + wn / 2, y - 17), nivel, font=av('bold', 38), fill=rgb(P['n5']), anchor='mm')


# -------------------------------------------------------- «¿Cuál es la diferencia?»
COL_A, COL_B = P['n5'], P['rojo_claro']       # las dos opciones: el morado claro de jlptest y el rojo de marca aclarado
FONDO_A, FONDO_B = P['acento'], P['rojo']


def chapa(d, x, y, alto, forma, fondo, tam_max, ancho_max, ancho_min=None, centro=None):
    """La chapa de una forma: un cuadro (o una píldora, si la forma es larga) del color de la opción, con la forma en
    oscuro (y su furigana, si la lleva). Devuelve su ancho. `centro`: x del centro, en vez de x a la izquierda."""
    ruby = '[' in forma
    tam = tam_max
    while tam > 30 and ancho_ruby(d, forma, tam) > ancho_max - alto * 0.3:
        tam -= 4
    if ruby:
        tam = min(tam, round(alto * 0.52))
    w = max(ancho_min or alto, ancho_ruby(d, forma, tam) + alto * 0.36)
    if centro is not None:
        x = centro - w / 2
    d.rounded_rectangle([x, y, x + w, y + alto], round(min(alto, w) * 0.22), fill=rgb(fondo))
    base = y + alto / 2 + tam * (0.5 if ruby else 0.36)
    frase_ruby(d, x + w / 2, base, forma, tam, rgb(P['fondo']), rgb(P['fondo']), ancho_max=9999, color_ruby=mezcla(P['fondo'], fondo, 0.25))
    return w


def lam_dif_gancho(e, g, W, H):
    from PIL import Image, ImageDraw
    p = g['par']; im = Image.new('RGB', (W, H), rgb(P['fondo'])); d = ImageDraw.Draw(im)
    cabecera(d, W, p.get('tema', 'Japonés'), p['nivel'])
    d.text((W / 2, 470), '¿Cuál es la', font=av('heavy', 92), fill=rgb(P['tinta']), anchor='ms')
    d.text((W / 2, 580), 'diferencia?', font=av('heavy', 92), fill=rgb(P['tinta']), anchor='ms')
    fa, fb = sin_marcas(p['a']['forma']), sin_marcas(p['b']['forma'])
    if max(len(fa), len(fb)) <= 2:   # dos cuadros lado a lado
        lado = 330; y = 680
        chapa(d, 120, y, lado, p['a']['forma'], FONDO_A, 238, lado); chapa(d, W - 120 - lado, y, lado, p['b']['forma'], FONDO_B, 238, lado)
        d.text((W / 2, y + lado / 2), 'o', font=av('demi', 80), fill=rgb(P['tinta3']), anchor='mm')
        y1, y2 = 1190, 1270
    else:   # formas largas: una píldora encima de otra
        alto = 200
        chapa(d, 0, 650, alto, p['a']['forma'], FONDO_A, 150, W - 160, ancho_min=560, centro=W / 2)
        d.text((W / 2, 650 + alto + 60), 'o', font=av('demi', 72), fill=rgb(P['tinta3']), anchor='mm')
        chapa(d, 0, 650 + alto + 120, alto, p['b']['forma'], FONDO_B, 150, W - 160, ancho_min=560, centro=W / 2)
        y1, y2 = 1290, 1370
    mixto(d, (W / 2, y1), p['gancho']['linea1'], 'demi', 58, rgb(P['tinta2']), 'm')
    mixto(d, (W / 2, y2), p['gancho']['linea2'], 'demi', 58, rgb(P['acento300']), 'm')
    return im


def tarjeta_dif(d, W, y0, op, fondo, color, modo):
    """Una opción: la chapa con la forma, la regla y su nota, la frase con furigana y su traducción.
    modo: 'activa' (con borde), 'llena' (sin borde), 'oculta' (sólo la chapa y la tarjeta apagada)."""
    x0, x1, alto = 60, W - 60, 560
    d.rounded_rectangle([x0, y0, x1, y0 + alto], 36, fill=rgb(P['tarjeta'] if modo != 'oculta' else P['tarjeta_off']),
                        outline=rgb(fondo) if modo == 'activa' else None, width=5)
    wch = chapa(d, x0 + 40, y0 + 40, 140, op['forma'], fondo if modo != 'oculta' else P['linea'], 100, 420)
    if modo == 'oculta':
        d.text(((x0 + x1) / 2 + 80, y0 + alto / 2 + 40), '?', font=av('heavy', 120), fill=rgb(P['linea']), anchor='mm')
        return
    tx = x0 + 40 + wch + 32; aw = x1 - 36 - tx
    # la regla: en un renglón si cabe (bajando la letra hasta 44), si no en dos; la nota, debajo
    tam = 56
    while tam > 44 and ancho_mixto(d, op['regla'], 'bold', tam) > aw:
        tam -= 2
    if ancho_mixto(d, op['regla'], 'bold', tam) > aw:
        tam = 46; renglones = partir(d, op['regla'], av('bold', tam), aw)
    else:
        renglones = [op['regla']]
    y = y0 + (100 if len(renglones) == 1 else 88)
    for r in renglones:
        mixto(d, (tx, y), r, 'bold', tam, rgb(color)); y += round(tam * 1.12)
    mixto(d, (tx, y + 6 - (0 if len(renglones) == 1 else 4)), op['nota'], 'medium', 40, rgb(P['tinta3']))
    abajo = y + 6
    # la frase: en un renglón, bajando la letra si hace falta; si ni así, en dos
    t = 74
    while t > 60 and ancho_ruby(d, op['ej'], t) > W - 200:
        t -= 2
    dos = ancho_ruby(d, op['ej'], t) > W - 200
    if dos:
        t = 60
    yb = frase_ruby(d, W / 2, max(y0 + 330, abajo + 50 + round(t * 1.4)) - (20 if dos else 0), op['ej'], t, rgb(P['tinta']), rgb(color), ancho_max=W - 200)
    f = av('medium', 46); y = yb + 88
    for linea in partir(d, op['es'], f, W - 220):
        d.text((W / 2, y), linea, font=f, fill=rgb(P['tinta2']), anchor='ms'); y += 56


def lam_dif(e, g, W, H):
    from PIL import Image, ImageDraw
    p = g['par']; act = e['activo']
    im = Image.new('RGB', (W, H), rgb(P['fondo'])); d = ImageDraw.Draw(im)
    if act == 'ambos':
        cabecera(d, W, 'Guárdalo para repasar', p['nivel'], color=P['acento300'], icono=True)
    else:
        cabecera(d, W, '¿Cuál es la diferencia?', p['nivel'])
    modo_a = 'activa' if act == 'a' else 'llena'
    modo_b = 'activa' if act == 'b' else ('oculta' if act == 'a' else 'llena')
    if act == 'ambos':
        modo_a = modo_b = 'llena'
    tarjeta_dif(d, W, 300, p['a'], FONDO_A, COL_A, modo_a)
    tarjeta_dif(d, W, 890, p['b'], FONDO_B, COL_B, modo_b)
    return im


# -------------------------------------------------------- «Kanji con historia»
# Los dibujos van en coordenadas de 0 a 1 dentro de su caja. Cada uno trae:
# - `ilus`: el dibujo de colores, por orden: círculos, elipses, polígonos (`liso` los redondea), líneas y rectángulos,
#   cada uno con su `p` (parte) si se resalta cuando la narradora la nombra; {'t': 'esqueleto'} pinta ahí los trazos del
#   pictograma con los colores de `col` (el tronco y las ramas del árbol);
# - `trazos`: el pictograma (`pic`) y el kanji (`kan`), con los mismos trazos en el mismo orden: cada uno se
#   remuestrea a N puntos y los puntos se mueven del uno al otro (`lp`/`lk`: redondear antes; `nace`: sólo aparece al
#   cambiar);
# - `rotulos`: por parte, el texto, dónde va (`pos`) y a qué puntas de trazo apunta (`a`: [(trazo, 0..1)]);
# - `final`: el color de cada parte en el kanji; `w`: el grosor del pictograma y del kanji; `girar`: grados que gira el
#   pictograma antes de convertirse (el ojo de 目 se pone de pie).
N = 40


def circulo(cx, cy, r, a0=-135, ry=None, n=48):
    ry = ry or r
    return [(cx + r * math.cos(math.radians(a0 + 360 * k / n)), cy + ry * math.sin(math.radians(a0 + 360 * k / n))) for k in range(n + 1)]


def arco(cx, cy, rx, ry, a0, a1, n=20):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def rect(x0, y0, x1, y1, desde='tl'):
    """El perímetro de un rectángulo, cerrado, en el sentido de las agujas del reloj, desde una esquina o desde arriba en medio."""
    if desde == 'tc':
        xm = (x0 + x1) / 2
        return [(xm, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0), (xm, y0)]
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]


def arbol_ilus(dx=0.0, k=1.0, cy=0.0):
    """El árbol de colores de 木 (tierra, esqueleto y hojas), desplazable y escalable (para 本 y 休)."""
    T = lambda x, y: (0.5 + (x - 0.5) * k + dx, cy + y * k)
    hojas = [(0.15, 0.10, 0.085, '#4c9a5c'), (0.24, 0.05, 0.07, '#5fae6e'), (0.08, 0.17, 0.06, '#5fae6e'), (0.25, 0.15, 0.06, '#7cc489'),
             (0.85, 0.10, 0.085, '#4c9a5c'), (0.76, 0.05, 0.07, '#5fae6e'), (0.92, 0.17, 0.06, '#5fae6e'), (0.75, 0.15, 0.06, '#7cc489'),
             (0.5, 0.04, 0.09, '#4c9a5c'), (0.42, 0.09, 0.065, '#7cc489'), (0.58, 0.09, 0.065, '#5fae6e')]
    return ([{'t': 'rect', 'c': (*T(0.02, 0.66), *T(0.98, 1.02)), 'r': 0.05 * k, 'col': '#2a2230'},
             {'t': 'linea', 'pts': [T(0.0, 0.66), T(1.0, 0.66)], 'w': 6, 'col': '#6b5a4a'},
             {'t': 'esqueleto', 'col': {'tronco': '#9a7454', 'ramas': '#9a7454', 'raices': '#b98b5e'}, 'w': {'tronco': 46 * k, 'ramas': 30 * k, 'raices': 26 * k},
              'orden': ['raices', 'tronco', 'ramas']}]
            + [{'t': 'circ', 'c': (*T(x, y), r * k), 'col': c, 'p': 'ramas'} for x, y, r, c in hojas])


def arbol_pic(dx=0.0, k=1.0, cy=0.0):
    T = lambda pts: [(0.5 + (x - 0.5) * k + dx, cy + y * k) for x, y in pts]
    return [T([(0.5, 0.07), (0.5, 0.36), (0.5, 0.66), (0.5, 0.96)]), T([(0.5, 0.44), (0.39, 0.32), (0.27, 0.21), (0.15, 0.11)]),
            T([(0.5, 0.44), (0.61, 0.32), (0.73, 0.21), (0.85, 0.11)]), T([(0.5, 0.68), (0.41, 0.77), (0.30, 0.87), (0.18, 0.96)]),
            T([(0.5, 0.68), (0.59, 0.77), (0.70, 0.87), (0.82, 0.96)])]


PIEL, CAMISA, PANTALON = '#e0b48a', '#9184d9', '#4a5a7a'

DIBUJOS = {
    'arbol': {
        'ilus': arbol_ilus(),
        'trazos': [{'p': 'tronco', 'pic': arbol_pic()[0], 'kan': [(0.5, 0.05), (0.5, 0.97)]},
                   {'p': 'ramas', 'pic': arbol_pic()[1], 'kan': [(0.5, 0.31), (0.10, 0.31)]},
                   {'p': 'ramas', 'pic': arbol_pic()[2], 'kan': [(0.5, 0.31), (0.90, 0.31)]},
                   {'p': 'raices', 'pic': arbol_pic()[3], 'kan': [(0.485, 0.34), (0.40, 0.48), (0.27, 0.64), (0.08, 0.81)], 'lk': True},
                   {'p': 'raices', 'pic': arbol_pic()[4], 'kan': [(0.515, 0.34), (0.61, 0.48), (0.74, 0.64), (0.93, 0.80)], 'lk': True}],
        'final': {'tronco': '#e9e9ed', 'ramas': '#8fd19a', 'raices': '#e0a96d'},
        'rotulos': {'ramas': {'t': 'ramas', 'pos': (0.5, -0.11), 'a': [(1, 1), (2, 1)]}, 'raices': {'t': 'raíces', 'pos': (0.5, 1.15), 'a': [(3, 1), (4, 1)]}},
    },
    'raiz': {   # 本: el árbol con una marca en la raíz
        'ilus': arbol_ilus() + [{'t': 'linea', 'pts': [(0.34, 0.82), (0.66, 0.82)], 'w': 18, 'col': '#e2445c', 'p': 'marca'}],
        'trazos': [{'p': 'tronco', 'pic': arbol_pic()[0], 'kan': [(0.5, 0.04), (0.5, 0.97)]},
                   {'p': 'ramas', 'pic': arbol_pic()[1], 'kan': [(0.5, 0.28), (0.09, 0.28)]},
                   {'p': 'ramas', 'pic': arbol_pic()[2], 'kan': [(0.5, 0.28), (0.91, 0.28)]},
                   {'p': 'raices', 'pic': arbol_pic()[3], 'kan': [(0.485, 0.31), (0.40, 0.44), (0.27, 0.58), (0.08, 0.71)], 'lk': True},
                   {'p': 'raices', 'pic': arbol_pic()[4], 'kan': [(0.515, 0.31), (0.61, 0.44), (0.74, 0.58), (0.93, 0.70)], 'lk': True},
                   {'p': 'marca', 'pic': [(0.36, 0.82), (0.64, 0.82)], 'kan': [(0.28, 0.75), (0.72, 0.75)]}],
        'final': {'tronco': '#e9e9ed', 'ramas': '#e9e9ed', 'raices': '#e9e9ed', 'marca': '#f4a3b0'},
        'rotulos': {'marca': {'t': 'la raíz', 'pos': (0.5, 1.15), 'a': [(5, 0), (5, 1)]}},
    },
    'montanas': {
        'ilus': [{'t': 'rect', 'c': (0.0, 0.86, 1.0, 0.93), 'r': 0.02, 'col': '#3f7a4c'},
                 {'t': 'poli', 'pts': [(0.02, 0.86), (0.19, 0.38), (0.36, 0.86)], 'col': '#56658a', 'p': 'lados'},
                 {'t': 'poli', 'pts': [(0.64, 0.86), (0.81, 0.38), (0.98, 0.86)], 'col': '#56658a', 'p': 'lados'},
                 {'t': 'poli', 'pts': [(0.19, 0.38), (0.145, 0.51), (0.19, 0.48), (0.235, 0.51)], 'col': '#e9ecf5', 'p': 'lados'},
                 {'t': 'poli', 'pts': [(0.81, 0.38), (0.765, 0.51), (0.81, 0.48), (0.855, 0.51)], 'col': '#e9ecf5', 'p': 'lados'},
                 {'t': 'poli', 'pts': [(0.28, 0.86), (0.5, 0.10), (0.72, 0.86)], 'col': '#6d7fa8', 'p': 'centro'},
                 {'t': 'poli', 'pts': [(0.5, 0.10), (0.42, 0.38), (0.465, 0.35), (0.5, 0.40), (0.535, 0.35), (0.58, 0.38)], 'col': '#f2f3f8', 'p': 'centro'}],
        'trazos': [{'p': 'centro', 'pic': [(0.28, 0.86), (0.5, 0.10), (0.72, 0.86)], 'kan': [(0.5, 0.86), (0.5, 0.10), (0.5, 0.86)], 'lp': False},
                   {'p': 'lados', 'pic': [(0.02, 0.86), (0.19, 0.38), (0.36, 0.86)], 'kan': [(0.155, 0.86), (0.155, 0.32), (0.155, 0.86)], 'lp': False},
                   {'p': 'lados', 'pic': [(0.64, 0.86), (0.81, 0.38), (0.98, 0.86)], 'kan': [(0.845, 0.86), (0.845, 0.32), (0.845, 0.86)], 'lp': False},
                   {'p': 'suelo', 'pic': [(0.02, 0.86), (0.98, 0.86)], 'kan': [(0.155, 0.86), (0.845, 0.86)]}],
        'final': {'centro': '#f2f2f6', 'lados': '#b5abfc', 'suelo': '#b5abfc'},
        'rotulos': {'centro': {'t': 'la más alta', 'pos': (0.5, -0.06), 'a': [(0, 0.5)]}},
    },
    'persona': {
        'ilus': [{'t': 'linea', 'pts': [(0.40, 0.52), (0.31, 0.74), (0.24, 0.95)], 'w': 40, 'col': PANTALON, 'p': 'persona'},
                 {'t': 'linea', 'pts': [(0.40, 0.52), (0.49, 0.74), (0.55, 0.95)], 'w': 40, 'col': '#5a6b8e', 'p': 'persona'},
                 {'t': 'linea', 'pts': [(0.42, 0.22), (0.40, 0.52)], 'w': 70, 'col': CAMISA, 'p': 'persona'},
                 {'t': 'linea', 'pts': [(0.43, 0.27), (0.58, 0.42), (0.72, 0.56)], 'w': 30, 'col': '#a59ae6', 'p': 'persona'},
                 {'t': 'circ', 'c': (0.735, 0.575, 0.032), 'col': PIEL, 'p': 'persona'},
                 {'t': 'circ', 'c': (0.43, 0.12, 0.075), 'col': PIEL, 'p': 'persona'},
                 {'t': 'linea', 'pts': [(0.36, 0.09), (0.43, 0.04), (0.50, 0.08)], 'w': 22, 'col': '#2b2b38', 'p': 'persona'}],
        'trazos': [{'p': 'persona', 'pic': [(0.43, 0.06), (0.42, 0.30), (0.38, 0.58), (0.24, 0.95)], 'kan': [(0.50, 0.07), (0.48, 0.36), (0.38, 0.66), (0.09, 0.92)], 'lk': True},
                   {'p': 'brazo', 'pic': [(0.43, 0.27), (0.53, 0.37), (0.63, 0.47), (0.74, 0.58)], 'kan': [(0.48, 0.42), (0.60, 0.62), (0.74, 0.80), (0.92, 0.92)], 'lk': True}],
        'final': {'persona': '#f2f2f6', 'brazo': '#f2f2f6'},
        'rotulos': {'persona': {'t': 'una sola persona', 'pos': (0.5, 1.15), 'a': []}},
    },
    'sol': {
        'ilus': ([{'t': 'linea', 'pts': [(0.5 + 0.36 * math.cos(math.radians(a)), 0.5 + 0.36 * math.sin(math.radians(a))),
                                         (0.5 + 0.47 * math.cos(math.radians(a)), 0.5 + 0.47 * math.sin(math.radians(a)))], 'w': 24, 'col': '#f2c94c', 'p': 'sol'}
                  for a in range(0, 360, 45)]
                 + [{'t': 'circ', 'c': (0.5, 0.5, 0.30), 'col': '#f2b84b', 'p': 'sol'}, {'t': 'circ', 'c': (0.5, 0.5, 0.235), 'col': '#f6cf67', 'p': 'sol'},
                    {'t': 'circ', 'c': (0.5, 0.5, 0.035), 'col': '#7a4d12', 'p': 'punto'}]),
        'trazos': [{'p': 'sol', 'pic': circulo(0.5, 0.5, 0.30, a0=-135), 'kan': rect(0.245, 0.08, 0.755, 0.93), 'lp': False},
                   {'p': 'punto', 'pic': [(0.475, 0.5), (0.525, 0.5)], 'kan': [(0.245, 0.505), (0.755, 0.505)]}],
        'final': {'sol': '#f6cf67', 'punto': '#f4a3b0'},
        'rotulos': {'punto': {'t': 'el punto', 'pos': (0.5, 1.13), 'a': [(1, 0.5)]}},
    },
    'luna': {
        'ilus': ([{'t': 'circ', 'c': (x, y, r), 'col': '#c9cbe0'} for x, y, r in ((0.12, 0.15, 0.012), (0.85, 0.30, 0.015), (0.80, 0.80, 0.012), (0.15, 0.85, 0.01), (0.92, 0.55, 0.01))]
                 + [{'t': 'luna', 'ext': [(0.66, 0.08), (0.36, 0.16), (0.16, 0.50), (0.36, 0.84), (0.66, 0.92)],
                     'int': [(0.66, 0.08), (0.48, 0.28), (0.41, 0.50), (0.48, 0.72), (0.66, 0.92)], 'col': '#f2d16b', 'p': 'luna'}]),
        'trazos': [{'p': 'luna', 'pic': [(0.66, 0.08), (0.36, 0.16), (0.16, 0.50), (0.36, 0.84), (0.66, 0.92)],
                    'kan': [(0.30, 0.08), (0.30, 0.30), (0.30, 0.55), (0.27, 0.77), (0.14, 0.93)], 'lk': True},
                   {'p': 'luna', 'pic': [(0.66, 0.08), (0.48, 0.28), (0.41, 0.50), (0.48, 0.72), (0.66, 0.92)],
                    'kan': [(0.30, 0.08), (0.72, 0.08), (0.72, 0.86), (0.63, 0.94)]},
                   {'p': 'rayas', 'pic': [(0.50, 0.42), (0.52, 0.42)], 'kan': [(0.30, 0.36), (0.72, 0.36)], 'nace': True},
                   {'p': 'rayas', 'pic': [(0.50, 0.58), (0.52, 0.58)], 'kan': [(0.30, 0.62), (0.72, 0.62)], 'nace': True}],
        'final': {'luna': '#f2d16b', 'rayas': '#f2f2f6'},
        'rotulos': {'luna': {'t': 'luna creciente', 'pos': (0.5, 1.13), 'a': []}},
    },
    'ojo': {
        'ilus': [{'t': 'luna', 'ext': [(0.04, 0.5), (0.25, 0.30), (0.5, 0.25), (0.75, 0.30), (0.96, 0.5)],
                  'int': [(0.04, 0.5), (0.25, 0.70), (0.5, 0.75), (0.75, 0.70), (0.96, 0.5)], 'col': '#f2f2f6'},
                 {'t': 'circ', 'c': (0.5, 0.5, 0.15), 'col': '#7a5233', 'p': 'pupila'}, {'t': 'circ', 'c': (0.5, 0.5, 0.075), 'col': '#141414', 'p': 'pupila'},
                 {'t': 'circ', 'c': (0.545, 0.455, 0.028), 'col': '#ffffff'},
                 {'t': 'linea', 'pts': [(0.04, 0.5), (0.25, 0.30), (0.5, 0.25), (0.75, 0.30), (0.96, 0.5)], 'w': 12, 'col': '#2b2b38', 'liso': True}],
        'trazos': [{'p': 'ojo', 'pic': [(0.04, 0.5), (0.25, 0.30), (0.5, 0.25), (0.75, 0.30), (0.96, 0.5), (0.75, 0.70), (0.5, 0.75), (0.25, 0.70), (0.04, 0.5)],
                    'kan': [(0.5, 0.09), (0.78, 0.09), (0.78, 0.91), (0.22, 0.91), (0.22, 0.09), (0.5, 0.09)]},
                   {'p': 'pupila', 'pic': arco(0.5, 0.5, 0.15, 0.15, 180, 360), 'kan': [(0.22, 0.365), (0.78, 0.365)], 'lp': False},
                   {'p': 'pupila', 'pic': arco(0.5, 0.5, 0.15, 0.15, 180, 0), 'kan': [(0.22, 0.635), (0.78, 0.635)], 'lp': False}],
        'final': {'ojo': '#f2f2f6', 'pupila': '#e0a96d'},
        'girar': 90,
        'rotulos': {'pupila': {'t': 'la pupila', 'pos': (0.5, 1.10), 'a': [(2, 0.5)]}},
    },
    'rio': {
        'ilus': [{'t': 'rect', 'c': (0.24, 0.02, 0.76, 0.98), 'r': 0.0, 'col': '#3d79c2', 'p': 'agua'},
                 {'t': 'rect', 'c': (0.0, 0.02, 0.24, 0.98), 'r': 0.04, 'col': '#4c9a5c', 'p': 'orillas'},
                 {'t': 'rect', 'c': (0.76, 0.02, 1.0, 0.98), 'r': 0.04, 'col': '#4c9a5c', 'p': 'orillas'},
                 {'t': 'linea', 'pts': [(0.40, 0.14), (0.36, 0.30), (0.42, 0.46)], 'w': 10, 'col': '#8fc1f0', 'liso': True, 'p': 'agua'},
                 {'t': 'linea', 'pts': [(0.60, 0.48), (0.64, 0.64), (0.58, 0.80)], 'w': 10, 'col': '#8fc1f0', 'liso': True, 'p': 'agua'}],
        'trazos': [{'p': 'orillas', 'pic': [(0.24, 0.04), (0.21, 0.30), (0.25, 0.55), (0.20, 0.80), (0.14, 0.96)],
                    'kan': [(0.24, 0.10), (0.24, 0.40), (0.23, 0.64), (0.19, 0.82), (0.10, 0.94)], 'lk': True},
                   {'p': 'agua', 'pic': [(0.50, 0.12), (0.46, 0.32), (0.54, 0.52), (0.47, 0.72), (0.50, 0.86)],
                    'kan': [(0.51, 0.18), (0.51, 0.35), (0.51, 0.52), (0.51, 0.68), (0.51, 0.80)]},
                   {'p': 'orillas', 'pic': [(0.76, 0.04), (0.79, 0.30), (0.75, 0.55), (0.80, 0.80), (0.78, 0.96)],
                    'kan': [(0.79, 0.06), (0.79, 0.30), (0.79, 0.55), (0.79, 0.78), (0.79, 0.96)]}],
        'final': {'orillas': '#8fd19a', 'agua': '#8fc1f0'},
        'rotulos': {'orillas': {'t': 'orillas', 'pos': (0.5, -0.07), 'a': [(0, 0), (2, 0)]}, 'agua': {'t': 'agua', 'pos': (0.5, 1.13), 'a': [(1, 1)]}},
    },
    'lluvia': {
        'ilus': ([{'t': 'rect', 'c': (0.04, 0.03, 0.96, 0.09), 'r': 0.03, 'col': '#4f6ea8', 'p': 'cielo'}]
                 + [{'t': 'circ', 'c': (x, y, r), 'col': c, 'p': 'cielo'} for x, y, r, c in
                    ((0.26, 0.30, 0.12, '#8b93a8'), (0.42, 0.24, 0.14, '#9aa2b6'), (0.60, 0.25, 0.14, '#8b93a8'), (0.75, 0.31, 0.11, '#9aa2b6'), (0.50, 0.33, 0.12, '#a7aec0'))]
                 + [{'t': 'gota', 'c': (x, y, 0.045), 'col': '#5aa0e6', 'p': 'gotas'} for x, y in ((0.33, 0.52), (0.33, 0.73), (0.67, 0.52), (0.67, 0.73), (0.50, 0.62))]),
        'trazos': [{'p': 'cielo', 'pic': [(0.06, 0.06), (0.94, 0.06)], 'kan': [(0.12, 0.10), (0.88, 0.10)]},
                   {'p': 'nube', 'pic': [(0.15, 0.40), (0.15, 0.26)], 'kan': [(0.15, 0.92), (0.15, 0.27)]},
                   {'p': 'nube', 'pic': [(0.15, 0.26), (0.32, 0.16), (0.50, 0.13), (0.68, 0.16), (0.85, 0.26), (0.85, 0.40)],
                    'kan': [(0.15, 0.27), (0.32, 0.27), (0.50, 0.27), (0.68, 0.27), (0.85, 0.27), (0.85, 0.90)], 'lk': False},
                   {'p': 'gotas', 'pic': [(0.50, 0.06), (0.50, 0.36)], 'kan': [(0.50, 0.10), (0.50, 0.86)]},
                   {'p': 'gotas', 'pic': [(0.33, 0.48), (0.33, 0.56)], 'kan': [(0.28, 0.43), (0.37, 0.50)]},
                   {'p': 'gotas', 'pic': [(0.33, 0.69), (0.33, 0.77)], 'kan': [(0.28, 0.63), (0.37, 0.70)]},
                   {'p': 'gotas', 'pic': [(0.67, 0.48), (0.67, 0.56)], 'kan': [(0.62, 0.43), (0.71, 0.50)]},
                   {'p': 'gotas', 'pic': [(0.67, 0.69), (0.67, 0.77)], 'kan': [(0.62, 0.63), (0.71, 0.70)]}],
        'final': {'cielo': '#8fc1f0', 'nube': '#e9e9ed', 'gotas': '#8fc1f0'},
        'w': (24, 34),
        'rotulos': {'cielo': {'t': 'cielo', 'pos': (0.5, -0.08), 'a': [(0, 0), (0, 1)]}, 'gotas': {'t': 'gotas', 'pos': (0.5, 1.13), 'a': [(5, 1), (7, 1)]}},
    },
    'boca': {
        'ilus': [{'t': 'elip', 'c': (0.5, 0.52, 0.30, 0.10), 'col': '#3a1a24'},
                 {'t': 'poli', 'pts': [(0.14, 0.48), (0.30, 0.34), (0.42, 0.32), (0.5, 0.37), (0.58, 0.32), (0.70, 0.34), (0.86, 0.48), (0.5, 0.46)],
                  'col': '#d9576b', 'p': 'labios', 'liso': True},
                 {'t': 'poli', 'pts': [(0.14, 0.50), (0.5, 0.56), (0.86, 0.50), (0.70, 0.68), (0.5, 0.73), (0.30, 0.68)], 'col': '#e8778a', 'p': 'labios', 'liso': True}],
        'trazos': [{'p': 'labios', 'pic': [(0.14, 0.46), (0.20, 0.62), (0.32, 0.71), (0.5, 0.74)], 'kan': [(0.18, 0.19), (0.18, 0.85)]},
                   {'p': 'labios', 'pic': [(0.14, 0.46), (0.32, 0.36), (0.5, 0.39), (0.68, 0.36), (0.86, 0.46)], 'kan': [(0.18, 0.19), (0.82, 0.19), (0.82, 0.85)]},
                   {'p': 'labios', 'pic': [(0.86, 0.46), (0.80, 0.62), (0.68, 0.71), (0.5, 0.74)], 'kan': [(0.82, 0.83), (0.18, 0.83)]}],
        'final': {'labios': '#f2f2f6'},
        'rotulos': {'labios': {'t': 'labios', 'pos': (0.5, 1.10), 'a': [(2, 1)]}},
    },
    'fuego': {
        'ilus': [{'t': 'linea', 'pts': [(0.20, 0.95), (0.80, 0.86)], 'w': 34, 'col': '#7a5233'}, {'t': 'linea', 'pts': [(0.20, 0.86), (0.80, 0.95)], 'w': 34, 'col': '#8a6040'},
                 {'t': 'poli', 'pts': [(0.22, 0.86), (0.13, 0.62), (0.19, 0.32), (0.28, 0.60), (0.32, 0.86)], 'col': '#f2994a', 'p': 'lados', 'liso': True},
                 {'t': 'poli', 'pts': [(0.68, 0.86), (0.72, 0.60), (0.81, 0.32), (0.87, 0.62), (0.78, 0.86)], 'col': '#f2994a', 'p': 'lados', 'liso': True},
                 {'t': 'poli', 'pts': [(0.5, 0.06), (0.62, 0.36), (0.72, 0.66), (0.64, 0.88), (0.36, 0.88), (0.28, 0.66), (0.38, 0.36)], 'col': '#f07b3f', 'p': 'llama', 'liso': True},
                 {'t': 'poli', 'pts': [(0.5, 0.36), (0.58, 0.58), (0.60, 0.80), (0.40, 0.80), (0.42, 0.58)], 'col': '#f6cf67', 'p': 'llama', 'liso': True}],
        'trazos': [{'p': 'lados', 'pic': [(0.22, 0.84), (0.14, 0.60), (0.19, 0.34)], 'kan': [(0.20, 0.33), (0.24, 0.42), (0.27, 0.51)]},
                   {'p': 'lados', 'pic': [(0.78, 0.84), (0.86, 0.60), (0.81, 0.34)], 'kan': [(0.80, 0.28), (0.74, 0.40), (0.68, 0.50)]},
                   {'p': 'llama', 'pic': [(0.5, 0.06), (0.36, 0.38), (0.28, 0.66), (0.36, 0.88)], 'kan': [(0.50, 0.08), (0.49, 0.44), (0.40, 0.70), (0.11, 0.93)], 'lk': True},
                   {'p': 'llama', 'pic': [(0.5, 0.06), (0.64, 0.38), (0.72, 0.66), (0.64, 0.88)], 'kan': [(0.50, 0.52), (0.62, 0.69), (0.75, 0.83), (0.92, 0.93)], 'lk': True}],
        'final': {'lados': '#f6cf67', 'llama': '#f2994a'},
        'rotulos': {},
    },
    'mujer': {   # 女: arrodillada (de lado, mirando a la izquierda) con las manos juntas
        'ilus': [{'t': 'linea', 'pts': [(0.30, 0.79), (0.66, 0.81)], 'w': 34, 'col': '#a8466a', 'p': 'cuerpo'},
                 {'t': 'linea', 'pts': [(0.57, 0.60), (0.30, 0.72)], 'w': 44, 'col': '#c85a7c', 'p': 'cuerpo'},
                 {'t': 'linea', 'pts': [(0.55, 0.24), (0.57, 0.60)], 'w': 64, 'col': '#c85a7c', 'p': 'cuerpo'},
                 {'t': 'linea', 'pts': [(0.55, 0.30), (0.45, 0.42), (0.34, 0.50)], 'w': 22, 'col': '#e0789a', 'p': 'manos'},
                 {'t': 'linea', 'pts': [(0.30, 0.43), (0.45, 0.50), (0.56, 0.47)], 'w': 22, 'col': '#e0789a', 'p': 'manos'},
                 {'t': 'circ', 'c': (0.33, 0.47, 0.03), 'col': PIEL, 'p': 'manos'},
                 {'t': 'circ', 'c': (0.53, 0.14, 0.072), 'col': PIEL},
                 {'t': 'circ', 'c': (0.60, 0.09, 0.05), 'col': '#2b2b38'},
                 {'t': 'linea', 'pts': [(0.46, 0.11), (0.53, 0.06), (0.60, 0.12)], 'w': 18, 'col': '#2b2b38'}],
        'trazos': [{'p': 'cuerpo', 'pic': [(0.50, 0.07), (0.56, 0.40), (0.30, 0.71), (0.66, 0.81)],
                    'kan': [(0.46, 0.08), (0.22, 0.63), (0.31, 0.59), (0.86, 0.88)], 'lk': False},
                   {'p': 'manos', 'pic': [(0.56, 0.29), (0.45, 0.41), (0.33, 0.50)], 'kan': [(0.72, 0.36), (0.63, 0.60), (0.45, 0.78), (0.10, 0.90)], 'lk': True},
                   {'p': 'manos', 'pic': [(0.30, 0.43), (0.45, 0.50), (0.56, 0.47)], 'kan': [(0.08, 0.33), (0.92, 0.33)]}],
        'final': {'cuerpo': '#f2f2f6', 'manos': '#f4a3b0'},
        'rotulos': {'manos': {'t': 'las manos', 'pos': (0.5, -0.07), 'a': [(1, 1)]}},
    },
    'bebe': {   # 子: la cabeza grande y los brazos abiertos
        'ilus': [{'t': 'poli', 'pts': [(0.40, 0.40), (0.60, 0.40), (0.66, 0.70), (0.56, 0.93), (0.44, 0.93), (0.34, 0.70)], 'col': '#8fc1f0', 'liso': True, 'p': 'cuerpo'},
                 {'t': 'linea', 'pts': [(0.15, 0.48), (0.85, 0.48)], 'w': 30, 'col': '#a9d0f5', 'p': 'brazos'},
                 {'t': 'circ', 'c': (0.13, 0.48, 0.04), 'col': PIEL, 'p': 'brazos'}, {'t': 'circ', 'c': (0.87, 0.48, 0.04), 'col': PIEL, 'p': 'brazos'},
                 {'t': 'circ', 'c': (0.5, 0.22, 0.15), 'col': PIEL, 'p': 'cabeza'},
                 {'t': 'linea', 'pts': [(0.44, 0.09), (0.50, 0.06), (0.55, 0.10)], 'w': 14, 'col': '#2b2b38', 'liso': True, 'p': 'cabeza'},
                 {'t': 'circ', 'c': (0.45, 0.22, 0.014), 'col': '#2b2b38'}, {'t': 'circ', 'c': (0.55, 0.22, 0.014), 'col': '#2b2b38'}],
        'trazos': [{'p': 'cabeza', 'pic': circulo(0.5, 0.22, 0.15, a0=-150), 'kan': [(0.20, 0.10), (0.78, 0.10), (0.52, 0.37)], 'lp': False},
                   {'p': 'cuerpo', 'pic': [(0.5, 0.38), (0.5, 0.66), (0.5, 0.92)], 'kan': [(0.52, 0.37), (0.52, 0.88), (0.48, 0.93), (0.40, 0.95)]},
                   {'p': 'brazos', 'pic': [(0.15, 0.48), (0.85, 0.48)], 'kan': [(0.07, 0.54), (0.93, 0.54)]}],
        'final': {'cabeza': '#f6cf67', 'cuerpo': '#f2f2f6', 'brazos': '#8fc1f0'},
        'rotulos': {'cabeza': {'t': 'la cabeza', 'pos': (0.5, -0.06), 'a': []}, 'brazos': {'t': 'los brazos', 'pos': (0.5, 1.12), 'a': [(2, 0), (2, 1)]}},
    },
    'campo': {   # 田: parcelas vistas desde arriba, con caminos que se cruzan
        'ilus': [{'t': 'rect', 'c': (0.10, 0.10, 0.90, 0.90), 'r': 0.03, 'col': '#8a6a4f'},
                 {'t': 'rect', 'c': (0.15, 0.15, 0.47, 0.47), 'r': 0.02, 'col': '#5fae6e', 'p': 'campo'},
                 {'t': 'rect', 'c': (0.53, 0.15, 0.85, 0.47), 'r': 0.02, 'col': '#4c9a5c', 'p': 'campo'},
                 {'t': 'rect', 'c': (0.15, 0.53, 0.47, 0.85), 'r': 0.02, 'col': '#4c9a5c', 'p': 'campo'},
                 {'t': 'rect', 'c': (0.53, 0.53, 0.85, 0.85), 'r': 0.02, 'col': '#5fae6e', 'p': 'campo'},
                 {'t': 'linea', 'pts': [(0.5, 0.12), (0.5, 0.88)], 'w': 26, 'col': '#a5825f', 'p': 'caminos'},
                 {'t': 'linea', 'pts': [(0.12, 0.5), (0.88, 0.5)], 'w': 26, 'col': '#a5825f', 'p': 'caminos'}],
        'trazos': [{'p': 'campo', 'pic': [(0.12, 0.12), (0.88, 0.13), (0.87, 0.88), (0.13, 0.87), (0.12, 0.12)], 'kan': rect(0.15, 0.12, 0.85, 0.90), 'lp': False},
                   {'p': 'caminos', 'pic': [(0.50, 0.13), (0.49, 0.50), (0.50, 0.87)], 'kan': [(0.50, 0.12), (0.50, 0.90)]},
                   {'p': 'caminos', 'pic': [(0.13, 0.50), (0.50, 0.51), (0.87, 0.50)], 'kan': [(0.15, 0.51), (0.85, 0.51)]}],
        'final': {'campo': '#8fd19a', 'caminos': '#e0a96d'},
        'rotulos': {'caminos': {'t': 'caminos', 'pos': (0.5, 1.12), 'a': [(1, 1)]}},
    },
    'labrar': {   # 男: arriba el campo, abajo la herramienta para labrarlo
        'ilus': [{'t': 'rect', 'c': (0.17, 0.03, 0.83, 0.47), 'r': 0.03, 'col': '#8a6a4f'},
                 {'t': 'rect', 'c': (0.21, 0.07, 0.48, 0.23), 'r': 0.015, 'col': '#5fae6e'}, {'t': 'rect', 'c': (0.52, 0.07, 0.79, 0.23), 'r': 0.015, 'col': '#4c9a5c'},
                 {'t': 'rect', 'c': (0.21, 0.27, 0.48, 0.43), 'r': 0.015, 'col': '#4c9a5c'}, {'t': 'rect', 'c': (0.52, 0.27, 0.79, 0.43), 'r': 0.015, 'col': '#5fae6e'},
                 {'t': 'linea', 'pts': [(0.55, 0.50), (0.46, 0.74), (0.22, 0.95)], 'w': 24, 'col': '#8a6040', 'liso': True, 'p': 'herramienta'},
                 {'t': 'linea', 'pts': [(0.25, 0.66), (0.75, 0.62), (0.74, 0.86), (0.62, 0.94)], 'w': 30, 'col': '#9aa2b6', 'p': 'herramienta'}],
        'trazos': [{'p': 'campo', 'pic': [(0.18, 0.05), (0.82, 0.05), (0.81, 0.45), (0.19, 0.45), (0.18, 0.05)], 'kan': rect(0.20, 0.04, 0.80, 0.47), 'lp': False},
                   {'p': 'campo', 'pic': [(0.50, 0.05), (0.50, 0.45)], 'kan': [(0.50, 0.04), (0.50, 0.47)]},
                   {'p': 'campo', 'pic': [(0.19, 0.25), (0.81, 0.25)], 'kan': [(0.20, 0.255), (0.80, 0.255)]},
                   {'p': 'herramienta', 'pic': [(0.25, 0.66), (0.75, 0.62), (0.74, 0.86), (0.62, 0.94)], 'kan': [(0.20, 0.62), (0.80, 0.62), (0.79, 0.88), (0.64, 0.96)], 'lp': False},
                   {'p': 'herramienta', 'pic': [(0.55, 0.50), (0.46, 0.74), (0.22, 0.95)], 'kan': [(0.50, 0.50), (0.47, 0.74), (0.16, 0.96)], 'lk': True}],
        'final': {'campo': '#8fd19a', 'herramienta': '#e0a96d'},
        'rotulos': {'herramienta': {'t': 'una herramienta', 'pos': (0.5, 1.12), 'a': [(4, 1)]}},
    },
    'sombra': {   # 休: un árbol que cubre a una persona
        'ilus': ([{'t': 'linea', 'pts': [(0.0, 0.965), (1.0, 0.965)], 'w': 6, 'col': '#6b5a4a'},
                  {'t': 'linea', 'pts': [(0.67, 0.10), (0.67, 0.96)], 'w': 34, 'col': '#9a7454', 'p': 'arbol'},
                  {'t': 'linea', 'pts': [(0.67, 0.40), (0.48, 0.24), (0.26, 0.15)], 'w': 22, 'col': '#9a7454', 'p': 'arbol', 'liso': True},
                  {'t': 'linea', 'pts': [(0.67, 0.40), (0.79, 0.26), (0.90, 0.14)], 'w': 22, 'col': '#9a7454', 'p': 'arbol'}]
                 + [{'t': 'circ', 'c': (x, y, r), 'col': c, 'p': 'arbol'} for x, y, r, c in
                    ((0.24, 0.14, 0.08, '#4c9a5c'), (0.34, 0.08, 0.075, '#5fae6e'), (0.15, 0.20, 0.06, '#7cc489'), (0.46, 0.12, 0.08, '#4c9a5c'),
                     (0.60, 0.07, 0.085, '#5fae6e'), (0.74, 0.06, 0.08, '#4c9a5c'), (0.88, 0.12, 0.075, '#7cc489'), (0.56, 0.18, 0.06, '#7cc489'))]
                 + [{'t': 'linea', 'pts': [(0.22, 0.70), (0.18, 0.95)], 'w': 26, 'col': PANTALON, 'p': 'persona'},
                    {'t': 'linea', 'pts': [(0.22, 0.70), (0.27, 0.95)], 'w': 26, 'col': '#5a6b8e', 'p': 'persona'},
                    {'t': 'linea', 'pts': [(0.22, 0.48), (0.22, 0.70)], 'w': 46, 'col': CAMISA, 'p': 'persona'},
                    {'t': 'linea', 'pts': [(0.23, 0.51), (0.14, 0.59), (0.08, 0.63)], 'w': 18, 'col': '#a59ae6', 'p': 'persona'},
                    {'t': 'circ', 'c': (0.22, 0.42, 0.05), 'col': PIEL, 'p': 'persona'}]),
        'trazos': [{'p': 'persona', 'pic': [(0.23, 0.51), (0.15, 0.58), (0.08, 0.63)], 'kan': [(0.33, 0.04), (0.27, 0.26), (0.08, 0.52)], 'lk': True},
                   {'p': 'persona', 'pic': [(0.22, 0.38), (0.22, 0.66), (0.21, 0.95)], 'kan': [(0.22, 0.30), (0.22, 0.97)]},
                   {'p': 'arbol', 'pic': [(0.67, 0.06), (0.67, 0.96)], 'kan': [(0.67, 0.04), (0.67, 0.97)]},
                   {'p': 'arbol', 'pic': [(0.67, 0.40), (0.55, 0.26), (0.44, 0.14)], 'kan': [(0.67, 0.32), (0.38, 0.32)]},
                   {'p': 'arbol', 'pic': [(0.67, 0.40), (0.79, 0.26), (0.90, 0.14)], 'kan': [(0.67, 0.32), (0.96, 0.32)]},
                   {'p': 'arbol', 'pic': [(0.67, 0.66), (0.58, 0.80), (0.48, 0.95)], 'kan': [(0.66, 0.35), (0.58, 0.50), (0.48, 0.64), (0.38, 0.77)], 'lk': True},
                   {'p': 'arbol', 'pic': [(0.67, 0.66), (0.76, 0.80), (0.86, 0.95)], 'kan': [(0.68, 0.35), (0.76, 0.50), (0.86, 0.63), (0.96, 0.75)], 'lk': True}],
        'final': {'persona': '#f4a3b0', 'arbol': '#8fd19a'},
        'rotulos': {'arbol': {'t': 'el árbol cubre', 'pos': (0.5, -0.08), 'a': []}},
    },
    'carro': {   # 車: un carro visto desde arriba: una rueda a cada lado, la caja en medio y el eje
        'ilus': [{'t': 'linea', 'pts': [(0.5, 0.05), (0.5, 0.96)], 'w': 16, 'col': '#6b5a4a', 'p': 'eje'},
                 {'t': 'rect', 'c': (0.08, 0.08, 0.92, 0.15), 'r': 0.03, 'col': '#3a3c4a', 'p': 'ruedas'},
                 {'t': 'rect', 'c': (0.05, 0.80, 0.95, 0.87), 'r': 0.03, 'col': '#3a3c4a', 'p': 'ruedas'},
                 {'t': 'rect', 'c': (0.22, 0.28, 0.78, 0.68), 'r': 0.03, 'col': '#b98b5e', 'p': 'caja'},
                 {'t': 'linea', 'pts': [(0.24, 0.48), (0.76, 0.48)], 'w': 12, 'col': '#8a6a4f', 'p': 'caja'},
                 {'t': 'circ', 'c': (0.5, 0.115, 0.03), 'col': '#9aa2b6'}, {'t': 'circ', 'c': (0.5, 0.835, 0.03), 'col': '#9aa2b6'}],
        'trazos': [{'p': 'ruedas', 'pic': [(0.10, 0.115), (0.90, 0.115)], 'kan': [(0.12, 0.10), (0.88, 0.10)]},
                   {'p': 'caja', 'pic': [(0.23, 0.29), (0.23, 0.67)], 'kan': [(0.22, 0.25), (0.22, 0.68)]},
                   {'p': 'caja', 'pic': [(0.23, 0.29), (0.77, 0.29), (0.77, 0.67)], 'kan': [(0.22, 0.25), (0.78, 0.25), (0.78, 0.68)], 'lp': False},
                   {'p': 'caja', 'pic': [(0.24, 0.48), (0.76, 0.48)], 'kan': [(0.22, 0.465), (0.78, 0.465)]},
                   {'p': 'caja', 'pic': [(0.23, 0.67), (0.77, 0.67)], 'kan': [(0.22, 0.68), (0.78, 0.68)]},
                   {'p': 'ruedas', 'pic': [(0.07, 0.835), (0.93, 0.835)], 'kan': [(0.06, 0.84), (0.94, 0.84)]},
                   {'p': 'eje', 'pic': [(0.5, 0.05), (0.5, 0.96)], 'kan': [(0.5, 0.02), (0.5, 0.98)]}],
        'final': {'ruedas': '#b5abfc', 'caja': '#e0a96d', 'eje': '#f2f2f6'},
        'w': (26, 36),
        'rotulos': {'ruedas': {'t': 'ruedas', 'pos': (0.5, 1.13), 'a': [(5, 0.1), (5, 0.9)]}, 'caja': {'t': 'la caja', 'pos': (0.5, -0.06), 'a': []}},
    },
    'saco': {   # 東: un saco atado por los dos lados
        'ilus': [{'t': 'linea', 'pts': [(0.5, 0.04), (0.5, 0.96)], 'w': 12, 'col': '#6b4a2f', 'p': 'cuerda'},
                 {'t': 'poli', 'pts': [(0.50, 0.24), (0.70, 0.28), (0.80, 0.45), (0.76, 0.64), (0.62, 0.74), (0.38, 0.74), (0.24, 0.64), (0.20, 0.45), (0.30, 0.28)],
                  'col': '#b98b5e', 'liso': True, 'p': 'saco'},
                 {'t': 'linea', 'pts': [(0.26, 0.47), (0.74, 0.47)], 'w': 8, 'col': '#9a7454', 'p': 'saco'},
                 {'t': 'linea', 'pts': [(0.14, 0.18), (0.86, 0.18)], 'w': 16, 'col': '#6b4a2f', 'p': 'nudos'},
                 {'t': 'linea', 'pts': [(0.48, 0.74), (0.36, 0.86), (0.22, 0.95)], 'w': 16, 'col': '#6b4a2f', 'p': 'nudos', 'liso': True},
                 {'t': 'linea', 'pts': [(0.52, 0.74), (0.64, 0.86), (0.78, 0.95)], 'w': 16, 'col': '#6b4a2f', 'p': 'nudos', 'liso': True}],
        'trazos': [{'p': 'nudos', 'pic': [(0.14, 0.18), (0.86, 0.18)], 'kan': [(0.10, 0.18), (0.90, 0.18)]},
                   {'p': 'saco', 'pic': circulo(0.5, 0.49, 0.30, a0=-90, ry=0.25), 'kan': rect(0.22, 0.30, 0.78, 0.63, desde='tc'), 'lp': False},
                   {'p': 'saco', 'pic': [(0.24, 0.47), (0.76, 0.47)], 'kan': [(0.22, 0.465), (0.78, 0.465)]},
                   {'p': 'cuerda', 'pic': [(0.5, 0.04), (0.5, 0.96)], 'kan': [(0.5, 0.04), (0.5, 0.97)]},
                   {'p': 'nudos', 'pic': [(0.48, 0.74), (0.36, 0.86), (0.22, 0.95)], 'kan': [(0.47, 0.64), (0.34, 0.76), (0.10, 0.90)], 'lk': True},
                   {'p': 'nudos', 'pic': [(0.52, 0.74), (0.64, 0.86), (0.78, 0.95)], 'kan': [(0.53, 0.64), (0.66, 0.76), (0.92, 0.90)], 'lk': True}],
        'final': {'saco': '#e0a96d', 'nudos': '#f2f2f6', 'cuerda': '#f2f2f6'},
        'w': (26, 38),
        'rotulos': {'saco': {'t': 'un saco', 'pos': (0.5, 1.13), 'a': [(1, 0.5)]}, 'nudos': {'t': 'atado', 'pos': (0.5, -0.07), 'a': [(0, 0), (0, 1)]}},
    },
}


def catmull(pts, n=10):
    """Una curva suave que pasa por los puntos."""
    if len(pts) < 3:
        return list(pts)
    ps = [pts[0]] + list(pts) + [pts[-1]]; out = []
    for i in range(1, len(ps) - 2):
        p0, p1, p2, p3 = ps[i - 1], ps[i], ps[i + 1], ps[i + 2]
        for k in range(n):
            t = k / n; t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    out.append(tuple(pts[-1])); return out


def remuestrear(pts, n=N, liso=False):
    """La línea en n puntos repartidos a lo largo (para que el pictograma y el kanji tengan los mismos)."""
    pts = catmull(pts, 12) if liso else [tuple(p) for p in pts]
    d = [0.0]
    for a, b in zip(pts, pts[1:]):
        d.append(d[-1] + math.dist(a, b))
    L = d[-1]
    if L == 0:
        return [pts[0]] * n
    out, j = [], 0
    for k in range(n):
        s = L * k / (n - 1)
        while j < len(d) - 2 and d[j + 1] < s:
            j += 1
        seg = (d[j + 1] - d[j]) or 1
        t = (s - d[j]) / seg
        out.append((pts[j][0] + (pts[j + 1][0] - pts[j][0]) * t, pts[j][1] + (pts[j + 1][1] - pts[j][1]) * t))
    return out


def preparado(dib):
    """Los trazos remuestreados, una vez por dibujo."""
    if '_tr' not in dib:
        dib['_tr'] = [(t, remuestrear(t['pic'], liso=t.get('lp', True)), remuestrear(t['kan'], liso=t.get('lk', False))) for t in dib['trazos']]
    return dib['_tr']


def girado(p, ang):
    a = math.radians(ang); dx, dy = p[0] - 0.5, p[1] - 0.5
    return (0.5 + dx * math.cos(a) - dy * math.sin(a), 0.5 + dx * math.sin(a) + dy * math.cos(a))


def puntos(dib, pic, kan, m):
    """Dónde está cada punto de un trazo a la altura m del cambio (0: pictograma, 1: kanji)."""
    ang = dib.get('girar', 0)
    if ang:
        g_ = suave(m / 0.45); m2 = suave((m - 0.45) / 0.55)
        pic = [girado(p, ang * g_) for p in pic]
        return [(p[0] + (q[0] - p[0]) * m2, p[1] + (q[1] - p[1]) * m2) for p, q in zip(pic, kan)]
    return [(p[0] + (q[0] - p[0]) * m, p[1] + (q[1] - p[1]) * m) for p, q in zip(pic, kan)]


def linea(d, pts, ancho, color):
    if ancho <= 0.5:
        return
    d.line(pts, fill=color, width=round(ancho))
    r = ancho / 2   # un círculo en cada punto: juntas y puntas redondas (joint='curve' dejaba pelitos con tantos puntos)
    for x, y in pts:
        d.ellipse([x - r, y - r, x + r, y + r], fill=color)


def tiempos(e, f, dur):
    """El segundo de la voz (arranca 0.15 s después que la escena) y dónde empieza y acaba cada frase."""
    return f * dur - 0.15, e.get('_tiempos') or []


def entra(v, t0, largo=0.35):
    return suave((v - t0) / largo)


CAJA = (220, 540, 640)   # x, y, lado de la caja del dibujo en el vertical


def pinta_ilus(dc, dib, pt, lado, S, col, brillo):
    """El dibujo de colores; `col(color, extra)` lo apaga al pasar a líneas y lo aviva si se nombra su parte."""
    for sh in dib['ilus']:
        t = sh['t']; c = None if t == 'esqueleto' else col(sh.get('col', '#ffffff'), brillo.get(sh.get('p'), 0))
        if t == 'circ':
            (x, y), r = pt(sh['c'][0], sh['c'][1]), sh['c'][2] * lado * S
            dc.ellipse([x - r, y - r, x + r, y + r], fill=c)
        elif t == 'elip':
            (x, y) = pt(sh['c'][0], sh['c'][1]); rx, ry = sh['c'][2] * lado * S, sh['c'][3] * lado * S
            dc.ellipse([x - rx, y - ry, x + rx, y + ry], fill=c)
        elif t == 'gota':   # una gota: un círculo con punta arriba
            (x, y), r = pt(sh['c'][0], sh['c'][1]), sh['c'][2] * lado * S
            dc.ellipse([x - r, y - r, x + r, y + r], fill=c); dc.polygon([(x - r * 0.92, y - r * 0.35), (x, y - r * 2.3), (x + r * 0.92, y - r * 0.35)], fill=c)
        elif t == 'poli':
            pts = catmull(sh['pts'] + [sh['pts'][0]], 8) if sh.get('liso') else sh['pts']
            dc.polygon([pt(*p) for p in pts], fill=c)
        elif t == 'luna':   # el borde de fuera de ida y el de dentro de vuelta
            pts = catmull(sh['ext'], 10) + catmull(sh['int'], 10)[::-1]
            dc.polygon([pt(*p) for p in pts], fill=c)
        elif t == 'linea':
            pts = catmull(sh['pts'], 8) if sh.get('liso') else sh['pts']
            linea(dc, [pt(*p) for p in pts], sh['w'] * S, c)
        elif t == 'rect':
            (x0, y0), (x1, y1) = pt(sh['c'][0], sh['c'][1]), pt(sh['c'][2], sh['c'][3])
            dc.rounded_rectangle([x0, y0, x1, y1], sh.get('r', 0) * lado * S, fill=c)
        elif t == 'esqueleto':
            for parte in sh['orden']:
                for tr in dib['trazos']:
                    if tr['p'] == parte:
                        linea(dc, [pt(*p) for p in catmull(tr['pic'], 8)], sh['w'][parte] * S, col(sh['col'][parte], brillo.get(parte, 0)))


def lam_kanji_origen(e, g, f, dur, W, H):
    from PIL import Image, ImageDraw
    k = g['kanji']; dib = DIBUJOS[k['dibujo']]
    v, ts = tiempos(e, f, dur)
    frases = e.get('voces') or []
    i_s = next((i for i, x in enumerate(frases) if x.get('simplifica')), len(ts) - 1)
    t_simpl = ts[i_s][0] if ts else dur * 0.6
    # cuándo se nombra cada parte: desde su frase hasta la siguiente con parte (o hasta que se simplifica)
    marcas = [(ts[i][0], x['parte']) for i, x in enumerate(frases) if x.get('parte') and i < len(ts)]
    brillo, aparece = {}, {}
    for j, (t0, parte) in enumerate(marcas):
        t1 = marcas[j + 1][0] if j + 1 < len(marcas) else t_simpl
        brillo[parte] = max(brillo.get(parte, 0), 0.35 * entra(v, t0) * (1 - entra(v, t1)))
        aparece.setdefault(parte, t0)
    a_pict = entra(v, t_simpl, 0.5)                                       # dibujo de colores → líneas
    tope = 2.6 if dib.get('girar') else 1.8
    largo = max(1.3, min(tope, dur - 1.25 - t_simpl - 0.45))              # líneas → kanji, y luego ~1 s quieto
    m = suave((v - t_simpl - 0.45) / largo) if not dib.get('girar') else max(0.0, min(1.0, (v - t_simpl - 0.45) / largo))
    im = Image.new('RGB', (W, H), rgb(P['fondo'])); d = ImageDraw.Draw(im)
    cabecera(d, W, 'Kanji con historia', k['nivel'])
    # el dibujo, a 3x para que los bordes salgan suaves
    S3 = 3; bx, by, lado = CAJA; zona = (0, 380, W, 1300)
    capa = Image.new('RGBA', ((zona[2] - zona[0]) * S3, (zona[3] - zona[1]) * S3), (0, 0, 0, 0)); dc = ImageDraw.Draw(capa)
    def pt(x, y):
        return ((bx + x * lado - zona[0]) * S3, (by + y * lado - zona[1]) * S3)
    fondo = rgb(P['fondo'])
    if a_pict < 1:
        vis = 1 - a_pict
        pinta_ilus(dc, dib, pt, lado, S3, lambda h, extra=0.0: mezcla(fondo, mezcla(h, '#ffffff', extra), vis), brillo)
    w0, w1 = dib.get('w', (30, 44))
    tr = preparado(dib)
    if a_pict > 0:
        for t, pic, kan in tr:
            pts = [pt(*p) for p in puntos(dib, pic, kan, m)]
            c = mezcla('#ffffff', dib['final'].get(t['p'], '#e9e9ed'), suave(m))
            ancho = (w0 + (w1 - w0) * suave(m)) * S3
            if t.get('nace'):
                ancho *= suave(m)
            linea(dc, pts, ancho, mezcla(fondo, c, a_pict))
    # los rótulos, con una raya fina a la punta de cada trazo (siguen al dibujo)
    for parte, r in dib.get('rotulos', {}).items():
        if parte not in aparece:
            continue
        a = entra(v, aparece[parte])
        if a <= 0:
            continue
        c = mezcla(fondo, mezcla('#ffffff', dib['final'].get(parte, '#e9e9ed'), max(suave(m), 0.6)), a)
        lx, ly = bx + r['pos'][0] * lado, by + r['pos'][1] * lado
        for i_t, fr in r['a']:
            t, pic, kan = tr[i_t]
            p = puntos(dib, pic, kan, m)[round(fr * (N - 1))]
            px, py = pt(*p)
            abajo = py / S3 + zona[1] > ly
            sx = lx + (0 if abs(px / S3 - lx) < 60 else (-60 if px / S3 < lx else 60))
            sy = ly + (14 if abajo else -52)
            dc.line([((sx - zona[0]) * S3, (sy - zona[1]) * S3), (px, py)], fill=c, width=4 * S3)
        dc.text(((lx - zona[0]) * S3, (ly - zona[1]) * S3), r['t'], font=av('bold', 54 * S3), fill=c, anchor='ms')
    capa = capa.resize((zona[2] - zona[0], zona[3] - zona[1]), Image.LANCZOS)
    im.paste(capa, (zona[0], zona[1]), capa)
    # la pregunta, debajo, hasta que empieza a simplificarse
    a = 1 - entra(v, t_simpl, 0.5)
    if a > 0:
        fq = av('bold', 56)
        y = 1390
        for ln in partir(d, k['pregunta'], fq, W - 160):
            d.text((W / 2, y), ln, font=fq, fill=mezcla(fondo, P['tinta'], a), anchor='ms'); y += 74
    return im


def lam_kanji_palabras(e, g, f, dur, W, H):
    from PIL import Image, ImageDraw
    k = g['kanji']; v, ts = tiempos(e, f, dur)
    activa = 1 if len(ts) >= 3 and v >= ts[2][0] - 0.2 else 0
    clave = ('_img', activa)
    if e.get('_cache', {}).get(clave):
        return e['_cache'][clave].copy()
    im = Image.new('RGB', (W, H), rgb(P['fondo'])); d = ImageDraw.Draw(im)
    cabecera(d, W, 'Kanji con historia', k['nivel'])
    # el kanji y sus lecturas
    d.text((300, 500), k['kanji'], font=_fuente(MINCHO, 330), fill=rgb(P['tinta']), anchor='mm')
    x = 520
    for y, et, lect in ((420, '訓', k['kun']), (540, '音', k['on'])):
        d.rounded_rectangle([x, y - 44, x + 76, y + 32], 16, fill=rgb(P['acento']))
        d.text((x + 38, y - 6), et, font=_fuente(GOTICA, 52), fill=rgb(P['fondo']), anchor='mm')
        tl = 66
        while tl > 44 and d.textlength(lect, font=_fuente(GOTICA, tl)) > W - 60 - (x + 100):
            tl -= 2
        d.text((x + 100, y + 14), lect, font=_fuente(GOTICA, tl), fill=rgb(P['tinta']), anchor='ls')
    ts_ = 54
    while ts_ > 40 and d.textlength(k['significado'], font=av('demi', ts_)) > W - 60 - x:
        ts_ -= 2
    d.text((x, 660), k['significado'], font=av('demi', ts_), fill=rgb(P['acento300']), anchor='ls')
    # las dos palabras
    for i, p in enumerate(k['palabras']):
        y0 = 800 + i * 270; act = i == activa
        d.rounded_rectangle([60, y0, W - 60, y0 + 230], 32, fill=rgb(P['tarjeta'] if act else P['tarjeta_off']),
                            outline=rgb(P['acento']) if act else None, width=5)
        tp = 96
        while tp > 70 and ancho_ruby(d, p['jp'], tp) > 440:
            tp -= 4
        wb = max(ancho_ruby(d, p['jp'], tp), 200)
        frase_ruby(d, 120 + wb / 2, y0 + 160, p['jp'], tp, rgb(P['tinta'] if act else P['tinta3']), rgb(P['tinta']))
        xe = max(560, 170 + wb); te = 60
        while te > 40 and d.textlength(p['es'], font=av('demi', te)) > W - 100 - xe:
            te -= 2
        d.text((xe, y0 + 145), p['es'], font=av('demi', te), fill=rgb(P['acento300'] if act else P['tinta4']), anchor='ls')
    e.setdefault('_cache', {})[clave] = im
    return im.copy()


def lam_kanji_remate(e, g, f, dur, W, H):
    from PIL import Image, ImageDraw
    k = g['kanji']; r = k['remate']; v, ts = tiempos(e, f, dur)
    t1 = ts[0][0] if ts else 0; t2 = ts[3][0] if len(ts) >= 4 else 1
    im = Image.new('RGB', (W, H), rgb(P['fondo'])); d = ImageDraw.Draw(im)
    cabecera(d, W, 'Kanji con historia', k['nivel'])
    d.text((W / 2, 460), r['titulo'], font=av('demi', 60), fill=rgb(P['tinta2']), anchor='ms')
    fondo = rgb(P['fondo'])
    for i, (kj, lect, es) in enumerate(r['kanji']):
        a = 1 if i == 0 else entra(v, t1 if i == 1 else t2, 0.4)
        if a <= 0:
            continue
        cx = 205 + i * 335; cy = 760
        brillo = 0.55 if i == 0 else 1
        d.text((cx, cy), kj, font=_fuente(MINCHO, 230), fill=mezcla(fondo, mezcla(P['fondo'], P['tinta'], brillo), a), anchor='mm')
        d.text((cx, 990), lect, font=_fuente(GOTICA, 58), fill=mezcla(fondo, P['tinta2'], a), anchor='ms')
        d.text((cx, 1075), es, font=av('demi', 52), fill=mezcla(fondo, P['acento300'], a), anchor='ms')
        cuenta = ['1', '2', '3'][i]
        d.text((cx, 1170), '木 × ' + cuenta, font=_fuente(GOTICA, 40), fill=mezcla(fondo, P['tinta4'], a), anchor='ms')
    return im


def dibujar(e, g, f, dur, voz_dur, W, H):
    t = e['lamina']
    if t in ('dif-gancho', 'dif'):   # fijas: se dibujan una vez
        if '_img' not in e:
            e['_img'] = (lam_dif_gancho if t == 'dif-gancho' else lam_dif)(e, g, W, H)
        return e['_img'].copy()
    if t == 'kanji-origen':
        return lam_kanji_origen(e, g, f, dur, W, H)
    if t == 'kanji-palabras':
        return lam_kanji_palabras(e, g, f, dur, W, H)
    if t == 'kanji-remate':
        return lam_kanji_remate(e, g, f, dur, W, H)
    raise SystemExit(f'lámina desconocida: {t}')


if __name__ == '__main__':
    if '--hoja' in sys.argv:
        i = sys.argv.index('--hoja'); hoja(sys.argv[i + 1], sys.argv[i + 2])
        sys.exit()
    guiones()
    if '--render' in sys.argv:
        solo = [a for a in sys.argv[1:] if not a.startswith('--')]
        render(solo or None, rehacer='--rehacer' in sys.argv and bool(solo))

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

Segunda tanda (17-dic-2026; «le gustaron mucho y reciben muchos me gusta: continúa con más tandas»): 19 a 49 de cada
serie, del 25-dic al 24-ene (la fecha sale del orden: PRIMERO + n). Nada repetido de los 01-18; los orígenes de los
kanji, leídos ese día en ja.wiktionary (字源) y en.wiktionary (Glyph origin), con su fuente en `fuentes`. Los dibujos
nuevos reusan piezas (frente_ilus, vaca_ilus, fuego_ilus); el remate admite dos kanji con `notas` (上 y 下) y cada
kanji puede traer su `final` (31-dic y 1-ene).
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
    # ---- segunda tanda (17-dic-2026): 19 a 49, del 25-dic al 24-ene
    {
        'clave': 'diferencias-19', 'nivel': 'N5', 'tema': 'Partículas',
        'fuente': 'jlptest, ficha n5-to, contraste con や («りんごとバナナ / りんごやバナナ»)',
        'gancho': {'linea1': 'Las dos son «y»', 'linea2': 'pero no dicen lo mismo', 'voz': 'Las dos se traducen «y», pero no dicen lo mismo.'},
        'a': {'forma': 'と', 'regla': 'Todo lo que hay', 'nota': 'la lista está completa',
              'ej': 'りんご{と} バナナを 買[か]いました。', 'es': 'Compré manzanas y plátanos.',
              'explica': 'nombra todo lo que hay: esas cosas, y nada más.', 'pie': 'と nombra todo lo que hay, y nada más:'},
        'b': {'forma': 'や', 'regla': 'Sólo algunos ejemplos', 'nota': 'hay más cosas',
              'ej': 'りんご{や} バナナを 買[か]いました。', 'es': 'Compré manzanas, plátanos y otras cosas.',
              'explica': 'sólo da ejemplos: en la lista hay más cosas.', 'pie': 'や sólo da ejemplos; en la lista hay más cosas:'},
        'resumen': [{'texto': 'Si es todo:', 'despues': 0.15}, {'texto': 'と。', **JA, 'despues': 0.4},
                    {'texto': 'si son ejemplos:', 'despues': 0.15}, {'texto': 'や。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿と o や? Las dos se traducen «y», pero no dicen lo mismo.',
        'pie_cta': 'Con や a menudo va など al final: りんごやバナナなど. Más en jlptest.org',
    },
    {
        'clave': 'diferencias-20', 'nivel': 'N5', 'tema': 'Vocabulario', 'tag': 'vocabulario',
        'fuente': 'banco de jlptest: 借りる (966) y 貸す (850), los dos N5',
        'gancho': {'linea1': 'Prestar y pedir prestado', 'linea2': 'se confunden mucho', 'voz': 'Prestar y pedir prestado: dos verbos que se confunden mucho.'},
        'a': {'forma': '借りる', 'forma_voz': 'かりる。', 'regla': 'Pedir prestado', 'nota': 'la cosa viene hacia ti',
              'ej': '友達[ともだち]に 本[ほん]を {借[か]りました}。', 'es': 'Le pedí prestado un libro a un amigo.',
              'explica': 'es pedir prestado: la cosa viene hacia ti.', 'pie': '借りる es pedir prestado: la cosa viene hacia ti (de quién, con に):'},
        'b': {'forma': '貸す', 'forma_voz': 'かす。', 'regla': 'Prestar', 'nota': 'la cosa se va de ti',
              'ej': '友達[ともだち]に 本[ほん]を {貸[か]しました}。', 'es': 'Le presté un libro a un amigo.',
              'explica': 'es prestar: la cosa se va de ti.', 'pie': '貸す es prestar: la cosa se va de ti (a quién, con に):'},
        'resumen': [{'texto': 'Viene hacia ti:', 'despues': 0.15}, {'texto': 'かりる。', **JA, 'despues': 0.4},
                    {'texto': 'se va de ti:', 'despues': 0.15}, {'texto': 'かす。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿借りる o 貸す? Prestar y pedir prestado, dos verbos que se confunden mucho.',
        'pie_cta': 'Fíjate: la frase es la misma y sólo cambia el verbo. Más vocabulario en jlptest.org',
    },
    {
        'clave': 'diferencias-21', 'nivel': 'N5', 'tema': 'Kanji', 'tag': 'kanji',
        'fuente': 'banco de jlptest: 右 (4423) y 左 (3912), los dos N5',
        'gancho': {'linea1': 'Se parecen mucho', 'linea2': 'pero son lo contrario', 'voz': 'Se parecen mucho, pero son justo lo contrario.'},
        'a': {'forma': '右', 'forma_voz': 'みぎ。', 'regla': 'Derecha', 'nota': 'abajo, un cuadrito: 口',
              'ej': 'あの 角[かど]を {右[みぎ]}に 曲[ま]がって ください。', 'es': 'En esa esquina, da vuelta a la derecha.',
              'explica': 'es derecha: abajo lleva un cuadrito.', 'pie': '右 (みぎ) es derecha; abajo lleva un cuadrito, 口:'},
        'b': {'forma': '左', 'forma_voz': 'ひだり。', 'regla': 'Izquierda', 'nota': 'abajo, 工: I de izquierda',
              'ej': 'あの 角[かど]を {左[ひだり]}に 曲[ま]がって ください。', 'es': 'En esa esquina, da vuelta a la izquierda.',
              'explica': 'es izquierda. Truco: abajo lleva algo que parece una I mayúscula. I, de izquierda.',
              'pie': '左 (ひだり) es izquierda; abajo lleva 工, que parece una I, de izquierda:'},
        'resumen': [{'texto': 'Con cuadrito:', 'despues': 0.15}, {'texto': 'みぎ。', **JA, 'despues': 0.4},
                    {'texto': 'con la I:', 'despues': 0.15}, {'texto': 'ひだり。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿右 o 左? Se parecen mucho, pero son justo lo contrario.',
        'pie_cta': 'Truco: el 工 de 左 parece una I, de izquierda. Más kanji en jlptest.org',
    },
    {
        'clave': 'diferencias-22', 'nivel': 'N5', 'tema': 'Partículas',
        'fuente': 'jlptest, ficha n5-ne, contraste con よ («あしたは休みだよ / きょうはさむいですね»)',
        'gancho': {'linea1': 'Las dos van al final', 'linea2': 'pero no buscan lo mismo', 'voz': 'Las dos van al final de la frase, pero no buscan lo mismo.'},
        'a': {'forma': 'よ', 'regla': 'Te cuento algo nuevo', 'nota': 'el otro no lo sabe',
              'ej': '明日[あした]は<わ> 休[やす]みです{よ}。', 'es': 'Oye, mañana es día libre.',
              'explica': 'cuenta algo que el otro no sabe.', 'pie': 'よ cuenta algo que el otro no sabe:'},
        'b': {'forma': 'ね', 'regla': 'Buscas que esté de acuerdo', 'nota': 'los dos lo saben',
              'ej': 'この ケーキ、 おいしいです{ね}。', 'es': 'Este pastel está rico, ¿verdad?',
              'explica': 'busca que el otro esté de acuerdo, en algo que los dos saben.', 'pie': 'ね busca que el otro esté de acuerdo, en algo que los dos saben:'},
        'resumen': [{'texto': 'Algo nuevo:', 'despues': 0.15}, {'texto': 'よ。', **JA, 'despues': 0.4},
                    {'texto': '¿de acuerdo?:', 'despues': 0.15}, {'texto': 'ね。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿よ o ね? Las dos van al final de la frase, pero no buscan lo mismo.',
        'pie_cta': 'Y juntas, よね: «¿verdad que sí?». Más en jlptest.org',
    },
    {
        'clave': 'diferencias-23', 'nivel': 'N5', 'tema': 'Vocabulario', 'tag': 'vocabulario',
        'fuente': 'banco de jlptest: 早い (3816) y 速い (3817), los dos N5',
        'gancho': {'linea1': 'Las dos se leen はやい', 'linea2': 'pero no son lo mismo', 'voz': 'Las dos se leen igual, pero no significan lo mismo.'},
        'a': {'forma': '早い', 'forma_voz': 'はやい。', 'regla': 'Temprano', 'nota': 'la hora, el momento',
              'ej': '今日[きょう]は<わ> {早[はや]く} 寝[ね]ます。', 'es': 'Hoy me voy a dormir temprano.',
              'explica': 'es temprano: habla de la hora.', 'pie': '早い es temprano: habla de la hora:'},
        'b': {'forma': '速い', 'forma_voz': 'はやい。', 'regla': 'Rápido', 'nota': 'la velocidad',
              'ej': '新幹線[しんかんせん]は<わ> とても {速[はや]い}です。', 'es': 'El tren bala es muy rápido.',
              'explica': 'es rápido: habla de la velocidad.', 'pie': '速い es rápido: habla de la velocidad:'},
        'resumen': [{'texto': 'La hora:', 'despues': 0.15}, {'texto': 'はやい。', **JA, 'despues': 0.4},
                    {'texto': 'la velocidad:', 'despues': 0.15}, {'texto': 'はやい。', **JA, 'despues': 0.5},
                    {'texto': 'Mismo sonido, otro kanji. Guárdalo para repasar.'}],
        'pie_intro': '¿早い o 速い? Las dos se leen はやい, pero no son lo mismo.',
        'pie_cta': 'Es como 暑い y 熱い: mismo sonido, otro kanji. Más vocabulario en jlptest.org',
    },
    {
        'clave': 'diferencias-24', 'nivel': 'N5', 'tema': 'Gramática',
        'fuente': 'jlptest, fichas n5-doushite y n5-douyatte («どうして来ましたか / どうやって来ましたか»)',
        'gancho': {'linea1': 'Se parecen mucho', 'linea2': 'pero preguntan otra cosa', 'voz': 'Se parecen mucho, pero preguntan cosas distintas.'},
        'a': {'forma': 'どうして', 'regla': '¿Por qué?', 'nota': 'pregunta la razón',
              'ej': '{どうして} 日本語[にほんご]を 勉強[べんきょう]して いますか。', 'es': '¿Por qué estudias japonés?',
              'explica': 'pregunta la razón: por qué.', 'pie': 'どうして pregunta la razón, «¿por qué?»:'},
        'b': {'forma': 'どうやって', 'regla': '¿Cómo?', 'nota': 'pregunta el medio',
              'ej': '{どうやって} 学校[がっこう]へ<え> 来[き]ますか。', 'es': '¿Cómo vienes a la escuela?',
              'explica': 'pregunta el medio: cómo lo haces.', 'pie': 'どうやって pregunta el medio, «¿cómo?» (se contesta, por ejemplo, バスで):'},
        'resumen': [{'texto': 'La razón:', 'despues': 0.15}, {'texto': 'どうして。', **JA, 'despues': 0.4},
                    {'texto': 'el medio:', 'despues': 0.15}, {'texto': 'どうやって。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿どうして o どうやって? Se parecen mucho, pero preguntan cosas distintas.',
        'pie_cta': 'A どうして se suele contestar con から: 好きだから. Más en jlptest.org',
    },
    {
        'clave': 'diferencias-25', 'nivel': 'N5', 'tema': 'Gramática',
        'fuente': 'jlptest, fichas n5-temo-ii-desu y n5-te-wa-ikenai («すってもいいです / すってはいけません»)',
        'gancho': {'linea1': 'Empiezan igual', 'linea2': 'pero una prohíbe', 'voz': 'Las dos empiezan igual, pero una da permiso y la otra lo prohíbe.'},
        'a': {'forma': '〜てもいい', 'forma_voz': 'てもいい。', 'regla': 'Se puede', 'nota': 'das permiso',
              'ej': 'ここで 写真[しゃしん]を 撮[と]っ{ても いいです}。', 'es': 'Aquí se pueden tomar fotos.',
              'explica': 'da permiso: se puede.', 'pie': '〜てもいい da permiso, «se puede»:'},
        'b': {'forma': '〜てはいけない', 'forma_voz': 'てわ いけない。', 'regla': 'No se puede', 'nota': 'está prohibido',
              'ej': 'ここで 写真[しゃしん]を 撮[と]っ{ては<わ> いけません}。', 'es': 'Aquí no se pueden tomar fotos.',
              'explica': 'lo prohíbe: no se puede.', 'pie': '〜てはいけない lo prohíbe, «no se puede»:'},
        'resumen': [{'texto': 'Se puede:', 'despues': 0.15}, {'texto': 'てもいい。', **JA, 'despues': 0.4},
                    {'texto': 'no se puede:', 'despues': 0.15}, {'texto': 'てわ いけない。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿〜てもいい o 〜てはいけない? Empiezan igual, pero una da permiso y la otra lo prohíbe.',
        'pie_cta': 'A 「〜てもいいですか」 se puede contestar 「はい、どうぞ」. Más en jlptest.org',
    },
    {
        'clave': 'diferencias-26', 'nivel': 'N5', 'tema': 'Vocabulario', 'tag': 'vocabulario',
        'fuente': 'banco de jlptest: 一日 (3040, ついたち, N5); いちにち, «un día», con los mismos kanji',
        'gancho': {'linea1': 'Se escriben igual', 'linea2': 'pero no se leen igual',
                   'voz': 'Se escriben igual, pero no se leen igual. Y hoy es el día perfecto para aprenderlo.'},
        'a': {'forma': '一日[ついたち]', 'forma_voz': 'ついたち。', 'regla': 'El día primero', 'nota': 'el 1 de cada mes',
              'ej': '一月[いちがつ] {一日[ついたち]}は<わ> 休[やす]みです。', 'es': 'El 1 de enero es día libre.',
              'explica': 'es el día primero del mes, como hoy.', 'pie': '一日 (ついたち) es el día primero del mes:'},
        'b': {'forma': '一日[いちにち]', 'forma_voz': 'いちにち。', 'regla': 'Un día', 'nota': 'veinticuatro horas',
              'ej': '{一日[いちにち]}に 三回[さんかい] 歯[は]を 磨[みが]きます。', 'es': 'Me lavo los dientes tres veces al día.',
              'explica': 'es un día entero, de veinticuatro horas.', 'pie': '一日 (いちにち) es un día, de veinticuatro horas:'},
        'resumen': [{'texto': 'El día primero:', 'despues': 0.15}, {'texto': 'ついたち。', **JA, 'despues': 0.4},
                    {'texto': 'un día:', 'despues': 0.15}, {'texto': 'いちにち。', **JA, 'despues': 0.5},
                    {'texto': 'Feliz año nuevo. Guárdalo para repasar.'}],
        'final': 'Más vocabulario en jota ele pe test punto org.',
        'pie_intro': '¿ついたち o いちにち? 一日 se escribe igual, pero no se lee igual. Y hoy, 1 de enero, es el día perfecto para aprenderlo.',
        'pie_cta': 'Y del 2 al 10 también tienen su lectura: ふつか, みっか, よっか… ¡Feliz año nuevo! Más vocabulario en jlptest.org',
    },
    {
        'clave': 'diferencias-27', 'nivel': 'N5', 'tema': 'Kanji', 'tag': 'kanji',
        'fuente': 'banco de jlptest: 待つ (4359) y 持つ (4597), los dos N5',
        'gancho': {'linea1': 'Sólo cambia la izquierda', 'linea2': 'y es otro verbo', 'voz': 'Se parecen mucho: sólo cambia la parte de la izquierda, y ya es otro verbo.'},
        'a': {'forma': '待つ', 'forma_voz': 'まつ。', 'regla': 'Esperar', 'nota': 'a la izquierda, 彳: camino',
              'ej': '駅[えき]で 友達[ともだち]を {待[ま]ちます}。', 'es': 'Espero a mi amigo en la estación.',
              'explica': 'es esperar. A la izquierda lleva un camino: esperas en el camino.', 'pie': '待つ es esperar; a la izquierda lleva 彳, el de los caminos:'},
        'b': {'forma': '持つ', 'forma_voz': 'もつ。', 'regla': 'Tener, llevar', 'nota': 'a la izquierda, 扌: mano',
              'ej': '重[おも]い 荷物[にもつ]を {持[も]ちます}。', 'es': 'Llevo el equipaje pesado.',
              'explica': 'es tener o llevar. A la izquierda lleva una mano: lo tienes en la mano.', 'pie': '持つ es tener o llevar; a la izquierda lleva 扌, la mano:'},
        'resumen': [{'texto': 'El camino:', 'despues': 0.15}, {'texto': 'まつ。', **JA, 'despues': 0.4},
                    {'texto': 'la mano:', 'despues': 0.15}, {'texto': 'もつ。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿待つ o 持つ? Se parecen mucho: sólo cambia la parte de la izquierda.',
        'pie_cta': 'El 扌 de la mano sale en muchos verbos de manos, como 打つ (golpear) o 押す (empujar). Más kanji en jlptest.org',
    },
    {
        'clave': 'diferencias-28', 'nivel': 'N5·N4', 'tema': 'Adverbios', 'tag': 'gramática',
        'fuente': 'jlptest, ficha n4-amari-nai, contraste con 全然〜ない («no mucho / nada en absoluto»)',
        'gancho': {'linea1': 'Las dos van con negativo', 'linea2': 'pero cambia cuánto', 'voz': 'Las dos van con un verbo en negativo, pero cambia cuánto.'},
        'a': {'forma': 'あまり', 'regla': 'No mucho', 'nota': 'un poco, sí',
              'ej': '肉[にく]は<わ> {あまり} 食[た]べません。', 'es': 'No como mucha carne.',
              'explica': 'es no mucho: un poco, sí.', 'pie': 'あまり con negativo es «no mucho»:'},
        'b': {'forma': '全然[ぜんぜん]', 'forma_voz': 'ぜんぜん。', 'regla': 'Nada, en absoluto', 'nota': 'cero, ni un poco',
              'ej': '肉[にく]は<わ> {全然[ぜんぜん]} 食[た]べません。', 'es': 'No como nada de carne.',
              'explica': 'es nada: cero, ni un poco.', 'pie': '全然 con negativo es «nada, en absoluto»:'},
        'resumen': [{'texto': 'Un poco:', 'despues': 0.15}, {'texto': 'あまり。', **JA, 'despues': 0.4},
                    {'texto': 'nada:', 'despues': 0.15}, {'texto': 'ぜんぜん。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿あまり o 全然? Las dos van con un verbo en negativo, pero cambia cuánto.',
        'pie_cta': 'Y para «a veces», ときどき, sin negativo. Más en jlptest.org',
    },
    {
        'clave': 'diferencias-29', 'nivel': 'N5', 'tema': 'Vocabulario', 'tag': 'vocabulario',
        'fuente': 'banco de jlptest: 話す (3795) y 言う (184), los dos N5',
        'gancho': {'linea1': 'Hablar y decir', 'linea2': 'no son lo mismo', 'voz': 'Hablar y decir: en japonés tampoco son lo mismo.'},
        'a': {'forma': '話す', 'forma_voz': 'はなす。', 'regla': 'Hablar, conversar', 'nota': 'con alguien: と',
              'ej': '昨日[きのう]、 母[はは]と 電話[でんわ]で {話[はな]しました}。', 'es': 'Ayer hablé con mi mamá por teléfono.',
              'explica': 'es hablar, conversar con alguien.', 'pie': '話す es hablar, conversar (con quién, con と):'},
        'b': {'forma': '言う', 'forma_voz': '言う。', 'regla': 'Decir', 'nota': 'lo dicho, entre 「」',
              'ej': '先生[せんせい]が 「おはよう」と {言[い]いました}。', 'es': 'El maestro dijo «buenos días».',
              'explica': 'es decir unas palabras: lo que alguien dice.', 'pie': '言う es decir unas palabras (lo dicho va con と):'},
        'resumen': [{'texto': 'Conversar:', 'despues': 0.15}, {'texto': 'はなす。', **JA, 'despues': 0.4},
                    {'texto': 'decir algo:', 'despues': 0.15}, {'texto': '言う。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿話す o 言う? Hablar y decir: en japonés tampoco son lo mismo.',
        'pie_cta': 'Ojo: 言う se escribe いう, pero se pronuncia «yuu». Más vocabulario en jlptest.org',
    },
    {
        'clave': 'diferencias-30', 'nivel': 'N4', 'tema': 'Gramática',
        'fuente': 'jlptest, ficha n4-mama, contraste con ながら («dos acciones a la vez / un estado que sigue»)',
        'gancho': {'linea1': 'Dos cosas a la vez', 'linea2': 'o algo que no cambia', 'voz': 'Dos cosas a la vez, o algo que se queda igual. Vamos a verlo.'},
        'a': {'forma': '〜ながら', 'forma_voz': 'ながら。', 'regla': 'A la vez', 'nota': 'dos acciones juntas',
              'ej': '音楽[おんがく]を 聞[き]き{ながら} 勉強[べんきょう]します。', 'es': 'Estudio mientras escucho música.',
              'explica': 'es hacer dos cosas a la vez.', 'pie': '〜ながら es hacer dos cosas a la vez (con la raíz -ます):'},
        'b': {'forma': '〜まま', 'forma_voz': 'まま。', 'regla': 'Sin cambiar', 'nota': 'algo se queda igual',
              'ej': '眼鏡[めがね]を かけた{まま} 寝[ね]て しまいました。', 'es': 'Me dormí con los lentes puestos.',
              'explica': 'es que algo se queda igual, sin cambiar.', 'pie': '〜まま es que algo se queda igual, sin cambiar (con la forma た):'},
        'resumen': [{'texto': 'A la vez:', 'despues': 0.15}, {'texto': 'ながら。', **JA, 'despues': 0.4},
                    {'texto': 'se queda igual:', 'despues': 0.15}, {'texto': 'まま。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿〜ながら o 〜まま? Dos cosas a la vez, o algo que se queda igual.',
        'pie_cta': 'Más con まま: 靴のまま (con los zapatos puestos), 電気をつけたまま (con la luz prendida). Más en jlptest.org',
    },
    {
        'clave': 'diferencias-31', 'nivel': 'N5', 'tema': 'Vocabulario', 'tag': 'vocabulario',
        'fuente': 'banco de jlptest: 時 (3323) y 時間 (1885), los dos N5',
        'gancho': {'linea1': 'Un kanji de diferencia', 'linea2': 'y ya no es la misma hora', 'voz': 'Sólo un kanji de diferencia, y ya no hablas de lo mismo.'},
        'a': {'forma': '三時[さんじ]', 'forma_voz': 'さんじ。', 'regla': 'Las tres', 'nota': 'la hora del reloj',
              'ej': '{三時[さんじ]}に 会[あ]いましょう。', 'es': 'Veámonos a las tres.',
              'explica': 'son las tres: la hora del reloj.', 'pie': '三時 (さんじ) son las tres, la hora del reloj:'},
        'b': {'forma': '三時間[さんじかん]', 'forma_voz': 'さんじかん。', 'regla': 'Tres horas', 'nota': 'cuánto dura algo',
              'ej': '毎日[まいにち] {三時間[さんじかん]} 勉強[べんきょう]します。', 'es': 'Estudio tres horas todos los días.',
              'explica': 'son tres horas: cuánto dura algo.', 'pie': '三時間 (さんじかん) son tres horas, cuánto dura algo:'},
        'resumen': [{'texto': 'La hora:', 'despues': 0.15}, {'texto': 'さんじ。', **JA, 'despues': 0.4},
                    {'texto': 'cuánto dura:', 'despues': 0.15}, {'texto': 'さんじかん。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿三時 o 三時間? Sólo un kanji de diferencia, y ya no hablas de lo mismo.',
        'pie_cta': 'Y con 半: 三時半 son las tres y media. Más vocabulario en jlptest.org',
    },
    {
        'clave': 'diferencias-32', 'nivel': 'N5', 'tema': 'Verbos', 'tag': 'gramática',
        'fuente': 'banco de jlptest: 入る (3696) y 入れる (326), los dos N5; ficha 他動詞・自動詞',
        'gancho': {'linea1': 'Entrar y meter', 'linea2': 'con el mismo kanji', 'voz': 'Entrar y meter: llevan el mismo kanji, pero se leen distinto.'},
        'a': {'forma': '入[はい]る', 'forma_voz': 'はいる。', 'regla': 'Entrar', 'nota': 'tú entras: に',
              'ej': '部屋[へや]に {入[はい]ります}。', 'es': 'Entro al cuarto.',
              'explica': 'es entrar: tú mismo entras.', 'pie': '入る (はいる) es entrar uno mismo (a dónde, con に):'},
        'b': {'forma': '入[い]れる', 'forma_voz': 'いれる。', 'regla': 'Meter', 'nota': 'metes algo: を',
              'ej': 'かばんに 本[ほん]を {入[い]れます}。', 'es': 'Meto el libro en la bolsa.',
              'explica': 'es meter algo en otro lugar.', 'pie': '入れる (いれる) es meter algo (va con を):'},
        'resumen': [{'texto': 'Entras tú:', 'despues': 0.15}, {'texto': 'はいる。', **JA, 'despues': 0.4},
                    {'texto': 'metes algo:', 'despues': 0.15}, {'texto': 'いれる。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿入る o 入れる? Entrar y meter: llevan el mismo kanji, pero se leen distinto.',
        'pie_cta': 'Y con el café: コーヒーを入れる es «preparar café». Más en jlptest.org',
    },
    {
        'clave': 'diferencias-33', 'nivel': 'N5', 'tema': 'Gramática',
        'fuente': 'jlptest, fichas n5-o-kudasai y n5-te-kudasai («水をください / 水をのんでください»)',
        'gancho': {'linea1': 'Las dos sirven para pedir', 'linea2': 'pero no piden lo mismo', 'voz': 'Las dos sirven para pedir, pero no piden lo mismo.'},
        'a': {'forma': 'をください', 'forma_voz': 'を ください。', 'regla': 'Pides una cosa', 'nota': 'con un sustantivo',
              'ej': 'コーヒー{を ください}。', 'es': 'Un café, por favor.',
              'explica': 'pide una cosa.', 'pie': 'をください pide una cosa:'},
        'b': {'forma': '〜てください', 'forma_voz': 'てください。', 'regla': 'Pides una acción', 'nota': 'con la forma て',
              'ej': 'もう 一度[いちど] 言[い]っ{て ください}。', 'es': 'Dígalo otra vez, por favor.',
              'explica': 'pide que alguien haga algo.', 'pie': '〜てください pide que alguien haga algo (con la forma て):'},
        'resumen': [{'texto': 'Una cosa:', 'despues': 0.15}, {'texto': 'を ください。', **JA, 'despues': 0.4},
                    {'texto': 'una acción:', 'despues': 0.15}, {'texto': 'てください。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿をください o 〜てください? Las dos sirven para pedir, pero no piden lo mismo.',
        'pie_cta': 'Y para pedir que NO lo hagan: 〜ないでください. Más en jlptest.org',
    },
    {
        'clave': 'diferencias-34', 'nivel': 'N5', 'tema': 'Kanji', 'tag': 'kanji',
        'fuente': 'banco de jlptest: 休む (4664) y 体 (964), los dos N5',
        'gancho': {'linea1': 'Una rayita de diferencia', 'linea2': 'y otro significado', 'voz': 'Una rayita de diferencia, y ya significan otra cosa.'},
        'a': {'forma': '休[やす]む', 'forma_voz': 'やすむ。', 'regla': 'Descansar', 'nota': 'a la derecha, 木: árbol',
              'ej': '今日[きょう]は<わ> 家[いえ]で {休[やす]みます}。', 'es': 'Hoy descanso en casa.',
              'explica': 'es descansar. A la derecha lleva un árbol, sin rayita.', 'pie': '休む es descansar; a la derecha lleva 木, árbol:'},
        'b': {'forma': '体[からだ]', 'forma_voz': 'からだ。', 'regla': 'Cuerpo', 'nota': 'a la derecha, 本: con rayita',
              'ej': '野菜[やさい]は<わ> {体[からだ]}に いいです。', 'es': 'Las verduras son buenas para el cuerpo.',
              'explica': 'es cuerpo. A la derecha lleva el árbol con una rayita abajo.', 'pie': '体 es cuerpo; a la derecha lleva 本, el árbol con una rayita:'},
        'resumen': [{'texto': 'Sin rayita:', 'despues': 0.15}, {'texto': 'やすむ。', **JA, 'despues': 0.4},
                    {'texto': 'con rayita:', 'despues': 0.15}, {'texto': 'からだ。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿休 o 体? Una rayita de diferencia, y ya significan otra cosa.',
        'pie_cta': '本 es 木 con una marca en la raíz: lo contamos en «Kanji con historia». Más kanji en jlptest.org',
    },
    {
        'clave': 'diferencias-35', 'nivel': 'N4', 'tema': 'Gramática',
        'fuente': 'jlptest, ficha n4-tara, contraste con と («着いたら電話して»: と no admite órdenes ni deseos detrás)',
        'gancho': {'linea1': 'Las dos: «si» o «cuando»', 'linea2': 'pero no sirven igual', 'voz': 'Las dos se traducen «si» o «cuando», pero no sirven para lo mismo.'},
        'a': {'forma': '〜たら', 'forma_voz': 'たら。', 'regla': 'Si pasa, haz algo', 'nota': 'detrás puede ir un pedido',
              'ej': '駅[えき]に 着[つ]い{たら}、 電話[でんわ]して ください。', 'es': 'Cuando llegues a la estación, llámame.',
              'explica': 'puede llevar detrás una petición, o un deseo.', 'pie': '〜たら puede llevar detrás una petición o un deseo:'},
        'b': {'forma': '〜と', 'forma_voz': 'と。', 'regla': 'Si pasa, pasa esto', 'nota': 'siempre, algo natural',
              'ej': 'この ボタンを 押[お]す{と}、 水[みず]が 出[で]ます。', 'es': 'Si aprietas este botón, sale agua.',
              'explica': 'es lo que pasa siempre, como algo natural. Detrás no va una petición.',
              'pie': '〜と es lo que pasa siempre, una consecuencia natural; detrás no va una petición:'},
        'resumen': [{'texto': 'Para pedir algo:', 'despues': 0.15}, {'texto': 'たら。', **JA, 'despues': 0.4},
                    {'texto': 'lo que pasa siempre:', 'despues': 0.15}, {'texto': 'と。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿〜たら o 〜と? Las dos se traducen «si» o «cuando», pero no sirven para lo mismo.',
        'pie_cta': 'En la duda, たら es la que más sirve. Más en jlptest.org',
    },
    {
        'clave': 'diferencias-36', 'nivel': 'N5', 'tema': 'Vocabulario', 'tag': 'vocabulario',
        'fuente': 'banco de jlptest: 習う (3506) y 勉強 (4200), los dos N5',
        'gancho': {'linea1': 'Aprender y estudiar', 'linea2': 'no se usan igual', 'voz': 'Aprender y estudiar: en japonés no se usan igual.'},
        'a': {'forma': '習う', 'forma_voz': 'ならう。', 'regla': 'Aprender de alguien', 'nota': 'con maestro: に',
              'ej': '先生[せんせい]に ピアノを {習[なら]って} います。', 'es': 'Tomo clases de piano con un maestro.',
              'explica': 'es aprender de alguien, con un maestro.', 'pie': '習う es aprender de alguien, con maestro (de quién, con に):'},
        'b': {'forma': '勉強する', 'forma_voz': 'べんきょうする。', 'regla': 'Estudiar', 'nota': 'por tu cuenta',
              'ej': '図書館[としょかん]で 日本語[にほんご]を {勉強[べんきょう]します}。', 'es': 'Estudio japonés en la biblioteca.',
              'explica': 'es estudiar, muchas veces por tu cuenta y con esfuerzo.', 'pie': '勉強する es estudiar, muchas veces por tu cuenta y con esfuerzo:'},
        'resumen': [{'texto': 'Con maestro:', 'despues': 0.15}, {'texto': 'ならう。', **JA, 'despues': 0.4},
                    {'texto': 'por tu cuenta:', 'despues': 0.15}, {'texto': 'べんきょうする。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿習う o 勉強する? Aprender y estudiar: en japonés no se usan igual.',
        'pie_cta': 'Por eso se dice ピアノを習う, pero 試験の勉強をする. Más vocabulario en jlptest.org',
    },
    {
        'clave': 'diferencias-37', 'nivel': 'N5', 'tema': 'Gramática',
        'fuente': 'jlptest, fichas n5-totemo y n5-sugiru («とても高い / 高すぎる»)',
        'gancho': {'linea1': 'Muy o demasiado', 'linea2': 'no es lo mismo', 'voz': 'Muy, o demasiado: no es lo mismo, y en la tienda se nota.'},
        'a': {'forma': 'とても', 'regla': 'Muy', 'nota': 'sin queja',
              'ej': 'この かばんは<わ> {とても} 高[たか]いです。', 'es': 'Esta bolsa es muy cara.',
              'explica': 'es muy, sin quejarse.', 'pie': 'とても es «muy», sin queja:'},
        'b': {'forma': '〜すぎる', 'forma_voz': 'すぎる。', 'regla': 'Demasiado', 'nota': 'pasa del límite: queja',
              'ej': 'この かばんは<わ> 高[たか]{すぎます}。', 'es': 'Esta bolsa es demasiado cara.',
              'explica': 'es demasiado: pasa del límite, y lleva queja.', 'pie': '〜すぎる es «demasiado», y lleva queja (va pegado: 高すぎる):'},
        'resumen': [{'texto': 'Muy:', 'despues': 0.15}, {'texto': 'とても。', **JA, 'despues': 0.4},
                    {'texto': 'demasiado:', 'despues': 0.15}, {'texto': 'すぎる。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿とても o 〜すぎる? Muy, o demasiado: no es lo mismo, y en la tienda se nota.',
        'pie_cta': 'Con verbos también: 食べすぎた, «comí de más». Más en jlptest.org',
    },
    {
        'clave': 'diferencias-38', 'nivel': 'N5·N4', 'tema': 'Vocabulario', 'tag': 'vocabulario',
        'fuente': 'banco de jlptest: 帰る (764, N5) y 戻る (4610, N4)',
        'gancho': {'linea1': 'Los dos son «volver»', 'linea2': 'pero no al mismo lugar', 'voz': 'Los dos se traducen «volver», pero no al mismo lugar.'},
        'a': {'forma': '帰る', 'forma_voz': 'かえる。', 'regla': 'Volver a casa', 'nota': 'a donde perteneces',
              'ej': '六時[ろくじ]に 家[いえ]へ<え> {帰[かえ]ります}。', 'es': 'Vuelvo a casa a las seis.',
              'explica': 'es volver a casa, o al lugar al que perteneces.', 'pie': '帰る es volver a casa, o al lugar al que perteneces:'},
        'b': {'forma': '戻る', 'forma_voz': 'もどる。', 'regla': 'Volver a donde estabas', 'nota': 'al punto de antes',
              'ej': 'すぐ 席[せき]に {戻[もど]ります}。', 'es': 'Enseguida vuelvo a mi lugar.',
              'explica': 'es volver al punto donde estabas antes.', 'pie': '戻る es volver al punto donde estabas antes:'},
        'resumen': [{'texto': 'A casa:', 'despues': 0.15}, {'texto': 'かえる。', **JA, 'despues': 0.4},
                    {'texto': 'a donde estabas:', 'despues': 0.15}, {'texto': 'もどる。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿帰る o 戻る? Los dos se traducen «volver», pero no al mismo lugar.',
        'pie_cta': 'Por eso, al salir de la oficina se dice 帰ります, y al ir un momento al baño, すぐ戻ります. Más vocabulario en jlptest.org',
    },
    {
        'clave': 'diferencias-39', 'nivel': 'N5·N4', 'tema': 'Gramática',
        'fuente': 'jlptest, ficha n5-ta-koto-ga-aru, contraste con Vる＋ことがある («experiencia / a veces»)',
        'gancho': {'linea1': 'Sólo cambia una た', 'linea2': 'y cambia el sentido', 'voz': 'Sólo cambia una ta, y cambia todo el sentido.'},
        'a': {'forma': '〜たことがある', 'forma_voz': 'たことがある。', 'regla': 'Lo he hecho alguna vez', 'nota': 'experiencia, con た',
              'ej': '富士山[ふじさん]に 登[のぼ]った{ことがあります}。', 'es': 'He subido al monte Fuji.',
              'explica': 'es experiencia: lo has hecho alguna vez.', 'pie': '〜たことがある es experiencia, «lo he hecho alguna vez» (con la forma た):'},
        'b': {'forma': '〜ことがある', 'forma_voz': 'ことがある。', 'regla': 'A veces pasa', 'nota': 'con la forma る',
              'ej': '朝[あさ]ご飯[はん]を 食[た]べない{ことがあります}。', 'es': 'A veces no desayuno.',
              'explica': 'es que algo pasa a veces.', 'pie': 'Vる＋ことがある es que algo pasa a veces:'},
        'resumen': [{'texto': 'Alguna vez:', 'despues': 0.15}, {'texto': 'たことがある。', **JA, 'despues': 0.4},
                    {'texto': 'a veces:', 'despues': 0.15}, {'texto': 'ことがある。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿〜たことがある o 〜ことがある? Sólo cambia una た, y cambia todo el sentido.',
        'pie_cta': 'Y para «nunca»: 〜たことがありません. Más en jlptest.org',
    },
    {
        'clave': 'diferencias-40', 'nivel': 'N5', 'tema': 'Kanji', 'tag': 'kanji',
        'fuente': 'banco de jlptest: 万 (4401) y 方 (4211, ほう), los dos N5',
        'gancho': {'linea1': 'Casi gemelos', 'linea2': 'pero uno lleva puntito', 'voz': 'Son casi gemelos, pero uno lleva un puntito arriba.'},
        'a': {'forma': '万', 'forma_voz': 'まん。', 'regla': 'Diez mil', 'nota': 'sin punto arriba',
              'ej': 'この 時計[とけい]は<わ> {一万[いちまん]}円[えん]です。', 'es': 'Este reloj cuesta diez mil yenes.',
              'explica': 'es diez mil. No lleva punto arriba.', 'pie': '万 (まん) es diez mil; no lleva punto arriba:'},
        'b': {'forma': '方', 'forma_voz': 'ほう。', 'regla': 'Lado, dirección', 'nota': 'con un puntito arriba',
              'ej': '駅[えき]の {方[ほう]}へ<え> 歩[ある]きます。', 'es': 'Camino hacia la estación.',
              'explica': 'es lado, o dirección, y lleva un puntito arriba.', 'pie': '方 (ほう) es lado o dirección; lleva un puntito arriba:'},
        'resumen': [{'texto': 'Sin punto:', 'despues': 0.15}, {'texto': 'まん。', **JA, 'despues': 0.4},
                    {'texto': 'con punto:', 'despues': 0.15}, {'texto': 'ほう。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿万 o 方? Son casi gemelos, pero uno lleva un puntito arriba.',
        'pie_cta': '方 también se lee かた: あの方, «aquella persona», con respeto. Más kanji en jlptest.org',
    },
    {
        'clave': 'diferencias-41', 'nivel': 'N5', 'tema': 'Gramática',
        'fuente': 'jlptest, fichas n5-demo y n5-kedo («高いです。でも、おいしい / 高いけど、おいしい»)',
        'gancho': {'linea1': 'Las dos son «pero»', 'linea2': 'pero van en otro lugar', 'voz': 'Las dos se traducen «pero», pero no van en el mismo lugar.'},
        'a': {'forma': 'でも', 'regla': 'Al principio', 'nota': 'empieza otra frase',
              'ej': '高[たか]いです。 {でも}、 おいしいです。', 'es': 'Es caro. Pero está rico.',
              'explica': 'va al principio: empieza una frase nueva.', 'pie': 'でも va al principio y empieza una frase nueva:'},
        'b': {'forma': 'けど', 'regla': 'En medio', 'nota': 'une las dos partes',
              'ej': '高[たか]い{けど}、 おいしいです。', 'es': 'Es caro, pero está rico.',
              'explica': 'va en medio: une las dos partes en una sola frase.', 'pie': 'けど va en medio y une las dos partes en una sola frase:'},
        'resumen': [{'texto': 'Frase nueva:', 'despues': 0.15}, {'texto': 'でも。', **JA, 'despues': 0.4},
                    {'texto': 'en la misma frase:', 'despues': 0.15}, {'texto': 'けど。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿でも o けど? Las dos se traducen «pero», pero no van en el mismo lugar.',
        'pie_cta': 'En tono más formal: しかし y けれども. Más en jlptest.org',
    },
    {
        'clave': 'diferencias-42', 'nivel': 'N5', 'tema': 'Vocabulario', 'tag': 'vocabulario',
        'fuente': 'banco de jlptest: 会う (16) y 見る (4475), los dos N5',
        'gancho': {'linea1': '«Ver a un amigo»', 'linea2': '¿con qué verbo?', 'voz': 'En español decimos «ver a un amigo». En japonés, ¿con qué verbo?'},
        'a': {'forma': '会う', 'forma_voz': 'あう。', 'regla': 'Ver a alguien', 'nota': 'encontrarse: に',
              'ej': '明日[あした]、 友達[ともだち]に {会[あ]います}。', 'es': 'Mañana veo a un amigo.',
              'explica': 'es ver a alguien, encontrarse con esa persona. Va con ni.', 'pie': '会う es ver a alguien, encontrarse con esa persona (va con に):'},
        'b': {'forma': '見る', 'forma_voz': 'みる。', 'regla': 'Mirar algo', 'nota': 'con los ojos: を',
              'ej': '明日[あした]、 映画[えいが]を {見[み]ます}。', 'es': 'Mañana veo una película.',
              'explica': 'es mirar algo con los ojos.', 'pie': '見る es mirar algo con los ojos (va con を):'},
        'resumen': [{'texto': 'A una persona:', 'despues': 0.15}, {'texto': 'あう。', **JA, 'despues': 0.4},
                    {'texto': 'algo con los ojos:', 'despues': 0.15}, {'texto': 'みる。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿会う o 見る? En español decimos «ver a un amigo». En japonés, ¿con qué verbo?',
        'pie_cta': 'Ojo: 友達を見る es mirar a tu amigo, no quedar con él. Más vocabulario en jlptest.org',
    },
    {
        'clave': 'diferencias-43', 'nivel': 'N4', 'tema': 'Gramática',
        'fuente': 'jlptest, ficha n4-te-kureru, contraste con てもらう («友だちが教えてくれた / 友だちに教えてもらった»)',
        'gancho': {'linea1': 'El mismo favor', 'linea2': 'visto desde dos lados', 'voz': 'Es el mismo favor, visto desde dos lados.'},
        'a': {'forma': '〜てくれる', 'forma_voz': 'てくれる。', 'regla': 'Alguien me lo hace', 'nota': 'quien ayuda: が',
              'ej': '友達[ともだち]が 宿題[しゅくだい]を 手伝[てつだ]っ{てくれました}。', 'es': 'Mi amigo me ayudó con la tarea.',
              'explica': 'pone delante a quien hace el favor.', 'pie': '〜てくれる pone delante a quien hace el favor (con が):'},
        'b': {'forma': '〜てもらう', 'forma_voz': 'てもらう。', 'regla': 'Yo recibo el favor', 'nota': 'quien ayuda: に',
              'ej': '友達[ともだち]に 宿題[しゅくだい]を 手伝[てつだ]っ{てもらいました}。', 'es': 'Tuve la ayuda de mi amigo con la tarea.',
              'explica': 'pone delante a quien recibe el favor: yo. Quien ayuda va con ni.', 'pie': '〜てもらう pone delante a quien recibe el favor; quien ayuda va con に:'},
        'resumen': [{'texto': 'Él me ayuda:', 'despues': 0.15}, {'texto': 'てくれる。', **JA, 'despues': 0.4},
                    {'texto': 'yo recibo la ayuda:', 'despues': 0.15}, {'texto': 'てもらう。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿〜てくれる o 〜てもらう? Es el mismo favor, visto desde dos lados.',
        'pie_cta': 'Y cuando yo se lo hago a otro: 〜てあげる. Más en jlptest.org',
    },
    {
        'clave': 'diferencias-44', 'nivel': 'N5·N4', 'tema': 'Verbos', 'tag': 'gramática',
        'fuente': 'banco de jlptest: 起きる (537, N5) y 起こす (102744, N4); ficha 他動詞・自動詞',
        'gancho': {'linea1': 'Despertarte tú', 'linea2': 'o despertar a alguien', 'voz': 'Despertarte tú, o despertar a alguien: no es el mismo verbo.'},
        'a': {'forma': '起きる', 'forma_voz': 'おきる。', 'regla': 'Despertarse', 'nota': 'tú mismo',
              'ej': '毎朝[まいあさ] 七時[しちじ]に {起[お]きます}。', 'es': 'Me levanto a las siete todas las mañanas.',
              'explica': 'es despertarte, o levantarte, tú mismo.', 'pie': '起きる es despertarse o levantarse uno mismo:'},
        'b': {'forma': '起こす', 'forma_voz': 'おこす。', 'regla': 'Despertar a alguien', 'nota': 'a quién: を',
              'ej': '母[はは]が 私[わたし]を {起[お]こしました}。', 'es': 'Mi mamá me despertó.',
              'explica': 'es despertar a otra persona.', 'pie': '起こす es despertar a otra persona (a quién, con を):'},
        'resumen': [{'texto': 'Tú mismo:', 'despues': 0.15}, {'texto': 'おきる。', **JA, 'despues': 0.4},
                    {'texto': 'a alguien:', 'despues': 0.15}, {'texto': 'おこす。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿起きる o 起こす? Despertarte tú, o despertar a alguien: no es el mismo verbo.',
        'pie_cta': '起こす también es «causar»: 事故を起こす, causar un accidente. Más en jlptest.org',
    },
    {
        'clave': 'diferencias-45', 'nivel': 'N4', 'tema': 'Gramática',
        'fuente': 'jlptest, ficha n4-sou-da-1, contraste con そうに／そうな («ふるそうだ / ふりそうだ»)',
        'gancho': {'linea1': 'Las dos terminan igual', 'linea2': 'pero no dicen lo mismo', 'voz': 'Las dos terminan igual, pero no dicen lo mismo.'},
        'a': {'forma': '降[ふ]りそう', 'forma_voz': 'ふりそう。', 'regla': 'Parece que…', 'nota': 'lo ves tú: con la raíz',
              'ej': '雨[あめ]が 降[ふ]{りそうです}。', 'es': 'Parece que va a llover.',
              'explica': 'es lo que parece, porque lo ves tú. Va con la raíz del verbo.', 'pie': '〜そう con la raíz (降りそう) es lo que parece, porque lo ves tú:'},
        'b': {'forma': '降[ふ]るそう', 'forma_voz': 'ふるそう。', 'regla': 'Dicen que…', 'nota': 'lo oíste: verbo entero',
              'ej': '明日[あした]は<わ> 雨[あめ]が 降[ふ]{るそうです}。', 'es': 'Dicen que mañana va a llover.',
              'explica': 'es lo que dicen: algo que oíste. Va con el verbo entero.', 'pie': '〜そうだ con el verbo entero (降るそうだ) es lo que dicen, algo que oíste:'},
        'resumen': [{'texto': 'Parece:', 'despues': 0.15}, {'texto': 'ふりそう。', **JA, 'despues': 0.4},
                    {'texto': 'dicen:', 'despues': 0.15}, {'texto': 'ふるそう。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿降りそう o 降るそう? Las dos terminan en そうです, pero no dicen lo mismo.',
        'pie_cta': 'Con adjetivos igual: おいしそう (se ve rico) y おいしいそうだ (dicen que está rico). Más en jlptest.org',
    },
    {
        'clave': 'diferencias-46', 'nivel': 'N5', 'tema': 'Gramática',
        'fuente': 'jlptest, ficha n5-ga-hoshii, contraste con たい («くつがほしい / くつをかいたい»)',
        'gancho': {'linea1': 'Querer una cosa', 'linea2': 'o querer hacer algo', 'voz': 'Querer una cosa, o querer hacer algo: en japonés son dos formas.'},
        'a': {'forma': 'ほしい', 'regla': 'Quiero una cosa', 'nota': 'con un sustantivo: が',
              'ej': '新[あたら]しい 靴[くつ]が {ほしい}です。', 'es': 'Quiero unos zapatos nuevos.',
              'explica': 'es querer una cosa.', 'pie': 'ほしい es querer una cosa (va con が):'},
        'b': {'forma': '〜たい', 'forma_voz': 'たい。', 'regla': 'Quiero hacer algo', 'nota': 'con la raíz del verbo',
              'ej': '新[あたら]しい 靴[くつ]を 買[か]い{たい}です。', 'es': 'Quiero comprar unos zapatos nuevos.',
              'explica': 'es querer hacer algo.', 'pie': '〜たい es querer hacer algo (con la raíz del verbo):'},
        'resumen': [{'texto': 'Una cosa:', 'despues': 0.15}, {'texto': 'ほしい。', **JA, 'despues': 0.4},
                    {'texto': 'una acción:', 'despues': 0.15}, {'texto': 'たい。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿ほしい o 〜たい? Querer una cosa, o querer hacer algo: en japonés son dos formas.',
        'pie_cta': 'Y si quieres que lo haga otra persona: 〜てほしい. Más en jlptest.org',
    },
    {
        'clave': 'diferencias-47', 'nivel': 'N5·N4', 'tema': 'Vocabulario', 'tag': 'vocabulario',
        'fuente': 'banco de jlptest: 初めて (3738, N5) y 始める (3740, N4)',
        'gancho': {'linea1': 'Las dos se leen はじめて', 'linea2': 'y se confunden al escribir', 'voz': 'Las dos se leen igual, y se confunden mucho al escribir.'},
        'a': {'forma': '初めて', 'forma_voz': 'はじめて。', 'regla': 'Por primera vez', 'nota': 'algo que nunca pasó',
              'ej': '日本[にほん]は<わ> {初[はじ]めて}です。', 'es': 'Es mi primera vez en Japón.',
              'explica': 'es por primera vez.', 'pie': '初めて es «por primera vez»:'},
        'b': {'forma': '始めて', 'forma_voz': 'はじめて。', 'regla': 'Empezar, en forma て', 'nota': 'de 始める',
              'ej': '日本語[にほんご]を {始[はじ]めて}、 一年[いちねん]です。', 'es': 'Empecé japonés hace un año.',
              'explica': 'es empezar, en forma te.', 'pie': '始めて es la forma て de 始める, «empezar»:'},
        'resumen': [{'texto': 'Por primera vez:', 'despues': 0.15}, {'texto': 'はじめて。', **JA, 'despues': 0.4},
                    {'texto': 'empezar:', 'despues': 0.15}, {'texto': 'はじめて。', **JA, 'despues': 0.5},
                    {'texto': 'Mismo sonido, otro kanji. Guárdalo para repasar.'}],
        'pie_intro': '¿初めて o 始めて? Las dos se leen はじめて, y se confunden mucho al escribir.',
        'pie_cta': 'Y en 初めまして, «mucho gusto», va 初: es la primera vez que se ven. Más vocabulario en jlptest.org',
    },
    {
        'clave': 'diferencias-48', 'nivel': 'N5', 'tema': 'Gramática',
        'fuente': 'jlptest, fichas n5-masen-ka y n5-mashou («行きませんか / 行きましょう»)',
        'gancho': {'linea1': 'Las dos invitan', 'linea2': 'pero no de la misma forma', 'voz': 'Las dos sirven para invitar, pero no de la misma forma.'},
        'a': {'forma': '〜ませんか', 'forma_voz': 'ませんか。', 'regla': 'Invitas y preguntas', 'nota': 'el otro decide',
              'ej': '一緒[いっしょ]に 映画[えいが]を 見[み]{ませんか}。', 'es': '¿No quieres ver una película conmigo?',
              'explica': 'invita, y deja que el otro decida.', 'pie': '〜ませんか invita y deja que el otro decida:'},
        'b': {'forma': '〜ましょう', 'forma_voz': 'ましょう。', 'regla': 'Propones con ganas', 'nota': 'o aceptas: ¡vamos!',
              'ej': 'いいですね。 見[み]{ましょう}。', 'es': '¡Qué buena idea! Vamos a verla.',
              'explica': 'propone con decisión, o acepta: vamos.', 'pie': '〜ましょう propone con decisión, o acepta, «¡vamos!»:'},
        'resumen': [{'texto': 'Para invitar:', 'despues': 0.15}, {'texto': 'ませんか。', **JA, 'despues': 0.4},
                    {'texto': 'para decir vamos:', 'despues': 0.15}, {'texto': 'ましょう。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿〜ませんか o 〜ましょう? Las dos sirven para invitar, pero no de la misma forma.',
        'pie_cta': 'Y para ofrecer ayuda: 持ちましょうか, «¿te ayudo a cargarlo?». Más en jlptest.org',
    },
    {
        'clave': 'diferencias-49', 'nivel': 'N4', 'tema': 'Gramática',
        'fuente': 'jlptest, ficha n4-nikui, contraste con やすい («読みにくい / 読みやすい»)',
        'gancho': {'linea1': 'Fácil o difícil', 'linea2': 'y se pegan igual', 'voz': 'Fácil o difícil: las dos se pegan igual al verbo.'},
        'a': {'forma': '〜やすい', 'forma_voz': 'やすい。', 'regla': 'Fácil de…', 'nota': 'raíz -ます ＋ やすい',
              'ej': 'この 本[ほん]は<わ> 読[よ]み{やすい}です。', 'es': 'Este libro es fácil de leer.',
              'explica': 'es fácil de hacer.', 'pie': '〜やすい es «fácil de…» (con la raíz -ます):'},
        'b': {'forma': '〜にくい', 'forma_voz': 'にくい。', 'regla': 'Difícil de…', 'nota': 'raíz -ます ＋ にくい',
              'ej': 'この 字[じ]は<わ> 読[よ]み{にくい}です。', 'es': 'Esta letra es difícil de leer.',
              'explica': 'es difícil de hacer.', 'pie': '〜にくい es «difícil de…» (con la raíz -ます):'},
        'resumen': [{'texto': 'Fácil:', 'despues': 0.15}, {'texto': 'やすい。', **JA, 'despues': 0.4},
                    {'texto': 'difícil:', 'despues': 0.15}, {'texto': 'にくい。', **JA, 'despues': 0.5}, {'texto': 'Guárdalo para repasar.'}],
        'pie_intro': '¿〜やすい o 〜にくい? Fácil o difícil: las dos se pegan igual al verbo.',
        'pie_cta': 'Ojo: este やすい no es 安い, «barato». Más en jlptest.org',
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
    # ---- segunda tanda (17-dic-2026): 19 a 49, del 25-dic al 24-ene. Los orígenes, de ja.wiktionary (字源) y
    # en.wiktionary (Glyph origin), leídos ese día; donde lo que circula no es el origen (年, 自, 母, 食), la narradora lo dice.
    {
        'clave': 'kanji-19', 'kanji': '生', 'nivel': 'N5', 'kun': 'う(まれる)', 'on': 'セイ・ショウ', 'significado': 'vida, nacer', 'dibujo': 'brote',
        'fuentes': [WIKI_JA + '生 (字源): 「象形。草が地上にはえ出る形を象る」',
                    'en.wiktionary.org/wiki/生, Glyph origin: «Ideogrammic compound (會意): 屮 (“bud”) + 一 (“ground”)»'],
        'origen': [{'texto': 'Este dibujo es un brote:', 'despues': 0.2}, {'texto': 'una plantita con sus hojas,', 'despues': 0.15, 'parte': 'hojas'},
                   {'texto': 'que sale de la tierra.', 'despues': 0.4, 'parte': 'suelo'}, {'texto': 'Con los siglos se simplificó, y quedó así.', **S}],
        'palabras': [{'id': 402, 'jp': '生[う]まれる', 'es': 'nacer'}, {'id': 802, 'jp': '学生[がくせい]', 'es': 'estudiante'}],
        'palabras_voz': [{'texto': 'Significa vida, o nacer, y nacer se dice:', 'despues': 0.25}, {'texto': 'うまれる。', **JA, 'despues': 0.5},
                         {'texto': 'En compuestos se lee sei, como en estudiante:', 'despues': 0.25}, {'texto': 'がくせい。', **JA}],
        'historia': 'Es el dibujo de un brote: una plantita que sale de la tierra. La raya larga de abajo del kanji es el suelo.',
        'pie_palabras': '生まれる(うまれる): nacer\n学生(がくせい): estudiante',
    },
    {
        'clave': 'kanji-20', 'kanji': '水', 'nivel': 'N5', 'kun': 'みず', 'on': 'スイ', 'significado': 'agua', 'dibujo': 'agua',
        'fuentes': [WIKI_JA + '水 (字源): 「象形。水流を象る」', 'en.wiktionary.org/wiki/水, Glyph origin: «Pictogram (象形) of water flowing»'],
        'origen': [{'texto': 'Este dibujo es agua que corre:', 'despues': 0.2}, {'texto': 'en medio, la corriente,', 'despues': 0.15, 'parte': 'corriente'},
                   {'texto': 'y a los lados, más agua.', 'despues': 0.4, 'parte': 'lados'}, {'texto': 'Con los siglos se simplificó, y quedó así.', **S}],
        'palabras': [{'id': 4430, 'jp': '水[みず]', 'es': 'agua'}, {'id': 102687, 'jp': '水曜日[すいようび]', 'es': 'miércoles'}],
        'palabras_voz': [{'texto': 'Significa agua, y se lee:', 'despues': 0.25}, {'texto': 'みず。', **JA, 'despues': 0.5},
                         {'texto': 'En compuestos se lee sui, como en miércoles:', 'despues': 0.25}, {'texto': 'すいようび。', **JA}],
        'historia': 'Es el dibujo del agua que corre: la corriente en medio y más agua a los lados.',
        'pie_palabras': '水(みず): agua\n水曜日(すいようび): miércoles',
    },
    {
        'clave': 'kanji-21', 'kanji': '何', 'nivel': 'N5', 'kun': 'なに・なん', 'on': 'カ', 'significado': 'qué', 'dibujo': 'carga',
        'fuentes': [WIKI_JA + '何 (字源): 「象形。物を担いだ人を象ったもの」; era la palabra 荷 (cargar al hombro) y luego, por 仮借, el interrogativo «qué»',
                    'en.wiktionary.org/wiki/何, Glyph origin: «a man carrying something on their shoulder – the original form of 荷»'],
        'origen': [{'texto': 'Este dibujo es una persona', 'despues': 0.15, 'parte': 'persona'},
                   {'texto': 'que lleva una carga al hombro.', 'despues': 0.4, 'parte': 'carga'},
                   {'texto': 'Después se usó para decir qué, porque sonaba parecido, y quedó así.', **S}],
        'palabras': [{'id': 3489, 'jp': '何[なに]', 'es': 'qué'}, {'id': 913337, 'jp': '何時[なんじ]', 'es': '¿qué hora?'}],
        'palabras_voz': [{'texto': 'Hoy significa qué, y se lee:', 'despues': 0.25}, {'texto': 'なに。', **JA, 'despues': 0.5},
                         {'texto': 'Y para preguntar la hora:', 'despues': 0.25}, {'texto': 'なんじ。', **JA}],
        'historia': ('Es una persona que lleva una carga al hombro. Después se usó para decir «qué» porque sonaba parecido; '
                     'para «cargar» se hizo otro kanji, 荷.'),
        'pie_palabras': '何(なに): qué\n何時(なんじ): ¿qué hora?',
    },
    {
        'clave': 'kanji-22', 'kanji': '手', 'nivel': 'N4', 'kun': 'て', 'on': 'シュ', 'significado': 'mano', 'dibujo': 'mano',
        'fuentes': [WIKI_JA + '手 (字源): 「象形。五本指のある手を象る」', 'en.wiktionary.org/wiki/手, Glyph origin: «Pictogram (象形) – hand and fingers»'],
        'origen': [{'texto': 'Este dibujo es una mano,', 'despues': 0.15, 'parte': 'mano'}, {'texto': 'con sus cinco dedos.', 'despues': 0.4, 'parte': 'dedos'},
                   {'texto': 'Con los siglos, los dedos se volvieron rayas, y quedó así.', **S}],
        'palabras': [{'id': 3141, 'jp': '手[て]', 'es': 'mano'}, {'id': 102698, 'jp': '手紙[てがみ]', 'es': 'carta'}],
        'palabras_voz': [{'texto': 'Significa mano, y se lee:', 'despues': 0.25}, {'texto': 'て。', **JA, 'despues': 0.5},
                         {'texto': 'Y una carta, «papel de mano», se dice:', 'despues': 0.25}, {'texto': 'てがみ。', **JA}],
        'historia': 'Es el dibujo de una mano con sus cinco dedos.',
        'pie_palabras': '手(て): mano\n手紙(てがみ): carta, «papel de mano»',
    },
    {
        'clave': 'kanji-23', 'kanji': '魚', 'nivel': 'N4', 'kun': 'さかな', 'on': 'ギョ', 'significado': 'pez, pescado', 'dibujo': 'pez',
        'fuentes': [WIKI_JA + '魚 (字源): 「象形。魚の姿を象る」', 'en.wiktionary.org/wiki/魚, Glyph origin: «Pictogram (象形) – a fish»'],
        'origen': [{'texto': 'Este dibujo es un pez:', 'despues': 0.2}, {'texto': 'arriba, la cabeza,', 'despues': 0.15, 'parte': 'cabeza'},
                   {'texto': 'y abajo, la cola.', 'despues': 0.4, 'parte': 'cola'}, {'texto': 'Con los siglos se simplificó, y quedó así.', **S}],
        'palabras': [{'id': 1744, 'jp': '魚[さかな]', 'es': 'pez, pescado'}, {'id': 1225, 'jp': '金魚[きんぎょ]', 'es': 'pez de colores'}],
        'palabras_voz': [{'texto': 'Significa pez, y pescado, y se lee:', 'despues': 0.25}, {'texto': 'さかな。', **JA, 'despues': 0.5},
                         {'texto': 'En compuestos se lee gyo, como en pez de colores:', 'despues': 0.25}, {'texto': 'きんぎょ。', **JA}],
        'historia': 'Es el dibujo de un pez, de la cabeza a la cola: arriba la cabeza, en medio el cuerpo con escamas y abajo la cola.',
        'pie_palabras': '魚(さかな): pez, pescado\n金魚(きんぎょ): pez de colores',
    },
    {
        'clave': 'kanji-24', 'kanji': '行', 'nivel': 'N5', 'kun': 'い(く)', 'on': 'コウ・ギョウ', 'significado': 'ir', 'dibujo': 'cruce',
        'fuentes': [WIKI_JA + '行 (字源): 「象形。十字路を象る」; luego 仮借 para «ir» y «hacer»',
                    'en.wiktionary.org/wiki/行, Glyph origin: «Pictogram (象形) – a street intersection»; «Later phonetically borrowed»'],
        'origen': [{'texto': 'Este dibujo es un cruce de caminos,', 'despues': 0.15, 'parte': 'caminos'}, {'texto': 'visto desde arriba.', 'despues': 0.4},
                   {'texto': 'Se usó para decir ir porque sonaba parecido, y quedó así.', **S}],
        'palabras': [{'id': 202, 'jp': '行[い]く', 'es': 'ir'}, {'id': 1227, 'jp': '銀行[ぎんこう]', 'es': 'banco'}],
        'palabras_voz': [{'texto': 'Hoy significa ir, y se lee:', 'despues': 0.25}, {'texto': 'いく。', **JA, 'despues': 0.5},
                         {'texto': 'En compuestos se lee kou, como en banco:', 'despues': 0.25}, {'texto': 'ぎんこう。', **JA}],
        'historia': 'Es un cruce de caminos visto desde arriba. Se usó para decir «ir» porque sonaba parecido.',
        'pie_palabras': '行く(いく): ir\n銀行(ぎんこう): banco',
    },
    {
        'clave': 'kanji-25', 'kanji': '年', 'nivel': 'N5', 'kun': 'とし', 'on': 'ネン', 'significado': 'año', 'dibujo': 'cosecha',
        'fuentes': [WIKI_JA + '年 (字源): 「形声」, 「禾」+ 音符「人」; leerlo como una persona que carga el grano (会意) es un 「誤った分析」',
                    'en.wiktionary.org/wiki/年, Glyph origin: «Phono-semantic compound (形聲)»: semántico 禾, fonético 人',
                    'Shuowen Jiezi (説文解字), 年: «穀孰也» (el grano maduro, la cosecha)'],
        'origen': [{'texto': 'Se suele contar que es una persona que carga el arroz.', 'despues': 0.25},
                   {'texto': 'Pero la persona sólo daba el sonido:', 'despues': 0.15, 'parte': 'persona'},
                   {'texto': 'lo que cuenta es la espiga, la cosecha.', 'despues': 0.4, 'parte': 'espiga'},
                   {'texto': 'De la cosecha pasó a significar año, y quedó así.', **S}],
        'palabras': [{'id': 3358, 'jp': '年[とし]', 'es': 'año'}, {'id': 102730, 'jp': '来年[らいねん]', 'es': 'próximo año'}],
        'palabras_voz': [{'texto': 'Significa año, y se lee:', 'despues': 0.25}, {'texto': 'とし。', **JA, 'despues': 0.5},
                         {'texto': 'En compuestos se lee nen, como en el año que viene:', 'despues': 0.25}, {'texto': 'らいねん。', **JA}],
        'historia': ('Se suele contar que es una persona que carga el arroz. Pero la persona sólo daba el sonido: lo que cuenta es la espiga, '
                     'la cosecha. De la cosecha pasó a significar «año».'),
        'pie_palabras': '年(とし): año\n来年(らいねん): el año que viene\n\n¡Feliz fin de año!',
        'final': 'Feliz fin de año. Guárdalo para repasar, y hay más en jota ele pe test punto org.',
    },
    {
        'clave': 'kanji-26', 'kanji': '明', 'nivel': 'N4', 'kun': 'あか(るい)', 'on': 'メイ・ミョウ', 'significado': 'luz, claro', 'dibujo': 'amanecer',
        'fuentes': [WIKI_JA + '明 (字源): el 古文 「明」 es 「「日」と「月」から成る会意文字」 (hay otra forma antigua, 眀 / 朙)',
                    'en.wiktionary.org/wiki/明, Glyph origin: «Ideogrammic compound (會意): 日 (“sun”) + 月 (“moon”) – the sun just rising and the moon not yet set – dawn»'],
        'origen': [{'texto': 'Este dibujo es el amanecer:', 'despues': 0.2}, {'texto': 'el sol que sale,', 'despues': 0.15, 'parte': 'sol'},
                   {'texto': 'y la luna, que todavía no se mete.', 'despues': 0.4, 'parte': 'luna'}, {'texto': 'Con los siglos se simplificó, y quedó así.', **S}],
        'palabras': [{'id': 102655, 'jp': '明[あか]るい', 'es': 'luminoso'}, {'id': 61, 'jp': '明日[あした]', 'es': 'mañana'}],
        'palabras_voz': [{'texto': 'Significa luz, o claro, y luminoso se dice:', 'despues': 0.25}, {'texto': 'あかるい。', **JA, 'despues': 0.5},
                         {'texto': 'Y mañana también se escribe con este kanji:', 'despues': 0.25}, {'texto': 'あした。', **JA}],
        'historia': 'Es el amanecer: el sol que sale y la luna, que todavía no se mete. Hay otra forma antigua, con una ventana en lugar del sol.',
        'pie_palabras': ('明るい(あかるい): luminoso, claro\n明日(あした): mañana\n\n'
                         'Y en 明けましておめでとう, «feliz año nuevo», va este kanji: el año nuevo «amanece». ¡Feliz año!'),
        'final': '¡Feliz año nuevo! Guárdalo para repasar. Hay más en jota ele pe test punto org.',
    },
    {
        'clave': 'kanji-27', 'kanji': '犬', 'nivel': 'N4', 'kun': 'いぬ', 'on': 'ケン', 'significado': 'perro', 'dibujo': 'perro',
        'fuentes': [WIKI_JA + '犬 (字源): 「象形。尾の長い犬を横から見た形を象る」', 'en.wiktionary.org/wiki/犬, Glyph origin: «Pictogram (象形) – the side view of a dog»'],
        'origen': [{'texto': 'Este dibujo es un perro, visto de lado,', 'despues': 0.15, 'parte': 'perro'},
                   {'texto': 'con su cola larga.', 'despues': 0.4, 'parte': 'cola'}, {'texto': 'Con los siglos, el perro se volvió rayas, y quedó así.', **S}],
        'palabras': [{'id': 295, 'jp': '犬[いぬ]', 'es': 'perro'}, {'id': 913769, 'jp': '子犬[こいぬ]', 'es': 'cachorro'}],
        'palabras_voz': [{'texto': 'Significa perro, y se lee:', 'despues': 0.25}, {'texto': 'いぬ。', **JA, 'despues': 0.5},
                         {'texto': 'Y un cachorro, un perro chiquito:', 'despues': 0.25}, {'texto': 'こいぬ。', **JA}],
        'historia': 'Es un perro visto de lado, con su cola larga. Ojo: no lo confundas con 大, «grande»; 犬 lleva un puntito.',
        'pie_palabras': '犬(いぬ): perro\n子犬(こいぬ): cachorro',
    },
    {
        'clave': 'kanji-28', 'kanji': '上', 'nivel': 'N5', 'kun': 'うえ', 'on': 'ジョウ', 'significado': 'arriba', 'dibujo': 'encima',
        'fuentes': [WIKI_JA + '上 (字源): 「指事。横棒の上側に印を加えたもの」', WIKI_JA + '下 (字源): 「指事。横棒の下側に印を加えたもの」',
                    'en.wiktionary.org/wiki/下, Glyph origin: «Ideogram (指事): short horizontal below long arc (contrast 上)»'],
        'origen': [{'texto': 'Este no es el dibujo de una cosa:', 'despues': 0.2}, {'texto': 'es una línea,', 'despues': 0.15, 'parte': 'linea'},
                   {'texto': 'con una marca encima.', 'despues': 0.4, 'parte': 'marca'}, {'texto': 'Encima: arriba. Con los siglos quedó así.', **S}],
        'palabras': [{'id': 345, 'jp': '上[うえ]', 'es': 'arriba'}, {'id': 2197, 'jp': '上手[じょうず]', 'es': 'hábil'}],
        'palabras_voz': [{'texto': 'Significa arriba, y se lee:', 'despues': 0.25}, {'texto': 'うえ。', **JA, 'despues': 0.5},
                         {'texto': 'En compuestos se lee jou, como en hábil:', 'despues': 0.25}, {'texto': 'じょうず。', **JA}],
        'remate': {'titulo': 'Y con la marca abajo…', 'kanji': [['上', 'うえ', 'arriba'], ['下', 'した', 'abajo']], 'notas': ['marca arriba', 'marca abajo'],
                   'voz': [{'texto': 'Con la marca abajo:', 'despues': 0.15}, {'texto': 'した。', **JA, 'despues': 0.3}, {'texto': 'abajo.'}]},
        'historia': 'No es el dibujo de una cosa, sino una idea: una línea con una marca encima, para decir «arriba».',
        'pie_palabras': '上(うえ): arriba\n上手(じょうず): hábil, bueno en algo\n\nY al revés, con la marca abajo: 下(した), abajo.',
    },
    {
        'clave': 'kanji-29', 'kanji': '大', 'nivel': 'N5', 'kun': 'おお(きい)', 'on': 'ダイ・タイ', 'significado': 'grande', 'dibujo': 'adulto',
        'fuentes': [WIKI_JA + '大 (字源): 「象形。正面を向いた大人を象る」', 'en.wiktionary.org/wiki/大, Glyph origin: «Pictogram (象形)», una persona de pie, de frente'],
        'origen': [{'texto': 'Este dibujo es una persona adulta,', 'despues': 0.15, 'parte': 'persona'}, {'texto': 'de pie y vista de frente.', 'despues': 0.4},
                   {'texto': 'Con los siglos se simplificó, y quedó así.', **S}],
        'palabras': [{'id': 512, 'jp': '大[おお]きい', 'es': 'grande'}, {'id': 2724, 'jp': '大学[だいがく]', 'es': 'universidad'}],
        'palabras_voz': [{'texto': 'Significa grande, y grande se dice:', 'despues': 0.25}, {'texto': 'おおきい。', **JA, 'despues': 0.5},
                         {'texto': 'En compuestos se lee dai, como en universidad:', 'despues': 0.25}, {'texto': 'だいがく。', **JA}],
        'historia': 'Es una persona adulta, de pie y vista de frente. Lo vas a ver dentro de otros kanji, como 天 o 立.',
        'pie_palabras': '大きい(おおきい): grande\n大学(だいがく): universidad',
    },
    {
        'clave': 'kanji-30', 'kanji': '出', 'nivel': 'N5', 'kun': 'で(る)', 'on': 'シュツ', 'significado': 'salir', 'dibujo': 'salida',
        'fuentes': [WIKI_JA + '出 (字源): 「会意」, 「凵」+「止」: 穴から出る足を象る', 'en.wiktionary.org/wiki/出, Glyph origin: 會意, 止 (pie) + 凵 (hoyo)'],
        'origen': [{'texto': 'Este dibujo es un pie', 'despues': 0.15, 'parte': 'pie'}, {'texto': 'que sale de un hoyo.', 'despues': 0.4, 'parte': 'hoyo'},
                   {'texto': 'Por eso significa salir. Con los siglos se simplificó, y quedó así.', **S}],
        'palabras': [{'id': 3223, 'jp': '出[で]る', 'es': 'salir'}, {'id': 2125, 'jp': '出発[しゅっぱつ]', 'es': 'salida, partida'}],
        'palabras_voz': [{'texto': 'Significa salir, y se lee:', 'despues': 0.25}, {'texto': 'でる。', **JA, 'despues': 0.5},
                         {'texto': 'Y la salida de un viaje se dice:', 'despues': 0.25}, {'texto': 'しゅっぱつ。', **JA}],
        'historia': 'Junta un pie y un hoyo: un pie que sale de un hoyo. Por eso significa «salir».',
        'pie_palabras': '出る(でる): salir\n出発(しゅっぱつ): salida, partida (de un viaje)',
    },
    {
        'clave': 'kanji-31', 'kanji': '牛', 'nivel': 'N4', 'kun': 'うし', 'on': 'ギュウ', 'significado': 'vaca', 'dibujo': 'vaca',
        'fuentes': [WIKI_JA + '牛 (字源): 「象形。牛の頭を象る」; la explicación del 説文解字 (cuernos, cabeza, lomo y cola) es 「誤った分析」',
                    'en.wiktionary.org/wiki/牛, Glyph origin: «Pictogram (象形) of a bull’s head, with two horns and two ears»'],
        'origen': [{'texto': 'Este dibujo es la cabeza de una vaca:', 'despues': 0.2}, {'texto': 'arriba, los cuernos,', 'despues': 0.15, 'parte': 'cuernos'},
                   {'texto': 'y a los lados, las orejas.', 'despues': 0.4, 'parte': 'orejas'}, {'texto': 'Con los siglos se simplificó, y quedó así.', **S}],
        'palabras': [{'id': 366, 'jp': '牛[うし]', 'es': 'vaca'}, {'id': 1166, 'jp': '牛乳[ぎゅうにゅう]', 'es': 'leche'}],
        'palabras_voz': [{'texto': 'Significa vaca, y se lee:', 'despues': 0.25}, {'texto': 'うし。', **JA, 'despues': 0.5},
                         {'texto': 'En compuestos se lee gyuu, como en leche:', 'despues': 0.25}, {'texto': 'ぎゅうにゅう。', **JA}],
        'historia': 'Es la cabeza de una vaca vista de frente: arriba, los cuernos, y a los lados, las orejas.',
        'pie_palabras': '牛(うし): vaca\n牛乳(ぎゅうにゅう): leche',
    },
    {
        'clave': 'kanji-32', 'kanji': '心', 'nivel': 'N4', 'kun': 'こころ', 'on': 'シン', 'significado': 'corazón, mente', 'dibujo': 'corazon',
        'fuentes': [WIKI_JA + '心 (字源): 「象形。心臓を象る」', 'en.wiktionary.org/wiki/心, Glyph origin: «Pictogram (象形) – a heart, now highly stylized»'],
        'origen': [{'texto': 'Este dibujo es un corazón:', 'despues': 0.2}, {'texto': 'el de verdad, el que late en el pecho.', 'despues': 0.4, 'parte': 'corazon'},
                   {'texto': 'Con los siglos se simplificó mucho, y quedó así.', **S}],
        'palabras': [{'id': 1599, 'jp': '心[こころ]', 'es': 'corazón, mente'}, {'id': 2316, 'jp': '心配[しんぱい]', 'es': 'preocupación'}],
        'palabras_voz': [{'texto': 'Significa corazón, y también mente, y se lee:', 'despues': 0.25}, {'texto': 'こころ。', **JA, 'despues': 0.5},
                         {'texto': 'En compuestos se lee shin, como en preocupación:', 'despues': 0.25}, {'texto': 'しんぱい。', **JA}],
        'historia': 'Es el dibujo de un corazón, el que late en el pecho. Con los siglos se simplificó tanto que hoy son cuatro trazos.',
        'pie_palabras': '心(こころ): corazón, mente\n心配(しんぱい): preocupación',
    },
    {
        'clave': 'kanji-33', 'kanji': '自', 'nivel': 'N4', 'kun': 'みずか(ら)', 'on': 'ジ・シ', 'significado': 'uno mismo', 'dibujo': 'nariz',
        'fuentes': [WIKI_JA + '自 (字源): 「象形。人の鼻を象る」, luego 仮借 para «uno mismo»; lo de señalarse la nariz es un 「民間俗説」',
                    'en.wiktionary.org/wiki/自, Glyph origin: «Pictogram (象形): a nose — original form of 鼻»; «Folk etymology considers the meaning to '
                    'arise from a habit of pointing at one’s nose to indicate oneself»'],
        'origen': [{'texto': 'Este dibujo es una nariz.', 'despues': 0.25, 'parte': 'nariz'},
                   {'texto': 'Se suele contar que significa uno mismo porque, al decir yo, uno se señala la nariz.', 'despues': 0.25},
                   {'texto': 'Pero no: se usó así porque sonaba parecido, y quedó así.', **S}],
        'palabras': [{'id': 2001, 'jp': '自分[じぶん]', 'es': 'uno mismo'}, {'id': 1982, 'jp': '自転車[じてんしゃ]', 'es': 'bicicleta'}],
        'palabras_voz': [{'texto': 'Hoy significa uno mismo, como en:', 'despues': 0.25}, {'texto': 'じぶん。', **JA, 'despues': 0.5},
                         {'texto': 'Y la bicicleta es el carro que gira por sí mismo:', 'despues': 0.25}, {'texto': 'じてんしゃ。', **JA}],
        'historia': ('Es el dibujo de una nariz. Se suele contar que significa «uno mismo» porque, al decir «yo», uno se señala la nariz. '
                     'Pero eso es una leyenda: se usó así porque sonaba parecido. Para «nariz» se hizo otro kanji, 鼻, que lleva 自 arriba.'),
        'pie_palabras': '自分(じぶん): uno mismo\n自転車(じてんしゃ): bicicleta',
    },
    {
        'clave': 'kanji-34', 'kanji': '小', 'nivel': 'N5', 'kun': 'ちい(さい)', 'on': 'ショウ', 'significado': 'pequeño', 'dibujo': 'granos',
        'fuentes': [WIKI_JA + '小 (字源): 「象形。小さいものを象る」',
                    'en.wiktionary.org/wiki/小, Glyph origin: tres puntos (指事) o tres granos de arena (象形, origen de 沙)'],
        'origen': [{'texto': 'Este dibujo son tres granitos,', 'despues': 0.15, 'parte': 'granos'}, {'texto': 'como de arena: cosas pequeñas.', 'despues': 0.4},
                   {'texto': 'Con los siglos se alargaron, y quedó así.', **S}],
        'palabras': [{'id': 2923, 'jp': '小[ちい]さい', 'es': 'pequeño'}, {'id': 2171, 'jp': '小学校[しょうがっこう]', 'es': 'primaria'}],
        'palabras_voz': [{'texto': 'Significa pequeño, y pequeño se dice:', 'despues': 0.25}, {'texto': 'ちいさい。', **JA, 'despues': 0.5},
                         {'texto': 'En compuestos se lee shou, como en primaria:', 'despues': 0.25}, {'texto': 'しょうがっこう。', **JA}],
        'historia': 'Son tres puntitos, como granos de arena: cosas pequeñas. Con los siglos los puntos se alargaron.',
        'pie_palabras': '小さい(ちいさい): pequeño\n小学校(しょうがっこう): primaria',
    },
    {
        'clave': 'kanji-35', 'kanji': '見', 'nivel': 'N5', 'kun': 'み(る)', 'on': 'ケン', 'significado': 'ver', 'dibujo': 'mirar',
        'fuentes': [WIKI_JA + '見 (字源): 「会意（又は象形）」, 「目」+「卩」: 人が見るさまを象る',
                    'en.wiktionary.org/wiki/見, Glyph origin: «Ideogrammic compound (會意)»: 目 + 卩, una persona arrodillada con un ojo grande'],
        'origen': [{'texto': 'Este dibujo es una persona arrodillada,', 'despues': 0.15, 'parte': 'persona'},
                   {'texto': 'con un ojo enorme encima.', 'despues': 0.4, 'parte': 'ojo'}, {'texto': 'Alguien que mira. Con los siglos quedó así.', **S}],
        'palabras': [{'id': 4475, 'jp': '見[み]る', 'es': 'ver'}, {'id': 3800, 'jp': '花見[はなみ]', 'es': 'ver los cerezos'}],
        'palabras_voz': [{'texto': 'Significa ver, y se lee:', 'despues': 0.25}, {'texto': 'みる。', **JA, 'despues': 0.5},
                         {'texto': 'Y ver los cerezos en flor se dice:', 'despues': 0.25}, {'texto': 'はなみ。', **JA}],
        'historia': 'Es una persona arrodillada con un ojo enorme encima: alguien que mira. Arriba quedó 目, el ojo.',
        'pie_palabras': '見る(みる): ver\n花見(はなみ): ver los cerezos en flor',
    },
    {
        'clave': 'kanji-36', 'kanji': '来', 'nivel': 'N5', 'kun': 'く(る)', 'on': 'ライ', 'significado': 'venir', 'dibujo': 'trigo',
        'fuentes': [WIKI_JA + '来: 「「來」の異体字」', WIKI_JA + '來 (字源): 「象形。麦の穂を象る」; 「のち仮借して「くる」を意味する漢語｛來｝に用いる」',
                    'en.wiktionary.org/wiki/来, Glyph origin: «Variant of 來»'],
        'origen': [{'texto': 'Este dibujo es una planta de trigo:', 'despues': 0.2}, {'texto': 'arriba, la espiga,', 'despues': 0.15, 'parte': 'espiga'},
                   {'texto': 'y abajo, las raíces.', 'despues': 0.4, 'parte': 'raices'},
                   {'texto': 'Se usó para decir venir porque sonaba parecido, y quedó así.', **S}],
        'palabras': [{'id': 1321, 'jp': '来[く]る', 'es': 'venir'}, {'id': 102729, 'jp': '来週[らいしゅう]', 'es': 'próxima semana'}],
        'palabras_voz': [{'texto': 'Hoy significa venir, y se lee:', 'despues': 0.25}, {'texto': 'くる。', **JA, 'despues': 0.5},
                         {'texto': 'En compuestos se lee rai, como en la semana que viene:', 'despues': 0.25}, {'texto': 'らいしゅう。', **JA}],
        'historia': 'Es una planta de trigo, con la espiga arriba y las raíces abajo. Se usó para decir «venir» porque sonaba parecido.',
        'pie_palabras': '来る(くる): venir\n来週(らいしゅう): la semana que viene',
    },
    {
        'clave': 'kanji-37', 'kanji': '鳥', 'nivel': 'N4', 'kun': 'とり', 'on': 'チョウ', 'significado': 'pájaro, ave', 'dibujo': 'pajaro',
        'fuentes': [WIKI_JA + '鳥 (字源): 「象形。鳥の姿を象る」', 'en.wiktionary.org/wiki/鳥, Glyph origin: «Pictogram (象形): a bird with a dangling tail»'],
        'origen': [{'texto': 'Este dibujo es un pájaro, visto de lado:', 'despues': 0.2}, {'texto': 'la cabeza,', 'despues': 0.15, 'parte': 'cabeza'},
                   {'texto': 'y la cola larga, colgando.', 'despues': 0.4, 'parte': 'cola'}, {'texto': 'Con los siglos se simplificó, y quedó así.', **S}],
        'palabras': [{'id': 3409, 'jp': '鳥[とり]', 'es': 'pájaro'}, {'id': 1643, 'jp': '小鳥[ことり]', 'es': 'pajarito'}],
        'palabras_voz': [{'texto': 'Significa pájaro, y se lee:', 'despues': 0.25}, {'texto': 'とり。', **JA, 'despues': 0.5},
                         {'texto': 'Y un pajarito se dice:', 'despues': 0.25}, {'texto': 'ことり。', **JA}],
        'historia': 'Es un pájaro visto de lado, con la cabeza arriba y la cola larga, colgando.',
        'pie_palabras': '鳥(とり): pájaro, ave\n小鳥(ことり): pajarito',
    },
    {
        'clave': 'kanji-38', 'kanji': '分', 'nivel': 'N5', 'kun': 'わ(かる)', 'on': 'ブン・フン', 'significado': 'dividir, minuto', 'dibujo': 'cortar',
        'fuentes': [WIKI_JA + '分 (字源): 「会意。「八」（左右にわけるの意）+「刀」（分ける道具）」',
                    'en.wiktionary.org/wiki/分, Glyph origin: «Ideogrammic compound (會意): 八 (“to separate”) + 刀 (“knife”) – to separate with a knife»'],
        'origen': [{'texto': 'Este kanji junta dos dibujos:', 'despues': 0.2}, {'texto': 'arriba, algo que se separa en dos;', 'despues': 0.15, 'parte': 'mitades'},
                   {'texto': 'abajo, el cuchillo que lo corta.', 'despues': 0.4, 'parte': 'cuchillo'},
                   {'texto': 'Separar con un cuchillo: dividir. Y quedó así.', **S}],
        'palabras': [{'id': 4924, 'jp': '分[わ]かる', 'es': 'entender'}, {'id': 913342, 'jp': '五分[ごふん]', 'es': 'cinco minutos'}],
        'palabras_voz': [{'texto': 'Entender se escribe con este kanji:', 'despues': 0.25}, {'texto': 'わかる。', **JA, 'despues': 0.5},
                         {'texto': 'Y en los minutos se lee fun, como en cinco minutos:', 'despues': 0.25}, {'texto': 'ごふん。', **JA}],
        'historia': 'Junta 八, «separar», y 刀, «cuchillo»: separar con un cuchillo. Por eso significa dividir, y también «parte» y «minuto».',
        'pie_palabras': '分かる(わかる): entender\n五分(ごふん): cinco minutos',
    },
    {
        'clave': 'kanji-39', 'kanji': '北', 'nivel': 'N5', 'kun': 'きた', 'on': 'ホク', 'significado': 'norte', 'dibujo': 'espaldas',
        'fuentes': [WIKI_JA + '北 (字源): 「象形。人がふたり背を向け合った形」; luego 仮借 para «norte»',
                    'en.wiktionary.org/wiki/北, Glyph origin: «Ideogrammic compound (會意) – two men back to back»'],
        'origen': [{'texto': 'Este dibujo son dos personas,', 'despues': 0.15, 'parte': 'personas'}, {'texto': 'de espaldas una a la otra.', 'despues': 0.4},
                   {'texto': 'Se usó para decir norte porque sonaba parecido, y quedó así.', **S}],
        'palabras': [{'id': 1101, 'jp': '北[きた]', 'es': 'norte'}, {'id': 911306, 'jp': '北口[きたぐち]', 'es': 'salida norte'}],
        'palabras_voz': [{'texto': 'Significa norte, y se lee:', 'despues': 0.25}, {'texto': 'きた。', **JA, 'despues': 0.5},
                         {'texto': 'Y la salida norte de una estación se dice:', 'despues': 0.25}, {'texto': 'きたぐち。', **JA}],
        'historia': 'Son dos personas de espaldas una a la otra. Se usó para decir «norte» porque sonaba parecido.',
        'pie_palabras': '北(きた): norte\n北口(きたぐち): salida norte (de una estación)',
    },
    {
        'clave': 'kanji-40', 'kanji': '土', 'nivel': 'N5', 'kun': 'つち', 'on': 'ド・ト', 'significado': 'tierra', 'dibujo': 'monton',
        'fuentes': [WIKI_JA + '土 (字源): 「象形。地面の上の土塊を象る」', 'en.wiktionary.org/wiki/土, Glyph origin: «Pictogram (象形): a mound of earth»'],
        'origen': [{'texto': 'Este dibujo es un montón de tierra', 'despues': 0.15, 'parte': 'monton'}, {'texto': 'sobre el suelo.', 'despues': 0.4, 'parte': 'suelo'},
                   {'texto': 'Con los siglos, el montón se volvió una cruz, y quedó así.', **S}],
        'palabras': [{'id': 3091, 'jp': '土[つち]', 'es': 'tierra'}, {'id': 102701, 'jp': '土曜日[どようび]', 'es': 'sábado'}],
        'palabras_voz': [{'texto': 'Significa tierra, y se lee:', 'despues': 0.25}, {'texto': 'つち。', **JA, 'despues': 0.5},
                         {'texto': 'En compuestos se lee do, como en sábado:', 'despues': 0.25}, {'texto': 'どようび。', **JA}],
        'historia': 'Es un montón de tierra sobre el suelo. La raya larga de abajo es el suelo.',
        'pie_palabras': '土(つち): tierra\n土曜日(どようび): sábado',
    },
    {
        'clave': 'kanji-41', 'kanji': '母', 'nivel': 'N5', 'kun': 'はは', 'on': 'ボ', 'significado': 'madre', 'dibujo': 'madre',
        'fuentes': [WIKI_JA + '母 (字源): 「象形」: 「女」 (una mujer arrodillada) con dos puntos añadidos; leerlos como pechos es un 「誤った分析」',
                    'en.wiktionary.org/wiki/母, Glyph origin: «Differentiated form of 女 with the addition of distinguishing dots»'],
        'origen': [{'texto': 'Este dibujo es una mujer arrodillada,', 'despues': 0.15, 'parte': 'mujer'}, {'texto': 'con dos puntos.', 'despues': 0.25, 'parte': 'puntos'},
                   {'texto': 'Se suele contar que son el pecho de una madre,', 'despues': 0.15},
                   {'texto': 'pero eran sólo marcas, para no confundirlo con mujer.', 'despues': 0.4}, {'texto': 'Con los siglos se simplificó, y quedó así.', **S}],
        'palabras': [{'id': 3808, 'jp': '母[はは]', 'es': 'mi mamá'}, {'id': 524, 'jp': 'お母[かあ]さん', 'es': 'mamá'}],
        'palabras_voz': [{'texto': 'Mi mamá, cuando hablo de ella, se dice:', 'despues': 0.25}, {'texto': 'はは。', **JA, 'despues': 0.5},
                         {'texto': 'Y para llamarla, o para la mamá de otro:', 'despues': 0.25}, {'texto': 'おかあさん。', **JA}],
        'historia': 'Es 女, una mujer arrodillada, con dos puntos. Se suele contar que son el pecho de una madre, pero eran marcas para no confundirlo con 女.',
        'pie_palabras': '母(はは): mi mamá\nお母さん(おかあさん): mamá',
    },
    {
        'clave': 'kanji-42', 'kanji': '高', 'nivel': 'N5', 'kun': 'たか(い)', 'on': 'コウ', 'significado': 'alto, caro', 'dibujo': 'torre',
        'fuentes': [WIKI_JA + '高 (字源): 「象形。原字は「京」と同じ形で、高い建物（望楼、物見櫓の類）を象る」',
                    'en.wiktionary.org/wiki/高, Glyph origin: «Pictogram (象形) – a tall building»'],
        'origen': [{'texto': 'Este dibujo es una torre alta,', 'despues': 0.15, 'parte': 'torre'},
                   {'texto': 'de las que servían para vigilar a lo lejos.', 'despues': 0.4}, {'texto': 'Con los siglos se simplificó, y quedó así.', **S}],
        'palabras': [{'id': 2786, 'jp': '高[たか]い', 'es': 'alto, caro'}, {'id': 102792, 'jp': '高校生[こうこうせい]', 'es': 'alumno de prepa'}],
        'palabras_voz': [{'texto': 'Significa alto, y también caro, y se lee:', 'despues': 0.25}, {'texto': 'たかい。', **JA, 'despues': 0.5},
                         {'texto': 'En compuestos se lee kou, como en estudiante de prepa:', 'despues': 0.25}, {'texto': 'こうこうせい。', **JA}],
        'historia': 'Es una torre alta, de las que servían para vigilar a lo lejos: el techo, el piso de arriba y la base con su puerta.',
        'pie_palabras': '高い(たかい): alto, caro\n高校生(こうこうせい): estudiante de prepa',
    },
    {
        'clave': 'kanji-43', 'kanji': '立', 'nivel': 'N4', 'kun': 'た(つ)', 'on': 'リツ', 'significado': 'ponerse de pie', 'dibujo': 'depie',
        'fuentes': [WIKI_JA + '立 (字源): 「会意。「大（人）」+「－（地面）」。人が地面に立っている様を象る」',
                    'en.wiktionary.org/wiki/立, Glyph origin: «Pictogram (象形) – a person standing on the ground»'],
        'origen': [{'texto': 'Este dibujo es una persona, de frente,', 'despues': 0.15, 'parte': 'persona'},
                   {'texto': 'de pie sobre el suelo.', 'despues': 0.4, 'parte': 'suelo'}, {'texto': 'Con los siglos se simplificó, pero sigue de pie, y quedó así.', **S}],
        'palabras': [{'id': 2830, 'jp': '立[た]つ', 'es': 'ponerse de pie'}, {'id': 102805, 'jp': '役[やく]に立[た]つ', 'es': 'ser útil'}],
        'palabras_voz': [{'texto': 'Ponerse de pie se dice:', 'despues': 0.25}, {'texto': 'たつ。', **JA, 'despues': 0.5},
                         {'texto': 'Y ser útil se dice:', 'despues': 0.25}, {'texto': 'やくにたつ。', **JA}],
        'historia': 'Es 大, una persona de frente, de pie sobre una línea: el suelo.',
        'pie_palabras': '立つ(たつ): ponerse de pie\n役に立つ(やくにたつ): ser útil',
    },
    {
        'clave': 'kanji-44', 'kanji': '半', 'nivel': 'N5', 'kun': 'なか(ば)', 'on': 'ハン', 'significado': 'mitad', 'dibujo': 'mitad',
        'fuentes': [WIKI_JA + '半 (字源): 「会意。「八」+「牛」」',
                    'en.wiktionary.org/wiki/半, Glyph origin: «Ideogrammic compound (會意): 八 (“to divide”) + 牛 (“cow”) – to cut a cow into two halves»'],
        'origen': [{'texto': 'Este kanji junta dos dibujos:', 'despues': 0.2}, {'texto': 'abajo, una vaca;', 'despues': 0.15, 'parte': 'vaca'},
                   {'texto': 'arriba, la señal de separar en dos.', 'despues': 0.4, 'parte': 'separar'},
                   {'texto': 'Partir una vaca por la mitad. Y quedó así.', **S}],
        'palabras': [{'id': 3863, 'jp': '半分[はんぶん]', 'es': 'la mitad'}, {'id': 3835, 'jp': '三時半[さんじはん]', 'es': 'las tres y media'}],
        'palabras_voz': [{'texto': 'Significa mitad, y la mitad se dice:', 'despues': 0.25}, {'texto': 'はんぶん。', **JA, 'despues': 0.5},
                         {'texto': 'Y con la hora significa y media, como en las tres y media:', 'despues': 0.25}, {'texto': 'さんじはん。', **JA}],
        'historia': 'Junta 八, «separar», y 牛, «vaca»: partir una vaca por la mitad.',
        'pie_palabras': '半分(はんぶん): la mitad\n三時半(さんじはん): las tres y media',
    },
    {
        'clave': 'kanji-45', 'kanji': '食', 'nivel': 'N5', 'kun': 'た(べる)', 'on': 'ショク', 'significado': 'comer', 'dibujo': 'comida',
        'fuentes': [WIKI_JA + '食 (字源): 「会意。「亼」（口）+「皀」（たべものを盛った食器）」; descarta que 亼 sea la tapa del recipiente (「誤った解釈」)',
                    'en.wiktionary.org/wiki/食, Glyph origin: «Ideogrammic compound (會意): 亼 (“mouth”) + 皀 (“a bowl of rice on a stand”)»'],
        'origen': [{'texto': 'Se suele contar que es una olla con su tapa.', 'despues': 0.25},
                   {'texto': 'Pero lo de arriba es una boca abierta,', 'despues': 0.15, 'parte': 'boca'},
                   {'texto': 'sobre un plato lleno de comida.', 'despues': 0.4, 'parte': 'comida'}, {'texto': 'Comer. Con los siglos quedó así.', **S}],
        'palabras': [{'id': 2864, 'jp': '食[た]べる', 'es': 'comer'}, {'id': 2242, 'jp': '食堂[しょくどう]', 'es': 'comedor'}],
        'palabras_voz': [{'texto': 'Significa comer, y se lee:', 'despues': 0.25}, {'texto': 'たべる。', **JA, 'despues': 0.5},
                         {'texto': 'En compuestos se lee shoku, como en comedor:', 'despues': 0.25}, {'texto': 'しょくどう。', **JA}],
        'historia': 'Se suele contar que es una olla con su tapa. Pero lo de arriba es una boca abierta, sobre un plato lleno de comida: comer.',
        'pie_palabras': '食べる(たべる): comer\n食堂(しょくどう): comedor',
    },
    {
        'clave': 'kanji-46', 'kanji': '先', 'nivel': 'N5', 'kun': 'さき', 'on': 'セン', 'significado': 'antes, adelante', 'dibujo': 'delante',
        'fuentes': [WIKI_JA + '先 (字源): 「会意。「止」（あるいは「之」）+「人」」', 'en.wiktionary.org/wiki/先, Glyph origin: 會意, 止 (pie) + 儿 (persona)'],
        'origen': [{'texto': 'Este kanji junta dos dibujos:', 'despues': 0.2}, {'texto': 'arriba, un pie;', 'despues': 0.15, 'parte': 'pie'}, {'texto': 'abajo, una persona.', 'despues': 0.4, 'parte': 'persona'},
                   {'texto': 'El pie va por delante: ir primero. Y quedó así.', **S}],
        'palabras': [{'id': 2585, 'jp': '先生[せんせい]', 'es': 'maestro'}, {'id': 102691, 'jp': '先週[せんしゅう]', 'es': 'semana pasada'}],
        'palabras_voz': [{'texto': 'Maestro, el que nació antes, se dice:', 'despues': 0.25}, {'texto': 'せんせい。', **JA, 'despues': 0.5},
                         {'texto': 'Y la semana pasada:', 'despues': 0.25}, {'texto': 'せんしゅう。', **JA}],
        'historia': 'Junta un pie, arriba, y una persona, abajo: el pie que va por delante. Por eso significa «antes» y «adelante».',
        'pie_palabras': '先生(せんせい): maestro, «el que nació antes»\n先週(せんしゅう): la semana pasada',
    },
    {
        'clave': 'kanji-47', 'kanji': '午', 'nivel': 'N5', 'kun': 'うま', 'on': 'ゴ', 'significado': 'mediodía', 'dibujo': 'mazo',
        'fuentes': [WIKI_JA + '午 (字源): 「象形。杵を象る」; 「のち仮借して「十二支の7番目」を意味する漢語｛午｝に用いる」',
                    'en.wiktionary.org/wiki/午, Glyph origin: «Pictogram (象形) – a pestle (now written 杵)»'],
        'origen': [{'texto': 'Este dibujo es un mazo', 'despues': 0.15, 'parte': 'mazo'},
                   {'texto': 'para machacar el grano en el mortero.', 'despues': 0.4, 'parte': 'mortero'},
                   {'texto': 'Se usó para un signo del calendario chino, el de las horas del mediodía, y quedó así.', **S}],
        'palabras': [{'id': 1613, 'jp': '午前[ごぜん]', 'es': 'mañana, a. m.'}, {'id': 1595, 'jp': '午後[ごご]', 'es': 'tarde, p. m.'}],
        'palabras_voz': [{'texto': 'Por eso, antes del mediodía se dice:', 'despues': 0.25}, {'texto': 'ごぜん。', **JA, 'despues': 0.5},
                         {'texto': 'Y después del mediodía:', 'despues': 0.25}, {'texto': 'ごご。', **JA}],
        'historia': 'Es un mazo para machacar el grano. Se usó para un signo del calendario chino, el séptimo, que marcaba las horas del mediodía.',
        'pie_palabras': '午前(ごぜん): antes del mediodía, a. m.\n午後(ごご): después del mediodía, p. m.',
    },
    {
        'clave': 'kanji-48', 'kanji': '赤', 'nivel': 'N4', 'kun': 'あか(い)', 'on': 'セキ', 'significado': 'rojo', 'dibujo': 'fogata',
        'fuentes': [WIKI_JA + '赤 (字源): 「会意。「大」（大きい）「火」から構成される」',
                    'en.wiktionary.org/wiki/赤, Glyph origin: «Ideogrammic compound (會意): 大 (“person, big”) + 火 (“fire”)»'],
        'origen': [{'texto': 'Este kanji junta dos dibujos:', 'despues': 0.2}, {'texto': 'arriba, grande,', 'despues': 0.15, 'parte': 'grande'},
                   {'texto': 'y abajo, fuego.', 'despues': 0.4, 'parte': 'fuego'}, {'texto': 'Un fuego grande, rojo. Con los siglos quedó así.', **S}],
        'palabras': [{'id': 24, 'jp': '赤[あか]い', 'es': 'rojo'}, {'id': 25, 'jp': '赤[あか]ちゃん', 'es': 'bebé'}],
        'palabras_voz': [{'texto': 'Significa rojo, y rojo se dice:', 'despues': 0.25}, {'texto': 'あかい。', **JA, 'despues': 0.5},
                         {'texto': 'Y bebé también se escribe con este kanji:', 'despues': 0.25}, {'texto': 'あかちゃん。', **JA}],
        'historia': 'Junta 大, «grande», arriba, y 火, «fuego», abajo: un fuego grande, rojo.',
        'pie_palabras': '赤い(あかい): rojo\n赤ちゃん(あかちゃん): bebé',
    },
    {
        'clave': 'kanji-49', 'kanji': '止', 'nivel': 'N4', 'kun': 'と(まる)', 'on': 'シ', 'significado': 'detenerse', 'dibujo': 'huella',
        'fuentes': [WIKI_JA + '止 (字源): 「象形。足裏、足跡を象る」; 「のち仮借して「とまる」を意味する漢語｛止｝に用いる」',
                    'en.wiktionary.org/wiki/止, Glyph origin: «Pictogram (象形) – a footprint pointing up, originally meaning “foot”»'],
        'origen': [{'texto': 'Este dibujo es un pie,', 'despues': 0.15, 'parte': 'pie'}, {'texto': 'o su huella, con los dedos hacia arriba.', 'despues': 0.4},
                   {'texto': 'Primero significaba pie; luego se usó para detenerse, y quedó así.', **S}],
        'palabras': [{'id': 3392, 'jp': '止[と]まる', 'es': 'detenerse'}, {'id': 3395, 'jp': '止[と]める', 'es': 'parar algo'}],
        'palabras_voz': [{'texto': 'Hoy significa detenerse, y se lee:', 'despues': 0.25}, {'texto': 'とまる。', **JA, 'despues': 0.5},
                         {'texto': 'Y parar algo, como un coche:', 'despues': 0.25}, {'texto': 'とめる。', **JA}],
        'historia': 'Es un pie, o su huella, con los dedos hacia arriba. Primero significaba «pie»; luego se usó para «detenerse». Lo vas a ver dentro de 歩, caminar.',
        'pie_palabras': '止まる(とまる): detenerse\n止める(とめる): parar algo\n\nEn las calles de Japón, la señal de alto dice 止まれ.',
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
    escenas.append({'final': True, 'voz': k.get('final', 'Guárdalo para repasar. Hay más en jota ele pe test punto org.')})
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
    pilotos()   # los cuatro pilotos, aparte: no entran en los índices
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


def T_(dx=0.0, dy=0.0, k=1.0, ky=None):
    """Una transformación de la caja: escala k (ky en vertical) alrededor de x=0.5 y desde arriba, más un desplazamiento."""
    ky = k if ky is None else ky
    return lambda x, y: (0.5 + (x - 0.5) * k + dx, y * ky + dy)


def con_parte(formas, p):
    return [dict(f, p=p) for f in formas] if p else formas


def frente_ilus(T=T_(), k=1.0, p='persona'):
    """Una persona de frente (大, 立, 赤): piernas, cuerpo, brazos, manos y cabeza."""
    return con_parte([
        {'t': 'linea', 'pts': [T(0.5, 0.56), T(0.38, 0.75), T(0.28, 0.94)], 'w': 40 * k, 'col': PANTALON},
        {'t': 'linea', 'pts': [T(0.5, 0.56), T(0.62, 0.75), T(0.72, 0.94)], 'w': 40 * k, 'col': '#5a6b8e'},
        {'t': 'linea', 'pts': [T(0.5, 0.25), T(0.5, 0.57)], 'w': 70 * k, 'col': CAMISA},
        {'t': 'linea', 'pts': [T(0.47, 0.29), T(0.30, 0.35), T(0.15, 0.41)], 'w': 28 * k, 'col': '#a59ae6'},
        {'t': 'linea', 'pts': [T(0.53, 0.29), T(0.70, 0.35), T(0.85, 0.41)], 'w': 28 * k, 'col': '#a59ae6'},
        {'t': 'circ', 'c': (*T(0.14, 0.42), 0.03 * k), 'col': PIEL}, {'t': 'circ', 'c': (*T(0.86, 0.42), 0.03 * k), 'col': PIEL},
        {'t': 'circ', 'c': (*T(0.5, 0.14), 0.085 * k), 'col': PIEL},
        {'t': 'linea', 'pts': [T(0.42, 0.11), T(0.5, 0.055), T(0.58, 0.11)], 'w': 22 * k, 'col': '#2b2b38', 'liso': True}], p)


def vaca_ilus(T=T_(), k=1.0, p=None):
    """La cabeza de una vaca de frente (牛, 半): cuernos, orejas, cara, hocico y ojos."""
    formas = [
        {'t': 'linea', 'pts': [T(0.42, 0.34), T(0.28, 0.30), T(0.18, 0.20), T(0.16, 0.08)], 'w': 30 * k, 'col': '#efe3c2', 'p': 'cuernos', 'liso': True},
        {'t': 'linea', 'pts': [T(0.58, 0.34), T(0.72, 0.30), T(0.82, 0.20), T(0.84, 0.08)], 'w': 30 * k, 'col': '#efe3c2', 'p': 'cuernos', 'liso': True},
        {'t': 'elip', 'c': (*T(0.22, 0.46), 0.12 * k, 0.05 * k), 'col': '#8a6040', 'p': 'orejas'},
        {'t': 'elip', 'c': (*T(0.78, 0.46), 0.12 * k, 0.05 * k), 'col': '#8a6040', 'p': 'orejas'},
        {'t': 'poli', 'pts': [T(0.36, 0.32), T(0.64, 0.32), T(0.68, 0.60), T(0.62, 0.88), T(0.38, 0.88), T(0.32, 0.60)], 'col': '#9a7454', 'p': 'cara', 'liso': True},
        {'t': 'poli', 'pts': [T(0.44, 0.34), T(0.56, 0.34), T(0.57, 0.54), T(0.50, 0.64), T(0.43, 0.54)], 'col': '#e8e2d8', 'p': 'cara', 'liso': True},
        {'t': 'elip', 'c': (*T(0.50, 0.81), 0.13 * k, 0.08 * k), 'col': '#e0a0a0', 'p': 'cara'},
        {'t': 'circ', 'c': (*T(0.45, 0.81), 0.016 * k), 'col': '#6b3a3a', 'p': 'cara'}, {'t': 'circ', 'c': (*T(0.55, 0.81), 0.016 * k), 'col': '#6b3a3a', 'p': 'cara'},
        {'t': 'circ', 'c': (*T(0.41, 0.52), 0.022 * k), 'col': '#141414', 'p': 'cara'}, {'t': 'circ', 'c': (*T(0.59, 0.52), 0.022 * k), 'col': '#141414', 'p': 'cara'}]
    return con_parte(formas, p)


def fuego_ilus(T=T_(), p='fuego', llama='#f07b3f', lados='#f2994a'):
    """Una fogata (赤): los leños, dos llamas chicas a los lados y una grande en medio."""
    return ([{'t': 'linea', 'pts': [T(0.20, 0.95), T(0.80, 0.86)], 'w': 34, 'col': '#7a5233'}, {'t': 'linea', 'pts': [T(0.20, 0.86), T(0.80, 0.95)], 'w': 34, 'col': '#8a6040'}]
            + con_parte([{'t': 'poli', 'pts': [T(0.22, 0.86), T(0.13, 0.62), T(0.19, 0.32), T(0.28, 0.60), T(0.32, 0.86)], 'col': lados, 'liso': True},
                         {'t': 'poli', 'pts': [T(0.68, 0.86), T(0.72, 0.60), T(0.81, 0.32), T(0.87, 0.62), T(0.78, 0.86)], 'col': lados, 'liso': True},
                         {'t': 'poli', 'pts': [T(0.5, 0.06), T(0.62, 0.36), T(0.72, 0.66), T(0.64, 0.88), T(0.36, 0.88), T(0.28, 0.66), T(0.38, 0.36)], 'col': llama, 'liso': True},
                         {'t': 'poli', 'pts': [T(0.5, 0.36), T(0.58, 0.58), T(0.60, 0.80), T(0.40, 0.80), T(0.42, 0.58)], 'col': '#f6cf67', 'liso': True}], p))


_T9 = T_(k=0.9, ky=0.925)               # 立: la persona de 大, un poco más chica, de pie sobre el suelo
_VAC = T_(k=0.72, ky=0.70, dy=0.30)     # 半: la vaca, abajo
_ARR = T_(k=0.5, ky=0.44)               # 赤: la persona de 大, arriba
_FUE = T_(ky=0.58, dy=0.42)             # 赤: el fuego, abajo
_LUN = lambda x, y: (0.50 + x * 0.44, 0.06 + y * 0.50)   # 明: la luna de 月, chica y arriba a la derecha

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
    # ---- segunda tanda (17-dic-2026)
    'brote': {   # 生: una plantita que sale de la tierra
        'ilus': [{'t': 'rect', 'c': (0.0, 0.88, 1.0, 1.0), 'r': 0.03, 'col': '#4a3a2e', 'p': 'suelo'},
                 {'t': 'linea', 'pts': [(0.0, 0.88), (1.0, 0.88)], 'w': 8, 'col': '#8a6a4f', 'p': 'suelo'},
                 {'t': 'linea', 'pts': [(0.5, 0.88), (0.5, 0.50), (0.5, 0.18)], 'w': 26, 'col': '#4c9a5c', 'p': 'tallo'},
                 {'t': 'poli', 'pts': [(0.49, 0.52), (0.40, 0.36), (0.22, 0.26), (0.15, 0.30), (0.26, 0.44), (0.42, 0.54)], 'col': '#5fae6e', 'p': 'hojas', 'liso': True},
                 {'t': 'poli', 'pts': [(0.51, 0.52), (0.60, 0.36), (0.78, 0.26), (0.85, 0.30), (0.74, 0.44), (0.58, 0.54)], 'col': '#4c9a5c', 'p': 'hojas', 'liso': True},
                 {'t': 'poli', 'pts': [(0.50, 0.72), (0.40, 0.62), (0.28, 0.60), (0.36, 0.69)], 'col': '#7cc489', 'p': 'hojas', 'liso': True},
                 {'t': 'poli', 'pts': [(0.50, 0.72), (0.60, 0.62), (0.72, 0.60), (0.64, 0.69)], 'col': '#5fae6e', 'p': 'hojas', 'liso': True},
                 {'t': 'circ', 'c': (0.5, 0.16, 0.05), 'col': '#7cc489', 'p': 'hojas'}],
        'trazos': [{'p': 'hojas', 'pic': [(0.18, 0.28), (0.34, 0.38), (0.49, 0.52)], 'kan': [(0.30, 0.13), (0.21, 0.32), (0.10, 0.48)], 'lk': True},
                   {'p': 'hojas', 'pic': [(0.51, 0.52), (0.66, 0.38), (0.82, 0.28)], 'kan': [(0.27, 0.31), (0.88, 0.31)]},
                   {'p': 'hojas', 'pic': [(0.30, 0.62), (0.50, 0.70), (0.70, 0.62)], 'kan': [(0.20, 0.58), (0.84, 0.58)]},
                   {'p': 'tallo', 'pic': [(0.50, 0.14), (0.50, 0.88)], 'kan': [(0.51, 0.06), (0.51, 0.87)]},
                   {'p': 'suelo', 'pic': [(0.02, 0.88), (0.98, 0.88)], 'kan': [(0.08, 0.87), (0.93, 0.87)]}],
        'final': {'hojas': '#8fd19a', 'tallo': '#e9e9ed', 'suelo': '#e0a96d'},
        'rotulos': {'hojas': {'t': 'hojas', 'pos': (0.5, -0.07), 'a': [(0, 0), (1, 1)]}, 'suelo': {'t': 'la tierra', 'pos': (0.5, 1.15), 'a': [(4, 0.5)]}},
    },
    'agua': {   # 水: la corriente en medio y más agua a los lados
        'ilus': [{'t': 'linea', 'pts': [(0.50, 0.02), (0.43, 0.25), (0.57, 0.50), (0.44, 0.75), (0.50, 0.98)], 'w': 64, 'col': '#3d79c2', 'p': 'corriente', 'liso': True},
                 {'t': 'linea', 'pts': [(0.50, 0.02), (0.43, 0.25), (0.57, 0.50), (0.44, 0.75), (0.50, 0.98)], 'w': 20, 'col': '#8fc1f0', 'p': 'corriente', 'liso': True},
                 {'t': 'linea', 'pts': [(0.14, 0.22), (0.24, 0.30), (0.16, 0.40), (0.26, 0.48)], 'w': 30, 'col': '#5aa0e6', 'p': 'lados', 'liso': True},
                 {'t': 'linea', 'pts': [(0.12, 0.58), (0.22, 0.66), (0.14, 0.76), (0.24, 0.84)], 'w': 30, 'col': '#5aa0e6', 'p': 'lados', 'liso': True},
                 {'t': 'linea', 'pts': [(0.86, 0.22), (0.76, 0.30), (0.84, 0.40), (0.74, 0.48)], 'w': 30, 'col': '#5aa0e6', 'p': 'lados', 'liso': True},
                 {'t': 'linea', 'pts': [(0.88, 0.58), (0.78, 0.66), (0.86, 0.76), (0.76, 0.84)], 'w': 30, 'col': '#5aa0e6', 'p': 'lados', 'liso': True}],
        'trazos': [{'p': 'corriente', 'pic': [(0.50, 0.04), (0.43, 0.25), (0.57, 0.50), (0.44, 0.75), (0.50, 0.94)], 'kan': [(0.51, 0.06), (0.51, 0.84), (0.45, 0.88), (0.32, 0.87)]},
                   {'p': 'lados', 'pic': [(0.14, 0.22), (0.24, 0.30), (0.16, 0.40), (0.26, 0.48), (0.14, 0.58), (0.22, 0.66), (0.14, 0.76), (0.24, 0.84)],
                    'kan': [(0.09, 0.31), (0.38, 0.31), (0.33, 0.52), (0.20, 0.72), (0.05, 0.83)]},
                   {'p': 'lados', 'pic': [(0.86, 0.22), (0.76, 0.30), (0.84, 0.40), (0.74, 0.48)], 'kan': [(0.87, 0.22), (0.74, 0.32), (0.60, 0.40)]},
                   {'p': 'lados', 'pic': [(0.74, 0.58), (0.86, 0.66), (0.76, 0.76), (0.88, 0.84)], 'kan': [(0.58, 0.40), (0.70, 0.62), (0.82, 0.74), (0.93, 0.80)], 'lk': True}],
        'final': {'corriente': '#8fc1f0', 'lados': '#b5abfc'},
        'rotulos': {'corriente': {'t': 'corriente', 'pos': (0.5, -0.07), 'a': [(0, 0)]}},
    },
    'carga': {   # 何: una persona que lleva una carga al hombro
        'ilus': [{'t': 'linea', 'pts': [(0.27, 0.58), (0.22, 0.76), (0.16, 0.95)], 'w': 34, 'col': PANTALON, 'p': 'persona'},
                 {'t': 'linea', 'pts': [(0.27, 0.58), (0.33, 0.76), (0.38, 0.95)], 'w': 34, 'col': '#5a6b8e', 'p': 'persona'},
                 {'t': 'linea', 'pts': [(0.28, 0.26), (0.27, 0.59)], 'w': 56, 'col': CAMISA, 'p': 'persona'},
                 {'t': 'circ', 'c': (0.29, 0.15, 0.07), 'col': PIEL, 'p': 'persona'},
                 {'t': 'linea', 'pts': [(0.23, 0.12), (0.29, 0.07), (0.35, 0.11)], 'w': 18, 'col': '#2b2b38', 'p': 'persona', 'liso': True},
                 {'t': 'linea', 'pts': [(0.14, 0.26), (0.80, 0.20)], 'w': 16, 'col': '#8a6040', 'p': 'carga'},
                 {'t': 'linea', 'pts': [(0.29, 0.30), (0.40, 0.36), (0.46, 0.26)], 'w': 22, 'col': '#a59ae6', 'p': 'persona'},
                 {'t': 'circ', 'c': (0.46, 0.24, 0.025), 'col': PIEL, 'p': 'persona'},
                 {'t': 'linea', 'pts': [(0.74, 0.21), (0.74, 0.31)], 'w': 8, 'col': '#6b4a2f', 'p': 'carga'},
                 {'t': 'rect', 'c': (0.58, 0.30, 0.90, 0.62), 'r': 0.05, 'col': '#b98b5e', 'p': 'carga'},
                 {'t': 'linea', 'pts': [(0.58, 0.45), (0.90, 0.45)], 'w': 10, 'col': '#8a6040', 'p': 'carga'}],
        'trazos': [{'p': 'persona', 'pic': [(0.29, 0.10), (0.28, 0.30), (0.27, 0.58), (0.18, 0.94)], 'kan': [(0.31, 0.08), (0.21, 0.33), (0.05, 0.57)], 'lk': True},
                   {'p': 'persona', 'pic': [(0.27, 0.58), (0.33, 0.76), (0.38, 0.94)], 'kan': [(0.22, 0.43), (0.22, 0.94)]},
                   {'p': 'carga', 'pic': [(0.14, 0.26), (0.80, 0.20)], 'kan': [(0.32, 0.18), (0.94, 0.18)]},
                   {'p': 'carga', 'pic': [(0.58, 0.32), (0.58, 0.62)], 'kan': [(0.41, 0.36), (0.41, 0.77)]},
                   {'p': 'carga', 'pic': [(0.58, 0.32), (0.90, 0.32), (0.90, 0.62)], 'kan': [(0.41, 0.36), (0.67, 0.36), (0.67, 0.65)], 'lp': False},
                   {'p': 'carga', 'pic': [(0.58, 0.62), (0.90, 0.62)], 'kan': [(0.41, 0.65), (0.67, 0.65)]},
                   {'p': 'carga', 'pic': [(0.74, 0.21), (0.74, 0.31)], 'kan': [(0.82, 0.18), (0.82, 0.86), (0.62, 0.87)]}],
        'final': {'persona': '#f4a3b0', 'carga': '#e0a96d'},
        'w': (26, 38),
        'rotulos': {'carga': {'t': 'la carga', 'pos': (0.74, -0.06), 'a': [(4, 0.5)]}},
    },
    'mano': {   # 手: una mano con sus cinco dedos
        'ilus': [{'t': 'rect', 'c': (0.40, 0.80, 0.60, 1.0), 'r': 0.03, 'col': '#d9a173', 'p': 'mano'},
                 {'t': 'linea', 'pts': [(0.32, 0.62), (0.20, 0.50), (0.12, 0.40)], 'w': 46, 'col': PIEL, 'p': 'dedos'},
                 {'t': 'linea', 'pts': [(0.39, 0.52), (0.35, 0.30), (0.32, 0.14)], 'w': 44, 'col': PIEL, 'p': 'dedos'},
                 {'t': 'linea', 'pts': [(0.50, 0.50), (0.50, 0.26), (0.50, 0.06)], 'w': 46, 'col': PIEL, 'p': 'dedos'},
                 {'t': 'linea', 'pts': [(0.61, 0.52), (0.65, 0.30), (0.68, 0.15)], 'w': 44, 'col': PIEL, 'p': 'dedos'},
                 {'t': 'linea', 'pts': [(0.69, 0.58), (0.78, 0.42), (0.86, 0.30)], 'w': 40, 'col': PIEL, 'p': 'dedos'},
                 {'t': 'poli', 'pts': [(0.30, 0.50), (0.70, 0.50), (0.72, 0.70), (0.62, 0.84), (0.38, 0.84), (0.28, 0.70)], 'col': PIEL, 'p': 'mano', 'liso': True},
                 {'t': 'linea', 'pts': [(0.36, 0.70), (0.48, 0.66), (0.60, 0.67)], 'w': 6, 'col': '#c48a5e', 'liso': True}],
        'trazos': [{'p': 'dedos', 'pic': [(0.68, 0.15), (0.60, 0.48), (0.50, 0.52), (0.40, 0.48), (0.32, 0.14)], 'kan': [(0.78, 0.10), (0.62, 0.13), (0.46, 0.16), (0.30, 0.18), (0.14, 0.20)], 'lp': False},
                   {'p': 'dedos', 'pic': [(0.12, 0.40), (0.30, 0.58), (0.50, 0.60), (0.70, 0.58), (0.86, 0.30)], 'kan': [(0.12, 0.40), (0.87, 0.40)], 'lp': False},
                   {'p': 'mano', 'pic': [(0.30, 0.80), (0.50, 0.84), (0.70, 0.80)], 'kan': [(0.05, 0.62), (0.95, 0.62)]},
                   {'p': 'dedos', 'pic': [(0.50, 0.06), (0.50, 0.50), (0.50, 0.96)], 'kan': [(0.50, 0.20), (0.50, 0.86), (0.27, 0.87)]}],
        'final': {'dedos': '#f6cf67', 'mano': '#e9e9ed'},
        'rotulos': {'dedos': {'t': 'cinco dedos', 'pos': (0.5, -0.07), 'a': [(3, 0)]}},
    },
    'pez': {   # 魚: un pez de la cabeza a la cola
        'ilus': [{'t': 'poli', 'pts': [(0.44, 0.66), (0.56, 0.66), (0.80, 0.96), (0.62, 0.88), (0.50, 0.80), (0.38, 0.88), (0.20, 0.96)], 'col': '#3d79c2', 'p': 'cola'},
                 {'t': 'poli', 'pts': [(0.22, 0.40), (0.08, 0.48), (0.22, 0.54)], 'col': '#3d79c2', 'p': 'cuerpo'},
                 {'t': 'poli', 'pts': [(0.78, 0.40), (0.92, 0.48), (0.78, 0.54)], 'col': '#3d79c2', 'p': 'cuerpo'},
                 {'t': 'poli', 'pts': [(0.50, 0.03), (0.70, 0.16), (0.80, 0.36), (0.76, 0.56), (0.60, 0.70), (0.40, 0.70), (0.24, 0.56), (0.20, 0.36), (0.30, 0.16)],
                  'col': '#5aa0e6', 'p': 'cuerpo', 'liso': True},
                 {'t': 'poli', 'pts': [(0.50, 0.03), (0.68, 0.14), (0.77, 0.29), (0.50, 0.31), (0.23, 0.29), (0.32, 0.14)], 'col': '#4c8fd6', 'p': 'cabeza', 'liso': True},
                 {'t': 'circ', 'c': (0.40, 0.17, 0.03), 'col': '#f2f2f6'}, {'t': 'circ', 'c': (0.40, 0.17, 0.015), 'col': '#141414'},
                 {'t': 'circ', 'c': (0.60, 0.17, 0.03), 'col': '#f2f2f6'}, {'t': 'circ', 'c': (0.60, 0.17, 0.015), 'col': '#141414'},
                 {'t': 'linea', 'pts': [(0.28, 0.48), (0.72, 0.48)], 'w': 6, 'col': '#8fc1f0', 'p': 'cuerpo'},
                 {'t': 'linea', 'pts': [(0.50, 0.33), (0.50, 0.66)], 'w': 6, 'col': '#8fc1f0', 'p': 'cuerpo'}],
        'trazos': [{'p': 'cabeza', 'pic': [(0.50, 0.04), (0.36, 0.12), (0.24, 0.26)], 'kan': [(0.32, 0.08), (0.20, 0.25), (0.09, 0.40)], 'lk': True},
                   {'p': 'cabeza', 'pic': [(0.50, 0.04), (0.66, 0.13), (0.76, 0.27)], 'kan': [(0.26, 0.20), (0.67, 0.17), (0.51, 0.30)]},
                   {'p': 'cuerpo', 'pic': [(0.24, 0.30), (0.20, 0.46), (0.26, 0.60)], 'kan': [(0.18, 0.29), (0.18, 0.67)]},
                   {'p': 'cuerpo', 'pic': [(0.24, 0.30), (0.50, 0.31), (0.76, 0.30), (0.80, 0.46), (0.74, 0.60)], 'kan': [(0.18, 0.29), (0.83, 0.29), (0.83, 0.67)]},
                   {'p': 'cuerpo', 'pic': [(0.50, 0.31), (0.50, 0.68)], 'kan': [(0.50, 0.29), (0.50, 0.67)]},
                   {'p': 'cuerpo', 'pic': [(0.22, 0.48), (0.78, 0.48)], 'kan': [(0.18, 0.47), (0.83, 0.47)]},
                   {'p': 'cuerpo', 'pic': [(0.30, 0.66), (0.70, 0.66)], 'kan': [(0.18, 0.67), (0.83, 0.67)]},
                   {'p': 'cola', 'pic': [(0.44, 0.70), (0.20, 0.95)], 'kan': [(0.25, 0.74), (0.09, 0.93)]},
                   {'p': 'cola', 'pic': [(0.47, 0.72), (0.40, 0.89)], 'kan': [(0.37, 0.75), (0.42, 0.93)]},
                   {'p': 'cola', 'pic': [(0.53, 0.72), (0.60, 0.89)], 'kan': [(0.58, 0.74), (0.65, 0.92)]},
                   {'p': 'cola', 'pic': [(0.56, 0.70), (0.80, 0.95)], 'kan': [(0.75, 0.73), (0.90, 0.93)]}],
        'final': {'cabeza': '#8fc1f0', 'cuerpo': '#e9e9ed', 'cola': '#8fc1f0'},
        'w': (24, 34),
        'rotulos': {'cabeza': {'t': 'la cabeza', 'pos': (0.5, -0.08), 'a': [(0, 0)]}, 'cola': {'t': 'la cola', 'pos': (0.5, 1.15), 'a': [(7, 1), (10, 1)]}},
    },
    'cruce': {   # 行: un cruce de caminos visto desde arriba
        'ilus': [{'t': 'rect', 'c': (0.0, 0.0, 1.0, 1.0), 'r': 0.04, 'col': '#3f7a4c'},
                 {'t': 'circ', 'c': (0.17, 0.17, 0.08), 'col': '#5fae6e'}, {'t': 'circ', 'c': (0.83, 0.83, 0.08), 'col': '#5fae6e'},
                 {'t': 'circ', 'c': (0.83, 0.16, 0.06), 'col': '#4c9a5c'}, {'t': 'circ', 'c': (0.16, 0.84, 0.06), 'col': '#4c9a5c'},
                 {'t': 'rect', 'c': (0.36, 0.0, 0.64, 1.0), 'r': 0.0, 'col': '#6b6f80', 'p': 'caminos'},
                 {'t': 'rect', 'c': (0.0, 0.36, 1.0, 0.64), 'r': 0.0, 'col': '#6b6f80', 'p': 'caminos'},
                 {'t': 'linea', 'pts': [(0.5, 0.04), (0.5, 0.28)], 'w': 8, 'col': '#f2c94c', 'p': 'caminos'},
                 {'t': 'linea', 'pts': [(0.5, 0.72), (0.5, 0.96)], 'w': 8, 'col': '#f2c94c', 'p': 'caminos'},
                 {'t': 'linea', 'pts': [(0.04, 0.5), (0.28, 0.5)], 'w': 8, 'col': '#f2c94c', 'p': 'caminos'},
                 {'t': 'linea', 'pts': [(0.72, 0.5), (0.96, 0.5)], 'w': 8, 'col': '#f2c94c', 'p': 'caminos'}],
        'trazos': [{'p': 'izq', 'pic': [(0.36, 0.02), (0.36, 0.36), (0.02, 0.36)], 'kan': [(0.32, 0.10), (0.20, 0.22), (0.07, 0.32)], 'lp': False},
                   {'p': 'izq', 'pic': [(0.36, 0.64), (0.02, 0.64)], 'kan': [(0.36, 0.30), (0.05, 0.63)]},
                   {'p': 'izq', 'pic': [(0.36, 0.64), (0.36, 0.98)], 'kan': [(0.25, 0.46), (0.25, 0.95)]},
                   {'p': 'der', 'pic': [(0.64, 0.02), (0.64, 0.36), (0.98, 0.36)], 'kan': [(0.43, 0.16), (0.65, 0.16), (0.88, 0.16)], 'lp': False},
                   {'p': 'der', 'pic': [(0.64, 0.64), (0.98, 0.64)], 'kan': [(0.37, 0.41), (0.94, 0.41)]},
                   {'p': 'der', 'pic': [(0.64, 0.64), (0.64, 0.98)], 'kan': [(0.73, 0.41), (0.73, 0.91), (0.52, 0.91)]}],
        'final': {'izq': '#b5abfc', 'der': '#8fd19a'},
        'rotulos': {'caminos': {'t': 'un cruce', 'pos': (0.5, 1.13), 'a': []}},
    },
    'cosecha': {   # 年: la espiga (禾) sobre una persona (人, que sólo daba el sonido)
        'ilus': [{'t': 'linea', 'pts': [(0.5, 0.78), (0.42, 0.96)], 'w': 28, 'col': PANTALON, 'p': 'persona'},
                 {'t': 'linea', 'pts': [(0.5, 0.78), (0.58, 0.96)], 'w': 28, 'col': '#5a6b8e', 'p': 'persona'},
                 {'t': 'linea', 'pts': [(0.5, 0.58), (0.5, 0.79)], 'w': 46, 'col': CAMISA, 'p': 'persona'},
                 {'t': 'linea', 'pts': [(0.5, 0.62), (0.38, 0.55), (0.40, 0.45)], 'w': 18, 'col': '#a59ae6', 'p': 'persona'},
                 {'t': 'linea', 'pts': [(0.5, 0.62), (0.62, 0.55), (0.60, 0.45)], 'w': 18, 'col': '#a59ae6', 'p': 'persona'},
                 {'t': 'circ', 'c': (0.5, 0.52, 0.06), 'col': PIEL, 'p': 'persona'},
                 {'t': 'linea', 'pts': [(0.5, 0.46), (0.5, 0.08)], 'w': 16, 'col': '#b8a04a', 'p': 'espiga'},
                 {'t': 'linea', 'pts': [(0.5, 0.30), (0.36, 0.24), (0.24, 0.30)], 'w': 12, 'col': '#8fbf5a', 'p': 'espiga', 'liso': True},
                 {'t': 'linea', 'pts': [(0.5, 0.36), (0.64, 0.30), (0.76, 0.36)], 'w': 12, 'col': '#8fbf5a', 'p': 'espiga', 'liso': True}]
                + [{'t': 'circ', 'c': (x, y, 0.026), 'col': '#f2c94c', 'p': 'espiga'} for x, y in
                   ((0.48, 0.06), (0.43, 0.045), (0.38, 0.05), (0.335, 0.075), (0.30, 0.11), (0.28, 0.155))],
        'trazos': [{'p': 'espiga', 'pic': [(0.50, 0.07), (0.40, 0.04), (0.30, 0.10), (0.27, 0.18)], 'kan': [(0.32, 0.07), (0.20, 0.25), (0.08, 0.43)], 'lk': True},
                   {'p': 'espiga', 'pic': [(0.24, 0.30), (0.36, 0.24), (0.50, 0.30)], 'kan': [(0.20, 0.20), (0.55, 0.20), (0.89, 0.20)]},
                   {'p': 'espiga', 'pic': [(0.50, 0.36), (0.64, 0.30), (0.76, 0.36)], 'kan': [(0.28, 0.42), (0.56, 0.42), (0.85, 0.42)]},
                   {'p': 'persona', 'pic': [(0.40, 0.45), (0.38, 0.55), (0.50, 0.62)], 'kan': [(0.32, 0.42), (0.32, 0.68)]},
                   {'p': 'persona', 'pic': [(0.42, 0.96), (0.50, 0.78), (0.58, 0.96)], 'kan': [(0.07, 0.68), (0.51, 0.68), (0.95, 0.68)], 'lp': False},
                   {'p': 'espiga', 'pic': [(0.50, 0.07), (0.50, 0.45), (0.50, 0.80)], 'kan': [(0.55, 0.20), (0.55, 0.95)]}],
        'final': {'espiga': '#f6cf67', 'persona': '#f4a3b0'},
        'rotulos': {'espiga': {'t': 'la espiga', 'pos': (0.5, -0.08), 'a': [(0, 0.5)]}, 'persona': {'t': 'el sonido', 'pos': (0.5, 1.13), 'a': [(4, 0.5)]}},
    },
    'amanecer': {   # 明: el sol que sale y la luna que todavía no se mete
        'ilus': ([{'t': 'rect', 'c': (0.0, 0.0, 1.0, 0.72), 'r': 0.04, 'col': '#2a3156'}]
                 + [{'t': 'circ', 'c': (x, y, r), 'col': '#c9cbe0'} for x, y, r in ((0.10, 0.10, 0.010), (0.45, 0.08, 0.012), (0.93, 0.62, 0.010), (0.40, 0.24, 0.008))]
                 + [{'t': 'circ', 'c': (0.27, 0.56, 0.20), 'col': '#7a4a3c', 'p': 'sol'}, {'t': 'circ', 'c': (0.27, 0.56, 0.15), 'col': '#f6cf67', 'p': 'sol'},
                    {'t': 'luna', 'ext': [_LUN(0.66, 0.08), _LUN(0.36, 0.16), _LUN(0.16, 0.50), _LUN(0.36, 0.84), _LUN(0.66, 0.92)],
                     'int': [_LUN(0.66, 0.08), _LUN(0.48, 0.28), _LUN(0.41, 0.50), _LUN(0.48, 0.72), _LUN(0.66, 0.92)], 'col': '#e9ecf5', 'p': 'luna'},
                    {'t': 'rect', 'c': (0.0, 0.71, 1.0, 1.0), 'r': 0.04, 'col': '#2f4a3a'},
                    {'t': 'linea', 'pts': [(0.0, 0.71), (1.0, 0.71)], 'w': 6, 'col': '#f2994a'}]),
        'trazos': [{'p': 'sol', 'pic': arco(0.27, 0.56, 0.15, 0.15, 270, 90, 16), 'kan': [(0.12, 0.13), (0.12, 0.77)], 'lp': False},
                   {'p': 'sol', 'pic': arco(0.27, 0.56, 0.15, 0.15, -90, 90, 16), 'kan': [(0.12, 0.13), (0.40, 0.13), (0.40, 0.74)], 'lp': False},
                   {'p': 'sol', 'pic': [(0.24, 0.56), (0.30, 0.56)], 'kan': [(0.12, 0.39), (0.40, 0.39)]},
                   {'p': 'sol', 'pic': [(0.05, 0.71), (0.49, 0.71)], 'kan': [(0.12, 0.73), (0.40, 0.73)]},
                   {'p': 'luna', 'pic': [_LUN(0.66, 0.08), _LUN(0.36, 0.16), _LUN(0.16, 0.50), _LUN(0.36, 0.84), _LUN(0.66, 0.92)],
                    'kan': [(0.58, 0.10), (0.58, 0.40), (0.57, 0.63), (0.40, 0.93)], 'lk': True},
                   {'p': 'luna', 'pic': [_LUN(0.66, 0.08), _LUN(0.48, 0.28), _LUN(0.41, 0.50), _LUN(0.48, 0.72), _LUN(0.66, 0.92)],
                    'kan': [(0.58, 0.10), (0.92, 0.10), (0.92, 0.87), (0.71, 0.91)]},
                   {'p': 'rayas', 'pic': [(0.70, 0.26), (0.72, 0.26)], 'kan': [(0.58, 0.38), (0.92, 0.38)], 'nace': True},
                   {'p': 'rayas', 'pic': [(0.70, 0.36), (0.72, 0.36)], 'kan': [(0.58, 0.61), (0.92, 0.61)], 'nace': True}],
        'final': {'sol': '#f6cf67', 'luna': '#e9ecf5', 'rayas': '#e9ecf5'},
        'rotulos': {'sol': {'t': 'el sol', 'pos': (0.27, 1.13), 'a': [(3, 0.5)]}, 'luna': {'t': 'la luna', 'pos': (0.75, 1.13), 'a': [(5, 1)]}},
    },
    'perro': {   # 犬: un perro de lado, mirando a la izquierda, con la cola larga
        'ilus': [{'t': 'linea', 'pts': [(0.10, 0.86), (0.90, 0.86)], 'w': 6, 'col': '#6b5a4a'},
                 {'t': 'linea', 'pts': [(0.30, 0.54), (0.28, 0.84)], 'w': 30, 'col': '#8a6040', 'p': 'perro'},
                 {'t': 'linea', 'pts': [(0.38, 0.54), (0.40, 0.84)], 'w': 30, 'col': '#8a6040', 'p': 'perro'},
                 {'t': 'linea', 'pts': [(0.62, 0.54), (0.62, 0.84)], 'w': 30, 'col': '#8a6040', 'p': 'perro'},
                 {'t': 'linea', 'pts': [(0.70, 0.54), (0.72, 0.84)], 'w': 30, 'col': '#8a6040', 'p': 'perro'},
                 {'t': 'linea', 'pts': [(0.74, 0.44), (0.84, 0.32), (0.86, 0.18)], 'w': 22, 'col': '#b98b5e', 'p': 'cola', 'liso': True},
                 {'t': 'elip', 'c': (0.50, 0.48, 0.26, 0.11), 'col': '#b98b5e', 'p': 'perro'},
                 {'t': 'linea', 'pts': [(0.30, 0.44), (0.24, 0.34)], 'w': 40, 'col': '#b98b5e', 'p': 'perro'},
                 {'t': 'circ', 'c': (0.22, 0.30, 0.09), 'col': '#b98b5e', 'p': 'perro'},
                 {'t': 'elip', 'c': (0.12, 0.34, 0.06, 0.04), 'col': '#c99a6a', 'p': 'perro'},
                 {'t': 'circ', 'c': (0.07, 0.33, 0.016), 'col': '#141414'},
                 {'t': 'poli', 'pts': [(0.22, 0.22), (0.30, 0.20), (0.30, 0.36)], 'col': '#8a6040', 'p': 'perro'},
                 {'t': 'circ', 'c': (0.18, 0.28, 0.013), 'col': '#141414'}],
        'trazos': [{'p': 'perro', 'pic': [(0.22, 0.40), (0.50, 0.37), (0.76, 0.40)], 'kan': [(0.08, 0.37), (0.93, 0.37)]},
                   {'p': 'perro', 'pic': [(0.22, 0.22), (0.24, 0.48), (0.30, 0.84)], 'kan': [(0.47, 0.07), (0.47, 0.40), (0.38, 0.62), (0.24, 0.79), (0.10, 0.90)], 'lk': True},
                   {'p': 'perro', 'pic': [(0.66, 0.56), (0.68, 0.70), (0.70, 0.84)], 'kan': [(0.49, 0.43), (0.63, 0.70), (0.92, 0.88)], 'lk': True},
                   {'p': 'cola', 'pic': [(0.76, 0.44), (0.84, 0.32), (0.86, 0.20)], 'kan': [(0.65, 0.12), (0.72, 0.20), (0.78, 0.27)]}],
        'final': {'perro': '#e0a96d', 'cola': '#f6cf67'},
        'rotulos': {'cola': {'t': 'la cola', 'pos': (0.82, -0.07), 'a': [(3, 1)]}},
    },
    'encima': {   # 上: una línea con una marca encima (指事)
        'ilus': [{'t': 'rect', 'c': (0.04, 0.78, 0.96, 0.88), 'r': 0.02, 'col': '#b98b5e', 'p': 'linea'},
                 {'t': 'circ', 'c': (0.5, 0.50, 0.09), 'col': '#e2445c', 'p': 'marca'},
                 {'t': 'circ', 'c': (0.47, 0.47, 0.025), 'col': '#f4a3b0', 'p': 'marca'}],
        'trazos': [{'p': 'marca', 'pic': [(0.50, 0.49), (0.50, 0.51)], 'kan': [(0.51, 0.09), (0.51, 0.85)], 'nace': True},
                   {'p': 'marca', 'pic': [(0.40, 0.50), (0.60, 0.50)], 'kan': [(0.53, 0.38), (0.86, 0.38)]},
                   {'p': 'linea', 'pic': [(0.05, 0.84), (0.50, 0.77), (0.95, 0.84)], 'kan': [(0.06, 0.83), (0.93, 0.83)]}],
        'final': {'marca': '#f4a3b0', 'linea': '#e9e9ed'},
        'rotulos': {'marca': {'t': 'la marca', 'pos': (0.5, -0.07), 'a': [(1, 0.5)]}, 'linea': {'t': 'la línea', 'pos': (0.5, 1.13), 'a': []}},
    },
    'adulto': {   # 大: una persona adulta de frente
        'ilus': frente_ilus(),
        'trazos': [{'p': 'brazos', 'pic': [(0.15, 0.41), (0.30, 0.35), (0.50, 0.29), (0.70, 0.35), (0.85, 0.41)], 'kan': [(0.07, 0.34), (0.93, 0.34)], 'lp': False},
                   {'p': 'persona', 'pic': [(0.50, 0.06), (0.50, 0.56), (0.38, 0.75), (0.28, 0.94)], 'kan': [(0.50, 0.07), (0.50, 0.37), (0.40, 0.62), (0.26, 0.79), (0.10, 0.90)], 'lk': True},
                   {'p': 'persona', 'pic': [(0.50, 0.56), (0.62, 0.75), (0.72, 0.94)], 'kan': [(0.52, 0.37), (0.65, 0.67), (0.92, 0.88)], 'lk': True}],
        'final': {'brazos': '#b5abfc', 'persona': '#f2f2f6'},
        'rotulos': {'persona': {'t': 'de frente', 'pos': (0.5, 1.13), 'a': []}},
    },
    'salida': {   # 出: un pie que sale de un hoyo
        'ilus': ([{'t': 'rect', 'c': (0.0, 0.58, 1.0, 1.0), 'r': 0.04, 'col': '#8a6a4f', 'p': 'hoyo'},
                  {'t': 'poli', 'pts': [(0.14, 0.58), (0.86, 0.58), (0.82, 0.92), (0.18, 0.92)], 'col': '#2a2230', 'p': 'hoyo'},
                  {'t': 'poli', 'pts': [(0.50, 0.18), (0.62, 0.24), (0.66, 0.40), (0.62, 0.58), (0.54, 0.70), (0.46, 0.70), (0.38, 0.58), (0.34, 0.40), (0.38, 0.24)],
                   'col': PIEL, 'p': 'pie', 'liso': True}]
                 + [{'t': 'circ', 'c': (x, y, r), 'col': PIEL, 'p': 'pie'} for x, y, r in
                    ((0.42, 0.12, 0.05), (0.53, 0.10, 0.04), (0.61, 0.12, 0.035), (0.67, 0.17, 0.03), (0.71, 0.23, 0.025))]),
        'trazos': [{'p': 'pie', 'pic': [(0.36, 0.20), (0.34, 0.40), (0.42, 0.60), (0.58, 0.62)], 'kan': [(0.19, 0.18), (0.19, 0.48), (0.81, 0.48)]},
                   {'p': 'pie', 'pic': [(0.50, 0.08), (0.50, 0.66)], 'kan': [(0.51, 0.07), (0.51, 0.85)]},
                   {'p': 'pie', 'pic': [(0.66, 0.20), (0.66, 0.42)], 'kan': [(0.81, 0.18), (0.81, 0.48)]},
                   {'p': 'hoyo', 'pic': [(0.14, 0.60), (0.18, 0.92), (0.82, 0.92)], 'kan': [(0.15, 0.59), (0.15, 0.85), (0.85, 0.85)], 'lp': False},
                   {'p': 'hoyo', 'pic': [(0.86, 0.60), (0.82, 0.92)], 'kan': [(0.85, 0.59), (0.85, 0.94)]}],
        'final': {'pie': '#f4a3b0', 'hoyo': '#e0a96d'},
        'rotulos': {'pie': {'t': 'un pie', 'pos': (0.5, -0.08), 'a': [(1, 0)]}, 'hoyo': {'t': 'un hoyo', 'pos': (0.5, 1.13), 'a': [(3, 0.6)]}},
    },
    'vaca': {   # 牛: la cabeza de una vaca, con cuernos y orejas
        'ilus': vaca_ilus(),
        'trazos': [{'p': 'cuernos', 'pic': [(0.16, 0.08), (0.20, 0.22), (0.30, 0.30), (0.42, 0.34)], 'kan': [(0.32, 0.13), (0.22, 0.33), (0.10, 0.48)], 'lk': True},
                   {'p': 'cuernos', 'pic': [(0.58, 0.34), (0.72, 0.30), (0.82, 0.20), (0.84, 0.08)], 'kan': [(0.20, 0.30), (0.52, 0.30), (0.85, 0.30)]},
                   {'p': 'orejas', 'pic': [(0.10, 0.46), (0.50, 0.44), (0.90, 0.46)], 'kan': [(0.07, 0.59), (0.93, 0.59)]},
                   {'p': 'cara', 'pic': [(0.50, 0.30), (0.50, 0.92)], 'kan': [(0.51, 0.05), (0.51, 0.95)]}],
        'final': {'cuernos': '#f6cf67', 'orejas': '#e0a96d', 'cara': '#e9e9ed'},
        'rotulos': {'cuernos': {'t': 'cuernos', 'pos': (0.5, -0.07), 'a': [(0, 0), (1, 1)]}, 'orejas': {'t': 'orejas', 'pos': (0.5, 1.13), 'a': []}},
    },
    'corazon': {   # 心: un corazón, el que late en el pecho
        'ilus': [{'t': 'linea', 'pts': [(0.36, 0.32), (0.30, 0.18)], 'w': 18, 'col': '#a8466a', 'p': 'corazon'},
                 {'t': 'linea', 'pts': [(0.58, 0.32), (0.64, 0.14)], 'w': 22, 'col': '#a8466a', 'p': 'corazon'},
                 {'t': 'linea', 'pts': [(0.44, 0.32), (0.44, 0.14), (0.56, 0.08)], 'w': 26, 'col': '#b8404f', 'p': 'corazon', 'liso': True},
                 {'t': 'poli', 'pts': [(0.50, 0.38), (0.60, 0.28), (0.76, 0.28), (0.84, 0.44), (0.76, 0.64), (0.50, 0.90), (0.24, 0.64), (0.16, 0.44), (0.24, 0.28), (0.40, 0.28)],
                  'col': '#d9576b', 'p': 'corazon', 'liso': True},
                 {'t': 'elip', 'c': (0.32, 0.44, 0.05, 0.03), 'col': '#e8778a', 'p': 'corazon'}],
        'trazos': [{'p': 'corazon', 'pic': [(0.24, 0.30), (0.17, 0.44), (0.24, 0.62)], 'kan': [(0.19, 0.40), (0.07, 0.78)]},
                   {'p': 'corazon', 'pic': [(0.40, 0.30), (0.30, 0.56), (0.50, 0.90), (0.72, 0.64), (0.76, 0.44)],
                    'kan': [(0.37, 0.24), (0.36, 0.62), (0.38, 0.80), (0.46, 0.88), (0.73, 0.87), (0.76, 0.65)]},
                   {'p': 'corazon', 'pic': [(0.44, 0.32), (0.44, 0.14), (0.56, 0.08)], 'kan': [(0.37, 0.11), (0.63, 0.26)]},
                   {'p': 'corazon', 'pic': [(0.66, 0.28), (0.80, 0.34), (0.84, 0.48)], 'kan': [(0.73, 0.38), (0.91, 0.73)]}],
        'final': {'corazon': '#f4a3b0'},
        'rotulos': {'corazon': {'t': 'un corazón', 'pos': (0.5, 1.13), 'a': []}},
    },
    'nariz': {   # 自: una nariz
        'ilus': [{'t': 'circ', 'c': (0.5, 0.56, 0.46), 'col': '#e0b48a'},
                 {'t': 'linea', 'pts': [(0.12, 0.30), (0.28, 0.27)], 'w': 10, 'col': '#5a3a2a'}, {'t': 'linea', 'pts': [(0.72, 0.27), (0.88, 0.30)], 'w': 10, 'col': '#5a3a2a'},
                 {'t': 'circ', 'c': (0.20, 0.37, 0.025), 'col': '#141414'}, {'t': 'circ', 'c': (0.80, 0.37, 0.025), 'col': '#141414'},
                 {'t': 'poli', 'pts': [(0.50, 0.10), (0.58, 0.22), (0.62, 0.52), (0.74, 0.74), (0.64, 0.86), (0.50, 0.82), (0.36, 0.86), (0.26, 0.74), (0.38, 0.52), (0.42, 0.22)],
                  'col': '#d39a6a', 'p': 'nariz', 'liso': True},
                 {'t': 'elip', 'c': (0.40, 0.80, 0.05, 0.025), 'col': '#5a3a2a', 'p': 'nariz'}, {'t': 'elip', 'c': (0.60, 0.80, 0.05, 0.025), 'col': '#5a3a2a', 'p': 'nariz'}],
        'trazos': [{'p': 'nariz', 'pic': [(0.50, 0.08), (0.44, 0.20)], 'kan': [(0.52, 0.06), (0.44, 0.21)]},
                   {'p': 'nariz', 'pic': [(0.42, 0.22), (0.38, 0.52), (0.26, 0.74)], 'kan': [(0.21, 0.20), (0.21, 0.94)]},
                   {'p': 'nariz', 'pic': [(0.42, 0.22), (0.58, 0.22), (0.62, 0.52), (0.74, 0.74)], 'kan': [(0.21, 0.20), (0.79, 0.20), (0.79, 0.94)]},
                   {'p': 'fosas', 'pic': [(0.30, 0.78), (0.40, 0.84), (0.48, 0.80)], 'kan': [(0.21, 0.44), (0.79, 0.44)]},
                   {'p': 'fosas', 'pic': [(0.52, 0.80), (0.60, 0.84), (0.70, 0.78)], 'kan': [(0.21, 0.63), (0.79, 0.63)]},
                   {'p': 'fosas', 'pic': [(0.36, 0.88), (0.64, 0.88)], 'kan': [(0.21, 0.87), (0.79, 0.87)]}],
        'final': {'nariz': '#e9e9ed', 'fosas': '#e0a96d'},
        'rotulos': {'nariz': {'t': 'la nariz', 'pos': (0.5, 1.13), 'a': [(5, 0.5)]}},
    },
    'granos': {   # 小: tres granitos
        'ilus': ([{'t': 'circ', 'c': (x, y, 0.012), 'col': '#6b5a4a'} for x, y in ((0.20, 0.80), (0.30, 0.86), (0.72, 0.84), (0.82, 0.78), (0.56, 0.88), (0.44, 0.82))]
                 + [{'t': 'elip', 'c': (x, y, 0.05, 0.085), 'col': '#e0c48a', 'p': 'granos'} for x, y in ((0.50, 0.42), (0.34, 0.60), (0.66, 0.60))]
                 + [{'t': 'elip', 'c': (x - 0.015, y - 0.03, 0.015, 0.03), 'col': '#f2e6c8', 'p': 'granos'} for x, y in ((0.50, 0.42), (0.34, 0.60), (0.66, 0.60))]),
        'trazos': [{'p': 'granos', 'pic': [(0.50, 0.34), (0.50, 0.50)], 'kan': [(0.50, 0.10), (0.50, 0.85), (0.30, 0.90)]},
                   {'p': 'granos', 'pic': [(0.35, 0.53), (0.33, 0.67)], 'kan': [(0.29, 0.30), (0.10, 0.72)]},
                   {'p': 'granos', 'pic': [(0.65, 0.53), (0.67, 0.67)], 'kan': [(0.71, 0.27), (0.92, 0.72)]}],
        'final': {'granos': '#f6cf67'},
        'w': (34, 44),
        'rotulos': {'granos': {'t': 'tres granitos', 'pos': (0.5, 1.13), 'a': [(1, 1), (2, 1)]}},
    },
    'mirar': {   # 見: una persona arrodillada con un ojo enorme encima
        'ilus': [{'t': 'linea', 'pts': [(0.10, 0.96), (0.90, 0.96)], 'w': 6, 'col': '#6b5a4a'},
                 {'t': 'linea', 'pts': [(0.64, 0.82), (0.34, 0.92)], 'w': 32, 'col': '#5a6b8e', 'p': 'persona'},
                 {'t': 'linea', 'pts': [(0.40, 0.72), (0.64, 0.80)], 'w': 40, 'col': PANTALON, 'p': 'persona'},
                 {'t': 'linea', 'pts': [(0.44, 0.48), (0.40, 0.72)], 'w': 56, 'col': CAMISA, 'p': 'persona'},
                 {'t': 'linea', 'pts': [(0.44, 0.54), (0.58, 0.66), (0.70, 0.66)], 'w': 22, 'col': '#a59ae6', 'p': 'persona'},
                 {'t': 'circ', 'c': (0.72, 0.66, 0.025), 'col': PIEL, 'p': 'persona'},
                 {'t': 'luna', 'ext': [(0.18, 0.28), (0.34, 0.14), (0.50, 0.10), (0.66, 0.14), (0.82, 0.28)],
                  'int': [(0.18, 0.28), (0.34, 0.42), (0.50, 0.46), (0.66, 0.42), (0.82, 0.28)], 'col': '#f2f2f6', 'p': 'ojo'},
                 {'t': 'circ', 'c': (0.50, 0.28, 0.10), 'col': '#7a5233', 'p': 'ojo'}, {'t': 'circ', 'c': (0.50, 0.28, 0.05), 'col': '#141414', 'p': 'ojo'},
                 {'t': 'circ', 'c': (0.53, 0.25, 0.018), 'col': '#ffffff'},
                 {'t': 'linea', 'pts': [(0.18, 0.28), (0.34, 0.14), (0.50, 0.10), (0.66, 0.14), (0.82, 0.28)], 'w': 10, 'col': '#2b2b38', 'liso': True}],
        'trazos': [{'p': 'ojo', 'pic': [(0.18, 0.28), (0.34, 0.42), (0.50, 0.46), (0.66, 0.42), (0.82, 0.28)], 'kan': [(0.24, 0.12), (0.24, 0.59)]},
                   {'p': 'ojo', 'pic': [(0.18, 0.28), (0.34, 0.14), (0.50, 0.10), (0.66, 0.14), (0.82, 0.28)], 'kan': [(0.24, 0.12), (0.76, 0.12), (0.76, 0.59)]},
                   {'p': 'ojo', 'pic': arco(0.50, 0.28, 0.10, 0.10, 180, 360), 'kan': [(0.24, 0.28), (0.76, 0.28)], 'lp': False},
                   {'p': 'ojo', 'pic': arco(0.50, 0.28, 0.10, 0.10, 180, 0), 'kan': [(0.24, 0.43), (0.76, 0.43)], 'lp': False},
                   {'p': 'persona', 'pic': [(0.40, 0.47), (0.48, 0.47)], 'kan': [(0.24, 0.59), (0.76, 0.59)]},
                   {'p': 'persona', 'pic': [(0.44, 0.48), (0.40, 0.72), (0.34, 0.92)], 'kan': [(0.37, 0.60), (0.35, 0.76), (0.12, 0.93)], 'lk': True},
                   {'p': 'persona', 'pic': [(0.44, 0.62), (0.64, 0.80), (0.74, 0.84)], 'kan': [(0.60, 0.60), (0.60, 0.87), (0.65, 0.92), (0.87, 0.90), (0.91, 0.72)]}],
        'final': {'ojo': '#e9e9ed', 'persona': '#f4a3b0'},
        'w': (26, 38),
        'rotulos': {'ojo': {'t': 'un ojo', 'pos': (0.5, -0.07), 'a': [(1, 0.5)]}, 'persona': {'t': 'arrodillada', 'pos': (0.5, 1.13), 'a': [(5, 1)]}},
    },
    'trigo': {   # 来 (來): una planta de trigo, con la espiga arriba y las raíces abajo
        'ilus': ([{'t': 'rect', 'c': (0.0, 0.82, 1.0, 1.0), 'r': 0.03, 'col': '#4a3a2e', 'p': 'raices'}]
                 + [{'t': 'linea', 'pts': pts, 'w': 10, 'col': '#b98b5e', 'p': 'raices'} for pts in
                    ([(0.5, 0.82), (0.40, 0.90), (0.30, 0.97)], [(0.5, 0.82), (0.60, 0.90), (0.70, 0.97)], [(0.5, 0.84), (0.5, 0.97)])]
                 + [{'t': 'linea', 'pts': [(0.5, 0.82), (0.5, 0.08)], 'w': 16, 'col': '#b8a04a', 'p': 'tallo'}]
                 + [{'t': 'linea', 'pts': pts, 'w': 14, 'col': '#8fbf5a', 'p': 'hojas', 'liso': True} for pts in
                    ([(0.5, 0.36), (0.36, 0.26), (0.22, 0.32)], [(0.5, 0.36), (0.64, 0.26), (0.78, 0.32)],
                     [(0.5, 0.56), (0.32, 0.50), (0.14, 0.60)], [(0.5, 0.56), (0.68, 0.50), (0.86, 0.60)])]
                 + [{'t': 'linea', 'pts': pts, 'w': 4, 'col': '#e8c25a', 'p': 'espiga'} for pts in ([(0.46, 0.10), (0.38, 0.02)], [(0.54, 0.10), (0.62, 0.02)])]
                 + [{'t': 'circ', 'c': (x, y, 0.028), 'col': '#f2c94c', 'p': 'espiga'} for x, y in
                    ((0.50, 0.06), (0.46, 0.10), (0.54, 0.10), (0.46, 0.15), (0.54, 0.15), (0.46, 0.20), (0.54, 0.20))]),
        'trazos': [{'p': 'espiga', 'pic': [(0.40, 0.12), (0.50, 0.04), (0.60, 0.12)], 'kan': [(0.13, 0.21), (0.87, 0.21)], 'lp': False},
                   {'p': 'hojas', 'pic': [(0.22, 0.32), (0.36, 0.26), (0.48, 0.36)], 'kan': [(0.22, 0.29), (0.32, 0.47)]},
                   {'p': 'hojas', 'pic': [(0.78, 0.32), (0.64, 0.26), (0.52, 0.36)], 'kan': [(0.73, 0.29), (0.63, 0.49)]},
                   {'p': 'hojas', 'pic': [(0.14, 0.60), (0.32, 0.50), (0.50, 0.56), (0.68, 0.50), (0.86, 0.60)], 'kan': [(0.07, 0.53), (0.93, 0.53)]},
                   {'p': 'tallo', 'pic': [(0.50, 0.04), (0.50, 0.82)], 'kan': [(0.49, 0.05), (0.49, 0.95)]},
                   {'p': 'raices', 'pic': [(0.50, 0.82), (0.40, 0.90), (0.30, 0.97)], 'kan': [(0.47, 0.53), (0.30, 0.73), (0.07, 0.88)], 'lk': True},
                   {'p': 'raices', 'pic': [(0.50, 0.82), (0.60, 0.90), (0.70, 0.97)], 'kan': [(0.53, 0.53), (0.70, 0.73), (0.93, 0.87)], 'lk': True}],
        'final': {'espiga': '#f6cf67', 'hojas': '#8fd19a', 'tallo': '#e9e9ed', 'raices': '#e0a96d'},
        'rotulos': {'espiga': {'t': 'la espiga', 'pos': (0.5, -0.08), 'a': [(0, 0.5)]}, 'raices': {'t': 'raíces', 'pos': (0.5, 1.15), 'a': [(5, 1), (6, 1)]}},
    },
    'pajaro': {   # 鳥: un pájaro de lado, con la cola larga colgando
        'ilus': [{'t': 'rect', 'c': (0.04, 0.90, 0.96, 0.95), 'r': 0.02, 'col': '#7a5233'},
                 {'t': 'linea', 'pts': [(0.72, 0.62), (0.84, 0.80), (0.88, 0.92)], 'w': 18, 'col': '#3d79c2', 'p': 'cola', 'liso': True},
                 {'t': 'linea', 'pts': [(0.76, 0.60), (0.92, 0.74), (0.98, 0.84)], 'w': 18, 'col': '#3d79c2', 'p': 'cola', 'liso': True},
                 {'t': 'linea', 'pts': [(0.42, 0.66), (0.40, 0.90)], 'w': 8, 'col': '#e0a96d'}, {'t': 'linea', 'pts': [(0.50, 0.66), (0.52, 0.90)], 'w': 8, 'col': '#e0a96d'},
                 {'t': 'poli', 'pts': [(0.30, 0.18), (0.44, 0.10), (0.56, 0.18), (0.58, 0.36), (0.74, 0.46), (0.92, 0.54), (0.84, 0.64), (0.56, 0.68), (0.34, 0.64), (0.26, 0.42)],
                  'col': '#5aa0e6', 'p': 'cuerpo', 'liso': True},
                 {'t': 'circ', 'c': (0.42, 0.22, 0.12), 'col': '#5aa0e6', 'p': 'cabeza'},
                 {'t': 'poli', 'pts': [(0.31, 0.19), (0.14, 0.25), (0.31, 0.29)], 'col': '#f2994a', 'p': 'cabeza'},
                 {'t': 'circ', 'c': (0.38, 0.20, 0.025), 'col': '#141414'}, {'t': 'circ', 'c': (0.385, 0.19, 0.008), 'col': '#ffffff'},
                 {'t': 'poli', 'pts': [(0.44, 0.42), (0.66, 0.42), (0.86, 0.56), (0.60, 0.60)], 'col': '#3d79c2', 'p': 'cuerpo', 'liso': True}],
        'trazos': [{'p': 'cabeza', 'pic': [(0.44, 0.10), (0.40, 0.16)], 'kan': [(0.47, 0.05), (0.41, 0.14)]},
                   {'p': 'cabeza', 'pic': [(0.30, 0.18), (0.26, 0.42), (0.32, 0.64)], 'kan': [(0.17, 0.18), (0.17, 0.625)]},
                   {'p': 'cabeza', 'pic': [(0.30, 0.18), (0.44, 0.10), (0.56, 0.18), (0.58, 0.36)], 'kan': [(0.17, 0.18), (0.77, 0.18), (0.77, 0.40)]},
                   {'p': 'cabeza', 'pic': [(0.34, 0.25), (0.46, 0.25)], 'kan': [(0.17, 0.29), (0.77, 0.29)]},
                   {'p': 'cabeza', 'pic': [(0.30, 0.36), (0.58, 0.36)], 'kan': [(0.17, 0.40), (0.77, 0.40)]},
                   {'p': 'cuerpo', 'pic': [(0.30, 0.48), (0.60, 0.44), (0.92, 0.54)], 'kan': [(0.17, 0.51), (0.95, 0.51)]},
                   {'p': 'cola', 'pic': [(0.32, 0.64), (0.70, 0.66), (0.88, 0.80), (0.88, 0.92)], 'kan': [(0.17, 0.625), (0.88, 0.625), (0.86, 0.88), (0.80, 0.92), (0.66, 0.91)]},
                   {'p': 'patas', 'pic': [(0.42, 0.70), (0.40, 0.90)], 'kan': [(0.13, 0.69), (0.06, 0.90)]},
                   {'p': 'patas', 'pic': [(0.50, 0.70), (0.52, 0.90)], 'kan': [(0.33, 0.69), (0.37, 0.88)]},
                   {'p': 'cola', 'pic': [(0.74, 0.62), (0.84, 0.80)], 'kan': [(0.47, 0.67), (0.57, 0.85)]},
                   {'p': 'cola', 'pic': [(0.78, 0.60), (0.94, 0.76)], 'kan': [(0.64, 0.67), (0.75, 0.79)]}],
        'final': {'cabeza': '#8fc1f0', 'cuerpo': '#e9e9ed', 'cola': '#b5abfc', 'patas': '#e0a96d'},
        'w': (22, 32),
        'rotulos': {'cabeza': {'t': 'la cabeza', 'pos': (0.5, -0.08), 'a': [(0, 0)]}, 'cola': {'t': 'la cola', 'pos': (0.5, 1.15), 'a': [(6, 1)]}},
    },
    'cortar': {   # 分: algo partido en dos (八) y el cuchillo (刀)
        'ilus': [{'t': 'poli', 'pts': [(0.46, 0.06), (0.34, 0.10), (0.24, 0.22), (0.26, 0.36), (0.38, 0.42), (0.44, 0.40)], 'col': '#f2994a', 'p': 'mitades', 'liso': True},
                 {'t': 'linea', 'pts': [(0.46, 0.07), (0.44, 0.40)], 'w': 10, 'col': '#f6cf67', 'p': 'mitades'},
                 {'t': 'poli', 'pts': [(0.54, 0.06), (0.66, 0.10), (0.76, 0.22), (0.74, 0.36), (0.62, 0.42), (0.56, 0.40)], 'col': '#f2994a', 'p': 'mitades', 'liso': True},
                 {'t': 'linea', 'pts': [(0.54, 0.07), (0.56, 0.40)], 'w': 10, 'col': '#f6cf67', 'p': 'mitades'},
                 {'t': 'rect', 'c': (0.08, 0.62, 0.36, 0.74), 'r': 0.03, 'col': '#7a5233', 'p': 'cuchillo'},
                 {'t': 'poli', 'pts': [(0.36, 0.60), (0.90, 0.60), (0.80, 0.72), (0.36, 0.76)], 'col': '#c9cbe0', 'p': 'cuchillo'},
                 {'t': 'linea', 'pts': [(0.36, 0.755), (0.80, 0.715)], 'w': 6, 'col': '#9aa2b6', 'p': 'cuchillo'}],
        'trazos': [{'p': 'mitades', 'pic': [(0.44, 0.08), (0.30, 0.16), (0.24, 0.30)], 'kan': [(0.37, 0.10), (0.27, 0.32), (0.07, 0.53)], 'lk': True},
                   {'p': 'mitades', 'pic': [(0.56, 0.08), (0.70, 0.16), (0.76, 0.30)], 'kan': [(0.58, 0.09), (0.73, 0.32), (0.93, 0.50)], 'lk': True},
                   {'p': 'cuchillo', 'pic': [(0.36, 0.60), (0.90, 0.60), (0.80, 0.72), (0.36, 0.76)], 'kan': [(0.22, 0.47), (0.76, 0.47), (0.73, 0.83), (0.47, 0.87)], 'lp': False},
                   {'p': 'cuchillo', 'pic': [(0.36, 0.68), (0.22, 0.68), (0.08, 0.68)], 'kan': [(0.47, 0.47), (0.40, 0.73), (0.10, 0.94)], 'lk': True}],
        'final': {'mitades': '#f6cf67', 'cuchillo': '#e9e9ed'},
        'rotulos': {'mitades': {'t': 'en dos', 'pos': (0.5, -0.08), 'a': [(0, 0), (1, 0)]}, 'cuchillo': {'t': 'cuchillo', 'pos': (0.5, 1.13), 'a': [(2, 0.6)]}},
    },
    'espaldas': {   # 北: dos personas de espaldas
        'ilus': [{'t': 'linea', 'pts': [(0.32, 0.62), (0.26, 0.94)], 'w': 30, 'col': PANTALON, 'p': 'personas'},
                 {'t': 'linea', 'pts': [(0.32, 0.62), (0.36, 0.94)], 'w': 30, 'col': '#5a6b8e', 'p': 'personas'},
                 {'t': 'linea', 'pts': [(0.33, 0.24), (0.32, 0.63)], 'w': 54, 'col': CAMISA, 'p': 'personas'},
                 {'t': 'linea', 'pts': [(0.32, 0.30), (0.20, 0.40), (0.10, 0.40)], 'w': 22, 'col': '#a59ae6', 'p': 'personas'},
                 {'t': 'circ', 'c': (0.09, 0.40, 0.025), 'col': PIEL, 'p': 'personas'},
                 {'t': 'circ', 'c': (0.32, 0.14, 0.075), 'col': PIEL, 'p': 'personas'},
                 {'t': 'linea', 'pts': [(0.28, 0.08), (0.36, 0.07), (0.40, 0.14)], 'w': 20, 'col': '#2b2b38', 'p': 'personas', 'liso': True},
                 {'t': 'linea', 'pts': [(0.68, 0.62), (0.74, 0.94)], 'w': 30, 'col': PANTALON, 'p': 'personas'},
                 {'t': 'linea', 'pts': [(0.68, 0.62), (0.64, 0.94)], 'w': 30, 'col': '#5a6b8e', 'p': 'personas'},
                 {'t': 'linea', 'pts': [(0.67, 0.24), (0.68, 0.63)], 'w': 54, 'col': '#e0789a', 'p': 'personas'},
                 {'t': 'linea', 'pts': [(0.68, 0.30), (0.80, 0.40), (0.90, 0.40)], 'w': 22, 'col': '#f4a3b0', 'p': 'personas'},
                 {'t': 'circ', 'c': (0.91, 0.40, 0.025), 'col': PIEL, 'p': 'personas'},
                 {'t': 'circ', 'c': (0.68, 0.14, 0.075), 'col': PIEL, 'p': 'personas'},
                 {'t': 'linea', 'pts': [(0.72, 0.08), (0.64, 0.07), (0.60, 0.14)], 'w': 20, 'col': '#2b2b38', 'p': 'personas', 'liso': True}],
        'trazos': [{'p': 'izq', 'pic': [(0.32, 0.08), (0.32, 0.94)], 'kan': [(0.35, 0.08), (0.35, 0.93)]},
                   {'p': 'izq', 'pic': [(0.10, 0.40), (0.32, 0.32)], 'kan': [(0.07, 0.35), (0.32, 0.35)]},
                   {'p': 'izq', 'pic': [(0.26, 0.94), (0.32, 0.62)], 'kan': [(0.07, 0.77), (0.32, 0.65)]},
                   {'p': 'der', 'pic': [(0.90, 0.40), (0.68, 0.32)], 'kan': [(0.89, 0.29), (0.60, 0.47)]},
                   {'p': 'der', 'pic': [(0.68, 0.08), (0.68, 0.62), (0.74, 0.94)], 'kan': [(0.60, 0.08), (0.60, 0.83), (0.70, 0.87), (0.88, 0.86), (0.91, 0.66)]}],
        'final': {'izq': '#b5abfc', 'der': '#f4a3b0'},
        'rotulos': {'personas': {'t': 'de espaldas', 'pos': (0.5, 1.13), 'a': []}},
    },
    'monton': {   # 土: un montón de tierra sobre el suelo
        'ilus': [{'t': 'rect', 'c': (0.0, 0.86, 1.0, 1.0), 'r': 0.03, 'col': '#4a3a2e', 'p': 'suelo'},
                 {'t': 'linea', 'pts': [(0.0, 0.86), (1.0, 0.86)], 'w': 8, 'col': '#8a6a4f', 'p': 'suelo'},
                 {'t': 'poli', 'pts': [(0.50, 0.20), (0.62, 0.40), (0.72, 0.62), (0.78, 0.86), (0.22, 0.86), (0.28, 0.62), (0.38, 0.40)], 'col': '#9a7454', 'p': 'monton', 'liso': True}]
                + [{'t': 'circ', 'c': (x, y, r), 'col': '#7a5a3c', 'p': 'monton'} for x, y, r in ((0.44, 0.56, 0.02), (0.58, 0.68, 0.025), (0.40, 0.76, 0.018), (0.54, 0.44, 0.015))],
        'trazos': [{'p': 'monton', 'pic': [(0.24, 0.84), (0.36, 0.42), (0.50, 0.20), (0.64, 0.42), (0.76, 0.84)], 'kan': [(0.14, 0.36), (0.50, 0.36), (0.86, 0.36)]},
                   {'p': 'monton', 'pic': [(0.50, 0.50), (0.50, 0.52)], 'kan': [(0.51, 0.07), (0.51, 0.85)], 'nace': True},
                   {'p': 'suelo', 'pic': [(0.02, 0.86), (0.98, 0.86)], 'kan': [(0.07, 0.85), (0.93, 0.85)]}],
        'final': {'monton': '#e0a96d', 'suelo': '#e9e9ed'},
        'rotulos': {'monton': {'t': 'tierra', 'pos': (0.5, -0.06), 'a': [(0, 0.5)]}, 'suelo': {'t': 'el suelo', 'pos': (0.5, 1.13), 'a': [(2, 0.5)]}},
    },
    'madre': {   # 母: la mujer arrodillada de 女, con dos puntos
        'ilus': [{'t': 'linea', 'pts': [(0.30, 0.79), (0.66, 0.81)], 'w': 34, 'col': '#a8466a', 'p': 'mujer'},
                 {'t': 'linea', 'pts': [(0.57, 0.60), (0.30, 0.72)], 'w': 44, 'col': '#c85a7c', 'p': 'mujer'},
                 {'t': 'linea', 'pts': [(0.55, 0.24), (0.57, 0.60)], 'w': 64, 'col': '#c85a7c', 'p': 'mujer'},
                 {'t': 'linea', 'pts': [(0.55, 0.30), (0.45, 0.42), (0.34, 0.50)], 'w': 22, 'col': '#e0789a', 'p': 'mujer'},
                 {'t': 'linea', 'pts': [(0.30, 0.43), (0.45, 0.50), (0.56, 0.47)], 'w': 22, 'col': '#e0789a', 'p': 'mujer'},
                 {'t': 'circ', 'c': (0.33, 0.47, 0.03), 'col': PIEL, 'p': 'mujer'},
                 {'t': 'circ', 'c': (0.53, 0.14, 0.072), 'col': PIEL},
                 {'t': 'circ', 'c': (0.60, 0.09, 0.05), 'col': '#2b2b38'},
                 {'t': 'linea', 'pts': [(0.46, 0.11), (0.53, 0.06), (0.60, 0.12)], 'w': 18, 'col': '#2b2b38'},
                 {'t': 'circ', 'c': (0.59, 0.35, 0.03), 'col': '#e2445c', 'p': 'puntos'},
                 {'t': 'circ', 'c': (0.59, 0.52, 0.03), 'col': '#e2445c', 'p': 'puntos'}],
        'trazos': [{'p': 'mujer', 'pic': [(0.40, 0.66), (0.30, 0.72)], 'kan': [(0.20, 0.13), (0.13, 0.87)]},
                   {'p': 'mujer', 'pic': [(0.46, 0.10), (0.56, 0.24), (0.57, 0.60), (0.66, 0.81)], 'kan': [(0.20, 0.13), (0.82, 0.13), (0.78, 0.85), (0.70, 0.91), (0.55, 0.89)]},
                   {'p': 'puntos', 'pic': [(0.58, 0.33), (0.60, 0.37)], 'kan': [(0.38, 0.22), (0.60, 0.39)]},
                   {'p': 'mujer', 'pic': [(0.34, 0.50), (0.45, 0.42), (0.55, 0.30)], 'kan': [(0.05, 0.44), (0.95, 0.44)]},
                   {'p': 'puntos', 'pic': [(0.58, 0.50), (0.60, 0.54)], 'kan': [(0.35, 0.50), (0.59, 0.69)]},
                   {'p': 'mujer', 'pic': [(0.30, 0.43), (0.45, 0.50), (0.56, 0.47)], 'kan': [(0.17, 0.76), (0.92, 0.76)]}],
        'final': {'mujer': '#f2f2f6', 'puntos': '#f4a3b0'},
        'rotulos': {'puntos': {'t': 'dos puntos', 'pos': (0.82, -0.07), 'a': [(2, 1), (4, 1)]}},
    },
    'torre': {   # 高: una torre alta para vigilar
        'ilus': [{'t': 'linea', 'pts': [(0.0, 0.97), (1.0, 0.97)], 'w': 6, 'col': '#6b5a4a'},
                 {'t': 'rect', 'c': (0.14, 0.52, 0.86, 0.97), 'r': 0.02, 'col': '#b98b5e', 'p': 'torre'},
                 {'t': 'poli', 'pts': [(0.38, 0.97), (0.38, 0.74), (0.50, 0.66), (0.62, 0.74), (0.62, 0.97)], 'col': '#2a2230', 'p': 'torre'},
                 {'t': 'rect', 'c': (0.26, 0.28, 0.74, 0.50), 'r': 0.02, 'col': '#c99a6a', 'p': 'torre'},
                 {'t': 'rect', 'c': (0.42, 0.33, 0.58, 0.45), 'r': 0.01, 'col': '#2a2230', 'p': 'torre'},
                 {'t': 'poli', 'pts': [(0.04, 0.29), (0.50, 0.09), (0.96, 0.29)], 'col': '#a8466a', 'p': 'torre'},
                 {'t': 'linea', 'pts': [(0.50, 0.02), (0.50, 0.11)], 'w': 12, 'col': '#e0a96d', 'p': 'torre'}],
        'trazos': [{'p': 'techo', 'pic': [(0.50, 0.02), (0.50, 0.11)], 'kan': [(0.52, 0.05), (0.52, 0.20)]},
                   {'p': 'techo', 'pic': [(0.04, 0.29), (0.50, 0.09), (0.96, 0.29)], 'kan': [(0.07, 0.18), (0.50, 0.18), (0.93, 0.18)], 'lp': False},
                   {'p': 'torre', 'pic': [(0.26, 0.28), (0.26, 0.50)], 'kan': [(0.23, 0.28), (0.23, 0.50)]},
                   {'p': 'torre', 'pic': [(0.26, 0.28), (0.74, 0.28), (0.74, 0.50)], 'kan': [(0.23, 0.28), (0.76, 0.28), (0.76, 0.48)], 'lp': False},
                   {'p': 'torre', 'pic': [(0.26, 0.50), (0.74, 0.50)], 'kan': [(0.23, 0.47), (0.76, 0.47)]},
                   {'p': 'torre', 'pic': [(0.14, 0.52), (0.14, 0.97)], 'kan': [(0.11, 0.57), (0.11, 0.95)]},
                   {'p': 'torre', 'pic': [(0.14, 0.52), (0.86, 0.52), (0.86, 0.97)], 'kan': [(0.11, 0.57), (0.87, 0.57), (0.87, 0.87), (0.73, 0.92)], 'lp': False},
                   {'p': 'puerta', 'pic': [(0.38, 0.74), (0.38, 0.97)], 'kan': [(0.30, 0.64), (0.30, 0.87)]},
                   {'p': 'puerta', 'pic': [(0.38, 0.74), (0.50, 0.66), (0.62, 0.74), (0.62, 0.97)], 'kan': [(0.30, 0.64), (0.69, 0.64), (0.69, 0.82)], 'lp': False},
                   {'p': 'puerta', 'pic': [(0.38, 0.97), (0.62, 0.97)], 'kan': [(0.30, 0.82), (0.69, 0.82)]}],
        'final': {'techo': '#f4a3b0', 'torre': '#e0a96d', 'puerta': '#e9e9ed'},
        'w': (24, 34),
        'rotulos': {'torre': {'t': 'una torre', 'pos': (0.5, 1.13), 'a': []}},
    },
    'depie': {   # 立: la persona de 大 de pie sobre el suelo
        'ilus': frente_ilus(_T9) + [{'t': 'rect', 'c': (0.02, 0.87, 0.98, 0.93), 'r': 0.02, 'col': '#8a6a4f', 'p': 'suelo'}],
        'trazos': [{'p': 'persona', 'pic': [_T9(0.5, 0.06), _T9(0.5, 0.56)], 'kan': [(0.50, 0.08), (0.50, 0.23)]},
                   {'p': 'persona', 'pic': [_T9(0.15, 0.41), _T9(0.5, 0.29), _T9(0.85, 0.41)], 'kan': [(0.10, 0.28), (0.90, 0.28)], 'lp': False},
                   {'p': 'persona', 'pic': [_T9(0.5, 0.56), _T9(0.38, 0.75), _T9(0.28, 0.94)], 'kan': [(0.25, 0.37), (0.35, 0.77)]},
                   {'p': 'persona', 'pic': [_T9(0.5, 0.56), _T9(0.62, 0.75), _T9(0.72, 0.94)], 'kan': [(0.73, 0.36), (0.58, 0.80)]},
                   {'p': 'suelo', 'pic': [(0.02, 0.90), (0.98, 0.90)], 'kan': [(0.06, 0.84), (0.94, 0.84)]}],
        'final': {'persona': '#f2f2f6', 'suelo': '#e0a96d'},
        'rotulos': {'suelo': {'t': 'el suelo', 'pos': (0.5, 1.13), 'a': [(4, 0.5)]}},
    },
    'mitad': {   # 半: separar (八) y una vaca (牛)
        'ilus': (vaca_ilus(_VAC, 0.72, 'vaca')
                 + [{'t': 'linea', 'pts': [(0.5, 0.30), (0.5, 0.98)], 'w': 8, 'col': '#e2445c', 'p': 'vaca'},
                    {'t': 'linea', 'pts': [(0.42, 0.22), (0.28, 0.06)], 'w': 22, 'col': '#e2445c', 'p': 'separar'},
                    {'t': 'linea', 'pts': [(0.58, 0.22), (0.72, 0.06)], 'w': 22, 'col': '#e2445c', 'p': 'separar'}]),
        'trazos': [{'p': 'separar', 'pic': [(0.30, 0.06), (0.42, 0.22)], 'kan': [(0.22, 0.13), (0.33, 0.34)]},
                   {'p': 'separar', 'pic': [(0.70, 0.06), (0.58, 0.22)], 'kan': [(0.82, 0.13), (0.69, 0.34)]},
                   {'p': 'vaca', 'pic': [_VAC(0.16, 0.08), _VAC(0.30, 0.30), _VAC(0.50, 0.34), _VAC(0.70, 0.30), _VAC(0.84, 0.08)], 'kan': [(0.13, 0.43), (0.87, 0.43)]},
                   {'p': 'vaca', 'pic': [_VAC(0.10, 0.46), _VAC(0.50, 0.44), _VAC(0.90, 0.46)], 'kan': [(0.07, 0.63), (0.93, 0.63)]},
                   {'p': 'vaca', 'pic': [_VAC(0.50, 0.30), _VAC(0.50, 0.95)], 'kan': [(0.49, 0.06), (0.49, 0.94)]}],
        'final': {'separar': '#f4a3b0', 'vaca': '#e9e9ed'},
        'rotulos': {'separar': {'t': 'separar', 'pos': (0.5, -0.07), 'a': [(0, 0), (1, 0)]}, 'vaca': {'t': 'una vaca', 'pos': (0.5, 1.13), 'a': []}},
    },
    'comida': {   # 食: una boca abierta sobre un plato lleno de comida
        'ilus': [{'t': 'poli', 'pts': [(0.12, 0.32), (0.50, 0.05), (0.88, 0.32), (0.50, 0.22)], 'col': '#d9576b', 'p': 'boca'},
                 {'t': 'poli', 'pts': [(0.20, 0.46), (0.80, 0.46), (0.68, 0.68), (0.32, 0.68)], 'col': '#b98b5e', 'p': 'comida'},
                 {'t': 'linea', 'pts': [(0.24, 0.52), (0.76, 0.52)], 'w': 8, 'col': '#8a6a4f', 'p': 'comida'},
                 {'t': 'poli', 'pts': [(0.24, 0.46), (0.30, 0.38), (0.40, 0.33), (0.50, 0.31), (0.60, 0.33), (0.70, 0.38), (0.76, 0.46)], 'col': '#f2f2f6', 'p': 'comida', 'liso': True},
                 {'t': 'rect', 'c': (0.45, 0.68, 0.55, 0.86), 'r': 0.0, 'col': '#9a7454', 'p': 'comida'},
                 {'t': 'rect', 'c': (0.28, 0.86, 0.72, 0.92), 'r': 0.02, 'col': '#9a7454', 'p': 'comida'}],
        'trazos': [{'p': 'boca', 'pic': [(0.50, 0.05), (0.30, 0.19), (0.12, 0.32)], 'kan': [(0.49, 0.06), (0.30, 0.27), (0.05, 0.43)], 'lk': True},
                   {'p': 'boca', 'pic': [(0.50, 0.05), (0.70, 0.19), (0.88, 0.32)], 'kan': [(0.51, 0.06), (0.73, 0.23), (0.96, 0.37)], 'lk': True},
                   {'p': 'boca', 'pic': [(0.50, 0.17), (0.50, 0.23)], 'kan': [(0.49, 0.23), (0.49, 0.32)]},
                   {'p': 'comida', 'pic': [(0.20, 0.46), (0.26, 0.58), (0.32, 0.68)], 'kan': [(0.27, 0.35), (0.27, 0.86)]},
                   {'p': 'comida', 'pic': [(0.24, 0.46), (0.40, 0.33), (0.60, 0.33), (0.76, 0.46), (0.68, 0.68)], 'kan': [(0.27, 0.35), (0.725, 0.35), (0.725, 0.62)]},
                   {'p': 'comida', 'pic': [(0.20, 0.46), (0.80, 0.46)], 'kan': [(0.27, 0.48), (0.725, 0.48)]},
                   {'p': 'comida', 'pic': [(0.32, 0.68), (0.68, 0.68)], 'kan': [(0.27, 0.62), (0.725, 0.62)]},
                   {'p': 'comida', 'pic': [(0.28, 0.90), (0.72, 0.90)], 'kan': [(0.13, 0.86), (0.55, 0.82)]},
                   {'p': 'comida', 'pic': [(0.50, 0.70), (0.50, 0.86)], 'kan': [(0.85, 0.63), (0.63, 0.78)]},
                   {'p': 'comida', 'pic': [(0.60, 0.86), (0.64, 0.90)], 'kan': [(0.57, 0.75), (0.93, 0.92)], 'nace': True}],
        'final': {'boca': '#f4a3b0', 'comida': '#e9e9ed'},
        'w': (24, 34),
        'rotulos': {'boca': {'t': 'una boca', 'pos': (0.5, -0.08), 'a': [(0, 0)]}, 'comida': {'t': 'comida', 'pos': (0.5, 1.13), 'a': [(7, 0.5)]}},
    },
    'delante': {   # 先: un pie (止) delante de una persona (儿)
        'ilus': ([{'t': 'poli', 'pts': [(0.50, 0.12), (0.60, 0.16), (0.64, 0.28), (0.60, 0.40), (0.54, 0.46), (0.46, 0.46), (0.40, 0.40), (0.36, 0.28), (0.40, 0.16)],
                   'col': PIEL, 'p': 'pie', 'liso': True}]
                 + [{'t': 'circ', 'c': (x, y, r), 'col': PIEL, 'p': 'pie'} for x, y, r in
                    ((0.42, 0.07, 0.035), (0.50, 0.05, 0.03), (0.57, 0.06, 0.027), (0.63, 0.09, 0.023), (0.67, 0.13, 0.02))]
                 + [{'t': 'linea', 'pts': [(0.47, 0.78), (0.36, 0.96)], 'w': 26, 'col': PANTALON, 'p': 'persona'},
                    {'t': 'linea', 'pts': [(0.47, 0.78), (0.60, 0.96)], 'w': 26, 'col': '#5a6b8e', 'p': 'persona'},
                    {'t': 'linea', 'pts': [(0.48, 0.62), (0.47, 0.79)], 'w': 40, 'col': CAMISA, 'p': 'persona'},
                    {'t': 'linea', 'pts': [(0.48, 0.66), (0.38, 0.76)], 'w': 16, 'col': '#a59ae6', 'p': 'persona'},
                    {'t': 'linea', 'pts': [(0.48, 0.66), (0.58, 0.74)], 'w': 16, 'col': '#a59ae6', 'p': 'persona'},
                    {'t': 'circ', 'c': (0.48, 0.56, 0.05), 'col': PIEL, 'p': 'persona'}]),
        'trazos': [{'p': 'pie', 'pic': [(0.40, 0.16), (0.36, 0.28)], 'kan': [(0.28, 0.10), (0.13, 0.43)]},
                   {'p': 'pie', 'pic': [(0.38, 0.07), (0.50, 0.04), (0.66, 0.11)], 'kan': [(0.22, 0.26), (0.86, 0.26)]},
                   {'p': 'pie', 'pic': [(0.50, 0.12), (0.50, 0.46)], 'kan': [(0.51, 0.05), (0.51, 0.50)]},
                   {'p': 'pie', 'pic': [(0.40, 0.44), (0.50, 0.48), (0.60, 0.44)], 'kan': [(0.07, 0.50), (0.93, 0.50)]},
                   {'p': 'persona', 'pic': [(0.48, 0.56), (0.47, 0.78), (0.36, 0.96)], 'kan': [(0.35, 0.52), (0.32, 0.73), (0.08, 0.92)], 'lk': True},
                   {'p': 'persona', 'pic': [(0.47, 0.78), (0.60, 0.96)], 'kan': [(0.59, 0.52), (0.59, 0.88), (0.67, 0.92), (0.85, 0.90), (0.90, 0.72)]}],
        'final': {'pie': '#f4a3b0', 'persona': '#e9e9ed'},
        'rotulos': {'pie': {'t': 'un pie', 'pos': (0.5, -0.08), 'a': [(2, 0)]}, 'persona': {'t': 'una persona', 'pos': (0.5, 1.13), 'a': []}},
    },
    'mazo': {   # 午: un mazo (杵) para machacar el grano
        'ilus': [{'t': 'poli', 'pts': [(0.20, 0.72), (0.80, 0.72), (0.70, 0.98), (0.30, 0.98)], 'col': '#7a5233', 'p': 'mortero'},
                 {'t': 'elip', 'c': (0.5, 0.74, 0.25, 0.03), 'col': '#f2e6c8', 'p': 'mortero'},
                 {'t': 'linea', 'pts': [(0.18, 0.72), (0.82, 0.72)], 'w': 14, 'col': '#8a6040', 'p': 'mortero'},
                 {'t': 'linea', 'pts': [(0.50, 0.26), (0.50, 0.78)], 'w': 34, 'col': '#9a7454', 'p': 'mazo'},
                 {'t': 'rect', 'c': (0.36, 0.04, 0.64, 0.28), 'r': 0.05, 'col': '#b98b5e', 'p': 'mazo'},
                 {'t': 'rect', 'c': (0.42, 0.50, 0.58, 0.56), 'r': 0.01, 'col': '#6b4a2f', 'p': 'mazo'}],
        'trazos': [{'p': 'mazo', 'pic': [(0.38, 0.06), (0.37, 0.28)], 'kan': [(0.32, 0.07), (0.23, 0.30), (0.11, 0.45)], 'lk': True},
                   {'p': 'mazo', 'pic': [(0.38, 0.06), (0.62, 0.06)], 'kan': [(0.20, 0.22), (0.85, 0.22)]},
                   {'p': 'mazo', 'pic': [(0.36, 0.53), (0.64, 0.53)], 'kan': [(0.07, 0.54), (0.93, 0.54)]},
                   {'p': 'mazo', 'pic': [(0.50, 0.28), (0.50, 0.78)], 'kan': [(0.51, 0.22), (0.51, 0.95)]}],
        'final': {'mazo': '#e0a96d'},
        'rotulos': {'mazo': {'t': 'un mazo', 'pos': (0.5, -0.08), 'a': [(1, 0.5)]}, 'mortero': {'t': 'mortero', 'pos': (0.5, 1.13), 'a': []}},
    },
    'fogata': {   # 赤: grande (大) arriba y fuego (火) abajo
        'ilus': frente_ilus(_ARR, 0.5, 'grande') + fuego_ilus(_FUE, 'fuego', '#e2445c', '#f07b3f'),
        'trazos': [{'p': 'grande', 'pic': [_ARR(0.15, 0.41), _ARR(0.5, 0.29), _ARR(0.85, 0.41)], 'kan': [(0.16, 0.22), (0.84, 0.22)], 'lp': False},
                   {'p': 'grande', 'pic': [_ARR(0.5, 0.06), _ARR(0.5, 0.56)], 'kan': [(0.49, 0.05), (0.49, 0.42)]},
                   {'p': 'grande', 'pic': [_ARR(0.28, 0.94), _ARR(0.5, 0.56), _ARR(0.72, 0.94)], 'kan': [(0.07, 0.42), (0.50, 0.42), (0.93, 0.42)], 'lp': False},
                   {'p': 'fuego', 'pic': [_FUE(0.19, 0.34), _FUE(0.14, 0.60), _FUE(0.22, 0.84)], 'kan': [(0.25, 0.52), (0.19, 0.66), (0.11, 0.78)], 'lk': True},
                   {'p': 'fuego', 'pic': [_FUE(0.5, 0.06), _FUE(0.38, 0.36), _FUE(0.28, 0.66), _FUE(0.36, 0.88)], 'kan': [(0.40, 0.43), (0.40, 0.63), (0.33, 0.80), (0.19, 0.93)], 'lk': True},
                   {'p': 'fuego', 'pic': [_FUE(0.5, 0.06), _FUE(0.62, 0.36), _FUE(0.72, 0.66), _FUE(0.64, 0.88)], 'kan': [(0.60, 0.43), (0.60, 0.87), (0.57, 0.92), (0.43, 0.93)]},
                   {'p': 'fuego', 'pic': [_FUE(0.81, 0.34), _FUE(0.86, 0.60), _FUE(0.78, 0.84)], 'kan': [(0.72, 0.52), (0.80, 0.65), (0.87, 0.78)]}],
        'final': {'grande': '#e9e9ed', 'fuego': '#ff7a8a'},
        'rotulos': {'grande': {'t': 'grande', 'pos': (0.5, -0.07), 'a': []}, 'fuego': {'t': 'fuego', 'pos': (0.5, 1.13), 'a': [(4, 1)]}},
    },
    'huella': {   # 止: un pie, o su huella, con los dedos hacia arriba
        'ilus': ([{'t': 'poli', 'pts': [(0.48, 0.26), (0.62, 0.30), (0.68, 0.46), (0.64, 0.66), (0.58, 0.86), (0.48, 0.94), (0.38, 0.88), (0.34, 0.68), (0.34, 0.46), (0.38, 0.32)],
                   'col': PIEL, 'p': 'pie', 'liso': True},
                  {'t': 'elip', 'c': (0.40, 0.62, 0.04, 0.12), 'col': '#c99064', 'p': 'pie'}]
                 + [{'t': 'circ', 'c': (x, y, r), 'col': PIEL, 'p': 'pie'} for x, y, r in
                    ((0.42, 0.17, 0.065), (0.54, 0.14, 0.05), (0.63, 0.17, 0.042), (0.70, 0.22, 0.036), (0.75, 0.29, 0.03))]),
        'trazos': [{'p': 'pie', 'pic': [(0.44, 0.10), (0.46, 0.40), (0.48, 0.90)], 'kan': [(0.53, 0.08), (0.53, 0.84)]},
                   {'p': 'pie', 'pic': [(0.54, 0.14), (0.66, 0.20), (0.75, 0.29)], 'kan': [(0.53, 0.40), (0.87, 0.40)]},
                   {'p': 'pie', 'pic': [(0.36, 0.36), (0.34, 0.60), (0.38, 0.86)], 'kan': [(0.26, 0.30), (0.26, 0.84)]},
                   {'p': 'pie', 'pic': [(0.36, 0.90), (0.48, 0.95), (0.60, 0.90)], 'kan': [(0.07, 0.84), (0.92, 0.84)]}],
        'final': {'pie': '#f4a3b0'},
        'rotulos': {'pie': {'t': 'un pie', 'pos': (0.5, 1.13), 'a': []}},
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
    n = len(r['kanji'])   # tres (木 林 森) o dos (上 下), centrados
    for i, (kj, lect, es) in enumerate(r['kanji']):
        a = 1 if i == 0 else entra(v, t1 if i == 1 else t2, 0.4)
        if a <= 0:
            continue
        cx = W / 2 + (i - (n - 1) / 2) * 335; cy = 760
        brillo = 0.55 if i == 0 else 1
        d.text((cx, cy), kj, font=_fuente(MINCHO, 230), fill=mezcla(fondo, mezcla(P['fondo'], P['tinta'], brillo), a), anchor='mm')
        d.text((cx, 990), lect, font=_fuente(GOTICA, 58), fill=mezcla(fondo, P['tinta2'], a), anchor='ms')
        d.text((cx, 1075), es, font=av('demi', 52), fill=mezcla(fondo, P['acento300'], a), anchor='ms')
        if r.get('notas'):   # una nota por kanji (la marca arriba, la marca abajo)
            mixto(d, (cx, 1170), r['notas'][i], 'demi', 40, mezcla(fondo, P['tinta4'], a), 'm')
        else:
            d.text((cx, 1170), '木 × ' + ['1', '2', '3'][i], font=_fuente(GOTICA, 40), fill=mezcla(fondo, P['tinta4'], a), anchor='ms')
    return im


# -------------------------------------------------------- pilotos de cuatro series nuevas (17-dic-2026)
# Adrián eligió cuatro ideas («del 1 al 4 por ahora»): «¿Cómo se lee?», «Falsos amigos», «Contadores» y
# «Onomatopeyas». Un piloto de cada una, para que las vea antes de hacer tandas: mismo estilo que las otras dos, texto
# escrito a mano y contenido del banco de jlptest y de JMdict. Sus guiones van a temas/piloto-<serie>.json, fuera de
# los índices (no se publican), y no cambian nada de «diferencias» ni de «kanji».
PILOTOS = [
    {
        'clave': 'piloto-lectura', 'serie': 'lectura', 'titulo': '¿Cómo se lee?', 'nivel': 'N5',
        'fuente': 'banco de jlptest: 大人 (606, おとな, N5), 今日 (1172, きょう) y 果物 (1272, くだもの); los tres, lecturas de la '
                  'palabra entera (熟字訓) del 付表 del 常用漢字表',
        'palabra': '大人', 'lectura': 'おとな', 'significado': 'adulto', 'pistas': [['大', 'grande'], ['人', 'persona']],
        'sueltas': [['大', 'おお・ダイ'], ['人', 'ひと・ジン']],
        'ej': '{大人[おとな]}に なったら、 日本[にほん]に 住[す]みたいです。', 'es': 'Cuando sea adulto, quiero vivir en Japón.',
        'otros': [['今日', 'きょう', 'hoy'], ['果物', 'くだもの', 'fruta']],
        'escenas': [
            {'lamina': 'lec-pregunta', 'dur': 7.8,
             'voces': [{'texto': 'Esta palabra no se lee como imaginas.', 'despues': 0.25}, {'texto': '¿Cómo se lee?'}]},
            {'lamina': 'lec-respuesta',
             'voces': [{'texto': 'おとな。', **JA, 'despues': 0.35}, {'texto': 'Significa adulto.', 'despues': 0.3},
                       {'texto': 'Es una lectura especial: aquí no se lee kanji por kanji.'}]},
            {'lamina': 'lec-ejemplo',
             'voces': [{'texto': 'おとなに なったら、にほんに すみたいです。', **JA, 'despues': 0.4},
                       {'texto': 'Pasa igual con hoy,', 'despues': 0.1}, {'texto': 'きょう。', **JA, 'despues': 0.3},
                       {'texto': 'y con fruta,', 'despues': 0.1}, {'texto': 'くだもの。', **JA}]},
            {'lamina': 'lec-comenta', 'voz': '¿Le atinaste, o te equivocaste? Dinos en los comentarios.'},
        ],
        'lema': '¿Preparas el JLPT?',
        'final': '¿Preparas el JLPT? Practica gratis en jota ele pe test punto org.',
        'pie': ('¿Cómo se lee? 大人\n\n'
                'No se lee como imaginas: se lee おとな (otona), y significa «adulto».\n\n'
                'Es una lectura especial: aquí no sirve leer kanji por kanji, porque la palabra entera tiene su propia lectura.\n\n'
                '大人(おとな)になったら、日本(にほん)に住(す)みたいです。 Cuando sea adulto, quiero vivir en Japón.\n\n'
                'Pasa igual con 今日 (きょう), «hoy», y con 果物 (くだもの), «fruta».\n\n'
                '¿Le atinaste o te equivocaste? Dinos en los comentarios. ¿Preparas el JLPT? Practica gratis en jlptest.org\n\n'
                '#AprenderJapones #JLPT #N5 #kanji #日本語 #jlptest'),
    },
    {
        'clave': 'piloto-falsos', 'serie': 'falsos', 'titulo': 'Falsos amigos', 'nivel': 'N3',
        'fuente': 'banco de jlptest: バイキング (900017, N3), «el bufé libre»; JMdict: バイキング «buffet; smorgasbord»; el origen, '
                  'ja.wikipedia.org/wiki/食べ放題 y notas de prensa del hotel (rurubu.jp/andmore/article/8263): el 1-ago-1958 el '
                  'hotel abrió el primer bufé de Japón, al estilo de la スモーガスボード escandinava, y el nombre «インペリアルバイキング» salió '
                  'de un concurso interno inspirado en el banquete de una película de vikingos de entonces',
        'palabra': 'バイキング', 'parece': 'vikingo', 'es_jp': 'bufé libre', 'nota_es': 'pagas una vez y comes lo que quieras',
        'ej': 'ホテルの 朝[あさ]ご飯[はん]は<わ> {バイキング}です。', 'es': 'El desayuno del hotel es bufé libre.',
        'escenas': [
            {'lamina': 'fal', 'modo': 'parece',
             'voces': [{'texto': 'En japonés, vikingo también es algo que te puedes comer:', 'despues': 0.2},
                       {'texto': 'バイキング。', **JA, 'despues': 0.5}]},
            {'lamina': 'fal', 'modo': 'es',
             'voces': [{'texto': 'En un restaurante, es el bufé libre:', 'despues': 0.2}, {'texto': 'pagas una vez, y comes todo lo que quieras.'}]},
            {'lamina': 'fal-ejemplo',
             'voces': [{'texto': 'ホテルの あさごはんは バイキングです。', **JA, 'despues': 0.3}, {'texto': 'El desayuno del hotel es bufé libre.'}]},
            {'lamina': 'fal-origen',
             'voces': [{'texto': '¿Y por qué vikingo?', 'despues': 0.25},
                       {'texto': 'En mil novecientos cincuenta y ocho, un hotel de Tokio abrió el primer bufé de Japón, al estilo escandinavo.',
                        'despues': 0.2},
                       {'texto': 'Y el nombre salió de una película de vikingos de esos días, con un banquete enorme.'}]},
            {'lamina': 'fal-remate',
             'voces': [{'texto': 'Así que, si te invitan a un', 'despues': 0.05}, {'texto': 'バイキング、', **JA, 'despues': 0.2},
                       {'texto': 'no vas a pelear:', 'despues': 0.15}, {'texto': 'vas a comer.'}]},
        ],
        'lema': '¿Conocías este significado?',
        'final': '¿Conocías este significado? Hay más curiosidades en jota ele pe test punto org.',
        'pie': ('Falsos amigos: バイキング\n\n'
                'En japonés, バイキング es «vikingo»… y también algo que te puedes comer. En un restaurante, バイキング es el bufé libre: '
                'pagas una vez y comes todo lo que quieras.\n\n'
                'ホテルの朝(あさ)ご飯(はん)はバイキングです。 El desayuno del hotel es bufé libre.\n\n'
                '¿Y por qué «vikingo»? En 1958, un hotel de Tokio abrió el primer bufé de Japón, al estilo escandinavo, y el nombre '
                'salió de una película de vikingos de esos días, con un banquete enorme.\n\n'
                'Así que, si te invitan a un バイキング, no vas a pelear: vas a comer.\n\n'
                '¿Conocías este significado? Más curiosidades del japonés en jlptest.org\n\n'
                '#AprenderJapones #JLPT #N3 #日本語 #jlptest'),
    },
    {
        'clave': 'piloto-contadores', 'serie': 'contadores', 'titulo': 'Contadores', 'nivel': 'N5',
        'fuente': 'banco de jlptest: 鉛筆 (482), 一本 (913363, いっぽん), 傘 (828); lecturas de 本 del 1 al 10 y 何本 (なんぼん) según JMdict',
        'pregunta': '¿3 lápices?', 'reto': '¿8 botellas?', 'respuesta': '鉛筆[えんぴつ]が {三本[さんぼん]}', 'traduccion': 'tres lápices',
        'cuenta': [['1', 'いっぽん'], ['2', 'にほん'], ['3', 'さんぼん'], ['4', 'よんほん'], ['5', 'ごほん'],
                   ['6', 'ろっぽん'], ['7', 'ななほん'], ['8', 'はっぽん'], ['9', 'きゅうほん'], ['10', 'じゅっぽん']],
        'escenas': [
            {'lamina': 'con-pregunta', 'dur': 8.6,
             'voces': [{'texto': 'Un lápiz y una persona no se cuentan igual.', 'despues': 0.2},
                       {'texto': '¿Cómo dices tres lápices?'}]},
            {'lamina': 'con-respuesta',
             'voces': [{'texto': 'えんぴつが さんぼん。', **JA, 'despues': 0.35}, {'texto': 'Hon cuenta cosas largas y delgadas:', 'despues': 0.15},
                       {'texto': 'lápices,', 'despues': 0.1}, {'texto': 'botellas,', 'despues': 0.1}, {'texto': 'paraguas.'}]},
            {'lamina': 'con-tabla',
             'voces': ([{'texto': 'Ojo, que el sonido cambia:', 'despues': 0.2}]
                       + [{'texto': r + '。', **JA, 'despues': 0.05} for r in ('いっぽん', 'にほん', 'さんぼん', 'よんほん', 'ごほん',
                                                                            'ろっぽん', 'ななほん', 'はっぽん', 'きゅうほん', 'じゅっぽん')]
                       + [{'texto': '¿Cuántos?', 'despues': 0.1}, {'texto': 'なんぼん。', **JA}])},
            {'lamina': 'con-reto',
             'voces': [{'texto': 'Y ahora, un reto:', 'despues': 0.15}, {'texto': '¿cómo dices ocho botellas?', 'despues': 0.25},
                       {'texto': 'Respóndelo en los comentarios.'}]},
        ],
        'final': 'Más japonés en jota ele pe test punto org.',
        'pie': ('Contadores: 本 (ほん)\n\n'
                'En japonés, un lápiz y una persona no se cuentan igual. ¿Cómo dices 3 lápices? 鉛筆(えんぴつ)が三本(さんぼん).\n\n'
                '本 cuenta cosas largas y delgadas: lápices, botellas, paraguas. Pero ojo, el sonido cambia con el número:\n'
                '1 いっぽん · 2 にほん · 3 さんぼん · 4 よんほん · 5 ごほん\n'
                '6 ろっぽん · 7 ななほん · 8 はっぽん · 9 きゅうほん · 10 じゅっぽん\n'
                '¿Cuántos? なんぼん\n\n'
                'Reto: ¿cómo dices «8 botellas»? Respóndelo en los comentarios.\n\n'
                'Guárdalo para repasar. Más japonés en jlptest.org\n\n'
                '#AprenderJapones #JLPT #N5 #日本語 #jlptest'),
    },
    {
        'clave': 'piloto-onomatopeyas', 'serie': 'onomatopeyas', 'titulo': 'Onomatopeyas', 'nivel': 'N2',
        'fuente': 'banco de jlptest: どきどき (3325, N2), «palpitar, latir (rápido)»; JMdict: どきどき «thump-thump; pit-a-pat; with a '
                  'pounding heart», わくわく «excited; thrilled; with a fluttering heart»',
        'palabra': 'ドキドキ', 'significado': 'el corazón late fuerte', 'motivos': ['por nervios', 'por emoción', 'cuando alguien te gusta'],
        'ej': '試験[しけん]の 前[まえ]は<わ> いつも {ドキドキ} します。', 'es': 'Antes de un examen, siempre me pongo nervioso.',
        'otra': ['ワクワク', 'como antes de un viaje'],
        'escenas': [
            {'lamina': 'ono-gancho', 'dur': 6.6,
             'voces': [{'texto': '¿Mariposas en el estómago?', 'despues': 0.25}, {'texto': 'En japonés, tu corazón hace:', 'despues': 0.15},
                       {'texto': 'ドキドキ。', **JA, 'despues': 0.6}]},
            {'lamina': 'ono-significa',
             'voces': [{'texto': 'Es el corazón que late fuerte:', 'despues': 0.15}, {'texto': 'por nervios,', 'despues': 0.1},
                       {'texto': 'por emoción,', 'despues': 0.1}, {'texto': 'o cuando ves a alguien que te gusta.'}]},
            {'lamina': 'ono-ejemplo',
             'voces': [{'texto': 'しけんの まえわ いつも ドキドキ します。', **JA, 'despues': 0.3},
                       {'texto': 'Antes de un examen, siempre me pongo nervioso.', 'despues': 0.4},
                       {'texto': 'En cambio, la ilusión por algo bueno que viene, como un viaje, es:', 'despues': 0.15},
                       {'texto': 'ワクワク。', **JA}]},
        ],
        'lema': '¿Cuál aprendemos después?',
        'final': '¿Qué onomatopeya aprendemos después? Dinos en los comentarios.',
        'pie': ('Onomatopeyas: ドキドキ\n\n'
                '¿Mariposas en el estómago? En japonés, tu corazón hace ドキドキ (dokidoki): es el corazón que late fuerte, por nervios, '
                'por emoción o cuando ves a alguien que te gusta.\n\n'
                '試験(しけん)の前(まえ)はいつもドキドキします。 Antes de un examen, siempre me pongo nervioso.\n\n'
                'En cambio, ワクワク (wakuwaku) es la ilusión por algo bueno que viene, como un viaje.\n\n'
                '¿Qué onomatopeya aprendemos después? Dinos en los comentarios. Más expresiones japonesas en jlptest.org\n\n'
                '#AprenderJapones #JLPT #N2 #日本語 #jlptest'),
    },
]


def guion_piloto(p):
    datos = {k: v for k, v in p.items() if k not in ('escenas', 'pie', 'final', 'fuente', 'lema')}
    escenas = [dict(e) for e in p['escenas']] + [{'final': True, 'voz': p['final']}]
    # el cierre cambia con la serie (pregunta, reto o «guárdalo»), para que no se repita igual en todos
    return {'serie': p['serie'], 'p': datos, 'marca': marca(p.get('lema', 'Guárdalo para repasar'), 'Vocabulario del N5 al N1, gratis'),
            'escenas': escenas, 'pie': p['pie']}


def pilotos():
    for p in PILOTOS:
        g = guion_piloto(p)
        g.update({'salida': os.path.join(MP4, p['clave'] + '.mp4'), 'voz': 'es-US-Chirp3-HD-Aoede', 'idioma': 'es-US', 'bpm': 88,
                  'colores': COLORES, 'laminas': os.path.abspath(__file__), 'recortar': True, 'nivel': p['nivel'],
                  'fuente_contenido': p['fuente']})
        json.dump(g, open(os.path.join(SAL, p['clave'] + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def suave_capa(im, zona, dibuja, S3=3):
    """Dibuja a 3x en una capa y la pega suavizada: dibuja(dc, T, S3), con T(x, y) en píxeles del cuadro."""
    from PIL import Image, ImageDraw
    x0, y0, x1, y1 = zona
    capa = Image.new('RGBA', ((x1 - x0) * S3, (y1 - y0) * S3), (0, 0, 0, 0)); dc = ImageDraw.Draw(capa)
    dibuja(dc, lambda x, y: ((x - x0) * S3, (y - y0) * S3), S3)
    capa = capa.resize((x1 - x0, y1 - y0), Image.LANCZOS)
    im.paste(capa, (x0, y0), capa)


def apaga(c, a):
    """Un color que entra desde el fondo (a: 0 → 1)."""
    return mezcla(P['fondo'], c if not isinstance(c, str) else rgb(c), max(0.0, min(1.0, a)))


def cuenta_atras(im, cx, cy, v, t0, r=105):
    """3-2-1 dentro de un anillo que se vacía; empieza en t0 (segundos de la voz)."""
    if v < t0:
        return
    k = min(v - t0, 2.999); n = 3 - int(k); resto = 1 - (k - int(k))
    def dib(dc, T, S):
        x, y = T(cx, cy)
        dc.ellipse([x - r * S, y - r * S, x + r * S, y + r * S], outline=rgb(P['linea']), width=14 * S)
        dc.arc([x - r * S, y - r * S, x + r * S, y + r * S], -90, -90 + 360 * resto, fill=rgb(P['acento']), width=14 * S)
        dc.text((x, y + 4 * S), str(n), font=av('heavy', 120 * S), fill=rgb(P['tinta']), anchor='mm')
    suave_capa(im, (int(cx - r - 20), int(cy - r - 20), int(cx + r + 20), int(cy + r + 20)), dib)


def tarjeta_ejemplo(d, W, y0, ej, es, color, titulo='Ejemplo'):
    """Una tarjeta con una frase con furigana (lo de {} resaltado) y su traducción; crece si hacen falta dos renglones.
    Devuelve dónde acaba."""
    x0, x1 = 60, W - 60
    t = 80
    while t > 60 and ancho_ruby(d, ej, t) > W - 200:
        t -= 2
    dos = ancho_ruby(d, ej, t) > W - 200
    if dos:
        t = 64
    f = av('medium', 48); lineas = partir(d, es, f, W - 220)
    base = y0 + (235 if not dos else 205)
    abajo = base + (round(t * 1.75) if dos else 0) + 95 + 58 * (len(lineas) - 1) + 55
    d.rounded_rectangle([x0, y0, x1, abajo], 36, fill=rgb(P['tarjeta']), outline=rgb(color), width=5)
    d.text((x0 + 44, y0 + 78), titulo, font=av('bold', 46), fill=rgb(color), anchor='ls')
    yb = frase_ruby(d, W / 2, base, ej, t, rgb(P['tinta']), rgb(color), ancho_max=W - 200)
    y = yb + 95
    for linea_ in lineas:
        d.text((W / 2, y), linea_, font=f, fill=rgb(P['tinta2']), anchor='ms'); y += 58
    return abajo


def chip_txt(d, cx, y, txt, tam, fondo, color, a=1.0, pad=34, alto=None):
    """Un rótulo en píldora, centrado en cx, con su base en y."""
    w = ancho_mixto(d, txt, 'demi', tam) + 2 * pad; alto = alto or round(tam * 1.7)
    d.rounded_rectangle([cx - w / 2, y - alto * 0.72, cx + w / 2, y + alto * 0.28], alto / 2, fill=apaga(fondo, a))
    mixto(d, (cx, y), txt, 'demi', tam, apaga(color, a), 'm')


# --- «¿Cómo se lee?»
def lam_lec_pregunta(e, g, f, dur, W, H):
    from PIL import Image, ImageDraw
    p = g['p']; v, ts = tiempos(e, f, dur)
    im = Image.new('RGB', (W, H), rgb(P['fondo'])); d = ImageDraw.Draw(im)
    cabecera(d, W, p['titulo'], p['nivel'])
    d.text((W / 2, 640), p['palabra'], font=_fuente(MINCHO, 340), fill=rgb(P['tinta']), anchor='mm')
    a = entra(v, ts[0][1] - 0.6) if ts else 1   # las pistas (grande, persona), al terminar el gancho
    for i, (kj, sig) in enumerate(p['pistas']):
        chip_txt(d, W / 2 + (i - 0.5) * 360, 935, f'{kj} = {sig}', 46, P['tarjeta'], P['tinta2'], a)
    d.text((W / 2, 1130), '¿Cómo se lee?', font=av('heavy', 96), fill=rgb(P['acento300']), anchor='ms')
    fin = ts[-1][1] if ts else 0
    cuenta_atras(im, W / 2, 1330, v, max(fin + 0.2, dur - 0.15 - 3.25))
    return im


def lam_lec_respuesta(e, g, f, dur, W, H):
    from PIL import Image, ImageDraw
    p = g['p']; v, ts = tiempos(e, f, dur)
    im = Image.new('RGB', (W, H), rgb(P['fondo'])); d = ImageDraw.Draw(im)
    cabecera(d, W, p['titulo'], p['nivel'])
    frase_ruby(d, W / 2, 760, f"{p['palabra']}[{p['lectura']}]", 300, rgb(P['tinta']), rgb(P['tinta']), ancho_max=9999, fuente=MINCHO,
               color_ruby=rgb(P['acento300']))
    a = entra(v, ts[1][0]) if len(ts) > 1 else 1
    d.text((W / 2, 880), p['significado'], font=av('demi', 72), fill=apaga(P['acento300'], a), anchor='ms')
    a = entra(v, ts[2][0]) if len(ts) > 2 else 1
    if a > 0:
        x0, x1, y0, y1 = 60, W - 60, 960, 1390
        d.rounded_rectangle([x0, y0, x1, y1], 36, fill=apaga(P['tarjeta'], a))
        d.text((x0 + 44, y0 + 78), 'Cada kanji suele leerse:', font=av('medium', 44), fill=apaga(P['tinta3'], a), anchor='ls')
        for i, (kj, lect) in enumerate(p['sueltas']):
            y = y0 + 190 + i * 110
            d.text((x0 + 70, y), kj, font=_fuente(GOTICA, 76), fill=apaga(P['tinta'], a), anchor='ls')
            d.text((x0 + 170, y - 6), lect, font=_fuente(GOTICA, 54), fill=apaga(P['tinta3'], a), anchor='ls')
        xm = 640
        d.line([(xm - 40, y0 + 110), (xm - 40, y1 - 50)], fill=apaga(P['linea'], a), width=4)
        d.text(((xm + x1) / 2, y0 + 150), 'la palabra entera:', font=av('medium', 44), fill=apaga(P['tinta3'], a), anchor='ms')
        d.text(((xm + x1) / 2, y0 + 270), p['palabra'], font=_fuente(GOTICA, 96), fill=apaga(P['tinta'], a), anchor='ms')
        d.text(((xm + x1) / 2, y0 + 370), p['lectura'], font=_fuente(GOTICA, 84), fill=apaga(P['acento300'], a), anchor='ms')
    return im


def lam_lec_ejemplo(e, g, f, dur, W, H):
    from PIL import Image, ImageDraw
    p = g['p']; v, ts = tiempos(e, f, dur)
    im = Image.new('RGB', (W, H), rgb(P['fondo'])); d = ImageDraw.Draw(im)
    cabecera(d, W, p['titulo'], p['nivel'])
    abajo = tarjeta_ejemplo(d, W, 300, p['ej'], p['es'], COL_A)
    # las voces: el ejemplo, «Pasa igual con hoy,», きょう, «y con fruta,», くだもの
    a = entra(v, ts[1][0]) if len(ts) > 1 else 1
    d.text((W / 2, abajo + 110), 'Pasa igual con:', font=av('demi', 60), fill=apaga(P['tinta2'], a), anchor='ms')
    for i, (kj, lect, es) in enumerate(p['otros']):
        a = entra(v, ts[2 + 2 * i][0] - 0.2) if len(ts) > 2 + 2 * i else 1
        if a <= 0:
            continue
        y0 = abajo + 170 + i * 230
        d.rounded_rectangle([60, y0, W - 60, y0 + 200], 32, fill=apaga(P['tarjeta'], a))
        frase_ruby(d, 270, y0 + 150, f'{kj}[{lect}]', 92, apaga(P['tinta'], a), apaga(P['tinta'], a), ancho_max=9999)
        d.text((560, y0 + 135), es, font=av('demi', 64), fill=apaga(P['acento300'], a), anchor='ls')
    return im


def lam_lec_comenta(e, g, f, dur, W, H):
    from PIL import Image, ImageDraw
    p = g['p']; v, ts = tiempos(e, f, dur)
    im = Image.new('RGB', (W, H), rgb(P['fondo'])); d = ImageDraw.Draw(im)
    cabecera(d, W, p['titulo'], p['nivel'])
    frase_ruby(d, W / 2, 620, f"{p['palabra']}[{p['lectura']}]", 150, rgb(P['tinta']), rgb(P['tinta']), ancho_max=9999, fuente=MINCHO,
               color_ruby=rgb(P['acento300']))
    def globo(dc, T, S):
        x0, y0 = T(150, 760); x1, y1 = T(930, 1150)
        dc.rounded_rectangle([x0, y0, x1, y1], 70 * S, fill=rgb(P['acento']))
        dc.polygon([T(300, 1140), T(260, 1250), T(400, 1140)], fill=rgb(P['acento']))
    suave_capa(im, (120, 740, 960, 1270), globo)
    d.text((W / 2, 990), '¿Le atinaste?', font=av('heavy', 104), fill=rgb('#ffffff'), anchor='ms')
    d.text((W / 2, 1370), 'Dinos en los comentarios', font=av('demi', 66), fill=rgb(P['acento300']), anchor='ms')
    return im


# --- «Falsos amigos»
def casco_vikingo(dc, T, S, cx, cy, k=1.0):
    """Un casco con cuernos, centrado en (cx, cy) (la base del casco), de unos 600 px de ancho a k=1."""
    for lado in (-1, 1):
        ext = [(cx + lado * 120 * k, cy - 40 * k), (cx + lado * 220 * k, cy - 70 * k), (cx + lado * 285 * k, cy - 170 * k), (cx + lado * 270 * k, cy - 270 * k)]
        int_ = [(cx + lado * 270 * k, cy - 270 * k), (cx + lado * 235 * k, cy - 190 * k), (cx + lado * 185 * k, cy - 130 * k), (cx + lado * 115 * k, cy - 105 * k)]
        dc.polygon([T(*q) for q in catmull(ext, 8) + catmull(int_, 8)], fill=rgb('#efe3c2'))
    x0, y0 = T(cx - 165 * k, cy - 165 * k); x1, y1 = T(cx + 165 * k, cy + 165 * k)
    dc.pieslice([x0, y0, x1, y1], 180, 360, fill=rgb('#9aa2b6'))
    dc.pieslice([*T(cx - 120 * k, cy - 135 * k), *T(cx + 40 * k, cy + 25 * k)], 200, 260, fill=rgb('#c9cbe0'))
    dc.rounded_rectangle([*T(cx - 180 * k, cy - 18 * k), *T(cx + 180 * k, cy + 34 * k)], 18 * k * S, fill=rgb('#8a6040'))
    dc.rectangle([*T(cx - 16 * k, cy - 150 * k), *T(cx + 16 * k, cy + 110 * k)], fill=rgb('#6b6f80'))
    for i in range(-3, 4):
        x, y = T(cx + i * 48 * k, cy + 8 * k); r = 7 * k * S
        dc.ellipse([x - r, y - r, x + r, y + r], fill=rgb('#e0c48a'))


def bufe(dc, T, S, cx, cy, k=1.0):
    """Una mesa de bufé con tres fuentes llenas, vista un poco de frente; (cx, cy): el borde de la mesa."""
    dc.rounded_rectangle([*T(cx - 300 * k, cy), *T(cx + 300 * k, cy + 40 * k)], 12 * k * S, fill=rgb('#8a6040'))
    dc.rectangle([*T(cx - 270 * k, cy + 40 * k), *T(cx - 240 * k, cy + 170 * k)], fill=rgb('#6b4a2f'))
    dc.rectangle([*T(cx + 240 * k, cy + 40 * k), *T(cx + 270 * k, cy + 170 * k)], fill=rgb('#6b4a2f'))
    comidas = [(-190, ['#f2f2f6', '#e9e4d4', '#f2f2f6']), (0, ['#5fae6e', '#7cc489', '#e2445c', '#4c9a5c']), (190, ['#f2994a', '#f6cf67', '#e0a96d'])]
    for dx, cols in comidas:
        x = cx + dx * k
        for j, c in enumerate(cols):   # la comida, un montoncito de bolitas
            ang = j * 2.4; xx = x + math.cos(ang) * 38 * k; yy = cy - 46 * k - (j % 2) * 26 * k
            px, py = T(xx, yy); r = 34 * k * S
            dc.ellipse([px - r, py - r, px + r, py + r], fill=rgb(c))
        dc.ellipse([*T(x - 95 * k, cy - 40 * k), *T(x + 95 * k, cy + 12 * k)], fill=rgb('#f2f2f6'))
        dc.ellipse([*T(x - 70 * k, cy - 30 * k), *T(x + 70 * k, cy + 2 * k)], fill=rgb('#d8d8e0'))
        for j, c in enumerate(cols[:3]):
            px, py = T(x - 36 * k + j * 36 * k, cy - 26 * k); r = 26 * k * S
            dc.ellipse([px - r, py - r, px + r, py + r], fill=rgb(c))


def lam_fal(e, g, f, dur, W, H):
    from PIL import Image, ImageDraw
    p = g['p']; v, ts = tiempos(e, f, dur); modo = e.get('modo', 'parece')
    im = Image.new('RGB', (W, H), rgb(P['fondo'])); d = ImageDraw.Draw(im)
    cabecera(d, W, p['titulo'], p['nivel'])
    d.text((W / 2, 500), p['palabra'], font=_fuente(GOTICA, 150), fill=rgb(P['tinta']), anchor='ms')
    # la tarjeta de «Parece…»
    a1 = 1 if modo == 'es' else (entra(v, ts[0][0], 0.3) if ts else 1)   # el casco, desde el gancho
    tacha = entra(v, ts[0][0], 0.4) if (modo == 'es' and ts) else 0
    if a1 > 0:
        y0, y1 = 570, 960
        d.rounded_rectangle([60, y0, W - 60, y1], 36, fill=apaga(P['tarjeta'], a1))
        d.text((110, y0 + 80), 'Suena a…', font=av('bold', 52), fill=apaga(P['tinta3'], a1), anchor='ls')
        oscuro = 1 - 0.55 * tacha
        suave_capa(im, (380, y0 + 20, 1000, y1 - 20), lambda dc, T, S: casco_vikingo(dc, T, S, 690, y0 + 300, 0.85))
        if oscuro < 1:   # se apaga lo de «parece»
            velo = Image.new('RGBA', (W - 120, y1 - y0), rgb(P['tarjeta']) + (round(255 * (1 - oscuro)),)); im.paste(velo, (60, y0), velo)
            d = ImageDraw.Draw(im)
        d.text((240, y0 + 260), p['parece'], font=av('heavy', 76), fill=apaga(P['tinta'] if not tacha else P['tinta3'], a1), anchor='ms')
    if modo == 'es':
        a2 = entra(v, ts[0][0] + 0.3) if ts else 1
        y0, y1 = 1000, 1480
        d.rounded_rectangle([60, y0, W - 60, y1], 36, fill=apaga(P['tarjeta'], a2), outline=apaga(P['acento'], a2), width=5)
        d.text((110, y0 + 80), 'En un restaurante es…', font=av('bold', 52), fill=apaga(P['acento300'], a2), anchor='ls')
        if a2 > 0.05:
            suave_capa(im, (120, y0 + 100, W - 120, y0 + 380), lambda dc, T, S: bufe(dc, T, S, W / 2, y0 + 250, 0.95))
            if a2 < 1:
                velo = Image.new('RGBA', (W - 240, 280), rgb(P['tarjeta']) + (round(255 * (1 - a2)),)); im.paste(velo, (120, y0 + 100), velo)
            d = ImageDraw.Draw(im)
        d.text((W / 2, y0 + 400), p['es_jp'], font=av('heavy', 76), fill=apaga(P['tinta'], a2), anchor='ms')
        a3 = entra(v, ts[1][0]) if len(ts) > 1 else 1
        d.text((W / 2, y0 + 455), p['nota_es'], font=av('medium', 42), fill=apaga(P['tinta3'], a3), anchor='ms')
    return im


def lam_fal_ejemplo(e, g, f, dur, W, H):
    from PIL import Image, ImageDraw
    p = g['p']
    im = Image.new('RGB', (W, H), rgb(P['fondo'])); d = ImageDraw.Draw(im)
    cabecera(d, W, p['titulo'], p['nivel'])
    tarjeta_ejemplo(d, W, 300, p['ej'], p['es'], COL_A)
    suave_capa(im, (160, 860, 920, 1260), lambda dc, T, S: bufe(dc, T, S, W / 2, 1110, 1.1))
    d.text((W / 2, 1380), f"{p['palabra']} = {p['es_jp']}", font=_fuente(GOTICA, 64), fill=rgb(P['acento300']), anchor='ms')
    return im


def lam_fal_origen(e, g, f, dur, W, H):
    from PIL import Image, ImageDraw
    p = g['p']; v, ts = tiempos(e, f, dur)
    im = Image.new('RGB', (W, H), rgb(P['fondo'])); d = ImageDraw.Draw(im)
    cabecera(d, W, p['titulo'], p['nivel'])
    d.text((W / 2, 440), '¿Por qué «vikingo»?', font=av('heavy', 80), fill=rgb(P['tinta']), anchor='ms')
    a = entra(v, ts[1][0]) if len(ts) > 1 else 1
    d.rounded_rectangle([60, 520, W - 60, 1000], 36, fill=apaga(P['tarjeta'], a))
    d.text((W / 2, 700), '1958', font=av('heavy', 170), fill=apaga(P['acento300'], a), anchor='ms')
    d.text((W / 2, 800), 'un hotel de Tokio abre', font=av('demi', 54), fill=apaga(P['tinta'], a), anchor='ms')
    d.text((W / 2, 880), 'el primer bufé de Japón', font=av('demi', 54), fill=apaga(P['tinta'], a), anchor='ms')
    d.text((W / 2, 950), '(al estilo escandinavo)', font=av('medium', 40), fill=apaga(P['tinta3'], a), anchor='ms')
    a = entra(v, ts[2][0]) if len(ts) > 2 else 1
    if a > 0:
        suave_capa(im, (300, 1040, 780, 1300), lambda dc, T, S: casco_vikingo(dc, T, S, 540, 1270, 0.7))
        if a < 1:
            velo = Image.new('RGBA', (480, 260), rgb(P['fondo']) + (round(255 * (1 - a)),)); im.paste(velo, (300, 1040), velo)
        d = ImageDraw.Draw(im)
        d.text((W / 2, 1420), '→ バイキング', font=_fuente(GOTICA, 84), fill=apaga(P['acento300'], a), anchor='ms')
        d.text((W / 2, 1500), 'por el banquete de una película', font=av('medium', 42), fill=apaga(P['tinta3'], a), anchor='ms')
    return im


def lam_fal_remate(e, g, f, dur, W, H):
    """El remate: «si te invitan a un バイキング, no vas a pelear: vas a comer»."""
    from PIL import Image, ImageDraw
    p = g['p']; v, ts = tiempos(e, f, dur)
    im = Image.new('RGB', (W, H), rgb(P['fondo'])); d = ImageDraw.Draw(im)
    cabecera(d, W, p['titulo'], p['nivel'])
    d.text((W / 2, 500), 'Si te invitan a un', font=av('demi', 66), fill=rgb(P['tinta2']), anchor='ms')
    d.text((W / 2, 660), p['palabra'] + '…', font=_fuente(GOTICA, 130), fill=rgb(P['tinta']), anchor='ms')
    a = entra(v, ts[2][0]) if len(ts) > 2 else 1   # «no vas a pelear»
    d.text((W / 2, 800), 'no vas a pelear:', font=av('demi', 62), fill=apaga(P['tinta3'], a), anchor='ms')
    a = entra(v, ts[3][0]) if len(ts) > 3 else 1   # «vas a comer»
    if a > 0:
        suave_capa(im, (160, 880, 920, 1260), lambda dc, T, S: bufe(dc, T, S, W / 2, 1110, 1.1))
        if a < 1:
            velo = Image.new('RGBA', (760, 380), rgb(P['fondo']) + (round(255 * (1 - a)),)); im.paste(velo, (160, 880), velo)
        d = ImageDraw.Draw(im)
        d.text((W / 2, 1400), '¡vas a comer!', font=av('heavy', 100), fill=apaga(P['acento300'], a), anchor='ms')
    return im


# --- «Contadores»
def lapiz(dc, T, S, x, y0, largo, ancho, color):
    """Un lápiz de pie: goma, casquillo, cuerpo, madera y punta; (x, y0): arriba en medio."""
    w = ancho / 2
    dc.rounded_rectangle([*T(x - w, y0), *T(x + w, y0 + ancho * 0.7)], 10 * S, fill=rgb('#f4a3b0'))
    dc.rectangle([*T(x - w, y0 + ancho * 0.6), *T(x + w, y0 + ancho * 1.05)], fill=rgb('#c9cbe0'))
    cuerpo = y0 + largo - ancho * 1.4
    dc.rectangle([*T(x - w, y0 + ancho * 1.05), *T(x + w, cuerpo)], fill=rgb(color))
    dc.rectangle([*T(x - w * 0.2, y0 + ancho * 1.05), *T(x + w * 0.2, cuerpo)], fill=mezcla(color, '#ffffff', 0.25))
    dc.polygon([T(x - w, cuerpo), T(x + w, cuerpo), T(x, y0 + largo)], fill=rgb('#e0c48a'))
    dc.polygon([T(x - w * 0.32, y0 + largo - ancho * 0.45), T(x + w * 0.32, y0 + largo - ancho * 0.45), T(x, y0 + largo)], fill=rgb('#3a3c4a'))


def botella(dc, T, S, x, y0, alto, ancho):
    w = ancho / 2
    dc.rounded_rectangle([*T(x - w * 0.32, y0), *T(x + w * 0.32, y0 + alto * 0.08)], 6 * S, fill=rgb('#e2445c'))
    dc.rectangle([*T(x - w * 0.25, y0 + alto * 0.08), *T(x + w * 0.25, y0 + alto * 0.3)], fill=rgb('#5fae6e'))
    dc.polygon([T(x - w * 0.25, y0 + alto * 0.3), T(x + w * 0.25, y0 + alto * 0.3), T(x + w, y0 + alto * 0.45), T(x - w, y0 + alto * 0.45)], fill=rgb('#5fae6e'))
    dc.rounded_rectangle([*T(x - w, y0 + alto * 0.44), *T(x + w, y0 + alto)], 22 * S, fill=rgb('#5fae6e'))
    dc.rectangle([*T(x - w, y0 + alto * 0.58), *T(x + w, y0 + alto * 0.78)], fill=rgb('#f2f2f6'))
    dc.rectangle([*T(x - w * 0.62, y0 + alto * 0.5), *T(x - w * 0.42, y0 + alto * 0.95)], fill=rgb('#8fd19a'))


def paraguas(dc, T, S, x, y0, alto, ancho):
    """Un paraguas cerrado: la punta, la tela recogida, la cinta y el mango en gancho."""
    w = ancho / 2
    dc.line([T(x, y0), T(x, y0 + alto * 0.12)], fill=rgb('#9aa2b6'), width=round(8 * S))
    dc.polygon([T(x, y0 + alto * 0.1), T(x + w, y0 + alto * 0.68), T(x + w * 0.4, y0 + alto * 0.74), T(x - w * 0.4, y0 + alto * 0.74), T(x - w, y0 + alto * 0.68)],
               fill=rgb('#5aa0e6'))
    dc.line([T(x, y0 + alto * 0.12), T(x + w * 0.2, y0 + alto * 0.7)], fill=rgb('#3d79c2'), width=round(5 * S))
    dc.rectangle([*T(x - w * 0.6, y0 + alto * 0.42), *T(x + w * 0.6, y0 + alto * 0.48)], fill=rgb('#3d79c2'))
    dc.line([T(x, y0 + alto * 0.74), T(x, y0 + alto * 0.9)], fill=rgb('#9aa2b6'), width=round(8 * S))
    xa, ya = T(x - w * 0.55, y0 + alto * 0.84); xb, yb = T(x + w * 0.05, y0 + alto * 1.0)
    dc.arc([xa, ya, xb, yb], 0, 180, fill=rgb('#8a6040'), width=round(16 * S))


def lam_con_pregunta(e, g, f, dur, W, H):
    from PIL import Image, ImageDraw
    p = g['p']; v, ts = tiempos(e, f, dur)
    im = Image.new('RGB', (W, H), rgb(P['fondo'])); d = ImageDraw.Draw(im)
    cabecera(d, W, p['titulo'], p['nivel'])
    def tres(dc, T, S):
        for i, c in enumerate(('#f6cf67', '#9184d9', '#5fae6e')):
            lapiz(dc, T, S, W / 2 + (i - 1) * 150, 360 + abs(i - 1) * 30, 560, 74, c)
    suave_capa(im, (200, 330, 880, 980), tres)
    d.text((W / 2, 1110), p['pregunta'], font=av('heavy', 104), fill=rgb(P['tinta']), anchor='ms')
    d.text((W / 2, 1185), '¿Cómo los cuentas?', font=av('demi', 54), fill=rgb(P['acento300']), anchor='ms')
    fin = ts[-1][1] if ts else 0
    cuenta_atras(im, W / 2, 1360, v, max(fin + 0.2, dur - 0.15 - 3.25))
    return im


def lam_con_respuesta(e, g, f, dur, W, H):
    from PIL import Image, ImageDraw
    p = g['p']; v, ts = tiempos(e, f, dur)
    im = Image.new('RGB', (W, H), rgb(P['fondo'])); d = ImageDraw.Draw(im)
    cabecera(d, W, p['titulo'], p['nivel'])
    frase_ruby(d, W / 2, 560, p['respuesta'], 120, rgb(P['tinta']), rgb(COL_A), ancho_max=9999)
    d.text((W / 2, 690), p['traduccion'], font=av('demi', 60), fill=rgb(P['tinta2']), anchor='ms')
    a = entra(v, ts[1][0]) if len(ts) > 1 else 1
    d.rounded_rectangle([60, 760, W - 60, 1440], 36, fill=apaga(P['tarjeta'], a))
    mixto(d, (W / 2, 850), '本 (ほん): cosas largas y delgadas', 'bold', 52, apaga(P['acento300'], a), 'm')
    dibujos = [('lápices', lambda dc, T, S: [lapiz(dc, T, S, 230 + i * 56, 930, 330, 48, c) for i, c in enumerate(('#f6cf67', '#9184d9'))]),
               ('botellas', lambda dc, T, S: botella(dc, T, S, 540, 930, 330, 120)),
               ('paraguas', lambda dc, T, S: paraguas(dc, T, S, 830, 930, 330, 120))]
    for i, (txt, dib) in enumerate(dibujos):
        ai = entra(v, ts[2 + i][0]) if len(ts) > 2 + i else 1
        if ai <= 0:
            continue
        x = 258 + i * 286
        suave_capa(im, (int(x - 140), 900, int(x + 140), 1290), dib)
        if ai < 1:
            velo = Image.new('RGBA', (280, 390), rgb(P['tarjeta']) + (round(255 * (1 - ai)),)); im.paste(velo, (int(x - 140), 900), velo)
        d = ImageDraw.Draw(im)
        d.text((x if i else 258, 1370), txt, font=av('demi', 50), fill=apaga(P['tinta'], ai), anchor='ms')
    return im


def lam_con_tabla(e, g, f, dur, W, H):
    from PIL import Image, ImageDraw
    p = g['p']; v, ts = tiempos(e, f, dur)
    im = Image.new('RGB', (W, H), rgb(P['fondo'])); d = ImageDraw.Draw(im)
    cabecera(d, W, p['titulo'], p['nivel'])
    d.text((W / 2, 400), 'Ojo: el sonido cambia', font=av('heavy', 74), fill=rgb(P['tinta']), anchor='ms')
    colores = {'ほ': P['tinta'], 'ぽ': COL_A, 'ぼ': COL_B}
    for i, (n, lect) in enumerate(p['cuenta']):
        col, fila = i // 5, i % 5
        x0 = 60 + col * 490; y0 = 460 + fila * 160
        activo = len(ts) > 1 + i and ts[1 + i][0] - 0.05 <= v < (ts[2 + i][0] - 0.05 if len(ts) > 2 + i else 1e9)
        dicho = len(ts) > 1 + i and v >= ts[1 + i][0] - 0.05
        d.rounded_rectangle([x0, y0, x0 + 470, y0 + 140], 28, fill=rgb(P['tarjeta'] if dicho else P['tarjeta_off']),
                            outline=rgb(P['acento']) if activo else None, width=5)
        d.text((x0 + 70, y0 + 98), n, font=av('heavy', 66), fill=rgb(P['tinta'] if dicho else P['tinta4']), anchor='ms')
        sufijo = lect[-2:]; base = lect[:-2]
        c = colores.get(sufijo[0], P['tinta'])
        fj = _fuente(GOTICA, 62); x = x0 + 150
        d.text((x, y0 + 96), base, font=fj, fill=rgb(P['tinta'] if dicho else P['tinta4']), anchor='ls'); x += d.textlength(base, font=fj)
        d.text((x, y0 + 96), sufijo, font=fj, fill=rgb(c if dicho else P['tinta4']), anchor='ls')
    # la leyenda: ほん, ぽん, ぼん; y al final, なんぼん
    for i, (s, c) in enumerate((('ほん', P['tinta']), ('ぽん', COL_A), ('ぼん', COL_B))):
        d.text((W / 2 + (i - 1) * 200, 1330), s, font=_fuente(GOTICA, 64), fill=rgb(c), anchor='ms')
    a = entra(v, ts[-2][0]) if len(ts) > 12 else 0
    if a > 0:
        chip_txt(d, W / 2, 1460, '¿cuántos? なんぼん', 56, P['acento'], '#ffffff', a)
    return im


def lam_con_reto(e, g, f, dur, W, H):
    """El reto: ocho botellas, para contestarlo en los comentarios (la respuesta no sale: es el chiste)."""
    from PIL import Image, ImageDraw
    p = g['p']; v, ts = tiempos(e, f, dur)
    im = Image.new('RGB', (W, H), rgb(P['fondo'])); d = ImageDraw.Draw(im)
    cabecera(d, W, p['titulo'], p['nivel'])
    chip_txt(d, W / 2, 430, 'Reto', 60, P['acento'], '#ffffff')
    def ocho(dc, T, S):
        for i in range(8):
            botella(dc, T, S, W / 2 + (i % 4 - 1.5) * 170, 530 + (i // 4) * 300, 260, 96)
    suave_capa(im, (160, 510, 920, 1120), ocho)
    d.text((W / 2, 1260), p['reto'], font=av('heavy', 104), fill=rgb(P['tinta']), anchor='ms')
    a = entra(v, ts[2][0]) if len(ts) > 2 else 1
    d.text((W / 2, 1370), 'Respóndelo en los comentarios', font=av('demi', 56), fill=apaga(P['acento300'], a), anchor='ms')
    return im


# --- «Onomatopeyas»
def corazon_pts(cx, cy, r, n=80):
    """El corazón de siempre (la curva de 16 sen³ t), centrado en (cx, cy), de unos 2r de ancho."""
    out = []
    for k in range(n):
        t = 2 * math.pi * k / n
        x = 16 * math.sin(t) ** 3; y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        out.append((cx + x * r / 16, cy - y * r / 16 - r * 0.1))
    return out


def latido(t, bpm=110):
    """El pulso de un corazón (dos golpes, «do-kin»), de 0 a 1."""
    fase = (t * bpm / 60) % 1
    return max(math.exp(-((fase - 0.08) / 0.05) ** 2), 0.7 * math.exp(-((fase - 0.28) / 0.05) ** 2))


def lam_ono_gancho(e, g, f, dur, W, H):
    from PIL import Image, ImageDraw
    p = g['p']; v, ts = tiempos(e, f, dur)
    im = Image.new('RGB', (W, H), rgb(P['fondo'])); d = ImageDraw.Draw(im)
    cabecera(d, W, p['titulo'], p['nivel'])
    t_ja = ts[2][0] if len(ts) > 2 else 0
    fuerte = entra(v, t_ja - 0.1, 0.3)
    k = 1 + (0.05 + 0.08 * fuerte) * latido(max(v, 0), 90 + 40 * fuerte)
    def dib(dc, T, S):
        dc.polygon([T(*q) for q in corazon_pts(540, 720, 250 * k)], fill=rgb('#e2445c'))
        dc.polygon([T(*q) for q in corazon_pts(470, 640, 60 * k)], fill=rgb('#f4a3b0'))
    suave_capa(im, (180, 380, 900, 1060), dib)
    if fuerte > 0:   # los «ドキ» que salen con cada latido
        for i, (x, y, ang) in enumerate(((210, 520, 0), (860, 600, 0), (230, 930, 0), (850, 960, 0))):
            a = entra(v, t_ja + i * 0.35, 0.2)
            if a > 0:
                d.text((x, y), 'ドキ', font=_fuente(GOTICA, round(70 + 20 * latido(v + i * 0.2, 130))), fill=apaga(P['rojo_claro'], a), anchor='mm')
    a = entra(v, t_ja, 0.3)
    d.text((W / 2, 1250), p['palabra'], font=_fuente(GOTICA, 170), fill=apaga(P['tinta'], a), anchor='ms')
    d.text((W / 2, 1420), '¿Mariposas en el estómago?', font=av('demi', 60), fill=rgb(P['tinta2']), anchor='ms')
    return im


def lam_ono_significa(e, g, f, dur, W, H):
    from PIL import Image, ImageDraw
    p = g['p']; v, ts = tiempos(e, f, dur)
    im = Image.new('RGB', (W, H), rgb(P['fondo'])); d = ImageDraw.Draw(im)
    cabecera(d, W, p['titulo'], p['nivel'])
    k = 1 + 0.08 * latido(max(v, 0), 120)
    suave_capa(im, (380, 330, 700, 620), lambda dc, T, S: dc.polygon([T(*q) for q in corazon_pts(540, 480, 110 * k)], fill=rgb('#e2445c')))
    d.text((W / 2, 760), p['palabra'], font=_fuente(GOTICA, 140), fill=rgb(P['tinta']), anchor='ms')
    a = entra(v, ts[0][0]) if ts else 1
    d.text((W / 2, 860), p['significado'], font=av('demi', 64), fill=apaga(P['acento300'], a), anchor='ms')
    for i, txt in enumerate(p['motivos']):
        ai = entra(v, ts[1 + i][0]) if len(ts) > 1 + i else 1
        if ai <= 0:
            continue
        y0 = 940 + i * 170
        d.rounded_rectangle([110, y0, W - 110, y0 + 140], 30, fill=apaga(P['tarjeta'], ai))
        d.rounded_rectangle([110, y0, 130, y0 + 140], 10, fill=apaga('#e2445c', ai))
        tam = 56
        while tam > 40 and d.textlength(txt, font=av('demi', tam)) > W - 320:
            tam -= 2
        d.text((W / 2 + 10, y0 + 90), txt, font=av('demi', tam), fill=apaga(P['tinta'], ai), anchor='ms')
    return im


def lam_ono_ejemplo(e, g, f, dur, W, H):
    from PIL import Image, ImageDraw
    p = g['p']; v, ts = tiempos(e, f, dur)
    im = Image.new('RGB', (W, H), rgb(P['fondo'])); d = ImageDraw.Draw(im)
    cabecera(d, W, p['titulo'], p['nivel'])
    y = tarjeta_ejemplo(d, W, 300, p['ej'], p['es'], COL_B) + 40
    a = entra(v, ts[2][0]) if len(ts) > 2 else 1
    d.text((W / 2, y + 90), 'En cambio, la ilusión', font=av('demi', 58), fill=apaga(P['tinta2'], a), anchor='ms')
    d.text((W / 2, y + 160), 'por algo bueno que viene:', font=av('demi', 58), fill=apaga(P['tinta2'], a), anchor='ms')
    a = entra(v, ts[3][0]) if len(ts) > 3 else 1
    if a > 0:
        d.rounded_rectangle([160, y + 220, W - 160, y + 500], 40, fill=apaga(P['tarjeta'], a), outline=apaga(P['acento'], a), width=5)
        d.text((W / 2, y + 400), p['otra'][0], font=_fuente(GOTICA, 150), fill=apaga(P['acento300'], a), anchor='ms')
        d.text((W / 2, y + 570), p['otra'][1], font=av('medium', 44), fill=apaga(P['tinta3'], a), anchor='ms')
    return im


PILOTO_LAMINAS = {'lec-pregunta': lam_lec_pregunta, 'lec-respuesta': lam_lec_respuesta, 'lec-ejemplo': lam_lec_ejemplo,
                  'lec-comenta': lam_lec_comenta, 'fal': lam_fal, 'fal-ejemplo': lam_fal_ejemplo, 'fal-origen': lam_fal_origen,
                  'fal-remate': lam_fal_remate, 'con-pregunta': lam_con_pregunta, 'con-respuesta': lam_con_respuesta,
                  'con-tabla': lam_con_tabla, 'con-reto': lam_con_reto,
                  'ono-gancho': lam_ono_gancho, 'ono-significa': lam_ono_significa, 'ono-ejemplo': lam_ono_ejemplo}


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
    if t in PILOTO_LAMINAS:   # los pilotos de las cuatro series nuevas
        return PILOTO_LAMINAS[t](e, g, f, dur, W, H)
    raise SystemExit(f'lámina desconocida: {t}')


if __name__ == '__main__':
    if '--hoja' in sys.argv:
        i = sys.argv.index('--hoja'); hoja(sys.argv[i + 1], sys.argv[i + 2])
        sys.exit()
    guiones()
    if '--render' in sys.argv:
        solo = [a for a in sys.argv[1:] if not a.startswith('--')]
        render(solo or None, rehacer='--rehacer' in sys.argv and bool(solo))

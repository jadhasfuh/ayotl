import type { Nota } from "./notas";

/**
 * Las cuatro notas del 6-dic-2026, de lo que pasó entre el 23-nov y el 6-dic: la fuga de ffmpeg que reinició la Mac
 * (23-nov), la mudanza de la nube al servidor propio (2-dic), el permiso de ubicación que War Zone pedía por un
 * plugin escondido (3-dic) y las palabras sin ficha de las noticias de jlptest (1 y 6-dic). En su propio archivo
 * para no alargar notas.ts. Sin cifras de dinero ni datos de usuarios.
 */
export const NOTAS_6_DIC: Nota[] = [
  {
    id: "la-fuga-que-reinicio-la-mac",
    fecha: "2026-11-23",
    proyecto: "ayotl",
    titulo: {
      es: "La fuga que reinició la Mac",
      en: "The leak that rebooted the Mac",
    },
    entradilla: {
      es: "Un lunes por la mañana la Mac se reinició sola a la mitad de un montaje de vídeo. El informe decía que se había quedado sin memoria. La causa eran ciento setenta y tantos ffmpeg que nadie cerró, y llevaba semanas pasando sin que la viéramos.",
      en: "One Monday morning the Mac rebooted itself in the middle of a video render. The report said it had run out of memory. The cause was a hundred and seventy-odd ffmpeg processes nobody closed, and it had been happening for weeks without us seeing it.",
    },
    cuerpo: [
      { tipo: "p", texto: {
        es: "Los vídeos de la casa (comerciales, Shorts y partidas largas con la voz de LeIA) se arman con un guion propio de Python. Cada escena lee los cuadros de un vídeo con su propio ffmpeg, Pillow los compone y otro ffmpeg los codifica. El 23 de noviembre, a los ocho minutos de montar en inglés una partida larga de ZANEI, de nueve minutos y 174 escenas, la Mac se reinició.",
        en: "The studio's videos (ads, Shorts and long playthroughs with LeIA's voice) are built by our own Python script. Each scene reads frames from a video with its own ffmpeg, Pillow composes them and another ffmpeg encodes. On November 23, eight minutes into rendering the English version of a long ZANEI playthrough, nine minutes and 174 scenes, the Mac rebooted.",
      } },
      { tipo: "p", texto: {
        es: "El informe del kernel hablaba de un «watchdog timeout» con el intercambio al cien por ciento de su límite: dieciséis archivos de swap en una máquina de 8 GB. Algo se había comido la memoria y después el disco.",
        en: "The kernel report spoke of a “watchdog timeout” with swap at a hundred percent of its limit: sixteen swap files on an 8 GB machine. Something had eaten the memory, and then the disk.",
      } },
      { tipo: "p", texto: {
        es: "Al terminar una escena, el guion simplemente dejaba de usar su lector. Pero soltar la referencia no mata el proceso. Si sigue vivo cuando Python recoge el objeto, el módulo subprocess lo guarda en una lista interna para recogerlo después, y con él queda abierta la tubería. Nadie lee de ella, así que ffmpeg se bloquea al escribir el siguiente cuadro y ahí se queda, con sus búferes: unos 95 MB cada uno. Con 174 escenas son unos 16 GB.",
        en: "When a scene ended, the script simply stopped using its reader. But dropping the reference doesn't kill the process. If it's still running when Python collects the object, the subprocess module keeps it in an internal list to reap later, and the pipe stays open with it. Nobody reads from it, so ffmpeg blocks writing the next frame and stays there, with its buffers: about 95 MB each. With 174 scenes, that's about 16 GB.",
      } },
      { tipo: "codigo", texto: `# antes: la escena se suelta y su ffmpeg sigue vivo, bloqueado escribiendo
clip = None

# ahora: se mata, se espera y se cierra la tubería al soltar cada escena
def cerrar(self):
    self.p.kill(); self.p.wait(); self.p.stdout.close()`, pie: {
        es: "Un proceso hijo es un recurso del sistema, no un objeto de Python: hay que cerrarlo como se cierra un archivo.",
        en: "A child process is a system resource, not a Python object: it has to be closed the way you close a file.",
      } },
      { tipo: "p", texto: {
        es: "Lo incómodo es que no era la primera vez. Dos días antes, el disco había bajado a 497 MB libres durante un montaje igual, y los largos de War Zone y Kazan ya habían dejado bajadas parecidas. Lo achacamos al audio y a montar tres idiomas a la vez, y el «arreglo» fue una regla: un idioma a la vez. La regla ayudaba de casualidad y tapaba la causa.",
        en: "The awkward part is that it wasn't the first time. Two days earlier the disk had dropped to 497 MB free during a similar render, and the long War Zone and Kazan videos had left similar dips. We blamed the audio and rendering three languages at once, and the “fix” was a rule: one language at a time. The rule helped by accident and hid the cause.",
      } },
      { tipo: "cifras", cifras: [
        { valor: "174", etiqueta: { es: "escenas, cada una con su ffmpeg", en: "scenes, each with its own ffmpeg" } },
        { valor: "~95 MB", etiqueta: { es: "por cada ffmpeg olvidado", en: "per forgotten ffmpeg" } },
        { valor: "2.0 GB", etiqueta: { es: "pico de memoria ya arreglado, en los tres idiomas", en: "peak memory once fixed, in all three languages" } },
      ] },
      { tipo: "p", texto: {
        es: "Con el arreglo siempre hay dos lectores y el que codifica, y la memoria se queda plana. Los tres montajes, de 156 a 184 escenas, terminaron en siete u ocho minutos cada uno. Y quedó una regla que sí ataca la causa: todo montaje largo corre con un vigilante que cuenta el swap, el disco y cuántos ffmpeg hay vivos. Contar procesos lo habría delatado el primer día.",
        en: "With the fix there are always two readers plus the encoder, and memory stays flat. The three renders, 156 to 184 scenes each, finished in seven or eight minutes apiece. And a rule that does go after the cause stayed: every long render runs with a watcher that counts swap, disk and how many ffmpeg processes are alive. Counting processes would have given it away on day one.",
      } },
    ],
  },
  {
    id: "la-mudanza-en-la-que-casi-solo-cambio-una-direccion",
    fecha: "2026-12-02",
    proyecto: "ayotl",
    titulo: {
      es: "La mudanza en la que casi sólo cambió una dirección",
      en: "The move where almost only an address changed",
    },
    entradilla: {
      es: "El 2 de diciembre las cinco apps, las dos bases, los usuarios, los archivos y los treinta trabajos programados salieron de la nube y se fueron a un servidor propio. Lo que permitió hacerlo en una tarde fue todo lo que no hubo que tocar.",
      en: "On December 2, the five apps, the two databases, the users, the files and the thirty scheduled jobs left the cloud for a server of our own. What made it a one-afternoon job was everything we didn't have to touch.",
    },
    cuerpo: [
      { tipo: "p", texto: {
        es: "Hasta principios de diciembre, cada sitio corría en una plataforma de despliegue y los datos vivían en dos proyectos de Supabase en la nube. Para el tamaño de lo que hacemos eran demasiadas piezas. Ahora todo corre en una sola máquina: Supabase autoalojado (el oficial, con Docker), Caddy delante con sus certificados y un respaldo cada noche fuera del proveedor.",
        en: "Until early December, each site ran on a deployment platform and the data lived in two Supabase projects in the cloud. For the size of what we do, that was too many pieces. Now everything runs on one machine: self-hosted Supabase (the official one, with Docker), Caddy in front with its certificates, and a nightly backup outside the provider.",
      } },
      { tipo: "h2", texto: { es: "Lo que no cambió", en: "What didn't change" } },
      { tipo: "lista", puntos: {
        es: [
          "La llave publicable. El Supabase autoalojado acepta las llaves nuevas (sb_publishable_ y sb_secret_) con el valor que uno les ponga, así que la publicable es la misma cadena de antes y en los clientes sólo cambió la URL. La secreta sí es nueva: vive en el servidor y nunca sale de él.",
          "El lugar de la sesión en Daily Challenge. supabase-js guarda la sesión del navegador bajo una clave que sale del nombre del proyecto en la URL; con la URL nueva, el navegador la habría buscado en otro sitio y no la habría encontrado. Daily Challenge fija esa clave al nombre viejo.",
          "Los trabajos programados. Los reels de cada día los dispara pg_cron, que llama por HTTPS a cada sitio con un secreto guardado en Vault. Como llaman a un dominio y no a una máquina, el día del corte siguieron funcionando. Después se recrearon en el Postgres nuevo y se apagaron en la nube.",
        ],
        en: [
          "The publishable key. Self-hosted Supabase accepts the new keys (sb_publishable_ and sb_secret_) with whatever value you give them, so the publishable one is the same string as before and the clients only changed the URL. The secret one is new: it lives on the server and never leaves it.",
          "Where Daily Challenge keeps the session. supabase-js stores the browser session under a key derived from the project name in the URL; with the new URL, the browser would have looked for it somewhere else and not found it. Daily Challenge pins that key to the old name.",
          "The scheduled jobs. Each day's reels are fired by pg_cron, which calls each site over HTTPS with a secret kept in Vault. Since they call a domain and not a machine, they kept working on cutover day. Afterwards they were recreated in the new Postgres and switched off in the cloud.",
        ],
      } },
      { tipo: "codigo", texto: `// la sesión se sigue guardando con el nombre del proyecto viejo:
// con la URL nueva, el navegador la sigue encontrando
createClient(url, llave, {
  auth: { storageKey: "sb-<proyecto-viejo>-auth-token" },
});`, pie: {
        es: "Una línea que se agradece el día de la mudanza y que nadie extraña el resto del año.",
        en: "One line you're grateful for on moving day and nobody misses the rest of the year.",
      } },
      { tipo: "h2", texto: { es: "Lo que sí costó", en: "What did take effort" } },
      { tipo: "p", texto: {
        es: "War Zone. Es la única app que lleva escrita dentro la dirección de su servidor (las demás cargan su sitio o hablan con nuestro dominio), así que su cambio tuvo que esperar a la revisión de Google y de Apple. Una dirección dentro de una app publicada ata la mudanza al calendario de las tiendas.",
        en: "War Zone. It's the only app with its server's address written inside it (the others load their site or talk to our domain), so its change had to wait for Google's and Apple's review. An address inside a published app ties the move to the stores' calendar.",
      } },
      { tipo: "p", texto: {
        es: "Los archivos: los audios de jlptest. Con 24 hilos, el almacenamiento de la nube contestaba 429, demasiadas peticiones; con 6 hilos y reintentos pasaron todos. Y el corte de la base compartida: cuatro sitios parados poco más de un minuto, la restauración en una sola transacción (o entra todo o no entra nada) y las filas contadas esquema por esquema antes de volver a abrir.",
        en: "The files: jlptest's audio clips. With 24 threads, cloud storage answered 429, too many requests; with 6 threads and retries, they all made it. And the cutover of the shared database: four sites down for just over a minute, the restore in a single transaction (all of it goes in or none of it does), and rows counted schema by schema before reopening.",
      } },
      { tipo: "cifras", cifras: [
        { valor: "73 s", etiqueta: { es: "con los sitios parados en el corte de la base", en: "with the sites down for the database cutover" } },
        { valor: "21 387", etiqueta: { es: "audios copiados", en: "audio clips copied" } },
        { valor: "30", etiqueta: { es: "trabajos programados recreados", en: "scheduled jobs recreated" } },
      ] },
      { tipo: "p", texto: {
        es: "Casi todo lo que salió bien fue porque las piezas se hablaban por nombre, con un dominio o una llave, y no por máquina. Lo único que dolió fue lo que tenía una dirección escrita dentro.",
        en: "Almost everything that went well did so because the pieces talked to each other by name, with a domain or a key, not by machine. The only thing that hurt was what had an address written inside it.",
      } },
    ],
  },
  {
    id: "el-permiso-de-ubicacion-de-una-funcion-escondida",
    fecha: "2026-12-03",
    proyecto: "warzone",
    titulo: {
      es: "El permiso de ubicación de una función escondida",
      en: "A location permission for a hidden feature",
    },
    entradilla: {
      es: "Google avisó que desde el 27 de enero de 2027 las apps que piden la ubicación precisa tendrán que justificarlo. War Zone no usa la ubicación para nada, y aun así la pedía: la había metido un plugin de Bluetooth que el jugador ni siquiera ve.",
      en: "Google announced that from January 27, 2027, apps that request precise location will have to justify it. War Zone doesn't use location for anything, and yet it requested it: a Bluetooth plugin the player never even sees had brought it in.",
    },
    cuerpo: [
      { tipo: "p", texto: {
        es: "War Zone tiene escondido un modo para jugar entre teléfonos sin internet, por Bluetooth de bajo consumo. Está apagado porque no lo hemos probado con teléfonos de verdad, pero su plugin nativo va dentro de la app, y con él, su manifiesto.",
        en: "War Zone has a hidden mode for playing phone to phone without internet, over Bluetooth Low Energy. It's switched off because we haven't tested it on real phones, but its native plugin ships inside the app, and its manifest with it.",
      } },
      { tipo: "p", texto: {
        es: "En Android 11 y anteriores, buscar aparatos Bluetooth exigía el permiso de ubicación precisa, porque con las señales de los aparatos cercanos se puede deducir dónde estás. Desde Android 12 existe el permiso de «dispositivos cercanos», que declara que la búsqueda no sirve para ubicar. El plugin pedía los dos, y el viejo sólo hasta Android 11. Para Google Play eso basta: la app declara ACCESS_FINE_LOCATION.",
        en: "On Android 11 and earlier, scanning for Bluetooth devices required the precise location permission, because nearby devices' signals can reveal where you are. Since Android 12 there's the “nearby devices” permission, which declares the scan isn't used for location. The plugin requested both, the old one only up to Android 11. For Google Play that's enough: the app declares ACCESS_FINE_LOCATION.",
      } },
      { tipo: "codigo", texto: `<!-- el plugin: hasta Android 11, buscar aparatos pedía la ubicación -->
<uses-permission android:name="android.permission.ACCESS_FINE_LOCATION"
    android:maxSdkVersion="30" />

<!-- la app: ninguna ubicación, venga del plugin que venga -->
<uses-permission android:name="android.permission.ACCESS_FINE_LOCATION" tools:node="remove" />
<uses-permission android:name="android.permission.ACCESS_COARSE_LOCATION" tools:node="remove" />
<uses-permission android:name="android.permission.ACCESS_BACKGROUND_LOCATION" tools:node="remove" />`, pie: {
        es: "El manifiesto que se publica es la mezcla del de la app con los de todas sus bibliotecas. tools:node=\"remove\" quita el permiso aunque otra pieza lo vuelva a pedir.",
        en: "The published manifest is the merge of the app's own with those of all its libraries. tools:node=\"remove\" strips the permission even if another piece asks for it again.",
      } },
      { tipo: "p", texto: {
        es: "En vez de justificar un permiso para una función que nadie ve, lo quitamos. En Android 11 o anteriores ya no habrá Bluetooth, y el juego lo dice («BLUETOOTH PIDE ANDROID 12 O MAS») en lugar de fallar en silencio. Salió en la 1.0.29, publicada en Google Play el mismo 3 de diciembre, casi ocho semanas antes de la fecha.",
        en: "Instead of justifying a permission for a feature nobody sees, we removed it. On Android 11 or earlier there will be no Bluetooth, and the game says so (“BLUETOOTH PIDE ANDROID 12 O MAS”, Bluetooth needs Android 12 or later) instead of failing silently. It shipped in 1.0.29, published on Google Play that same December 3, almost eight weeks ahead of the deadline.",
      } },
      { tipo: "p", texto: {
        es: "Lo que nos llevamos: el manifiesto que revisa Google no es el que uno escribe. Desde ahora, con cada plugin nuevo, se mira el del paquete final con bundletool dump manifest antes de subirlo.",
        en: "The takeaway: the manifest Google reviews isn't the one you write. From now on, with every new plugin, we check the final bundle's with bundletool dump manifest before uploading.",
      } },
    ],
  },
  {
    id: "las-palabras-que-no-ensenaban-nada",
    fecha: "2026-12-06",
    proyecto: "jlptest",
    titulo: {
      es: "Las palabras de las noticias que no enseñaban nada",
      en: "The words in the news that taught nothing",
    },
    entradilla: {
      es: "En jlptest las noticias se leen tocando las palabras: cada toque abre su ficha. Una palabra sin ficha es un toque que no enseña nada. Revisamos dos tandas de noticias completas y salieron 660 palabras sin ficha. Hoy quedan 166, y casi todas deben quedarse así.",
      en: "On jlptest, the news is read by tapping words: each tap opens its card. A word without a card is a tap that teaches nothing. We went through two full batches of news and found 660 words without a card. Today 166 are left, and nearly all of them should stay that way.",
    },
    cuerpo: [
      { tipo: "p", texto: {
        es: "Cada día jlptest publica cinco noticias cortas, una por nivel del JLPT, escritas a partir de titulares reales. Cada palabra abre una ficha con su lectura, su significado y su nivel, y se puede guardar en un mazo. A principios de diciembre decidimos revisar las lecturas completas, no sólo las palabras que esperábamos encontrar, para dar con las que no tienen ficha, crearla y darle su lección.",
        en: "Every day jlptest publishes five short news stories, one per JLPT level, written from real headlines. Every word opens a card with its reading, meaning and level, and can be saved to a deck. In early December we decided to go through the full texts, not just the words we expected to find, to catch the ones without a card, create it and give it its lesson.",
      } },
      { tipo: "p", texto: {
        es: "Un guion simula un toque en cada palabra de cada noticia y apunta las que no abren nada. Casi todo lo que sale es ruido: nombres propios y trozos que el separador de palabras cortó mal de un compuesto que sí tiene ficha. Para quedarnos con lo que vale la pena, cada candidata se busca tal cual en JMdict, el diccionario abierto de japonés. Si no está como entrada, casi nunca es una palabra.",
        en: "A script simulates a tap on every word of every story and notes the ones that open nothing. Most of what comes out is noise: proper names, and pieces the word splitter cut badly out of a compound that does have a card. To keep only what's worth it, each candidate is looked up as is in JMdict, the open Japanese dictionary. If it isn't an entry, it's almost never a word.",
      } },
      { tipo: "cifras", cifras: [
        { valor: "660", etiqueta: { es: "sin ficha en las noticias del 7 al 26 de diciembre", en: "without a card in the news from December 7 to 26" } },
        { valor: "482", etiqueta: { es: "fichas nuevas, con nivel y lección", en: "new cards, with level and lesson" } },
        { valor: "28", etiqueta: { es: "variantes de palabras que ya tenían ficha", en: "variants of words that already had a card" } },
      ] },
      { tipo: "p", texto: {
        es: "Lo que sí está en JMdict se revisa una por una, con tres salidas: fuera (un nombre, un trozo, algo demasiado técnico); variante, si la palabra ya tenía ficha con otra escritura y basta con enseñarle al buscador que 味噌 es la misma que みそ; o ficha nueva, con nivel, sección y una glosa en español escrita desde el japonés y no traducida del inglés del diccionario. Por eso 研ぐ dice «afilar; lavar (el arroz)»: en japonés, el arroz se lava con el mismo verbo con el que se afila un cuchillo.",
        en: "What is in JMdict gets reviewed one by one, with three outcomes: out (a name, a fragment, something too technical); variant, if the word already had a card under another spelling and it's enough to teach the lookup that 味噌 is the same as みそ; or a new card, with level, section and a Spanish gloss written from the Japanese, not translated from the dictionary's English. That's why 研ぐ says “afilar; lavar (el arroz)”: in Japanese, you wash rice with the same verb you use to sharpen a knife.",
      } },
      { tipo: "h2", texto: { es: "La trampa de la misma lectura", en: "The same-reading trap" } },
      { tipo: "p", texto: {
        es: "Las variantes son las que más engañan. 反り se lee そり, y そり ya tenía ficha: la del trineo. El emparejamiento por lectura las juntaba, y quien tocara 反り en una noticia habría leído «trineo» donde decía curvatura. Desde entonces, una variante sólo se acepta después de leer la glosa de la ficha a la que apunta.",
        en: "Variants are the trickiest. 反り is read そり, and そり already had a card: the sled. Matching by reading put them together, and anyone tapping 反り in a story would have read “sled” where it said curvature. Since then, a variant is only accepted after reading the gloss of the card it points to.",
      } },
      { tipo: "p", texto: {
        es: "Lo que queda sin ficha, 85 y 81 palabras en cada tanda, son a propósito nombres y trozos de compuestos que sí la tienen. La revisión ya es un paso fijo de cada tanda de noticias, antes de publicarla, igual que las voces. Y las palabras nuevas no se quedan en el diccionario: entran a las lecciones del curso, en la unidad que les toca.",
        en: "What's left without a card, 85 and 81 words in each batch, is on purpose: names and fragments of compounds that do have one. The review is now a fixed step of every news batch, before publishing, just like the voices. And the new words don't stay in the dictionary: they join the course lessons, in the unit where they belong.",
      } },
    ],
  },
];

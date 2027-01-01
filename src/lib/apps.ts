import type { Idioma } from "./idioma";

/**
 * Las fichas de la vitrina. Una entrada por producto; añadir una app es
 * añadir un objeto aquí (y su id a APPS_BETA en beta.ts si entra al programa).
 *
 * La portada sólo cuenta lo justo para que alguien decida si le interesa: un
 * lema, una línea y tres datos. Lo demás, en la web de cada producto.
 *
 * Los datos son reales y salen de la base o del código de cada app
 * (comprobados el 2026-09-22); si crecen, se actualizan aquí a mano.
 */
export type App = {
  id: "mercadito" | "jlptest" | "dailychallenge" | "warzone" | "procesion" | "kazan" | "zanei" | "panpam" | "sfmaster";
  nombre: string;
  /** Lo que va bajo el nombre en la tarjeta: el dominio, o dónde está si aún no tiene web. */
  dominio: string;
  /** Si falta, la app todavía no se puede abrir desde aquí (está en camino a la tienda). */
  url?: string;
  /**
   * La ficha del juego en Daily Challenge (dailychallenge.click/juegos/…), si la
   * tiene: la página de la app la enlaza junto al botón de abrir.
   */
  ficha?: string;
  /**
   * La página de «Become a tester» de la prueba cerrada de Play. Es el paso
   * que de verdad cuenta para Google, y el que más se olvida: sin aceptar
   * ahí, la ficha de la app no abre y la instalación no cuenta.
   */
  playTester?: string;
  /**
   * El paquete de Android. En cuanto su ficha de Play es pública (ver
   * lib/en-play), la página de la app pone la insignia oficial de Google Play.
   */
  paquetePlay?: string;
  /**
   * El bundle de iOS y el id numérico de la App Store (Kazan: 6826747985,
   * aprobada el 29-oct-2026; War Zone: 6827221095, en revisión). En cuanto el lookup de iTunes devuelve la app
   * (ver lib/en-play), la página pone la insignia oficial de la App Store.
   */
  bundleIos?: string;
  appStoreId?: string;
  /** Color de acento de la tarjeta (par claro/oscuro, ver globals.css). */
  acento: "agua" | "caparazon" | "tierra";
  lema: Record<Idioma, string>;
  descripcion: Record<Idioma, string>;
  /** Tres cifras concretas; dicen más que un párrafo y son escaneables. */
  datos: { valor: string; etiqueta: Record<Idioma, string> }[];
  etiquetas: Record<Idioma, string[]>;
  /**
   * Las pantallas de su página propia. El fichero vive en
   * `public/capturas/<imagen>.webp` y se hizo con la tienda de demostración
   * o con las pantallas públicas de cada app.
   */
  pantallas: { imagen: string; titulo: Record<Idioma, string>; texto: Record<Idioma, string> }[];
  /** Juegos apaisados: la captura se monta en un teléfono acostado, en vez de parado. */
  apaisada?: boolean;
};

export const APPS: App[] = [
  {
    id: "mercadito",
    nombre: "Mercadito",
    dominio: "mercadito.cx",
    url: "https://mercadito.cx",
    // La app de los negocios: pública en Google Play (vc 96 en producción
    // desde el 5-nov-2026) y a la venta en la App Store desde el 8-nov-2026.
    // Las insignias salen solas mientras las fichas respondan (lib/en-play).
    paquetePlay: "mx.mercadito.cx",
    bundleIos: "mx.mercadito.cx",
    appStoreId: "6771926373",   // https://apps.apple.com/app/id6771926373 («Mercadito»)
    acento: "tierra",
    lema: {
      es: "Menú digital y herramientas para negocios locales.",
      en: "Digital menu and tools for local businesses.",
    },
    descripcion: {
      es: "Los pedidos llegan al WhatsApp del negocio; Mercadito no toca el dinero.",
      en: "Orders go straight to the business's WhatsApp; Mercadito never touches the money.",
    },
    datos: [
      // Sin mensualidad hasta el 31-oct-2027 (el piloto de investigación terminó el 19-dic-2026; lo gratis se queda).
      { valor: "Gratis", etiqueta: { es: "hasta oct. de 2027", en: "until Oct 2027" } },
      { valor: "0 %", etiqueta: { es: "comisión", en: "commission" } },
      { valor: "3", etiqueta: { es: "municipios", en: "towns" } },
    ],
    etiquetas: { es: ["Negocios", "iOS y Android", "Web"], en: ["Business", "iOS & Android", "Web"] },
    pantallas: [
      { imagen: "mercadito-menu",
        titulo: { es: "El menú que ve tu cliente", en: "The menu your customer sees" },
        texto: { es: "Abre el QR, arma su pedido y te lo manda por WhatsApp. Sin registrarse, sin descargar nada y sin comisión por lo que venda.", en: "They open the QR, build their order and send it to you on WhatsApp. No signup, no download, no commission on what you sell." } },
      { imagen: "mercadito-panel-movil",
        titulo: { es: "Tu panel, desde el teléfono", en: "Your dashboard, from your phone" },
        texto: { es: "Tus precios, el QR de tu menú listo para imprimir y cuánta gente lo abrió. Todo desde el mismo aparato con el que atiendes.", en: "Your prices, your menu's QR ready to print, and how many people opened it. All from the same phone you work with." } },
      { imagen: "mercadito-mesas",
        titulo: { es: "Mesas y meseros", en: "Tables and waiters" },
        texto: { es: "El comensal escanea el código de su mesa y el pedido cae en cocina. Tus meseros toman y cobran desde su propio celular.", en: "Diners scan their table's code and the order lands in the kitchen. Your waiters take orders and charge from their own phones." } },
      { imagen: "mercadito-caja",
        titulo: { es: "Punto de venta", en: "Point of sale" },
        texto: { es: "Cobra en la barra con los mismos precios del menú: comer aquí, para llevar o a domicilio.", en: "Charge at the counter with the same menu prices: dine in, takeaway or delivery." } },
      { imagen: "mercadito-corte",
        titulo: { es: "Corte de caja", en: "End-of-day count" },
        texto: { es: "Abres el turno diciendo con cuánto empiezas; al cerrar cuentas el cajón y te dice si cuadra, sin enseñarte el número antes.", en: "You open the shift saying how much you start with; at closing you count the drawer and it tells you whether it matches, without showing the number first." } },
      { imagen: "mercadito-ventas",
        titulo: { es: "Lo que vendiste", en: "What you sold" },
        texto: { es: "Ventas por día, ticket promedio, lo que más se pide y tus horas más fuertes. Datos de tu negocio, no de una hoja de cálculo.", en: "Sales by day, average ticket, best sellers and your busiest hours. Your business's numbers, not a spreadsheet's." } },
    ],
  },
  {
    id: "jlptest",
    nombre: "JLPTest",
    dominio: "jlptest.org",
    url: "https://jlptest.org",
    playTester: "https://play.google.com/apps/testing/org.jlptest.twa",
    paquetePlay: "org.jlptest.twa",
    bundleIos: "org.jlptest.app",
    appStoreId: "6833284708",   // https://apps.apple.com/app/id6833284708 («jlptest»), la 1.1.0 aprobada el 11-nov-2026: primera vez en la App Store
    acento: "agua",
    lema: {
      es: "Japonés del N5 al N1, en unidades de 20 palabras.",
      en: "Japanese from N5 to N1, in 20-word units.",
    },
    descripcion: {
      es: "Vocabulario, gramática, lecturas y mini exámenes con repaso espaciado.",
      en: "Vocabulary, grammar, readings and mini-tests with spaced repetition.",
    },
    datos: [
      // Lo que dice la portada de jlptest.org el 2026-10-20 (VOCABULARIO,
      // GRAMATICA y UNIDADES de su lib/contenido.ts).
      { valor: "9 452", etiqueta: { es: "palabras", en: "words" } },
      { valor: "864", etiqueta: { es: "gramáticas", en: "grammar points" } },
      { valor: "600", etiqueta: { es: "unidades", en: "units" } },
    ],
    etiquetas: { es: ["Japonés", "iOS", "Android", "Web"], en: ["Japanese", "iOS", "Android", "Web"] },
    pantallas: [
      { imagen: "jlptest-inicio",
        titulo: { es: "Tu camino, por niveles", en: "Your path, level by level" },
        texto: { es: "Del N5 al N1, partido en unidades de 20 palabras con su gramática y su lectura. Siempre sabes qué toca hoy.", en: "From N5 to N1, split into 20-word units with their grammar and reading. You always know what's next." } },
      { imagen: "jlptest-nivel",
        titulo: { es: "Secciones temáticas", en: "Themed sections" },
        texto: { es: "El vocabulario se agrupa por tema —la ciudad, la comida, el tiempo—, no en una lista alfabética que nadie termina.", en: "Vocabulary is grouped by topic — the city, food, time — not in an alphabetical list nobody finishes." } },
      { imagen: "jlptest-examen",
        titulo: { es: "Mini exámenes del JLPT", en: "JLPT mini-tests" },
        texto: { es: "Con la estructura real del examen: eliges nivel, duración y si quieres reloj. Sirve para medirte, no para adivinar.", en: "Built on the real exam's structure: pick level, length and whether you want the clock. To measure yourself, not to guess." } },
      { imagen: "jlptest-repaso",
        titulo: { es: "Repaso espaciado", en: "Spaced repetition" },
        texto: { es: "Cada palabra vuelve justo antes de que se te olvide. Si aciertas se aleja, si fallas regresa.", en: "Each word comes back right before you forget it. Get it right and it moves away; miss it and it returns." } },
      { imagen: "jlptest-noticias",
        titulo: { es: "Noticias a tu nivel", en: "News at your level" },
        texto: { es: "Lo que pasa en Japón, contado para tu nivel: con furigana, la gramática marcada y preguntas. Cinco al día, y tres se leen sin cuenta.", en: "What's happening in Japan, told at your level: with furigana, the grammar highlighted and questions. Five a day, and three can be read without an account." } },
    ],
  },
  {
    id: "dailychallenge",
    nombre: "Daily Challenge",
    dominio: "dailychallenge.click",
    url: "https://dailychallenge.click",
    playTester: "https://play.google.com/apps/testing/click.dailychallenge.twa",
    paquetePlay: "click.dailychallenge.twa",
    bundleIos: "click.dailychallenge.app",
    appStoreId: "6842245429",   // https://apps.apple.com/app/id6842245429 («Daily Challenge: Arcade»), la 1.1.1 a la venta desde el 5-dic-2026
    acento: "caparazon",
    lema: {
      es: "Un reto arcade nuevo cada día, de píxel gordo y 128 colores.",
      en: "A new arcade challenge every day, in fat pixels and 128 colours.",
    },
    descripcion: {
      es: "Una partida por persona y top 10 a medianoche. Gratis.",
      en: "One run per person and a top 10 at midnight. Free.",
    },
    datos: [
      // Lo que dice dailychallenge.click/juegos el 2026-10-20 (40 recreativas) y public/content/maps (147).
      { valor: "40", etiqueta: { es: "recreativas", en: "arcade games" } },
      { valor: "147", etiqueta: { es: "mapas", en: "maps" } },
      { valor: "1", etiqueta: { es: "partida/día", en: "run/day" } },
    ],
    etiquetas: { es: ["Juegos", "Android", "iOS", "Web"], en: ["Games", "Android", "iOS", "Web"] },
    pantallas: [
      { imagen: "dailychallenge-juego",
        titulo: { es: "El reto de hoy", en: "Today's challenge" },
        texto: { es: "Un juego distinto cada día, con su mapa y su música. Una partida por persona: la misma para todo el mundo.", en: "A different game every day, with its own map and music. One run per person: the same one for everybody." } },
      { imagen: "dailychallenge-juegos",
        titulo: { es: "40 recreativas", en: "40 arcade games" },
        texto: { es: "Escritos en JavaScript puro, sin motor ni descargas, con la paleta y el sonido de una consola de 1977.", en: "Written in plain JavaScript, no engine and no downloads, with the palette and sound of a 1977 console." } },
      { imagen: "dailychallenge-party",
        titulo: { es: "Modo party", en: "Party mode" },
        texto: { es: "Creas una sala, pasas el código a tus amigos y juegan las mismas rondas. La tabla se actualiza en vivo.", en: "Create a room, share the code with your friends and play the same rounds. The table updates live." } },
    ],
  },
  {
    // Estrategia en tiempo real en una isla con volcán, el juego completo (ya
    // no la demo): en la web en kazan.dailychallenge.click (y como «juego
    // extra» en Daily Challenge), en línea desde el 22-oct y en Google Play
    // desde el 23-oct-2026 (prueba cerrada, dev.ayotl.kazan, con AdMob). El
    // nombre es 火山, «volcán» en japonés. Las cifras salen de sim/sim.js y
    // sim/mapa.js del repo jadhasfuh/kazan.
    id: "kazan",
    nombre: "Kazan",
    dominio: "kazan.dailychallenge.click",
    url: "https://kazan.dailychallenge.click",
    playTester: "https://play.google.com/apps/testing/dev.ayotl.kazan",
    paquetePlay: "dev.ayotl.kazan",
    bundleIos: "dev.ayotl.kazan",
    appStoreId: "6826747985",   // https://apps.apple.com/app/id6826747985 («Kazan: Volcano Island»)
    acento: "agua",
    apaisada: true,
    lema: {
      es: "Levanta tu ciudad, arma tu ejército y escapa de la lava.",
      en: "Build your city, raise an army and outrun the lava.",
    },
    descripcion: {
      es: "Estrategia en tiempo real en una isla con volcán: obreros, tropas, niebla de guerra y una erupción que se come el mapa. Solo contra la computadora o en línea, en el reto de la isla (hasta 12 naciones, con rondas de lunes a jueves y de jueves a lunes) o en una sala con código para tus amigos. En la web, en Android y en iPhone, gratis.",
      en: "Real-time strategy on a volcano island: workers, troops, fog of war and an eruption that eats the map. Solo against the computer or online, in the island challenge (up to 12 nations, with rounds from Monday to Thursday and Thursday to Monday) or a room with a code for your friends. On the web, Android and iPhone, free.",
    },
    datos: [
      { valor: "12", etiqueta: { es: "edificios", en: "buildings" } },
      { valor: "9", etiqueta: { es: "tropas", en: "unit types" } },
      { valor: "4", etiqueta: { es: "islas", en: "island types" } },
    ],
    etiquetas: { es: ["Juegos", "Android", "iOS", "Web"], en: ["Games", "Android", "iOS", "Web"] },
    pantallas: [
      { imagen: "kazan-ciudad",
        titulo: { es: "Obreros que recogen y construyen", en: "Workers who gather and build" },
        texto: { es: "Empiezas con tu base y cuatro obreros: tres ya cortan madera y uno saca hierro. Cada árbol y cada veta se agotan, así que la ciudad crece hacia el bosque y la sierra.", en: "You start with your base and four workers: three already chop wood and one mines iron. Every tree and every seam runs out, so the city grows toward the forest and the hills." } },
      { imagen: "kazan-construir",
        titulo: { es: "Una cuadrícula que dice dónde", en: "A grid that says where" },
        texto: { es: "Eliges un edificio y la isla se pinta de verde donde cabe y de rojo donde no: árboles, mineral, agua, montaña o por donde viene la lava. El fantasma se arrastra con el dedo y una torre enseña su alcance.", en: "Pick a building and the island turns green where it fits and red where it doesn't: trees, ore, water, mountain or where the lava is headed. The ghost drags with your finger and a tower shows its range." } },
      { imagen: "kazan-cuartel",
        titulo: { es: "Nueve tropas que se contrarrestan", en: "Nine unit types that counter each other" },
        texto: { es: "Soldado barato, francotirador de alcance, moto que caza obreros, médico que cura a los suyos, tanque que pega el doble a los edificios, artillería que dispara a siete casillas, explorador que corre, dron que vuela sobre el agua, y el obrero. Las tropas en marcha atacan lo que encuentran.", en: "A cheap soldier, a long-range sniper, a bike that hunts workers, a medic that heals its own, a tank that hits buildings twice as hard, artillery that shoots seven tiles away, a fast scout, a drone that flies over water, and the worker. Troops on the march attack whatever they find." } },
      { imagen: "kazan-tropas",
        titulo: { es: "Hecho para el dedo", en: "Made for a finger" },
        texto: { es: "Tocas un muñeco y se elige su grupo. Dejas el dedo quieto un momento y arrastras: eliges todo lo que quede en el área. Luego tocas a dónde van.", en: "Tap a figure and its group is selected. Hold still for a moment and drag: everything inside the area is selected. Then tap where they go." } },
      { imagen: "kazan-lava",
        titulo: { es: "El volcán se come la isla", en: "The volcano eats the island" },
        texto: { es: "A un cuarto de la partida hace erupción. La lava avanza por tierra, casilla a casilla, y el agua la para. Si se come tu base, sigues con la gente que te quede: huir también es jugar.", en: "A quarter of the way in, it erupts. The lava moves over land, tile by tile, and water stops it. If it swallows your base, you carry on with whoever is left: running is part of the game." } },
      { imagen: "kazan-nieve",
        titulo: { es: "Cuatro islas", en: "Four islands" },
        texto: { es: "Bosque, nieve, desierto y pantano, cada una con su propio mapa a partir de una semilla. En el pantano las ciénagas frenan y no se construye; en el desierto casi no hay agua donde esconderse.", en: "Forest, snow, desert and swamp, each with its own map from a seed. In the swamp the marshes slow you down and can't be built on; in the desert there is hardly any water to hide behind." } },
    ],
  },
  {
    // Se juega en la web dentro de Daily Challenge (como «juego extra», sin
    // anuncios). La app, con AdMob, es pública en Google Play desde el
    // 30-oct-2026; en la App Store, en revisión (con bundleIos y appStoreId la
    // insignia sale sola cuando Apple la apruebe). Las cifras salen del
    // código: www/game/weapons.js, maps.js y campaign.js del repo jadhasfuh/warzone.
    id: "warzone",
    nombre: "War Zone",
    dominio: "dailychallenge.click/warzone",
    url: "https://dailychallenge.click/warzone",
    paquetePlay: "dev.ayotl.warzone",
    bundleIos: "dev.ayotl.warzone",
    appStoreId: "6827221095",   // «War Zone» en App Store Connect; la 1.0 (compilación 25) aprobada el 5-nov-2026 tras el «Information Needed» del 31-oct
    acento: "caparazon",
    apaisada: true,
    lema: {
      es: "Batallas por turnos de soldados, estilo Atari 2600.",
      en: "Turn-based stick-figure battles, Atari 2600 style.",
    },
    descripcion: {
      es: "Terreno que se rompe, doce armas, campaña, retos, partidas pasando el teléfono y en línea. Gratis, con anuncios.",
      en: "Destructible terrain, twelve weapons, a campaign, challenges, pass-the-phone and online matches. Free, with ads.",
    },
    datos: [
      { valor: "12", etiqueta: { es: "armas", en: "weapons" } },
      { valor: "8", etiqueta: { es: "mapas", en: "maps" } },
      { valor: "10", etiqueta: { es: "misiones", en: "missions" } },
    ],
    etiquetas: { es: ["Juegos", "Android", "iOS"], en: ["Games", "Android", "iOS"] },
    pantallas: [
      { imagen: "warzone-castillo",
        titulo: { es: "El terreno se rompe", en: "The ground breaks" },
        texto: { es: "Cada granada deja un cráter. El muro que te cubría deja de cubrirte en tres turnos, y un buen tiro puede tirar a alguien al vacío.", en: "Every grenade leaves a crater. The wall that covered you stops covering you in three turns, and a good shot can knock someone off the map." } },
      { imagen: "warzone-isla",
        titulo: { es: "Doce armas", en: "Twelve weapons" },
        texto: { es: "Granada, rifle y bota sin límite. Bazuca, francotirador, bomba, pico, plataforma, muro y hara kiri con munición contada. El láser y el lanzagranadas se ganan.", en: "Grenade, rifle and boot, unlimited. Bazooka, sniper, bomb, pickaxe, platform, wall and hara-kiri with counted ammo. The laser and the grenade launcher are earned." } },
      { imagen: "warzone-campana",
        titulo: { es: "Campaña de diez misiones", en: "A ten-mission campaign" },
        texto: { es: "Del tres contra tres en la isla al seis contra seis en la cueva. Cada misión ganada abre un mapa, un arma o un gorro.", en: "From three-on-three on the island to six-on-six in the cave. Each mission won unlocks a map, a weapon or a hat." } },
      { imagen: "warzone-pasa",
        titulo: { es: "Pasa el teléfono", en: "Pass the phone" },
        texto: { es: "Dos jugadores en el mismo aparato. Entre turno y turno la pantalla se apaga para que nadie vea el plan del otro.", en: "Two players on the same device. Between turns the screen goes dark so nobody sees the other side's plan." } },
      { imagen: "warzone-menu",
        titulo: { es: "En línea, sin servidor de juego", en: "Online, with no game server" },
        texto: { es: "Salas con código de cinco letras, uno contra uno y dos contra dos cooperativo, ranking por victorias. Sólo viajan los botones que pulsas: la partida se calcula igual en cada teléfono.", en: "Rooms with a five-letter code, one-on-one and two-on-two co-op, a ranking by wins. Only the buttons you press travel: every phone computes the same match." } },
      { imagen: "warzone-vector",
        titulo: { es: "Dos estilos", en: "Two looks" },
        texto: { es: "La paleta de una consola de 1977, o puro contorno: líneas blancas sobre negro. Mismo juego, mismas reglas; sólo cambia el dibujo.", en: "The palette of a 1977 console, or pure outline: white lines on black. Same game, same rules; only the drawing changes." } },
    ],
  },
  {
    // «La procesión de los dormidos» es el nombre de trabajo (octubre de 2026).
    // La demo (capítulos 1 a 3) se juega en Daily Challenge, la app de juegos,
    // como War Zone; ayotl.dev/procesion redirige allá (next.config.ts). El
    // juego completo va a itch.io y a Google Play. Las cifras salen del guion
    // (PROCESION.md del repo procesion-de-los-dormidos).
    id: "procesion",
    nombre: "La procesión de los dormidos (demo)",
    dominio: "dailychallenge.click/procesion",
    url: "https://dailychallenge.click/procesion",
    acento: "tierra",
    apaisada: true,
    lema: {
      es: "Survival horror en las calles reales de Sahuayo, estilo FAITH y Atari 2600.",
      en: "Survival horror on the real streets of Sahuayo, FAITH and Atari 2600 style.",
    },
    descripcion: {
      es: "Liobas vuelve después de quince años y el pueblo despertó a otra cosa. Ocho capítulos de historia; la demo trae los tres primeros, gratis.",
      en: "Liobas comes back after fifteen years and the town woke up to something else. An eight-chapter story; the demo has the first three, free.",
    },
    datos: [
      { valor: "8", etiqueta: { es: "capítulos", en: "chapters" } },
      { valor: "1 h 30", etiqueta: { es: "de historia", en: "of story" } },
      { valor: "21", etiqueta: { es: "documentos", en: "documents" } },
    ],
    etiquetas: { es: ["Juegos", "Terror", "Web"], en: ["Games", "Horror", "Web"] },
    pantallas: [
      { imagen: "procesion-titulo",
        titulo: { es: "Líneas sobre negro", en: "Lines on black" },
        texto: { es: "Lienzo de 240 por 160, la paleta de 128 colores del Atari 2600, un acento por lugar y un monitor viejo encima: líneas de barrido, viñeta y estática que crece cuando algo se acerca.", en: "A 240 by 160 canvas, the Atari 2600's 128-colour palette, one accent colour per place and an old monitor on top: scanlines, vignette and static that grows when something gets close." } },
      { imagen: "procesion-boulevard",
        titulo: { es: "Las calles de verdad", en: "The real streets" },
        texto: { es: "El trazo del centro de Sahuayo sale de OpenStreetMap: la central de autobuses, la Presidencia, Constitución, la plaza, el mercado. Las cuadras se acortan; los nombres no cambian.", en: "The layout of downtown Sahuayo comes from OpenStreetMap: the bus station, the town hall, Constitución, the plaza, the market. Blocks get shorter; the names stay." } },
      { imagen: "procesion-plaza",
        titulo: { es: "Un pueblo que no está vacío", en: "A town that isn't empty" },
        texto: { es: "La gente sigue ahí, haciendo lo de siempre: barrer, vender, rezar, mirar la Parroquia. No se mueren: se caen y se levantan. Y responden a su propio nombre.", en: "The people are still there, doing what they always did: sweeping, selling, praying, staring at the church. They don't die: they fall and get up. And they answer to their own name." } },
      { imagen: "procesion-catacumbas",
        titulo: { es: "La historia se lee", en: "The story is read" },
        texto: { es: "Veintiún documentos con voz propia: partes de la policía, actas de cabildo, cartas sin enviar, hojas de oración, la libreta de un cura. Los nombres que aprendes ahí son la munición del final.", en: "Twenty-one documents, each in its own voice: police reports, council minutes, unsent letters, prayer sheets, a priest's notebook. The names you learn there are the ammunition for the ending." } },
      { imagen: "procesion-torre",
        titulo: { es: "Campanas que suenan solas", en: "Bells that ring on their own" },
        texto: { es: "Todo el sonido es chiptune sintetizado al vuelo, y los diálogos los lee una voz de chip, letra por letra, con la boca del retrato sincronizada. Sin un solo archivo de audio.", en: "All the sound is chiptune synthesized on the fly, and a chip voice reads the dialogue letter by letter, with the portrait's mouth in sync. Not a single audio file." } },
      { imagen: "procesion-ayotl",
        titulo: { es: "Lo que hay abajo", en: "What's underneath" },
        texto: { es: "Cinemáticas rotoscopiadas con líneas, como las de FAITH, en los momentos que importan. Lo que despertó bajo el cerro no se ve nunca completo. Ficción: la Hermandad, la vasija y los túneles son invención.", en: "Rotoscoped line cinematics, FAITH style, at the moments that matter. What woke up under the hill is never fully seen. Fiction: the Brotherhood, the vessel and the tunnels are invented." } },
    ],
  },
  {
    // Shoot 'em up vertical de líneas de neón, séptimo producto (3-nov-2026): se
    // juega en la web dentro de Daily Challenge como «juego extra»; la app con
    // AdMob está a la venta en la App Store desde el 9-nov-2026 (la insignia sale
    // con bundleIos + appStoreId) y es pública en Google Play desde el 26-nov-2026
    // (la insignia salió sola con paquetePlay). ZANEI es 残影, «la imagen que queda de
    // lo que se fue». Las cifras salen del código: www/game/niveles.js, armas.js y
    // enemigos.js del repo zanei.
    id: "zanei",
    nombre: "ZANEI",
    dominio: "dailychallenge.click/zanei",
    url: "https://dailychallenge.click/zanei",
    paquetePlay: "dev.ayotl.zanei",
    bundleIos: "dev.ayotl.zanei",
    appStoreId: "6830828241",   // https://apps.apple.com/app/id6830828241 («ZANEI»), la 1.0.9 aprobada el 8/9-nov-2026
    acento: "agua",
    lema: {
      es: "Una piloto sin cuerpo contra una invasión que sólo sabe repetirse.",
      en: "A bodiless pilot against an invasion that only knows how to repeat itself.",
    },
    descripcion: {
      es: "Shoot 'em up vertical dibujado con líneas de neón: doce niveles en tres actos, siete municiones, bombas, jefes que se rompen por partes y una historia por radio que reacciona a cómo juegas. Música clásica pasada a techno. Gratis en la web, en Android y en iPhone y iPad.",
      en: "A vertical shoot 'em up drawn in neon lines: twelve levels in three acts, seven weapons, bombs, bosses that break apart piece by piece and a radio story that reacts to how you play. Classical music turned into techno. Free on the web, on Android and on iPhone and iPad.",
    },
    datos: [
      { valor: "12", etiqueta: { es: "niveles", en: "levels" } },
      { valor: "7", etiqueta: { es: "municiones", en: "weapons" } },
      { valor: "20", etiqueta: { es: "enemigos", en: "enemy types" } },
    ],
    etiquetas: { es: ["Juegos", "Android", "iOS", "Web"], en: ["Games", "Android", "iOS", "Web"] },
    pantallas: [
      { imagen: "zanei-titulo",
        titulo: { es: "Líneas de neón sobre negro", en: "Neon lines on black" },
        texto: { es: "Todo lo dibuja el juego en cada cuadro, con brillo de fósforo: la nave, la ciudad en ruinas, el mar, la luna, la colmena. La cámara va detrás y encima de la nave, y el camino se curva como visto desde un avión.", en: "The game draws everything every frame, with a phosphor glow: the ship, the ruined city, the sea, the moon, the hive. The camera sits behind and above the ship, and the road curves as if seen from a plane." } },
      { imagen: "zanei-juego",
        titulo: { es: "Un dedo y una ráfaga", en: "One finger and a burst" },
        texto: { es: "Arrastras para mover la nave; un toque en DISPARO suelta una ráfaga y mantenerlo dispara seguido. Siete municiones que se cambian recogiendo el icono, potencia de cuatro niveles y bombas que borran las balas.", en: "Drag to move the ship; a tap on FIRE fires a burst and holding it fires nonstop. Seven weapons swapped by picking up the icon, four power levels and bombs that wipe the bullets." } },
      { imagen: "zanei-jefe",
        titulo: { es: "Jefes por partes", en: "Bosses in pieces" },
        texto: { es: "Una barra de OBJETIVO se llena al acercarte al jefe y se vuelve su barra de vida. Torretas, vainas y espinas se rompen por separado; cuando no queda nada fuera, el núcleo se destapa y cambia de patrón.", en: "A TARGET bar fills as you approach the boss and becomes its health bar. Turrets, pods and spines break separately; when nothing is left outside, the core opens up and changes its pattern." } },
      { imagen: "zanei-dialogo",
        titulo: { es: "La historia por radio", en: "The story over the radio" },
        texto: { es: "NOA, la piloto; VEGA, la doctora que dirige el proyecto; CONTROL, la torre. Hablan en cuadros que no pausan la partida, y lo que dicen depende de cómo juegas: la torre sólo confirma una transferencia si perdiste una nave.", en: "NOA, the pilot; VEGA, the doctor who runs the project; CONTROL, the tower. They talk in boxes that never pause the game, and what they say depends on how you play: the tower only confirms a transfer if you lost a ship." } },
      { imagen: "zanei-interludio",
        titulo: { es: "Entre nivel y nivel", en: "Between levels" },
        texto: { es: "Al dar SIGUIENTE la nave vuelve a volar sola, la pantalla se funde a negro y sale un cuadro dibujado a línea con un pensamiento de la piloto. Las cinemáticas cambian con la historia: en el segundo acto la transmisión se corta; en el tercero, el dibujo se copia a sí mismo.", en: "When you press NEXT the ship flies on alone, the screen fades to black and a line-drawn frame appears with one thought from the pilot. The cutscenes change with the story: in the second act the transmission breaks up; in the third, the drawing copies itself." } },
      { imagen: "zanei-resultado",
        titulo: { es: "La ficha y los récords", en: "The score card and the records" },
        texto: { es: "Al terminar: tiempo, destruidos, precisión, bombas, naves perdidas, bono y rango. La historia lleva los doce niveles seguidos; el arcade, los doce sin pausa, tres actos de cuatro, cada nivel suelto y la Señal del día: un reto de tres minutos que cambia cada día. Récords mundiales por dificultad. En español, inglés y japonés.", en: "At the end: time, kills, accuracy, bombs, ships lost, bonus and rank. Story mode runs the twelve levels in a row; Arcade has all twelve nonstop, three acts of four, every level on its own and the Daily Signal: a three-minute challenge that changes every day. World records per difficulty. In Spanish, English and Japanese." } },
    ],
  },
  {
    // Juego de soltar y fusionar panes, noveno producto (27-nov-2026): pixel art
    // de 16 colores estilo PC-98, en negro y rosa. Es un DEMO EN PRUEBAS que se
    // juega en la web dentro de Daily Challenge como «juego extra»; la app con
    // AdMob (dev.ayotl.panpam) es SÓLO PARA ANDROID: Apple la rechazó por 4.3(a)
    // y desde el 2-dic-2026 PanPam! es Android y web, sin iOS. La insignia de
    // Google Play saldrá sola con paquetePlay. Las cifras salen
    // del código: www/game/config.js (la cadena), www/core/paleta.js y
    // www/game/textos.js del repo ayotl-drop.
    id: "panpam",
    nombre: "PanPam! (demo)",
    dominio: "dailychallenge.click/panpam",
    url: "https://dailychallenge.click/panpam",
    ficha: "https://dailychallenge.click/juegos/panpam",
    paquetePlay: "dev.ayotl.panpam",
    acento: "tierra",
    lema: {
      es: "Suelta panes, junta dos iguales y hazlos crecer hasta la gran Ayotl dorada.",
      en: "Drop sweet breads, match two of a kind and grow them into the great golden Ayotl.",
    },
    descripcion: {
      es: "Juego de soltar y fusionar con pan dulce mexicano y dulces japoneses, en pixel art de 16 colores estilo PC-98, negro y rosa. Reto del día igual para todos, modo libre, colección de diez panes y récords en línea. Bach en arreglo electro-barroco. Es un demo en pruebas: gratis y sin anuncios en la web.",
      en: "A drop-and-merge game with Mexican sweet bread and Japanese sweets, in 16-colour PC-98-style pixel art, black and pink. A daily challenge that is the same for everyone, free play, a collection of ten breads and online records. Bach in an electro-baroque arrangement. It is a demo in testing: free and ad-free on the web.",
    },
    datos: [
      { valor: "10", etiqueta: { es: "panes", en: "breads" } },
      { valor: "16", etiqueta: { es: "colores", en: "colours" } },
      { valor: "3", etiqueta: { es: "idiomas", en: "languages" } },
    ],
    etiquetas: { es: ["Juegos", "Demo", "Web"], en: ["Games", "Demo", "Web"] },
    pantallas: [
      { imagen: "panpam-titulo",
        titulo: { es: "Negro y rosa, como en una PC-98", en: "Black and pink, like a PC-98" },
        texto: { es: "Pixel art de 16 colores, al estilo de las computadoras japonesas de finales de los ochenta. Desde la portada se entra al reto de hoy, al modo libre y a la colección. Se juega en vertical y con un dedo, en español, inglés y japonés.", en: "16-colour pixel art, in the style of the Japanese computers of the late eighties. The title screen leads to today's challenge, free play and the collection. You play in portrait with one finger, in Spanish, English and Japanese." } },
      { imagen: "panpam-juego",
        titulo: { es: "Suelta, junta y ¡pam!", en: "Drop, match and pam!" },
        texto: { es: "Sueltas un pan a la vez dentro del vaso. Dos iguales que se tocan se funden en el siguiente de la cadena: dango, polvorón, daifuku de fresa, dona, dorayaki, concha, melonpan, pan de muerto, rosca de Reyes y la gran Ayotl dorada, un pan con forma de tortuga. Si los panes pasan la línea, se acabó.", en: "You drop one bread at a time into the cup. Two of a kind that touch merge into the next one in the chain: dango, polvorón, strawberry daifuku, donut, dorayaki, concha, melon pan, pan de muerto, rosca de Reyes and the great golden Ayotl, a bread shaped like a turtle. If the breads go over the line, the game is over." } },
      { imagen: "panpam-carga",
        titulo: { es: "Momo y Kai cargan el pan", en: "Momo and Kai carry the bread" },
        texto: { es: "Dos personajes originales, chibis de estilo gothic lolita y aristócrata: Momo, tsundere de pelo rosa, y Kai, alegre y con una bufanda de rayas que le tapa la boca. Cargan el pan arriba del vaso, como si nada si es chico y con todo el esfuerzo si es grande, y lo comentan al soltarlo. Los dibujos se generaron con IA a partir de descripciones propias y se pasaron a 16 colores.", en: "Two original characters, chibis in gothic lolita and aristocrat style: Momo, a pink-haired tsundere, and Kai, cheerful and with a striped scarf that covers his mouth. They carry the bread above the cup, effortlessly if it is small and with all their strength if it is big, and comment on it when you drop it. The drawings were generated with AI from our own descriptions and reduced to 16 colours." } },
      { imagen: "panpam-estallido",
        titulo: { es: "Bach con bombo electrónico", en: "Bach with an electronic kick drum" },
        texto: { es: "Las fusiones estallan y, si van en cadena, sube el multiplicador. De fondo suenan Bach y otros clásicos de dominio público, sacados de partitura y arreglados en «electro-barroco»: clavecín, órgano, caja de música y bombo electrónico. La música y los efectos los sintetiza el propio juego.", en: "Merges burst and, when they chain, the multiplier goes up. In the background, Bach and other public-domain classics, taken from the score and arranged as “electro-baroque”: harpsichord, organ, music box and an electronic kick drum. The game itself synthesises the music and the sound effects." } },
      { imagen: "panpam-fin",
        titulo: { es: "El reto del día", en: "The daily challenge" },
        texto: { es: "La misma secuencia de panes para todo el mundo, que cambia cada día en hora de México; jugarlo días seguidos suma racha. El modo libre es para jugar a tu ritmo. Los récords van a tablas en línea con unas iniciales, sin cuenta.", en: "The same sequence of breads for everyone, changing every day on Mexico time; playing it on consecutive days builds a streak. Free play is for going at your own pace. Records go to online tables with a set of initials, no account." } },
      { imagen: "panpam-album",
        titulo: { es: "La colección y los premios", en: "The collection and the prizes" },
        texto: { es: "Los diez panes que vas descubriendo quedan en tu colección, y jugando ganas premios para vestir a Momo y a Kai: sombreros y colores de pelo. Todo eso se guarda en tu aparato. Es un demo en pruebas y puede cambiar de un día para otro; la app para Android y iPhone, con anuncios, viene después.", en: "The ten breads you discover stay in your collection, and by playing you earn prizes to dress up Momo and Kai: hats and hair colours. All of that is kept on your device. It is a demo in testing and can change from one day to the next; the app for Android and iPhone, with ads, comes later." } },
    ],
  },
  {
    // App de estudio para las certificaciones de Salesforce, décimo producto
    // (30-dic-2026): Capacitor, Android y iPhone, sin versión web pública (por
    // eso va sin `url`; la página dice «Próximamente»). Las apps están creadas
    // en las dos tiendas y en camino: las insignias saldrán solas con
    // paquetePlay y con bundleIos + appStoreId en cuanto las publiquen. Las
    // cifras salen del contenido del repo sf-master (contenido/admin) el
    // 31-dic-2026: 514 preguntas activas, 8 secciones y la interfaz en es/en.
    // No es oficial: Salesforce sólo se nombra para decir de qué trata, y el
    // aviso de que no hay afiliación va en la descripción.
    id: "sfmaster",
    nombre: "SF Master",
    dominio: "Android · iPhone",
    paquetePlay: "dev.ayotl.sfmaster",
    bundleIos: "dev.ayotl.sfmaster",
    appStoreId: "6854420708",   // «SF Master: Cert Exam Prep» en App Store Connect, creada el 30-dic-2026
    acento: "agua",
    lema: {
      es: "Prepara tu certificación de Salesforce con simulacros con reloj y un roadmap por colores.",
      en: "Prepare for your Salesforce certification with timed practice exams and a color-coded roadmap.",
    },
    descripcion: {
      es: "App para preparar las certificaciones de Salesforce; empieza con Platform Administrator. Un examen de localización pinta tu roadmap, la práctica empieza por lo que más fallas y los simulacros llevan reloj y el reparto por secciones de la guía del examen. Preguntas originales, en español (con los términos de Salesforce en español de México) o en inglés, cada una con su explicación. Gratis, con anuncios y sin cuenta. SF Master no está afiliada a Salesforce, Inc. ni cuenta con su respaldo.",
      en: "An app to prepare for Salesforce certifications, starting with Platform Administrator. A placement exam paints your roadmap, practice starts with what you miss most, and practice exams are timed and follow the section weights of the exam guide. Original questions, in English or in Spanish (with the terms Salesforce uses in Latin American Spanish), each with its explanation. Free, with ads and no account. SF Master is not affiliated with or endorsed by Salesforce, Inc.",
    },
    datos: [
      { valor: "+600", etiqueta: { es: "preguntas", en: "questions" } },
      { valor: "8", etiqueta: { es: "secciones", en: "sections" } },
      { valor: "2", etiqueta: { es: "idiomas", en: "languages" } },
    ],
    etiquetas: { es: ["Certificaciones", "Android", "iOS"], en: ["Certifications", "Android", "iOS"] },
    pantallas: [
      { imagen: "sfmaster-inicio",
        titulo: { es: "Qué tan listo estás", en: "How ready you are" },
        texto: { es: "Un número contra el 68 % que pide el examen, calculado con lo que has contestado en cada sección y con su peso. Al lado, la racha, la meta del día y un botón que arma una sesión de diez preguntas a tu medida.", en: "One number against the 68% the exam asks for, worked out from your answers in each section and its weight. Next to it, your streak, the daily goal and a button that builds a ten-question session tailored to you." } },
      { imagen: "sfmaster-roadmap",
        titulo: { es: "El temario, por colores", en: "The outline, color-coded" },
        texto: { es: "Las ocho secciones del examen con su peso y, dentro, sus temas. Un examen de localización de 24 preguntas pinta el primer color; después cada tema se gana el suyo con tus respuestas: verde, amarillo o rojo. Cada tema trae un resumen, las ideas clave y enlaces a la documentación.", en: "The eight exam sections with their weights and, inside, their topics. A 24-question placement exam paints the first color; after that each topic earns its own from your answers: green, yellow or red. Every topic has a summary, the key ideas and links to the documentation." } },
      { imagen: "sfmaster-examen",
        titulo: { es: "Simulacros con reloj", en: "Timed practice exams" },
        texto: { es: "Sesenta preguntas en 105 minutos, con el reparto por secciones de la guía del examen, o versiones de 15 y de 30. Marcas preguntas para revisarlas, ves cuáles te faltan y no hay pistas hasta el final. Si sales de la app, el reloj sigue.", en: "Sixty questions in 105 minutes, with the section weights of the exam guide, or versions of 15 and 30. You flag questions for review, see which ones are left, and get no hints until the end. If you leave the app, the clock keeps running." } },
      { imagen: "sfmaster-flujo",
        titulo: { es: "Flows, fórmulas y jerarquías", en: "Flows, formulas and hierarchies" },
        texto: { es: "Los diagramas los dibuja la propia app, no son capturas de pantalla: flujos, procesos de aprobación, jerarquías de funciones y modelos de objetos. Las fórmulas y las reglas de validación van en bloques de código con resaltado.", en: "The app draws the diagrams itself, they are not screenshots: flows, approval processes, role hierarchies and object models. Formulas and validation rules come in highlighted code blocks." } },
      { imagen: "sfmaster-explicada",
        titulo: { es: "El porqué de cada opción", en: "The why behind every option" },
        texto: { es: "En la práctica la respuesta sale al momento: cuál era la correcta, por qué las demás no y una explicación con enlaces a Trailhead y a la Ayuda de Salesforce. Las preguntas son originales y se estudian en español o en inglés, que es como se presenta el examen; cada una cambia de idioma con un toque.", en: "In practice mode the answer comes right away: which option was right, why the others were not, and an explanation with links to Trailhead and Salesforce Help. The questions are original and can be studied in English, like the exam, or in Spanish; one tap switches any question." } },
      { imagen: "sfmaster-resultado",
        titulo: { es: "El resultado, por sección", en: "Your result, section by section" },
        texto: { es: "Al terminar un simulacro: el porcentaje contra el 68 %, las correctas, las falladas y las que quedaron sin contestar, el tiempo usado y una barra por sección con la raya del aprobatorio. Desde ahí se practica la sección más débil. Todo el avance se guarda en el teléfono, sin cuenta.", en: "When a practice exam ends: your percentage against 68%, correct, missed and unanswered, the time used and one bar per section with the passing mark. From there you can practice your weakest section. All progress stays on your phone, with no account." } },
    ],
  },
];

import type { Nota } from "./notas";

/**
 * Las dos notas del 19-dic-2026, las dos de Mercadito: los logos que pesaban más que la página (el directorio bajaba
 * 3.7 MB de logos para pintarlos a 76 píxeles) y el día en que Mercadito dejó de ser un piloto sin dejar de ser gratis
 * (una bandera que decidía dos cosas a la vez). En su propio archivo para no alargar notas.ts. Sin cifras de dinero ni
 * datos de usuarios.
 */
export const NOTAS_19_DIC: Nota[] = [
  {
    id: "los-logos-que-pesaban-mas-que-la-pagina",
    fecha: "2026-12-19",
    proyecto: "mercadito",
    titulo: {
      es: "Los logos que pesaban más que la página",
      en: "The logos that weighed more than the page",
    },
    entradilla: {
      es: "El directorio de Mercadito se sentía lento con mal internet. El servidor contestaba en un tercio de segundo, así que el problema no estaba ahí: la página bajaba 3.7 MB de logos para pintarlos del tamaño de una uña.",
      en: "Mercadito's directory felt slow on a bad connection. The server answered in a third of a second, so the problem wasn't there: the page downloaded 3.7 MB of logos to paint them the size of a fingernail.",
    },
    cuerpo: [
      { tipo: "p", texto: {
        es: "La queja era vaga: «el otro día estaba un poco lento, aunque quizá era el internet». Con una queja así lo primero es medir, y medir por partes. El servidor entregaba el directorio, la carta de un negocio y la lista de negocios en 0.25 a 0.4 segundos. El JavaScript de la página pesaba 164 KB. Nada de eso explica una página lenta.",
        en: "The complaint was vague: “it was a bit slow the other day, though maybe it was the connection”. With a complaint like that the first thing is to measure, and to measure in parts. The server delivered the directory, a business's menu and the list of businesses in 0.25 to 0.4 seconds. The page's JavaScript weighed 164 KB. None of that explains a slow page.",
      } },
      { tipo: "p", texto: {
        es: "Lo que sí la explica salió al sumar las imágenes. Cada negocio sube su logo desde el teléfono y Mercadito lo guardaba tal cual. El directorio pide un logo por negocio, y los pedía a tamaño original para pintarlos en un cuadro de 76 píxeles. Treinta logos sumaban 3.7 MB; uno solo pesaba 1.2 MB. Además se pedían todos al abrir la página, también los de los negocios que quedan veinte pantallas más abajo.",
        en: "What does explain it showed up when we added up the images. Each business uploads its logo from a phone and Mercadito stored it as is. The directory requests one logo per business, and it requested them at original size to paint them in a 76-pixel box. Thirty logos added up to 3.7 MB; a single one weighed 1.2 MB. And all of them were requested when the page opened, including those of businesses twenty screens further down.",
      } },
      { tipo: "cifras", cifras: [
        { valor: "3.7 MB", etiqueta: { es: "30 logos, antes", en: "30 logos, before" } },
        { valor: "68 KB", etiqueta: { es: "los mismos 30, ahora", en: "the same 30, now" } },
        { valor: "310 → 15 KB", etiqueta: { es: "una foto de producto en la tarjeta", en: "one product photo on its card" } },
      ] },
      { tipo: "h2", texto: { es: "Pedir la imagen del tamaño en que se va a ver", en: "Asking for the image at the size it will be shown" } },
      { tipo: "p", texto: {
        es: "El arreglo no cambia nada de lo que se ve. La dirección del logo acepta ahora un ancho, y el servidor devuelve una versión reducida en WebP. Sólo se aceptan unos cuantos anchos fijos, para que nadie pueda pedir miles de tamaños distintos, y cada versión se calcula una vez y se guarda en memoria. La página pide el ancho que corresponde a su cuadro y a la densidad de la pantalla.",
        en: "The fix changes nothing you can see. The logo's address now accepts a width, and the server returns a reduced WebP version. Only a handful of fixed widths are accepted, so nobody can ask for thousands of different sizes, and each version is computed once and kept in memory. The page asks for the width that matches its box and the screen's density.",
      } },
      { tipo: "codigo", texto: `<img src="/api/puestos/tacos-lupita/logo?v=87d5d1bd&w=96"
     srcset="…&w=96 2x, …&w=144 3x"
     width="76" height="76" loading="lazy" decoding="async">`, pie: {
        es: "El ancho (w), la versión (v) y la carga diferida. Con ancho y alto fijos, la página ya no brinca cuando llega cada logo.",
        en: "The width (w), the version (v) and lazy loading. With a fixed width and height the page no longer jumps as each logo arrives.",
      } },
      { tipo: "lista", puntos: {
        es: [
          "Si el reductor de imágenes falla, el servidor manda el original. Una miniatura que no sale no puede dejar a un negocio sin logo.",
          "Un logo en SVG o un GIF pasan sin tocar.",
          "La dirección lleva una huella del contenido. Con ella el navegador puede guardar la imagen un año, y cuando el negocio cambia su logo la dirección cambia y se ve al momento. Antes tardaba un día.",
          "Las fotos de los productos ya vivían en un almacenamiento que sabe redimensionar: bastó pedírselas del tamaño de la tarjeta.",
        ],
        en: [
          "If the image resizer fails, the server sends the original. A thumbnail that doesn't come out can't leave a business without its logo.",
          "An SVG or GIF logo passes through untouched.",
          "The address carries a fingerprint of the content. With it the browser can keep the image for a year, and when the business changes its logo the address changes and it shows at once. It used to take a day.",
          "Product photos already lived in storage that knows how to resize: it was enough to ask for them at the size of the card.",
        ],
      } },
      { tipo: "h2", texto: { es: "Lo que salió de paso", en: "What turned up along the way" } },
      { tipo: "p", texto: {
        es: "Buscando los logos aparecieron parientes del mismo problema. Tres listados leían de la base el logo entero de cada negocio sólo para saber si tenía uno. La carta hacía ocho consultas una detrás de otra cuando siete de ellas no dependen entre sí; ahora van juntas. Y al arrancar, dos peticiones que llegaban a la vez preparaban la base de datos dos veces, con un error ocasional que nadie había relacionado con nada.",
        en: "Looking for the logos, relatives of the same problem turned up. Three listings read each business's whole logo from the database just to know whether it had one. The menu ran eight queries one after another when seven of them don't depend on each other; now they go together. And at startup, two requests arriving at once prepared the database twice, with an occasional error nobody had connected to anything.",
      } },
      { tipo: "p", texto: {
        es: "La lección es vieja y la volvimos a pagar: «lento» no es un lugar. El servidor era rápido y la página era ligera, y aun así quien abría el directorio con dos rayitas de señal esperaba 3.7 MB de imágenes. Hay que medir lo que baja el teléfono, no lo que tarda el servidor.",
        en: "The lesson is old and we paid for it again: “slow” is not a place. The server was fast and the page was light, and still whoever opened the directory on two bars of signal waited for 3.7 MB of images. Measure what the phone downloads, not how long the server takes.",
      } },
    ],
  },
  {
    id: "dejar-de-ser-un-piloto-sin-dejar-de-ser-gratis",
    fecha: "2026-12-19",
    proyecto: "mercadito",
    titulo: {
      es: "Dejar de ser un piloto sin dejar de ser gratis",
      en: "No longer a pilot, still free",
    },
    entradilla: {
      es: "El estudio que acompañó el arranque de Mercadito se cerró en diciembre. Mercadito sigue, y sigue gratis para los negocios hasta el 31 de octubre de 2027, como se prometió. En el código, una sola bandera decidía las dos cosas.",
      en: "The study that accompanied Mercadito's start closed in December. Mercadito goes on, and stays free for businesses until October 31, 2027, as promised. In the code, a single flag decided both things.",
    },
    cuerpo: [
      { tipo: "p", texto: {
        es: "Desde septiembre de 2026 Mercadito se presentó como un piloto: gratis para los negocios, sin comisiones, y con un estudio sobre cómo vende el comercio chico por WhatsApp. El estudio se cerró en diciembre de 2026. Lo que se prometió a los negocios no cambia: Mercadito no cobra nada hasta el 31 de octubre de 2027, y antes de esa fecha se avisará con meses de anticipación cómo se sostiene después.",
        en: "Since September 2026 Mercadito presented itself as a pilot: free for businesses, no commissions, and with a study of how small shops sell over WhatsApp. The study closed in December 2026. What was promised to businesses doesn't change: Mercadito charges nothing until October 31, 2027, and before that date it will announce, months ahead, how it sustains itself afterwards.",
      } },
      { tipo: "h2", texto: { es: "Una bandera con dos significados", en: "One flag with two meanings" } },
      { tipo: "p", texto: {
        es: "En el código había una bandera llamada «piloto activo». Decidía que no asomara ningún precio, que el panel no ofreciera planes, que no salieran avisos de vencimiento. También decidía las frases: «gratis durante el piloto». Lo tentador era apagarla, porque el piloto terminó. Apagarla habría devuelto de golpe los precios, los planes y los avisos a más de sesenta negocios a los que se les dijo otra cosa.",
        en: "The code had a flag called “pilot active”. It decided that no price would show, that the panel wouldn't offer plans, that no expiry notices would go out. It also decided the wording: “free during the pilot”. The tempting move was to switch it off, because the pilot ended. Switching it off would have brought back, all at once, the prices, the plans and the notices for more than sixty businesses that had been told otherwise.",
      } },
      { tipo: "p", texto: {
        es: "La bandera nunca quiso decir «hay un estudio». Quiso decir «no se cobra hasta tal fecha», y el estudio era la razón de ese momento. Así que se quedó encendida, con una nota que dice lo que significa hoy, y lo que cambió fue todo lo que se lee: la franja al pie de cada carta, la portada, los términos, la política de privacidad, los mensajes de bienvenida y los paneles. Donde decía «durante el piloto» ahora dice la fecha.",
        en: "The flag never meant “there is a study”. It meant “nothing is charged until such a date”, and the study was the reason at the time. So it stayed on, with a note saying what it means today, and what changed was everything that is read: the strip at the foot of every menu, the home page, the terms, the privacy policy, the welcome messages and the panels. Where it said “during the pilot” it now says the date.",
      } },
      { tipo: "h2", texto: { es: "Lo que no se puede borrar", en: "What can't be deleted" } },
      { tipo: "lista", puntos: {
        es: [
          "La dirección de la página del piloto está impresa en tarjetas y escrita en mensajes ya enviados. Se queda, y ahora explica qué pasa después, que el estudio terminó, qué se sigue contando y qué no se guarda.",
          "La política de privacidad ya no habla de investigación. Dice lo que se cuenta hoy y para qué: que cada negocio vea cuántas veces se abre su carta y qué le piden más.",
          "Al reescribirla salieron dos datos que ya se guardaban y ningún texto decía: de dónde llega cada visita y qué se busca en una carta sin encontrarlo. Ahora están escritos.",
          "Se quitó una promesa que no se podía cumplir: «pide quedar fuera del conteo». No existía ningún interruptor por negocio.",
        ],
        en: [
          "The pilot page's address is printed on cards and written in messages already sent. It stays, and now explains what happens next, that the study ended, what is still counted and what isn't stored.",
          "The privacy policy no longer speaks of research. It says what is counted today and why: so each business can see how often its menu is opened and what is ordered most.",
          "Rewriting it surfaced two things that were already stored and no text mentioned: where each visit comes from and what people search for in a menu without finding it. They are written down now.",
          "A promise that couldn't be kept was removed: “ask to be left out of the count”. There was no per-business switch.",
        ],
      } },
      { tipo: "h2", texto: { es: "Abrir las tiendas no es abrir el producto", en: "Opening the stores is not opening the product" } },
      { tipo: "p", texto: {
        es: "El mismo día la app pasó de estar sólo en México a estar en las tiendas de los países de habla hispana. Eso es un interruptor en cada tienda. Que funcione de verdad para un negocio de otro país es otro trabajo: hoy el teléfono se valida con diez dígitos y se marca con el prefijo de México, la hora de «abierto ahora» es la del centro de México y los precios llevan el signo de pesos. Un negocio de fuera puede ver Mercadito; todavía no puede usarlo bien. Eso es lo que sigue.",
        en: "The same day the app went from being available only in Mexico to being in the stores of the Spanish-speaking countries. That is a switch in each store. Making it really work for a business in another country is a different job: today the phone number is validated as ten digits and dialled with Mexico's prefix, the “open now” clock is central Mexico's and prices carry the peso sign. A business abroad can see Mercadito; it can't yet use it well. That is what comes next.",
      } },
      { tipo: "p", texto: {
        es: "Para la próxima vez que una palabra del producto cambie de sentido: antes de tocar la bandera, preguntar qué decide de verdad, y buscar la palabra en todo lo que se lee, que casi nunca está en un solo archivo.",
        en: "For the next time a word in the product changes meaning: before touching the flag, ask what it actually decides, and look for the word in everything that is read, which is almost never in a single file.",
      } },
    ],
  },
];

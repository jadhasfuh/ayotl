import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { atari } from "@/app/fuentes";
import { TextoRico } from "@/components/aprende/TextoRico";
import { Cabecera } from "@/components/Cabecera";
import { EditorReto } from "@/components/EditorReto";
import { PoemaVivo } from "@/components/poemas/PoemaVivo";
import { IDIOMAS, ruta, t } from "@/lib/idioma";
import { idiomaDe } from "@/lib/paginas";
import { POEMAS, rutaPoema, videoDe } from "@/lib/poemas";
import type { Codigo } from "@/lib/retos";
import { sitio } from "@/lib/sitio";

type Props = { params: Promise<{ idioma: string; poema: string }> };

export function generateStaticParams() {
  return IDIOMAS.flatMap((i) => POEMAS.map((p) => ({ idioma: i.id, poema: p.id })));
}
export const dynamicParams = false;
// El vídeo aparece a la hora en que deja de ser privado: la página se rehace cada hora.
export const revalidate = 3600;

async function datosDe(params: Props["params"]) {
  const { poema } = await params;
  const idioma = await idiomaDe(params as Promise<{ idioma: string }>);
  const p = POEMAS.find((q) => q.id === poema);
  if (!p) notFound();
  return { p, idioma };
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { p, idioma } = await datosDe(params);
  const url = sitio() + rutaPoema(p, idioma);
  const titulo = `${p.titulo[idioma]}: ${idioma === "es" ? "un poema en ASCII" : "an ASCII poem"} · Ayotl`;
  return {
    title: titulo,
    description: p.resumen[idioma],
    alternates: { canonical: url, languages: { es: sitio() + rutaPoema(p, "es"), en: sitio() + rutaPoema(p, "en") } },
    openGraph: {
      type: "article", title: titulo, description: p.resumen[idioma], url, siteName: "Ayotl",
      locale: idioma === "es" ? "es_MX" : "en_US",
      images: [{ url: `${sitio()}/og/${idioma}`, width: 1200, height: 630, alt: "Ayotl" }],
    },
    twitter: { card: "summary_large_image", title: titulo, description: p.resumen[idioma] },
  };
}

/** Un poema en ASCII: el dibujo corriendo, el poema, el vídeo y el programa de Python que lo dibuja, para copiarlo. */
export default async function PaginaPoema({ params }: Props) {
  const { p, idioma } = await datosDe(params);
  const x = t(idioma);
  const es = idioma === "es";
  const video = videoDe(p, idioma);
  const c = p.codigo[idioma];
  const codigo: Codigo[] = [{
    lenguaje: "python", nombre: c.archivo, archivo: c.archivo, texto: c.texto, lineas: c.lineas,
    comando: `python3 ${c.archivo}`, salida: [es ? "(el dibujo, moviéndose en la terminal)" : "(the picture, moving in the terminal)"], ok: true,
  }];
  // el original en la lengua de la página (Martí en español) va solo; si no, la traducción son los versos que el
  // programa escribe después del original
  const lengua = p.lengua ?? "ja";
  const propio = lengua === idioma;
  const versos = propio ? [] : p.poema[idioma].filter((v) => v && v !== p.original.join(""));
  const lineas = (vs: string[]) => vs.map((v, i) => <span key={i}>{v}{i < vs.length - 1 && <br />}</span>);

  return (
    <>
      <a href="#contenido" className="salto">{x("irAlContenido")}</a>
      <Cabecera idioma={idioma} pagina="aprende" />
      <main id="contenido" className={`seccion ${atari.variable}`}>
        <div className="contenedor reto">
          <p className="dato"><Link href={ruta("aprende", idioma)}>← {x("aprendeTitulo")}</Link></p>
          <h1>{p.titulo[idioma]}</h1>
          <p className="dato">{es ? "Poemas en ASCII" : "ASCII poems"} · {p.autor}</p>

          <PoemaVivo id={p.id} poema={p.poema[idioma]} etiqueta={`${p.titulo[idioma]}: ${(propio ? p.original : versos).join(" ")}`} />

          <blockquote className="prosa" style={{ textAlign: "center", margin: "2rem auto" }}>
            {lengua === "ja" ? (
              <>
                <p lang="ja" style={{ fontSize: "1.25em", marginBottom: "0.25rem" }}>{p.original.join("　")}</p>
                {p.lectura && <p lang="ja-Latn" style={{ marginTop: 0, fontSize: "0.9em", fontStyle: "italic", opacity: 0.75 }}>{p.lectura}</p>}
              </>
            ) : (
              <p lang={lengua} style={propio ? undefined : { fontStyle: "italic", opacity: 0.85 }}>{lineas(p.original)}</p>
            )}
            {versos.length > 0 && <p>{lineas(versos)}</p>}
            <p style={{ fontSize: "0.9em", opacity: 0.75 }}>{p.autor}. {p.version[idioma]}</p>
          </blockquote>

          <div className="prosa"><TextoRico texto={p.intro[idioma]} /></div>

          {video && (
            <section aria-labelledby="video">
              <h2 id="video">{x("codigoVideo")}</h2>
              <div className="reto-video">
                <iframe src={`https://www.youtube-nocookie.com/embed/${video}`} title={p.titulo[idioma]} loading="lazy" allowFullScreen
                        allow="accelerometer; encrypted-media; gyroscope; picture-in-picture" />
              </div>
              <p><a href={`https://www.youtube.com/watch?v=${video}`} target="_blank" rel="noopener">{x("retosVerYoutube")} →</a></p>
              <div className="prosa"><TextoRico texto={p.musica[idioma]} /></div>
            </section>
          )}

          <section aria-labelledby="copiar">
            <h2 id="copiar">{x("codigoTitulo")}</h2>
            <EditorReto codigo={codigo} textos={{ copiar: x("retosCopiar"), copiado: x("retosCopiado"), salida: x("codigoComo") }} />
            <div className="prosa"><TextoRico texto={p.correr[idioma]} /></div>
          </section>
        </div>
      </main>
    </>
  );
}

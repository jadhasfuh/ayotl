import type { MetadataRoute } from "next";
import { APPS } from "@/lib/apps";
import { CURSOS, leccionesDe, rutaCurso, rutaLeccion } from "@/lib/aprende";
import { PROGRAMANDO, rutaCodigo } from "@/lib/aprende/programando";
import { PAGINAS, ruta } from "@/lib/idioma";
import { NOTAS } from "@/lib/notas";
import { POEMAS, rutaPoema } from "@/lib/poemas";
import { publicados } from "@/lib/retos";
import { sitio } from "@/lib/sitio";

// Dinámico por los retos: cada día entra uno (ver `publicados`).
export const dynamic = "force-dynamic";

export default function sitemap(): MetadataRoute.Sitemap {
  const base = sitio();
  const apps: MetadataRoute.Sitemap = APPS.map((app) => ({
    url: `${base}/apps/${app.id}`,
    lastModified: new Date(),
    changeFrequency: "monthly" as const,
    priority: 0.8,
    alternates: { languages: { es: `${base}/apps/${app.id}`, en: `${base}/en/apps/${app.id}` } },
  }));
  const paginas: MetadataRoute.Sitemap = PAGINAS.map((pagina) => ({
    url: base + ruta(pagina, "es"),
    lastModified: new Date(),
    changeFrequency: "monthly" as const,
    priority: pagina === "inicio" ? 1 : 0.7,
    alternates: {
      languages: { es: base + ruta(pagina, "es"), en: base + ruta(pagina, "en") },
    },
  }));
  const notas: MetadataRoute.Sitemap = NOTAS.map((n) => ({
    url: `${base}/notas/${n.id}`,
    lastModified: new Date(n.fecha),
    changeFrequency: "yearly" as const,
    priority: 0.6,
    alternates: { languages: { es: `${base}/notas/${n.id}`, en: `${base}/en/notes/${n.id}` } },
  }));
  const retos: MetadataRoute.Sitemap = publicados().map((r) => ({
    url: `${base}/retos/${r.slug}`,
    lastModified: r.fecha ? new Date(r.fecha) : new Date(),
    changeFrequency: "yearly" as const,
    priority: 0.5,
    alternates: { languages: { es: `${base}/retos/${r.slug}`, en: `${base}/en/challenges/${r.slug}` } },
  }));
  const cursos: MetadataRoute.Sitemap = CURSOS.flatMap((c) => [
    { url: base + rutaCurso(c.id, "es"), changeFrequency: "monthly" as const, priority: 0.6,
      alternates: { languages: { es: base + rutaCurso(c.id, "es"), en: base + rutaCurso(c.id, "en") } } },
    ...leccionesDe(c).map((l) => ({
      url: base + rutaLeccion(c.id, l.id, "es"), changeFrequency: "yearly" as const, priority: 0.5,
      alternates: { languages: { es: base + rutaLeccion(c.id, l.id, "es"), en: base + rutaLeccion(c.id, l.id, "en") } },
    })),
  ]);
  const codigos: MetadataRoute.Sitemap = PROGRAMANDO.map((p) => ({
    url: base + rutaCodigo(p, "es"), changeFrequency: "yearly" as const, priority: 0.5,
    alternates: { languages: { es: base + rutaCodigo(p, "es"), en: base + rutaCodigo(p, "en") } },
  }));
  const poemas: MetadataRoute.Sitemap = POEMAS.map((p) => ({
    url: base + rutaPoema(p, "es"), changeFrequency: "yearly" as const, priority: 0.5,
    alternates: { languages: { es: base + rutaPoema(p, "es"), en: base + rutaPoema(p, "en") } },
  }));
  // El research statement va sin alternates: existe sólo en inglés y las dos
  // direcciones apuntan a la misma canónica.
  const research: MetadataRoute.Sitemap = [
    {
      url: `${base}/en/research`,
      lastModified: new Date(),
      changeFrequency: "monthly" as const,
      priority: 0.6,
    },
    {
      url: `${base}/en/research/chronology`,
      lastModified: new Date(),
      changeFrequency: "monthly" as const,
      priority: 0.5,
    },
  ];
  return [...paginas, ...apps, ...notas, ...retos, ...cursos, ...codigos, ...poemas, ...research];
}

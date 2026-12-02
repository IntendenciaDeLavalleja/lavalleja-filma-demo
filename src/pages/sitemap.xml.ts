import type { APIRoute } from "astro";
import { locales, localizedRoutes, pathFor, publicRoutes } from "../lib/i18n";

export const GET: APIRoute = ({ site, url }) => {
  const entries = publicRoutes.flatMap((route) => {
    const versions = locales.map((locale) => ({
      locale,
      href: new URL(pathFor(locale, localizedRoutes[locale][route]), site ?? url).href,
    }));
    const alternates = [
      ...versions,
      { locale: "x-default", href: versions[0].href },
    ].map(({ locale, href }) => `<xhtml:link rel="alternate" hreflang="${locale}" href="${href}" />`).join("");
    return versions.map(({ href }) => `<url><loc>${href}</loc>${alternates}</url>`);
  });

  return new Response(
    `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n${entries.join("\n")}\n</urlset>\n`,
    { headers: { "Content-Type": "application/xml; charset=utf-8" } },
  );
};

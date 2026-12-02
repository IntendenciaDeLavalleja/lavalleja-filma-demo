import { es } from "../i18n/es";
import { en } from "../i18n/en";
import { pt } from "../i18n/pt";

export const locales = ["es", "en", "pt"] as const;
export type Locale = (typeof locales)[number];
export const defaultLocale: Locale = "es";

export const localizedRoutes = {
  es: { home: "", locations: "locaciones", services: "servicios", permits: "permisos", filming: "filmar-en-lavalleja", contact: "contacto", application: "solicitud" },
  en: { home: "", locations: "locations", services: "services", permits: "permits", filming: "filming-in-lavalleja", contact: "contact", application: "application" },
  pt: { home: "", locations: "locacoes", services: "servicos", permits: "permissoes", filming: "filmar-em-lavalleja", contact: "contato", application: "solicitacao" },
} as const;

export const publicRoutes = ["home", "locations", "services", "permits", "filming", "contact"] as const;
export type RouteKey = keyof (typeof localizedRoutes)["es"];

export const dictionaries: Record<Locale, typeof es> = {
  es,
  en,
  pt,
};

export function isLocale(value: string | undefined | null): value is Locale {
  return value === "es" || value === "en" || value === "pt";
}

export function detectLocaleFromPath(pathname: string): Locale {
  const segments = pathname.split("/").filter(Boolean);
  const head = segments[0];
  return isLocale(head) ? head : defaultLocale;
}

export function getDictionary(locale: Locale): typeof es {
  return dictionaries[locale];
}

export function pathFor(locale: Locale, path: string): string {
  const slug = path.replace(/^\/+|\/+$/g, "");
  return slug ? `/${locale}/${slug}/` : `/${locale}/`;
}

export function routeForPath(locale: Locale, pathname: string): RouteKey | undefined {
  const slug = pathname.split("/").filter(Boolean)[1] ?? "";
  const routes = localizedRoutes[locale];
  return (Object.keys(routes) as RouteKey[]).find((key) => routes[key] === slug);
}

export function switchLocalePath(
  currentPath: string,
  currentLocale: Locale,
  target: Locale
): string {
  const url = new URL(currentPath, "https://lavalleja.invalid");
  const slug = url.pathname.split("/").filter(Boolean)[1] ?? "";
  const key = routeForPath(currentLocale, url.pathname);
  const translatedSlug = key ? localizedRoutes[target][key] : slug;
  return `${pathFor(target, translatedSlug)}${url.search}${url.hash}`;
}

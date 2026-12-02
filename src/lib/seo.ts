import { dictionaries, type Locale, type RouteKey } from "./i18n";
import { homePanels } from "../data/homePanels";

export const siteName = "Lavalleja Filma";
export const siteLogo = "/marca/lavalleja-filma.png";
export const defaultShareImage = homePanels[0].image;
export const socialLocales: Record<Locale, string> = { es: "es_UY", en: "en_US", pt: "pt_BR" };

const applicationNames: Record<Locale, string> = {
  es: "Solicitud de permiso de rodaje",
  en: "Filming permit application",
  pt: "Solicitação de permissão de filmagem",
};

export function routeMetadata(locale: Locale, route: RouteKey | undefined) {
  const dictionary = dictionaries[locale];
  if (!route || route === "home") return dictionary.meta;
  if (route === "application") {
    return { title: `${applicationNames[locale]} · ${siteName}`, description: dictionary.permits.subtitle };
  }
  const page = dictionary[route];
  return { title: `${page.title} · ${siteName}`, description: page.subtitle };
}

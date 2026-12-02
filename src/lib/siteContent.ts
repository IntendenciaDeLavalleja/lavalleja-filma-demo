import { useMemo } from "react";
import type { Dictionary } from "../i18n/es";
import type { Locale } from "./i18n";
import {
  fetchSiteBundle,
  type ApiPage,
  type ApiPageSection,
  type ApiSetting,
  type SiteBundleResponse,
} from "./api";
import { useAsync } from "./useAsync";

const EMPTY_LOCATION_CATEGORIES = {
  sierras: "",
  agua: "",
  villaSerrana: "",
  minas: "",
  patrimonio: "",
  rutas: "",
  productivos: "",
  pueblos: "",
  geoparque: "",
};

const EMPTY_SERVICE_CATEGORIES = {
  fletes: "",
  backline: "",
  sonido: "",
  iluminacion: "",
  catering: "",
  alojamiento: "",
  guias: "",
  seguridad: "",
  banos: "",
  generadores: "",
  talleres: "",
  maquillaje: "",
  fotoVideo: "",
  drones: "",
  productoras: "",
};

export interface SiteContent {
  dictionary: Dictionary;
  pages: Record<string, ApiPage>;
  settings: Record<string, string | null>;
}

function settingsToMaps(settings: ApiSetting[]): {
  json: Record<string, unknown>;
  values: Record<string, string | null>;
} {
  const json: Record<string, unknown> = {};
  const values: Record<string, string | null> = {};

  for (const setting of settings) {
    values[setting.key] = setting.value ?? null;
    const raw = setting.text;
    if (!raw) {
      continue;
    }
    try {
      json[setting.key] = JSON.parse(raw);
    } catch {
      json[setting.key] = raw;
    }
  }

  return { json, values };
}

function sectionByKey(
  page: ApiPage | undefined,
  key: string
): ApiPageSection | undefined {
  return page?.sections.find((section) => section.section_key === key);
}

function pageSummary(page: ApiPage | undefined): string {
  return page?.summary ?? "";
}

function buildDictionary(bundle: SiteBundleResponse): SiteContent {
  const { json, values } = settingsToMaps(bundle.settings);
  const pages = bundle.pages ?? {};
  const homePage = pages.home;
  const filmingPage = pages.filming;
  const contactPage = pages.contact;
  const permitsPage = pages.permits;

  const meta = (json.meta ?? {}) as Dictionary["meta"];
  const nav = (json.nav ?? {}) as Dictionary["nav"];
  const footer = (json.footer ?? {}) as Dictionary["footer"];
  const common = (json.common ?? {}) as Dictionary["common"];
  const homeUi = (json.home_ui ?? {}) as Omit<Dictionary["home"], "panels">;
  const locationsUi = (json.locations_ui ?? {}) as Omit<Dictionary["locations"], "categories">;
  const servicesUi = (json.services_ui ?? {}) as Omit<Dictionary["services"], "categories">;
  const contactUi = (json.contact_ui ?? {}) as Omit<Dictionary["contact"], "title" | "subtitle">;
  const permitsUi = (json.permits_ui ?? {}) as Omit<Dictionary["permits"], "title" | "subtitle">;
  const filmingUi = (json.filming_ui ?? {}) as Omit<Dictionary["filming"], "title" | "subtitle" | "sections">;

  const dictionary: Dictionary = {
    meta: {
      title: meta.title ?? "Lavalleja Filma",
      description: meta.description ?? "Lavalleja Filma",
    },
    nav: {
      home: nav.home ?? "",
      locations: nav.locations ?? "",
      services: nav.services ?? "",
      permits: nav.permits ?? "",
      filming: nav.filming ?? "",
      contact: nav.contact ?? "",
      language: nav.language ?? "",
    },
    home: {
      slogan: homeUi.slogan ?? "",
      institutional: homeUi.institutional ?? "",
      cta: homeUi.cta ?? "",
      ctaApply: homeUi.ctaApply ?? "",
      panels: {
        lavalleja: {
          eyebrow: sectionByKey(homePage, "lavalleja")?.eyebrow ?? "",
          title: sectionByKey(homePage, "lavalleja")?.title ?? "",
          subtitle: sectionByKey(homePage, "lavalleja")?.subtitle ?? "",
        },
        locations: {
          eyebrow: sectionByKey(homePage, "locations")?.eyebrow ?? "",
          title: sectionByKey(homePage, "locations")?.title ?? "",
          subtitle: sectionByKey(homePage, "locations")?.subtitle ?? "",
        },
        services: {
          eyebrow: sectionByKey(homePage, "services")?.eyebrow ?? "",
          title: sectionByKey(homePage, "services")?.title ?? "",
          subtitle: sectionByKey(homePage, "services")?.subtitle ?? "",
        },
        permits: {
          eyebrow: sectionByKey(homePage, "permits")?.eyebrow ?? "",
          title: sectionByKey(homePage, "permits")?.title ?? "",
          subtitle: sectionByKey(homePage, "permits")?.subtitle ?? "",
        },
        contact: {
          eyebrow: sectionByKey(homePage, "contact")?.eyebrow ?? "",
          title: sectionByKey(homePage, "contact")?.title ?? "",
          subtitle: sectionByKey(homePage, "contact")?.subtitle ?? "",
        },
      },
    },
    locations: {
      title: locationsUi.title ?? "",
      subtitle: locationsUi.subtitle ?? "",
      filters: {
        all: locationsUi.filters?.all ?? "",
        sierras: "",
        agua: "",
        villaSerrana: "",
        minas: "",
        patrimonio: "",
        rutas: "",
        productivos: "",
        pueblos: "",
        geoparque: "",
      },
      seeDetail: locationsUi.seeDetail ?? "",
      detailComingSoon: locationsUi.detailComingSoon ?? "",
      categories: EMPTY_LOCATION_CATEGORIES,
    },
    services: {
      title: servicesUi.title ?? "",
      subtitle: servicesUi.subtitle ?? "",
      filters: {
        all: servicesUi.filters?.all ?? "",
        category: servicesUi.filters?.category ?? "",
        locality: servicesUi.filters?.locality ?? "",
      },
      verified: servicesUi.verified ?? "",
      pending: servicesUi.pending ?? "",
      contactCta: servicesUi.contactCta ?? "",
      categories: EMPTY_SERVICE_CATEGORIES,
    },
    permits: {
      title: permitsPage?.title ?? "",
      subtitle: pageSummary(permitsPage),
      ...permitsUi,
    },
    filming: {
      title: filmingPage?.title ?? "",
      subtitle: pageSummary(filmingPage),
      sections: {
        why: {
          title: sectionByKey(filmingPage, "why")?.title ?? "",
          body: sectionByKey(filmingPage, "why")?.body ?? "",
        },
        territory: {
          title: sectionByKey(filmingPage, "territory")?.title ?? "",
          body: sectionByKey(filmingPage, "territory")?.body ?? "",
        },
        proximity: {
          title: sectionByKey(filmingPage, "proximity")?.title ?? "",
          body: sectionByKey(filmingPage, "proximity")?.body ?? "",
        },
        support: {
          title: sectionByKey(filmingPage, "support")?.title ?? "",
          body: sectionByKey(filmingPage, "support")?.body ?? "",
        },
        services: {
          title: sectionByKey(filmingPage, "services")?.title ?? "",
          body: sectionByKey(filmingPage, "services")?.body ?? "",
        },
        permits: {
          title: sectionByKey(filmingPage, "permits")?.title ?? "",
          body: sectionByKey(filmingPage, "permits")?.body ?? "",
        },
      },
      faq: filmingUi.faq ?? { title: "", items: [] },
    },
    contact: {
      title: contactPage?.title ?? "",
      subtitle: pageSummary(contactPage),
      ...contactUi,
    },
    footer,
    common,
  };

  return {
    dictionary,
    pages,
    settings: values,
  };
}

export function useSiteContent(locale: Locale) {
  const state = useAsync<SiteBundleResponse>(() => fetchSiteBundle(locale), [locale]);
  const content = useMemo(
    () => (state.data ? buildDictionary(state.data) : null),
    [state.data]
  );

  return {
    ...state,
    content,
  };
}

import { useMemo } from "react";
import type { Dictionary } from "../i18n/es";
import { dictionaries, type Locale } from "./i18n";
import { fetchSiteBundle, type ApiPage, type ApiSetting, type SiteBundleResponse } from "./api";
import { isStaticDemo } from "./deployment";
import { useAsync } from "./useAsync";

const initialSettings = {
  contact_email: "filmcommission@lavalleja.gub.uy",
  contact_address: "Minas, Lavalleja, Uruguay",
};

export interface SiteContent {
  dictionary: Dictionary;
  pages: Record<string, ApiPage>;
  settings: Record<string, string | null>;
}

function settingsToMaps(settings: ApiSetting[]) {
  const json: Record<string, unknown> = {};
  const values: Record<string, string | null> = { ...initialSettings };

  for (const setting of settings) {
    values[setting.key] = setting.value ?? null;
    if (!setting.text) continue;
    try {
      json[setting.key] = JSON.parse(setting.text);
    } catch {
      json[setting.key] = setting.text;
    }
  }

  return { json, values };
}

function pageHeading(page: ApiPage | undefined, fallback: { title: string; subtitle: string }) {
  return {
    title: page?.title ?? fallback.title,
    subtitle: page?.summary ?? fallback.subtitle,
  };
}

export function buildContent(bundle: SiteBundleResponse, fallback: Dictionary): SiteContent {
  const { json, values } = settingsToMaps(bundle.settings);
  const pages = bundle.pages ?? {};
  const homeUi = json.home_ui as Partial<Omit<Dictionary["home"], "panels">> | undefined;
  const locationsUi = json.locations_ui as Partial<Omit<Dictionary["locations"], "categories">> | undefined;
  const servicesUi = json.services_ui as Partial<Omit<Dictionary["services"], "categories">> | undefined;
  const filmingUi = json.filming_ui as Partial<Pick<Dictionary["filming"], "faq">> | undefined;

  const panels = { ...fallback.home.panels };
  for (const key of Object.keys(panels) as (keyof typeof panels)[]) {
    const section = pages.home?.sections.find((entry) => entry.section_key === key);
    if (!section) continue;
    panels[key] = {
      eyebrow: section.eyebrow ?? panels[key].eyebrow,
      title: section.title ?? panels[key].title,
      subtitle: section.subtitle ?? panels[key].subtitle,
    };
  }

  const sections = { ...fallback.filming.sections };
  for (const key of Object.keys(sections) as (keyof typeof sections)[]) {
    const section = pages.filming?.sections.find((entry) => entry.section_key === key);
    if (!section) continue;
    sections[key] = {
      title: section.title ?? sections[key].title,
      body: section.body ?? sections[key].body,
    };
  }

  return {
    pages,
    settings: values,
    dictionary: {
      meta: { ...fallback.meta, ...json.meta as Partial<Dictionary["meta"]> },
      nav: { ...fallback.nav, ...json.nav as Partial<Dictionary["nav"]> },
      footer: { ...fallback.footer, ...json.footer as Partial<Dictionary["footer"]> },
      common: { ...fallback.common, ...json.common as Partial<Dictionary["common"]> },
      home: { ...fallback.home, ...homeUi, panels },
      locations: {
        ...fallback.locations,
        ...locationsUi,
        filters: { ...fallback.locations.filters, ...locationsUi?.filters },
      },
      services: {
        ...fallback.services,
        ...servicesUi,
        filters: { ...fallback.services.filters, ...servicesUi?.filters },
      },
      permits: {
        ...fallback.permits,
        ...json.permits_ui as Partial<Dictionary["permits"]>,
        ...pageHeading(pages.permits, fallback.permits),
      },
      filming: {
        ...fallback.filming,
        ...filmingUi,
        ...pageHeading(pages.filming, fallback.filming),
        sections,
      },
      contact: {
        ...fallback.contact,
        ...json.contact_ui as Partial<Dictionary["contact"]>,
        ...pageHeading(pages.contact, fallback.contact),
      },
    },
  };
}

export function useSiteContent(locale: Locale) {
  const state = useAsync<SiteBundleResponse>(() => fetchSiteBundle(locale), [locale], !isStaticDemo);
  const content = useMemo<SiteContent>(() => {
    const fallback = dictionaries[locale];
    return state.data?.language === locale
      ? buildContent(state.data, fallback)
      : { dictionary: fallback, pages: {}, settings: initialSettings };
  }, [locale, state.data]);

  return { ...state, content };
}

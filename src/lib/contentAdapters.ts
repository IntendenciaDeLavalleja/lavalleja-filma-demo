import type { ApiCategory, ApiLocation, ApiPageSection, ApiService } from "../lib/api";
import type { LocationCategory, LocationItem } from "../data/locations";
import type { ServiceCategory, LocalService } from "../data/localServices";

export type AnyLocale = "es" | "en" | "pt";

export function apiCategoryToFallback(
  cat: ApiCategory | null
): LocationCategory | ServiceCategory | null {
  if (!cat) return null;
  return cat.slug as LocationCategory & ServiceCategory;
}

export function apiLocationToItem(
  loc: ApiLocation,
  categories: ApiCategory[]
): LocationItem {
  const category = categories.find((c) => c.id === loc.category?.id) || loc.category;
  const categorySlug = (category?.slug || "pueblos") as LocationCategory;
  return {
    id: String(loc.id),
    slug: loc.slug,
    name: {
      es: loc.name ?? "",
      en: loc.name ?? "",
      pt: loc.name ?? "",
    },
    category: categorySlug,
    locality: loc.locality ?? "",
    description: {
      es: loc.description ?? "",
      en: loc.description ?? "",
      pt: loc.description ?? "",
    },
    tags: {
      es: loc.tags ?? [],
      en: loc.tags ?? [],
      pt: loc.tags ?? [],
    },
    image: loc.image_url ?? "",
    bestLight: loc.best_light ?? undefined,
  };
}

export function apiServiceToItem(
  svc: ApiService,
  categories: ApiCategory[]
): LocalService {
  const category = categories.find((c) => c.id === svc.category?.id) || svc.category;
  const categorySlug = (category?.slug || "productoras") as ServiceCategory;
  return {
    id: String(svc.id),
    name: svc.name,
    category: categorySlug,
    locality: svc.locality ?? "",
    contact: svc.contact ?? "",
    phone: svc.phone ?? undefined,
    email: svc.email ?? undefined,
    website: svc.website ?? undefined,
    description: {
      es: svc.description ?? "",
      en: svc.description ?? "",
      pt: svc.description ?? "",
    },
    tags: svc.tags ?? [],
    verified: svc.verified,
  };
}

/**
 * Map the API home sections to the shape consumed by the home panels.
 * The home page uses five panels (lavalleja, locations, services,
 * permits, contact). Unknown sections are ignored so the layout
 * doesn't shift if the API doesn't return a panel yet.
 */
export interface HomePanelData {
  key: string;
  image: string;
  eyebrow: string;
  title: string;
  subtitle: string;
  cta: "discover" | "apply";
}

const DEFAULT_PANEL_KEYS = ["lavalleja", "locations", "services", "permits", "contact"] as const;
const DEFAULT_PANEL_IMAGE = "/marca/lavalleja-filma.png";

export function apiSectionToPanel(
  section: ApiPageSection
): HomePanelData | null {
  if (!DEFAULT_PANEL_KEYS.includes(section.section_key as (typeof DEFAULT_PANEL_KEYS)[number])) {
    return null;
  }
  return {
    key: section.section_key,
    image: section.image_url || DEFAULT_PANEL_IMAGE,
    eyebrow: section.eyebrow ?? "",
    title: section.title ?? "",
    subtitle: section.subtitle ?? "",
    cta: (section.cta_label === "apply" ? "apply" : "discover") as
      | "discover"
      | "apply",
  };
}

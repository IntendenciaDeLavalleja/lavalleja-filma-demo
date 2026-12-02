import { homePanels } from "../../data/homePanels";
import { locationPhotos } from "../../data/locationPhotos";
import type { Dictionary } from "../../i18n/es";
import type { ApiPage } from "../../lib/api";

const curatedImages = new Set(Object.values(locationPhotos).flat());

export function resolveHomePanels(dictionary: Dictionary, page?: ApiPage) {
  const panelContent = { ...dictionary.home.panels };
  const sections = page?.sections ?? [];
  const configured = sections.flatMap((section) => {
    const panel = homePanels.find((entry) => entry.key === section.section_key);
    if (!panel) return [];
    const fallback = panelContent[panel.key];
    panelContent[panel.key] = {
      eyebrow: section.eyebrow || fallback.eyebrow,
      title: section.title || fallback.title,
      subtitle: section.subtitle || fallback.subtitle,
    };
    return [{
      ...panel,
      image: section.image_url && curatedImages.has(section.image_url) ? section.image_url : panel.image,
      cta: section.cta_label === "apply" ? "apply" as const : panel.cta,
    }];
  });
  return { dictionary, panelContent, panels: configured.length ? configured : homePanels };
}

import { homePanels, type HomePanelKey } from "../../data/homePanels";
import { locationPhotos } from "../../data/locationPhotos";
import { dictionaries, type Locale } from "../../lib/i18n";
import { useSiteContent } from "../../lib/siteContent";

const curatedImages = new Set(Object.values(locationPhotos).flat());
type PanelCopy = { eyebrow: string; title: string; subtitle: string };

export function useHomePanels(locale: Locale) {
  const { content } = useSiteContent(locale);
  const dictionary = content?.dictionary ?? dictionaries[locale];
  const panelContent: Record<HomePanelKey, PanelCopy> = { ...dictionaries[locale].home.panels };
  const sections = content?.pages.home?.sections ?? [];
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

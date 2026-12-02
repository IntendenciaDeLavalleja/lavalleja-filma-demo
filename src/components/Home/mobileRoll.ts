import { locationPhotoSrcSet } from "../../data/locationPhotos";
import { fetchSiteBundle } from "../../lib/api";
import { dictionaries, isLocale } from "../../lib/i18n";
import { buildContent } from "../../lib/siteContent";
import { resolveHomePanels } from "./resolveHomePanels";

function setText(element: Element | null, value: string) {
  if (element && element.textContent !== value) element.textContent = value;
}

export async function refreshMobileRoll() {
  const roll = document.querySelector<HTMLOListElement>("[data-film-locale]");
  const locale = roll?.dataset.filmLocale;
  if (!roll || !isLocale(locale)) return;

  const bundle = await fetchSiteBundle(locale);
  const { dictionary, pages } = buildContent(bundle, dictionaries[locale]);
  const { panels, panelContent } = resolveHomePanels(dictionary, pages.home);
  const names: Record<string, string> = JSON.parse(roll.dataset.placeNames ?? "{}");
  const frames = new Map(
    Array.from(roll.querySelectorAll<HTMLElement>("[data-film-panel]"), (frame) => [frame.dataset.filmPanel, frame]),
  );
  const current = new Set<string>(panels.map(({ key }) => key));

  for (const [key, frame] of frames) {
    if (key && !current.has(key) && !frame.contains(document.activeElement)) frame.remove();
  }

  panels.forEach((panel, index) => {
    const frame = frames.get(panel.key);
    if (!frame) return;
    const text = panelContent[panel.key];
    const heading = frame.querySelector<HTMLElement>("[data-film-title]");
    const tag = index === 0 ? "H1" : "H2";
    if (heading && heading.tagName !== tag) {
      const replacement = document.createElement(tag);
      replacement.className = heading.className;
      replacement.id = heading.id;
      replacement.dataset.filmTitle = "";
      heading.replaceWith(replacement);
    }
    setText(frame.querySelector("[data-film-title]"), text.title);
    setText(frame.querySelector(".film-section"), text.eyebrow);
    setText(frame.querySelector(".film-description"), text.subtitle);
    setText(frame.querySelector("[data-film-index]"), String(index + 1).padStart(2, "0"));
    setText(frame.querySelector("[data-film-place]"), names[panel.image.split("/")[2]] ?? "");
    setText(frame.querySelector(".film-action-label"),
      panel.key === "lavalleja" ? dictionary.nav.filming
        : panel.cta === "apply" ? dictionary.home.ctaApply : dictionary.nav[panel.key]);

    const source = frame.querySelector("source");
    const srcSet = locationPhotoSrcSet(panel.image);
    if (source && source.srcset !== srcSet) source.srcset = srcSet;
    if (roll.children[index] !== frame) roll.insertBefore(frame, roll.children[index] ?? null);
  });
}

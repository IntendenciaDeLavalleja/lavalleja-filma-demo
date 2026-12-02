import type { Locale } from "../../lib/i18n";
import { locationPhotoPreview } from "../../data/locationPhotos";
import { locationStories } from "../../data/locationStories";
import { useHomePanels } from "./useHomePanels";
import "./filmRoll.css";

interface Props {
  locale: Locale;
}

export default function SmallHome({ locale }: Props) {
  const { dictionary, panels, panelContent } = useHomePanels(locale);
  const nav = dictionary.nav;

  return (
    <main className="film-home" aria-label={nav.home}>
      <ol className="film-roll">
        {panels.map((panel, index) => {
          const content = panelContent[panel.key];
          const slug = panel.image.split("/")[2];
          const locationName = locationStories[slug]?.[locale].name;
          const Heading = index === 0 ? "h1" : "h2";
          const action = panel.key === "lavalleja" ? nav.filming
            : panel.cta === "apply" ? dictionary.home.ctaApply : nav[panel.key];
          return (
            <li key={panel.key} className="film-frame">
              <a className="film-link" href={panel.href[locale]}
                aria-labelledby={`mobile-panel-${panel.key} mobile-link-${panel.key}`}>
                <div className="film-edge lf-mono">
                  <span aria-hidden="true">{String(index + 1).padStart(2, "0")} <i>▸</i></span>
                  {locationName && <span>{locationName}</span>}
                </div>
                <img className="film-photo" src={panel.image}
                  srcSet={`${locationPhotoPreview(panel.image)} 768w, ${panel.image} 1920w`}
                  sizes="(min-width: 1024px) 160vh, (min-width: 768px) 690px, 100vw"
                  width={1920} height={1080} alt=""
                  loading={index === 0 ? "eager" : "lazy"}
                  fetchPriority={index === 0 ? "high" : undefined}
                />
                <div className="film-caption">
                  <p className="film-section lf-mono">{content.eyebrow}</p>
                  <Heading className="lf-display" id={`mobile-panel-${panel.key}`}>{content.title}</Heading>
                  <p className="film-description">{content.subtitle}</p>
                  <span className="film-action" id={`mobile-link-${panel.key}`}>
                    {action}<span aria-hidden="true">↗</span>
                  </span>
                </div>
              </a>
            </li>
          );
        })}
      </ol>
    </main>
  );
}

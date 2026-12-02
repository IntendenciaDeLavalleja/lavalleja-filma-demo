import { dictionaries, type Locale } from "../../lib/i18n";
import { homePanels as panels } from "../../data/homePanels";
import { locationPhotoSrcSet } from "../../data/locationPhotos";
import { locationStories } from "../../data/locationStories";
import HomePanelImage from "./HomePanelImage";
import "./filmRoll.css";

interface Props {
  locale: Locale;
}

export default function SmallHome({ locale }: Props) {
  const dictionary = dictionaries[locale];
  const panelContent = dictionary.home.panels;
  const nav = dictionary.nav;
  const placeNames = Object.fromEntries(Object.entries(locationStories).map(([slug, story]) => [slug, story[locale].name]));

  return (
    <main className="film-home" aria-label={nav.home}>
      <ol className="film-roll" data-film-locale={locale} data-place-names={JSON.stringify(placeNames)}>
        {panels.map((panel, index) => {
          const content = panelContent[panel.key];
          const slug = panel.image.split("/")[2];
          const locationName = placeNames[slug];
          const Heading = index === 0 ? "h1" : "h2";
          const action = panel.key === "lavalleja" ? nav.filming
            : panel.cta === "apply" ? dictionary.home.ctaApply : nav[panel.key];
          return (
            <li key={panel.key} className="film-frame" data-film-panel={panel.key}>
              <a className="film-link" href={panel.href[locale]}
                aria-labelledby={`mobile-panel-${panel.key} mobile-link-${panel.key}`}>
                <div className="film-edge lf-mono">
                  <span aria-hidden="true"><span data-film-index>{String(index + 1).padStart(2, "0")}</span> <i>▸</i></span>
                  <span data-film-place>{locationName}</span>
                </div>
                <HomePanelImage className="film-photo" srcSet={locationPhotoSrcSet(panel.image)}
                  media="(max-width: 1023.98px)" sizes="(min-width: 768px) 690px, 88vw"
                  priority={index === 0}
                />
                <div className="film-caption">
                  <p className="film-section lf-mono">{content.eyebrow}</p>
                  <Heading className="lf-display" data-film-title id={`mobile-panel-${panel.key}`}>{content.title}</Heading>
                  <p className="film-description">{content.subtitle}</p>
                  <span className="film-action" id={`mobile-link-${panel.key}`}>
                    <span className="film-action-label">{action}</span><span aria-hidden="true">↗</span>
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

import { useState } from "react";
import type { Locale } from "../../lib/i18n";
import type { HomePanelKey } from "../../data/homePanels";
import { locationPhotoSrcSet } from "../../data/locationPhotos";
import { useSiteContent } from "../../lib/siteContent";
import HomePanelImage from "./HomePanelImage";
import { resolveHomePanels } from "./resolveHomePanels";
import "./shutters.css";

export default function BigHome({ locale }: { locale: Locale }) {
  const { content } = useSiteContent(locale);
  const { dictionary, panels, panelContent } = resolveHomePanels(content.dictionary, content.pages.home);
  const [active, setActive] = useState<HomePanelKey>("lavalleja");

  return (
    <main className="relative flex h-screen w-full overflow-hidden bg-base-300" aria-label={dictionary.nav.home}>
      {panels.map((panel, index) => {
        const isActive = active === panel.key;
        const content = panelContent[panel.key];
        const Heading = index === 0 ? "h1" : "h2";

        return (
          <a key={panel.key}
            href={panel.href[locale]}
            className="home-shutter relative h-full overflow-hidden"
            data-active={isActive}
            aria-label={content.title}
            onMouseEnter={() => setActive(panel.key)}
            onFocus={() => setActive(panel.key)}
          >
            <HomePanelImage className="home-shutter-photo absolute inset-0 h-full w-full object-cover"
              srcSet={locationPhotoSrcSet(panel.image)} media="(min-width: 1024px)"
              sizes={isActive ? "160vh" : "420px"} priority={index === 0}
            />
            <div aria-hidden="true" className={
              isActive
                ? "absolute inset-0 lf-shutter-open-shade"
                : "absolute inset-0 bg-linear-to-b from-black/40 via-black/55 to-black/85"
            } />

            <div className="absolute inset-0 flex flex-col justify-end p-7 xl:p-10">
              {isActive ? (
                <div key="expanded" className="home-shutter-caption max-w-md">
                  <p className="lf-mono inline-block rounded-sm bg-black/70 px-1.5 py-0.5 text-[0.65rem] uppercase tracking-[0.32em] text-[#ffd4a4]">
                    {content.eyebrow}
                  </p>
                  <Heading className="lf-display mt-4 text-4xl leading-[0.95] lf-text-shadow xl:text-5xl">
                    {content.title}
                  </Heading>
                  <p className="mt-5 max-w-md text-base text-base-content/90">{content.subtitle}</p>
                  <span className="lf-btn lf-btn-primary mt-8">
                    {panel.cta === "apply" ? dictionary.home.ctaApply : dictionary.home.cta}
                    <span aria-hidden="true">→</span>
                  </span>
                </div>
              ) : (
                <div key="compact" className="home-shutter-caption">
                  <p className="lf-mono text-[0.6rem] uppercase tracking-[0.32em] text-base-content/70">
                    {String(index + 1).padStart(2, "0")}
                  </p>
                  <h2 className="lf-display mt-3 text-2xl leading-tight text-base-content/90 xl:text-3xl">
                    {content.eyebrow}
                  </h2>
                </div>
              )}
            </div>
          </a>
        );
      })}
    </main>
  );
}

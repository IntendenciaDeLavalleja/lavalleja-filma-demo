import { lazy, Suspense, useEffect, useLayoutEffect, useRef, useState, type MouseEvent } from "react";
import { locationPhotos, locationPhotoPreview, locationPhotoSrcSet } from "../../data/locationPhotos";
import { locationStories } from "../../data/locationStories";
import { dictionaries, type Locale } from "../../lib/i18n";
import { catalogCopy } from "./catalogCopy";
import ArchiveDrawer from "./ArchiveDrawer";

const LocationDossier = lazy(() => import("./LocationDossier"));

const featured = ["cerros-de-lavalleja", "teatro-lavalleja", "villa-serrana", "isla-de-ombues"];
const locations = [...new Set([...featured, ...Object.keys(locationPhotos)])]
  .filter((slug) => locationPhotos[slug]?.length && locationStories[slug]);

function locationFromUrl() {
  const slug = new URL(window.location.href).searchParams.get("locacion");
  return slug && locations.includes(slug) ? slug : null;
}

export default function LocationsExplorer({ locale }: { locale: Locale }) {
  const copy = catalogCopy[locale];
  const [category, setCategory] = useState<string | null>("");
  const [selected, setSelected] = useState<string | null>(null);
  const [returnPoint, setReturnPoint] = useState<{ slug: string; scroll: number } | null>(null);
  const historyGroup = useRef("");
  const categories = [...new Set(locations.map((slug) => locationStories[slug][locale].category))];
  const visible = locations.filter((slug) => !category || locationStories[slug][locale].category === category);
  const folders = ["", ...categories].map(choice => ({
    category: choice,
    count: choice ? locations.filter(slug => locationStories[slug][locale].category === choice).length : locations.length,
  }));

  useEffect(() => {
    historyGroup.current = history.state?.locationCatalogKey || String(performance.timeOrigin + performance.now());

    function restoreEntry() {
      const slug = locationFromUrl();
      const state = history.state;
      setCategory(state && "locationCatalogCategory" in state ? state.locationCatalogCategory : "");
      setSelected(slug);
      setReturnPoint(!slug && locations.includes(state?.locationCatalogFocus)
        ? { slug: state.locationCatalogFocus, scroll: state.locationCatalogScroll }
        : null);
    }

    restoreEntry();
    document.addEventListener("catalog:history", restoreEntry);
    return () => document.removeEventListener("catalog:history", restoreEntry);
  }, []);

  useLayoutEffect(() => {
    if (!returnPoint) return;
    const { slug, scroll } = returnPoint;
    const pocket = document.querySelector(".archive-pocket");
    if (!pocket) return;

    function restoreFocus() {
      const card = document.getElementById(`scout-card-${slug}`);
      if (!card || card.closest("[inert]")) return;

      if (Number.isFinite(scroll)) {
        window.scrollTo({ top: scroll, behavior: "instant" });
      }
      card.focus({ preventScroll: true });
      if (document.activeElement === card) observer.disconnect();
    }

    const observer = new MutationObserver(restoreFocus);
    // Folder transitions can briefly leave the outgoing grid inert or remove it.
    const frame = requestAnimationFrame(() => {
      observer.observe(pocket, { childList: true, subtree: true, attributes: true, attributeFilter: ["inert"] });
      restoreFocus();
    });
    return () => {
      cancelAnimationFrame(frame);
      observer.disconnect();
    };
  }, [returnPoint]);

  function chooseFolder(choice: string | null) {
    setCategory(choice);
    setReturnPoint(null);
    history.replaceState({
      ...history.state,
      locationCatalogKey: historyGroup.current,
      locationCatalogCategory: choice,
      locationCatalogFocus: null,
      locationCatalogScroll: null,
    }, "");
  }

  function openLocation(event: MouseEvent<HTMLAnchorElement>, slug: string) {
    if (event.button !== 0 || event.altKey || event.ctrlKey || event.shiftKey || event.metaKey) return;
    event.preventDefault();
    const currentEntry = history.state;
    // A card can still be finishing its exit animation after a folder change.
    const activeCategory = currentEntry?.locationCatalogKey === historyGroup.current && "locationCatalogCategory" in currentEntry
      ? currentEntry.locationCatalogCategory
      : category;
    const state = {
      ...currentEntry,
      locationCatalogKey: historyGroup.current,
      locationCatalogCategory: activeCategory,
      locationCatalogFocus: slug,
      locationCatalogScroll: window.scrollY,
    };
    history.replaceState(state, "");
    const url = new URL(window.location.href);
    url.searchParams.set("locacion", slug);
    history.pushState({ ...state, locationCatalogViewer: true }, "", url);
    setSelected(slug);
  }

  function closeLocation() {
    if (history.state?.locationCatalogViewer && history.state.locationCatalogKey === historyGroup.current) {
      history.back();
      return;
    }
    const url = new URL(window.location.href);
    url.searchParams.delete("locacion");
    history.replaceState(history.state, "", url);
    setSelected(null);
  }

  return (
    <>
      <ArchiveDrawer folders={folders} category={category} onChoose={chooseFolder} copy={copy}>
        <ul className="scout-grid">
          {visible.map((slug, index) => {
            const story = locationStories[slug][locale];
            const photos = locationPhotos[slug];
            const cover = photos[0];
            return (
              <li key={slug}>
                <a
                  id={`scout-card-${slug}`}
                  href={`?locacion=${encodeURIComponent(slug)}`}
                  className="scout-card"
                  onClick={(event) => openLocation(event, slug)}
                  aria-haspopup="dialog"
                >
                  <div className="scout-image">
                    <img
                      src={locationPhotoPreview(cover)}
                      srcSet={locationPhotoSrcSet(cover)}
                      sizes={index < 2 ? "(min-width: 1100px) 44vw, (min-width: 640px) 42vw, 78vw"
                        : "(min-width: 1440px) 400px, (min-width: 1100px) 29vw, (min-width: 640px) 42vw, 78vw"}
                      alt="" width={1920} height={1080}
                      loading={index === 0 ? "eager" : "lazy"}
                      fetchPriority={index === 0 ? "high" : undefined}
                    />
                    <span className="scout-card-count lf-mono">
                      {photos.length} {copy.frames}
                    </span>
                  </div>
                  <div className="scout-card-info">
                    <p className="scout-category lf-mono">{story.category}</p>
                    <h2 className="lf-display">{story.name}</h2>
                  </div>
                  <p className="scout-card-tagline">{story.tagline}</p>
                  <span className="scout-card-open">{copy.dossier.open} <span aria-hidden="true">↗</span></span>
                </a>
              </li>
            );
          })}
        </ul>
      </ArchiveDrawer>
      {selected && (
        <Suspense fallback={<p role="status" className="fixed right-4 bottom-4 z-50 rounded-lg bg-base-200 p-3">{dictionaries[locale].common.loading}</p>}>
          <LocationDossier
            key={selected}
            slug={selected}
            locale={locale}
            photos={locationPhotos[selected]}
            story={locationStories[selected][locale]}
            copy={copy}
            onDismiss={closeLocation}
          />
        </Suspense>
      )}
    </>
  );
}

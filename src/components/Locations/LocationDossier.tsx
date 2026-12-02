import { useEffect, useId, useLayoutEffect, useRef, useState, type CSSProperties } from "react";
import { locationDossiers } from "../../data/locationDossiers";
import { locationPhotoPreview } from "../../data/locationPhotos";
import type { locationStories } from "../../data/locationStories";
import type { Locale } from "../../lib/i18n";
import type { CatalogCopy } from "./catalogCopy";
import LocationViewer from "./LocationViewer";
import "./locationDossier.css";

interface Props {
  slug: string;
  locale: Locale;
  photos: string[];
  story: (typeof locationStories)[string]["es"];
  copy: CatalogCopy;
  onDismiss: () => void;
}

export default function LocationDossier({ slug, locale, photos, story, copy, onDismiss }: Props) {
  const dialog = useRef<HTMLDialogElement>(null);
  const titleId = useId();
  const [galleryFrame, setGalleryFrame] = useState<number | null>(null);
  const [captions, setCaptions] = useState<string[]>([]);
  const labels = copy.dossier;
  const profile = locationDossiers[slug];
  const chosenFrames = (profile?.frames ?? [])
    .map(frame => photos.findIndex(photo => photo.endsWith(`/${frame}.webp`)))
    .filter(index => index >= 0);
  const [coverIndex, ...detailFrames] = [...new Set([...chosenFrames, ...photos.keys()])].slice(0, 3);
  const cover = photos[coverIndex];

  useLayoutEffect(() => {
    const modal = dialog.current!;
    modal.showModal();
    return () => modal.close();
  }, []);

  useEffect(() => {
    let active = true;
    import("../../data/locationFrameNotes").then(({ getFrameNotes }) => {
      if (active) setCaptions(getFrameNotes(photos, locale));
    }).catch(() => {
      // The dossier and gallery can open before the photo captions are available.
    });
    return () => { active = false; };
  }, [photos, locale]);

  return (
    <>
      <dialog
        ref={dialog}
        className="location-dossier"
        aria-labelledby={titleId}
        closedby="any"
        onClose={(event) => { if (!event.currentTarget.open) onDismiss(); }}
        style={{ "--dossier-stock": profile?.stock, "--dossier-accent": profile?.ink } as CSSProperties}
      >
        <div className="dossier-jacket">
          <div className="dossier-bar">
            <p className="dossier-tab">{labels.label}</p>
            <form method="dialog">
              <button type="submit" className="dossier-close" autoFocus>
                {copy.close} <span aria-hidden="true">×</span>
              </button>
            </form>
          </div>

          <div className="dossier-paper">
            <header className="dossier-header">
              <h1 id={titleId}>{story.name}</h1>
            </header>
            <div className="dossier-layout">
              <div className="dossier-visuals">
                <figure className="dossier-print">
                  <img
                    src={cover}
                    srcSet={`${locationPhotoPreview(cover)} 768w, ${cover} 1920w`}
                    sizes="(min-width: 1150px) 530px, (min-width: 800px) 46vw, 86vw"
                    alt={captions[coverIndex] ? "" : story.name}
                    width={1920} height={1080}
                  />
                  {captions[coverIndex] && <figcaption>{captions[coverIndex]}</figcaption>}
                </figure>
                <div className="dossier-gallery-access">
                  <button
                    type="button" className="dossier-gallery-button" aria-haspopup="dialog"
                    onClick={() => setGalleryFrame(coverIndex)}
                  >
                    <span>{labels.gallery}<small>{photos.length} {photos.length === 1 ? copy.frame.toLowerCase() : copy.frames}</small></span>
                    <span aria-hidden="true">↗</span>
                  </button>
                  <div className="dossier-detail-frames">
                    {detailFrames.map(index => (
                      <button key={photos[index]} type="button" className="dossier-detail-frame" aria-haspopup="dialog"
                        aria-label={`${labels.openPhoto} ${index + 1} ${copy.of} ${photos.length}${captions[index] ? ` · ${captions[index]}` : ""}`}
                        onClick={() => setGalleryFrame(index)}
                      >
                        <img src={locationPhotoPreview(photos[index])} alt="" width={768} height={432} loading="lazy" />
                      </button>
                    ))}
                  </div>
                </div>
                <p className="dossier-provenance">{copy.provenance}</p>
              </div>

              <div className="dossier-information">
                <dl className="dossier-fields">
                  <div><dt>{labels.surroundings}</dt><dd>{story.category}</dd></div>
                  {profile && <div><dt>{labels.spaces}</dt><dd>{labels[profile.spaces]}</dd></div>}
                </dl>
                <div className="dossier-story">
                  <h2>{story.tagline}</h2>
                  <p>{story.story}</p>
                </div>
                <div className="dossier-shot">
                  <h3>{labels.shot}</h3>
                  <p>{story.shot}</p>
                </div>
                <a className="dossier-contact" href={copy.contactPath}>{copy.contact} <span aria-hidden="true">↗</span></a>
              </div>
            </div>
          </div>
        </div>
      </dialog>

      {galleryFrame !== null && (
        <LocationViewer
          photos={photos} captions={captions} story={story} copy={copy}
          initialIndex={galleryFrame} onDismiss={() => setGalleryFrame(null)}
        />
      )}
    </>
  );
}

import { useEffect, useId, useLayoutEffect, useRef, useState, type KeyboardEvent } from "react";
import { locationPhotoPreview } from "../../data/locationPhotos";
import type { locationStories } from "../../data/locationStories";
import type { CatalogCopy } from "./catalogCopy";

interface Props {
  photos: string[];
  captions: string[];
  initialIndex: number;
  story: (typeof locationStories)[string]["es"];
  copy: CatalogCopy;
  onDismiss: () => void;
}

export default function LocationViewer({ photos, captions, initialIndex, story, copy, onDismiss }: Props) {
  const dialog = useRef<HTMLDialogElement>(null);
  const track = useRef<HTMLDivElement>(null);
  const thumbnails = useRef<HTMLDivElement>(null);
  const titleId = useId();
  const [index, setIndex] = useState(initialIndex);
  const [expanded, setExpanded] = useState(false);
  const frameLabel = (position: number) => `${copy.frame} ${position + 1} ${copy.of} ${photos.length}`;

  useLayoutEffect(() => {
    const modal = dialog.current!;
    modal.showModal();
    const scroller = track.current!;
    const slide = scroller.children[initialIndex] as HTMLElement;
    scroller.scrollLeft = slide.offsetLeft;
    return () => modal.close();
  }, [initialIndex]);

  // Sync native touch, trackpad and keyboard scrolling to the frame counter and thumbnail.
  useEffect(() => {
    const scroller = track.current!;
    let frame = 0;
    const syncFrame = () => {
      cancelAnimationFrame(frame);
      frame = requestAnimationFrame(() => {
        if (scroller.clientWidth) setIndex(Math.round(scroller.scrollLeft / scroller.clientWidth));
      });
    };
    scroller.addEventListener("scroll", syncFrame, { passive: true });
    return () => {
      scroller.removeEventListener("scroll", syncFrame);
      cancelAnimationFrame(frame);
    };
  }, []);

  useEffect(() => {
    const strip = thumbnails.current;
    const button = strip?.children[index] as HTMLButtonElement | undefined;
    if (!strip || !button) return;
    if (button.offsetLeft < strip.scrollLeft) strip.scrollLeft = button.offsetLeft;
    if (button.offsetLeft + button.offsetWidth > strip.scrollLeft + strip.clientWidth) {
      strip.scrollLeft = button.offsetLeft + button.offsetWidth - strip.clientWidth;
    }
  }, [index, expanded]);

  function showFrame(position: number) {
    const next = (position + photos.length) % photos.length;
    const scroller = track.current!;
    const slide = scroller.children[next] as HTMLElement;
    scroller.scrollTo({ left: slide.offsetLeft, behavior: "instant" });
    setIndex(next);
  }

  function handleKeys(event: KeyboardEvent<HTMLDialogElement>) {
    if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
    const keys: Record<string, number> = {
      ArrowLeft: index - 1, ArrowRight: index + 1, Home: 0, End: photos.length - 1,
    };
    if (!Object.hasOwn(keys, event.key)) return;
    event.preventDefault();
    showFrame(keys[event.key]);
    if (thumbnails.current?.contains(event.target as HTMLElement)) {
      const next = (keys[event.key] + photos.length) % photos.length;
      (thumbnails.current.children[next] as HTMLButtonElement).focus({ preventScroll: true });
    }
  }

  return (
    <dialog
      ref={dialog}
      className={`scout-dialog${expanded ? " scout-dialog-expanded" : ""}`}
      aria-labelledby={titleId}
      closedby="any"
      onKeyDown={handleKeys}
      onClose={(event) => { if (!event.currentTarget.open) onDismiss(); }}
    >
      <header className="scout-viewer-header">
        <div>
          <p className="scout-category lf-mono">{story.category}</p>
          <h1 id={titleId} className="lf-display">{story.name}</h1>
        </div>
        <form method="dialog">
          <button className="scout-close" type="submit" autoFocus>
            {copy.dossier.back}<span aria-hidden="true">↩</span>
          </button>
        </form>
      </header>
      <div className="scout-viewer-body">
        <section className="scout-viewer-media" aria-label={copy.gallery}>
          <div className="scout-stage">
            <div className="scout-track" ref={track} tabIndex={0} role="group" aria-label={copy.gallery}>
              {photos.map((photo, position) => (
                <div key={photo} className="scout-slide">
                  <img
                    src={photo}
                    srcSet={`${locationPhotoPreview(photo)} 768w, ${photo} 1920w`}
                    sizes={expanded ? "100vw" : "(min-width: 1400px) 1000px, (min-width: 900px) 68vw, 100vw"}
                    alt={captions[position] || `${story.name} · ${frameLabel(position)}`}
                    width={1920} height={1080}
                    loading={position === initialIndex ? "eager" : "lazy"}
                    decoding="async"
                  />
                </div>
              ))}
            </div>
            <button
              className="scout-expand"
              type="button"
              aria-label={expanded ? copy.collapse : copy.expand}
              title={expanded ? copy.collapse : copy.expand}
              aria-pressed={expanded}
              onClick={() => setExpanded(!expanded)}
            >
              <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6">
                <path d={expanded ? "M3 8h5V3m13 5h-5V3M3 16h5v5m13-5h-5v5" : "M9 4H4v5m11-5h5v5M4 15v5h5m11-5v5h-5"} />
              </svg>
            </button>
          </div>
          <div className="scout-controls">
            <div className="scout-caption-block" aria-live="polite" aria-atomic="true">
              <div className="scout-frame lf-mono" aria-label={frameLabel(index)}>
                <span>{copy.frame}</span> {String(index + 1).padStart(2, "0")} <i>/</i> {String(photos.length).padStart(2, "0")}
              </div>
              {captions[index] && <p className="scout-caption">{captions[index]}</p>}
            </div>
            {photos.length > 1 && (
              <div className="scout-arrows">
                <button type="button" aria-label={copy.previous} title={copy.previous} onClick={() => showFrame(index - 1)}>←</button>
                <button type="button" aria-label={copy.next} title={copy.next} onClick={() => showFrame(index + 1)}>→</button>
              </div>
            )}
          </div>
          {photos.length > 1 && (
            <div ref={thumbnails} className="scout-thumbs" role="group" aria-label={copy.select}>
              {photos.map((photo, position) => (
                <button key={photo} type="button" aria-label={frameLabel(position)}
                  aria-current={index === position ? "true" : undefined}
                  onClick={() => showFrame(position)}>
                  <img src={locationPhotoPreview(photo)} alt="" width={120} height={68} loading="lazy" decoding="async" />
                </button>
              ))}
            </div>
          )}
        </section>
        <aside className="scout-notes" hidden={expanded}>
          <h2>{story.tagline}</h2>
          <p>{story.story}</p>
          <div className="scout-shot">
            <h3 className="scout-category lf-mono">{copy.shot}</h3>
            <p>{story.shot}</p>
          </div>
          <a href={copy.contactPath}>{copy.contact}<span aria-hidden="true">↗</span></a>
          <small>{copy.provenance}</small>
        </aside>
      </div>
    </dialog>
  );
}

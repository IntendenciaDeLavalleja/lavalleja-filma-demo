import type { Locale } from "../lib/i18n";
import { frameNotesInteriors } from "./frameNotesInteriors";
import { frameNotesLandscapes } from "./frameNotesLandscapes";
import { frameNotesPlaces } from "./frameNotesPlaces";

const notes = { ...frameNotesInteriors, ...frameNotesLandscapes, ...frameNotesPlaces };
const languageIndex = { es: 0, en: 1, pt: 2 } as const;

export function getFrameNotes(photos: string[], locale: Locale): string[] {
  return photos.map((photo) => {
    const key = decodeURIComponent(photo).replace(/^\/locaciones\//, "").replace(/\.webp$/, "");
    return notes[key]?.[languageIndex[locale]] ?? "";
  });
}

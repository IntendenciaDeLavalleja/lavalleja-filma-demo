/** Vite lists the public files at build time without importing the photographs. */
const masterFiles = Object.keys(import.meta.glob("/public/locaciones/*/*.webp")).sort();

export const locationPhotos: Record<string, string[]> = {};

for (const file of masterFiles) {
  const [slug, filename] = file.slice("/public/locaciones/".length).split("/");
  const gallery = (locationPhotos[slug] ??= []);
  gallery.push(`/locaciones/${slug}/${encodeURIComponent(filename)}`);
}

export function locationPhotoPreview(url: string): string {
  return url.replace(/\/([^/]+)$/, "/preview/$1");
}

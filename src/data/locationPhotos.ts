/** Vite lists the public files at build time without importing the photographs. */
const masterFiles = Object.keys(import.meta.glob("/public/locaciones/*/*.webp")).sort();
const thumbnailFiles = new Set(Object.keys(import.meta.glob("/public/locaciones/*/thumb/*.webp"))
  .map((file) => file.slice("/public".length)));

export const locationPhotos: Record<string, string[]> = {};

for (const file of masterFiles) {
  const [slug, filename] = file.slice("/public/locaciones/".length).split("/");
  const gallery = (locationPhotos[slug] ??= []);
  gallery.push(`/locaciones/${slug}/${encodeURIComponent(filename)}`);
}

export function locationPhotoPreview(url: string): string {
  return url.replace(/\/([^/]+)$/, "/preview/$1");
}

export function locationPhotoSrcSet(url: string): string {
  const preview = locationPhotoPreview(url);
  const thumbnail = url.replace(/\/([^/]+)$/, "/thumb/$1");
  const sources = `${preview} 768w, ${url} 1920w`;
  return thumbnailFiles.has(thumbnail) ? `${thumbnail} 640w, ${sources}` : sources;
}

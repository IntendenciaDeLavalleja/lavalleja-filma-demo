import { isStaticDemo } from "./deployment";

const runtimeApiBase = typeof window !== "undefined"
  ? (window as unknown as { __LAVALLEJA_API_BASE__?: string }).__LAVALLEJA_API_BASE__
  : undefined;

export const API_BASE_URL = (
  runtimeApiBase || import.meta.env.PUBLIC_API_BASE_URL || ""
).replace(/\/$/, "");

function apiUrl(path: string): string {
  return API_BASE_URL ? `${API_BASE_URL}${path}` : path;
}

function apiBaseForUrl(): string {
  return API_BASE_URL || (typeof window !== "undefined" ? window.location.origin : "http://localhost:4321");
}

export interface PermitRequestPayload {
  email: string;
  captcha_a: number;
  captcha_b: number;
  captcha_answer: number;
  accept: boolean;
  locale: string;
}

export interface PermitRequestResponse {
  ok: boolean;
  message?: string;
  error?: string;
  code?: string;
}

export interface PermitValidationResponse {
  valid: boolean;
  reason?: string;
  email?: string;
}

export interface PermitApplicationPayload {
  token?: string;
  applicant_name: string;
  company_name?: string;
  country: string;
  production_type: string;
  project_title: string;
  project_description?: string;
  shooting_start_date?: string;
  shooting_end_date?: string;
  shooting_days?: number;
  crew_size?: number;
  requested_locations?: string;
  public_space_required: boolean;
  street_closure_required: boolean;
  traffic_support_required: boolean;
  drones_required: boolean;
  municipal_buildings_required: boolean;
  special_scenes: boolean;
  technical_needs?: string;
  external_links?: string;
  contact_name: string;
  contact_email: string;
  contact_phone?: string;
  comments?: string;
  locale: string;
}

export interface PermitApplicationResponse {
  ok: boolean;
  code?: string;
  message?: string;
  error?: string;
}

export interface ContactPayload {
  name: string;
  email: string;
  subject: string;
  message: string;
  captcha_a: number;
  captcha_b: number;
  captcha_answer: number;
  locale: string;
}

export interface ContactResponse {
  ok: boolean;
  error?: string;
  message?: string;
}

// ─── Public content types (from /api/public/*) ─────────────────────────────

export interface ApiTranslation {
  id: number;
  language: "es" | "en" | "pt";
  [key: string]: unknown;
}

export interface ApiPageSection {
  id: number;
  section_key: string;
  image_url: string | null;
  cta_url: string | null;
  cta_label: string | null;
  order: number;
  is_active: boolean;
  eyebrow?: string;
  title?: string;
  subtitle?: string;
  body?: string | null;
  translations: ApiTranslation[];
}

export interface ApiPage {
  id: number;
  slug: string;
  is_active: boolean;
  order: number;
  title?: string;
  summary?: string;
  sections: ApiPageSection[];
  translations: ApiTranslation[];
  created_at: string;
  updated_at: string;
}

export interface ApiCategory {
  id: number;
  slug: string;
  name?: string;
  order: number;
  is_active: boolean;
  translations: ApiTranslation[];
}

export interface ApiLocation {
  id: number;
  slug: string;
  name?: string;
  description?: string;
  tags?: string[];
  locality: string | null;
  image_url: string | null;
  best_light: string | null;
  is_active: boolean;
  order: number;
  category: ApiCategory | null;
  translations: ApiTranslation[];
}

export interface ApiService {
  id: number;
  name: string;
  description?: string;
  locality: string | null;
  contact: string | null;
  phone: string | null;
  email: string | null;
  website: string | null;
  tags: string[];
  verified: boolean;
  is_active: boolean;
  order: number;
  category: ApiCategory | null;
  translations: ApiTranslation[];
}

export interface ApiSetting {
  id: number;
  key: string;
  value: string | null;
  text?: string;
  order: number;
  is_active: boolean;
  translations: ApiTranslation[];
}

async function jsonFetch<T>(input: string, init?: RequestInit): Promise<T> {
  if (isStaticDemo) throw new Error("The static demo has no API.");

  const response = await fetch(input, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      Accept: "application/json",
      ...(init?.headers || {}),
    },
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const message = (data && (data.error as string)) || `HTTP ${response.status}`;
    const error = new Error(message);
    (error as Error & { data?: unknown; status?: number }).data = data;
    (error as Error & { status?: number }).status = response.status;
    throw error;
  }
  return data as T;
}

function withLang(path: string, lang: string): string {
  const sep = path.includes("?") ? "&" : "?";
  return `${path}${sep}lang=${encodeURIComponent(lang)}`;
}

export function requestPermitToken(
  payload: PermitRequestPayload
): Promise<PermitRequestResponse> {
  return jsonFetch<PermitRequestResponse>(apiUrl("/api/public/permit/request-token"), {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function validatePermitToken(
  token: string
): Promise<PermitValidationResponse> {
  const url = new URL(apiUrl("/api/public/permit/validate-token"), apiBaseForUrl());
  url.searchParams.set("token", token);
  return jsonFetch<PermitValidationResponse>(url.toString());
}

export function submitPermitApplication(
  payload: PermitApplicationPayload
): Promise<PermitApplicationResponse> {
  return jsonFetch<PermitApplicationResponse>(
    apiUrl("/api/public/permit/application"),
    {
      method: "POST",
      body: JSON.stringify(payload),
    }
  );
}

export function sendContactMessage(
  payload: ContactPayload
): Promise<ContactResponse> {
  return jsonFetch<ContactResponse>(apiUrl("/api/public/contact"), {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

// ─── Public content endpoints ─────────────────────────────────────────────

export interface HomeResponse {
  language: string;
  page: ApiPage | null;
  sections: ApiPageSection[];
}

export interface SiteBundleResponse {
  language: string;
  pages: Record<string, ApiPage>;
  settings: ApiSetting[];
}

export interface PageResponse {
  language: string;
  page: ApiPage;
  sections: ApiPageSection[];
}

export interface ListResponse<T> {
  language: string;
  items?: T[];
  categories?: T[];
  pages?: ApiPage[];
  settings?: T[];
}

export function fetchHome(lang: string): Promise<HomeResponse> {
  return jsonFetch<HomeResponse>(withLang(apiUrl("/api/public/home"), lang));
}

const pendingSiteBundles = new Map<string, Promise<SiteBundleResponse>>();

export function fetchSiteBundle(lang: string): Promise<SiteBundleResponse> {
  const pending = pendingSiteBundles.get(lang);
  if (pending) return pending;
  const response = jsonFetch<SiteBundleResponse>(
    withLang(apiUrl("/api/public/site-bundle"), lang)
  ).finally(() => pendingSiteBundles.delete(lang));
  pendingSiteBundles.set(lang, response);
  return response;
}

export function fetchPage(slug: string, lang: string): Promise<PageResponse> {
  return jsonFetch<PageResponse>(withLang(apiUrl(`/api/public/pages/${slug}`), lang));
}

export function fetchLocations(
  lang: string,
  categorySlug?: string
): Promise<ListResponse<ApiLocation>> {
  const url = withLang(apiUrl("/api/public/locations"), lang);
  if (categorySlug) {
    return jsonFetch<ListResponse<ApiLocation>>(`${url}&category=${encodeURIComponent(categorySlug)}`);
  }
  return jsonFetch<ListResponse<ApiLocation>>(url);
}

export function fetchLocationDetail(
  slug: string,
  lang: string
): Promise<{ language: string; location: ApiLocation }> {
  return jsonFetch(apiUrl(`/api/public/locations/${slug}?lang=${encodeURIComponent(lang)}`));
}

export function fetchLocationCategories(
  lang: string
): Promise<ListResponse<ApiCategory>> {
  return jsonFetch<ListResponse<ApiCategory>>(withLang(apiUrl("/api/public/location-categories"), lang));
}

export function fetchServices(
  lang: string,
  categorySlug?: string
): Promise<ListResponse<ApiService>> {
  const url = withLang(apiUrl("/api/public/services"), lang);
  if (categorySlug) {
    return jsonFetch<ListResponse<ApiService>>(`${url}&category=${encodeURIComponent(categorySlug)}`);
  }
  return jsonFetch<ListResponse<ApiService>>(url);
}

export function fetchServiceCategories(
  lang: string
): Promise<ListResponse<ApiCategory>> {
  return jsonFetch<ListResponse<ApiCategory>>(withLang(apiUrl("/api/public/service-categories"), lang));
}

export function fetchSiteSettings(
  lang: string
): Promise<ListResponse<ApiSetting>> {
  return jsonFetch<ListResponse<ApiSetting>>(withLang(apiUrl("/api/public/settings"), lang));
}

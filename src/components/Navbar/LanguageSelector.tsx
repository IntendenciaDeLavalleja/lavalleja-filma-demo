import { dictionaries, isLocale, locales, switchLocalePath, type Locale } from "../../lib/i18n";
import "./languageSelector.css";

const names: Record<Locale, string> = { es: "Español", en: "English", pt: "Português" };

export default function LanguageSelector({ locale }: { locale: Locale }) {
  return (
    <label className="language-selector">
      <span className="sr-only">{dictionaries[locale].nav.language}</span>
      <svg className="language-globe" aria-hidden="true" width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
        <circle cx="12" cy="12" r="9" />
        <ellipse cx="12" cy="12" rx="4" ry="9" />
        <path d="M3 12h18" />
      </svg>
      <select
        name="language"
        value={locale}
        onChange={(event) => {
          const language = event.currentTarget.value;
          if (isLocale(language) && language !== locale) {
            window.location.assign(switchLocalePath(window.location.href, locale, language));
          }
        }}
      >
        {locales.map((language) => (
          <option key={language} value={language} lang={language} data-code={language.toUpperCase()}>
            {names[language]}
          </option>
        ))}
      </select>
      <svg className="language-chevron" aria-hidden="true" width="12" height="12" viewBox="0 0 12 12" fill="none">
        <path d="m2.5 4.5 3.5 3.5 3.5-3.5" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
    </label>
  );
}

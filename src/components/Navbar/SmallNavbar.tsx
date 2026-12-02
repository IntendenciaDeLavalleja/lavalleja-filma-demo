import { useState } from "react";
import type { Locale } from "../../lib/i18n";
import { dictionaries, pathFor } from "../../lib/i18n";
import LanguageSelector from "./LanguageSelector";

interface Props {
  locale: Locale;
  pathname: string;
}

const spanishPaths = {
  home: "/",
  locations: "locaciones",
  services: "servicios",
  permits: "permisos",
  filming: "filmar-en-lavalleja",
  contact: "contacto",
} as const;

const englishPaths = {
  home: "/",
  locations: "locations",
  services: "services",
  permits: "permits",
  filming: "filming-in-lavalleja",
  contact: "contact",
} as const;

const portuguesePaths = {
  home: "/",
  locations: "locacoes",
  services: "servicos",
  permits: "permissoes",
  filming: "filmar-em-lavalleja",
  contact: "contato",
} as const;

type NavKey = keyof typeof spanishPaths;

const localizedPaths: Record<Locale, Record<NavKey, string>> = {
  es: spanishPaths,
  en: englishPaths,
  pt: portuguesePaths,
};

export default function SmallNavbar({ locale, pathname }: Props) {
  const [open, setOpen] = useState(false);
  const dictionary = dictionaries[locale];
  const paths = localizedPaths[locale];
  const items: { key: NavKey; href: string; label: string }[] = [
    { key: "home", href: pathFor(locale, paths.home), label: dictionary.nav.home },
    { key: "locations", href: pathFor(locale, paths.locations), label: dictionary.nav.locations },
    { key: "services", href: pathFor(locale, paths.services), label: dictionary.nav.services },
    { key: "permits", href: pathFor(locale, paths.permits), label: dictionary.nav.permits },
    { key: "filming", href: pathFor(locale, paths.filming), label: dictionary.nav.filming },
    { key: "contact", href: pathFor(locale, paths.contact), label: dictionary.nav.contact },
  ];

  const isActive = (href: string) => pathname === href || pathname.startsWith(href + "/");

  return (
    <header className="fixed inset-x-0 top-0 z-50 border-b border-white/5 bg-base-200/80 backdrop-blur-lg">
      <div className="flex h-16 items-center justify-between px-5">
        <a
          href={pathFor(locale, "")}
          className="lf-display flex items-baseline gap-1.5 text-xl tracking-wider text-base-content"
        >
          <span className="text-primary">Lavalleja</span>
          <span className="opacity-80">Filma</span>
        </a>

        <div className="flex items-center gap-2">
          <LanguageSelector locale={locale} />

          <button
            type="button"
            onClick={() => setOpen((v) => !v)}
            aria-label="Menu"
            aria-expanded={open}
            className="flex h-10 w-10 items-center justify-center rounded-full border border-white/10 text-base-content"
          >
            <span className="sr-only">Menu</span>
            <svg
              className="pointer-events-none"
              width="20"
              height="20"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="1.6"
              strokeLinecap="round"
            >
              {open ? (
                <>
                  <line x1="6" y1="6" x2="18" y2="18" />
                  <line x1="18" y1="6" x2="6" y2="18" />
                </>
              ) : (
                <>
                  <line x1="4" y1="7" x2="20" y2="7" />
                  <line x1="4" y1="12" x2="20" y2="12" />
                  <line x1="4" y1="17" x2="20" y2="17" />
                </>
              )}
            </svg>
          </button>
        </div>
      </div>

      {open && (
        <div className="border-t border-white/5 bg-base-200/95 backdrop-blur-lg">
          <nav className="flex flex-col py-3">
            {items.map((item) => (
              <a
                key={item.key}
                href={item.href}
                onClick={() => setOpen(false)}
                className={
                  "flex items-center justify-between px-6 py-4 text-base font-medium transition-colors " +
                  (isActive(item.href)
                    ? "text-primary"
                    : "text-base-content/85 hover:text-base-content")
                }
              >
                <span>{item.label}</span>
                <span className="text-base-content/30">→</span>
              </a>
            ))}
          </nav>
        </div>
      )}
    </header>
  );
}

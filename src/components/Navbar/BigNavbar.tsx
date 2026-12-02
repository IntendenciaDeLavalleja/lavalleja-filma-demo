import type { Locale } from "../../lib/i18n";
import { dictionaries, pathFor } from "../../lib/i18n";
import LanguageSelector from "./LanguageSelector";

interface Props {
  locale: Locale;
  pathname: string;
}

type NavKey = {
  home: string;
  locations: string;
  services: string;
  permits: string;
  filming: string;
  contact: string;
};

const englishPaths: Record<keyof NavKey, string> = {
  home: "/",
  locations: "locations",
  services: "services",
  permits: "permits",
  filming: "filming-in-lavalleja",
  contact: "contact",
};

const portuguesePaths: Record<keyof NavKey, string> = {
  home: "/",
  locations: "locacoes",
  services: "servicos",
  permits: "permissoes",
  filming: "filmar-em-lavalleja",
  contact: "contato",
};

const spanishPaths: Record<keyof NavKey, string> = {
  home: "/",
  locations: "locaciones",
  services: "servicios",
  permits: "permisos",
  filming: "filmar-en-lavalleja",
  contact: "contacto",
};

const localizedPaths: Record<Locale, Record<keyof NavKey, string>> = {
  es: spanishPaths,
  en: englishPaths,
  pt: portuguesePaths,
};

export default function BigNavbar({ locale, pathname }: Props) {
  const dictionary = dictionaries[locale];
  const paths = localizedPaths[locale];
  const items: { key: keyof NavKey; href: string; label: string }[] = [
    { key: "home", href: pathFor(locale, paths.home), label: dictionary.nav.home },
    { key: "locations", href: pathFor(locale, paths.locations), label: dictionary.nav.locations },
    { key: "services", href: pathFor(locale, paths.services), label: dictionary.nav.services },
    { key: "permits", href: pathFor(locale, paths.permits), label: dictionary.nav.permits },
    { key: "filming", href: pathFor(locale, paths.filming), label: dictionary.nav.filming },
    { key: "contact", href: pathFor(locale, paths.contact), label: dictionary.nav.contact },
  ];

  const isActive = (href: string) => {
    if (href.endsWith("/")) {
      return pathname === href || pathname === href + locale;
    }
    return pathname === href || pathname.startsWith(href + "/") || pathname.startsWith(href + "?");
  };

  return (
    <header className="fixed inset-x-0 top-0 z-50 border-b border-white/5 bg-base-200/60 backdrop-blur-md">
      <div className="mx-auto flex h-20 max-w-375 items-center gap-8 px-8">
        <a
          href={pathFor(locale, "")}
          className="lf-display flex items-baseline gap-2 text-2xl tracking-wider text-base-content"
        >
          <span className="text-primary">Lavalleja</span>
          <span className="opacity-80">Filma</span>
        </a>

        <nav className="ml-auto hidden items-center gap-7 lg:flex">
          {items.map((item) => (
            <a
              key={item.key}
              href={item.href}
              className={
                "lf-mono text-[0.72rem] uppercase tracking-[0.2em] transition-colors " +
                (isActive(item.href)
                  ? "text-primary"
                  : "text-base-content/70 hover:text-base-content")
              }
            >
              {item.label}
            </a>
          ))}
        </nav>

        <LanguageSelector locale={locale} />
      </div>
    </header>
  );
}

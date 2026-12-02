import type { Locale } from "../../lib/i18n";
import { pathFor } from "../../lib/i18n";
import { useSiteContent } from "../../lib/siteContent";

interface Props {
  locale?: Locale;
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

export default function BigFooter({ locale = "es" }: Props) {
  const site = useSiteContent(locale);
  const dictionary = site.content?.dictionary;
  const address = site.content?.settings.contact_address ?? "";
  const email = site.content?.settings.contact_email ?? "";
  const paths = localizedPaths[locale];
  const navItems: { key: NavKey; href: string; label: string }[] = [
    { key: "home", href: pathFor(locale, paths.home), label: dictionary?.nav.home ?? "" },
    { key: "locations", href: pathFor(locale, paths.locations), label: dictionary?.nav.locations ?? "" },
    { key: "services", href: pathFor(locale, paths.services), label: dictionary?.nav.services ?? "" },
    { key: "permits", href: pathFor(locale, paths.permits), label: dictionary?.nav.permits ?? "" },
    { key: "filming", href: pathFor(locale, paths.filming), label: dictionary?.nav.filming ?? "" },
    { key: "contact", href: pathFor(locale, paths.contact), label: dictionary?.nav.contact ?? "" },
  ];

  return (
    <footer className="border-t border-white/5 bg-base-300/60">
      <div className="mx-auto grid max-w-375 gap-12 px-8 py-20 md:grid-cols-12">
        <div className="md:col-span-5">
          <div className="lf-display text-3xl tracking-wider text-base-content">
            <span className="text-primary">Lavalleja</span> Filma
          </div>
          <p className="mt-4 max-w-md text-sm text-base-content/65">
            {dictionary?.footer.tagline}
          </p>
          <p className="mt-2 text-xs uppercase tracking-widest text-base-content/40">
            {dictionary?.footer.institutional}
          </p>
        </div>

        <div className="md:col-span-3">
          <p className="lf-mono text-[0.7rem] uppercase tracking-[0.2em] text-base-content/45">
            {dictionary?.footer.sections}
          </p>
          <ul className="mt-5 space-y-2.5">
            {navItems.map((item) => (
              <li key={item.key}>
                <a
                  href={item.href}
                  className="text-sm text-base-content/75 transition-colors hover:text-primary"
                >
                  {item.label}
                </a>
              </li>
            ))}
          </ul>
        </div>

        <div className="md:col-span-4">
          <p className="lf-mono text-[0.7rem] uppercase tracking-[0.2em] text-base-content/45">
            {dictionary?.footer.legal}
          </p>
          <ul className="mt-5 space-y-2.5 text-sm text-base-content/75">
            <li>{dictionary?.footer.institutional}</li>
            <li className="text-base-content/55">{address}</li>
            <li className="text-base-content/55">{email}</li>
          </ul>
        </div>
      </div>
      <div className="border-t border-white/5">
        <div className="mx-auto flex max-w-375 items-center justify-between px-8 py-6 text-xs text-base-content/40">
          <p>{dictionary?.footer.copyright}</p>
          <p className="lf-mono tracking-widest">LF · IDL · 2026</p>
        </div>
      </div>
    </footer>
  );
}

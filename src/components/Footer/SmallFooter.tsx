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

export default function SmallFooter({ locale = "es" }: Props) {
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
    <footer className="border-t border-white/5 bg-base-300/60 px-5 py-12">
      <div className="lf-display text-2xl tracking-wider text-base-content">
        <span className="text-primary">Lavalleja</span> Filma
      </div>
      <p className="mt-3 text-sm text-base-content/65">{dictionary?.footer.tagline}</p>
      <p className="mt-1 text-[0.65rem] uppercase tracking-[0.18em] text-base-content/40">
        {dictionary?.footer.institutional}
      </p>

      <div className="lf-divider my-8" />

      <ul className="grid grid-cols-2 gap-y-3 text-sm text-base-content/80">
        {navItems.map((item) => (
          <li key={item.key}>
            <a href={item.href} className="hover:text-primary">
              {item.label}
            </a>
          </li>
        ))}
      </ul>

      <div className="lf-divider my-8" />

      <div className="space-y-1 text-xs text-base-content/55">
        <p>{address}</p>
        <p>{email}</p>
      </div>

      <p className="mt-8 text-[0.65rem] text-base-content/40">
        {dictionary?.footer.copyright}
      </p>
    </footer>
  );
}

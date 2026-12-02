import { localizedRoutes, pathFor, publicRoutes, type Locale } from "../../lib/i18n";
import { useSiteContent } from "../../lib/siteContent";

export default function BigFooter({ locale }: { locale: Locale }) {
  const { content: { dictionary, settings } } = useSiteContent(locale);
  const { footer, nav } = dictionary;
  const home = pathFor(locale, "");
  const email = settings.contact_email;

  return (
    <footer className="border-t border-white/5 bg-base-300/60">
      <div className="mx-auto grid max-w-375 gap-8 px-5 py-10 md:grid-cols-12 md:gap-12 md:px-8 md:py-16">
        <div className="md:col-span-5">
          <a href={home} className="inline-block rounded-sm">
            <img src="/marca/lavalleja-filma.png" alt="Lavalleja Filma" width={781} height={340}
              className="h-auto w-32" loading="lazy" decoding="async" />
          </a>
          <p className="mt-4 max-w-md text-sm text-base-content/75">{footer.tagline}</p>
          <p className="mt-2 text-xs uppercase tracking-widest text-base-content/65">{footer.institutional}</p>
        </div>

        <div className="md:col-span-3">
          <p className="lf-mono text-[0.7rem] uppercase tracking-[0.2em] text-base-content/65">{footer.sections}</p>
          <ul className="mt-4 grid grid-cols-2 gap-2.5 md:grid-cols-1">
            {publicRoutes.map((key) => (
              <li key={key}>
                <a href={pathFor(locale, localizedRoutes[locale][key])}
                  className="text-sm text-base-content/80 transition-colors hover:text-primary">
                  {nav[key]}
                </a>
              </li>
            ))}
          </ul>
        </div>

        <div className="md:col-span-4">
          <p className="lf-mono text-[0.7rem] uppercase tracking-[0.2em] text-base-content/65">{footer.legal}</p>
          <ul className="mt-4 space-y-2.5 text-sm text-base-content/75">
            <li>{footer.institutional}</li>
            {settings.contact_address && <li>{settings.contact_address}</li>}
            {email && <li><a href={`mailto:${email}`} className="break-all underline-offset-4 hover:underline">{email}</a></li>}
          </ul>
        </div>
      </div>
      <div className="border-t border-white/5">
        <div className="mx-auto flex max-w-375 flex-wrap justify-between gap-3 px-5 py-5 text-xs text-base-content/65 md:px-8">
          <p>{footer.copyright}</p>
          <p className="lf-mono tracking-widest">LF · IDL · 2026</p>
        </div>
      </div>
    </footer>
  );
}

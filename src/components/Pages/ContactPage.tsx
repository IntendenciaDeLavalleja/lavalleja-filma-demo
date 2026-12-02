import type { Locale } from "../../lib/i18n";
import { useSiteContent } from "../../lib/siteContent";
import ContactForm from "../Contact/ContactForm";

interface Props {
  locale: Locale;
}

export default function ContactPage({ locale }: Props) {
  const site = useSiteContent(locale);

  if (!site.content) {
    return <main className="pt-24 pb-24 lg:pt-32 lg:pb-32" />;
  }

  const { dictionary, settings } = site.content;

  return (
    <main className="pt-24 pb-24 lg:pt-32 lg:pb-32">
      <section className="mx-auto max-w-375 px-5 lg:px-12">
        <p className="lf-mono text-[0.65rem] uppercase tracking-[0.32em] text-primary">
          {dictionary.nav.contact}
        </p>
        <h1 className="lf-display mt-3 text-5xl leading-[0.95] text-base-content md:text-7xl">
          {dictionary.contact.title}
        </h1>
        <p className="mt-6 max-w-2xl text-base text-base-content/75">
          {dictionary.contact.subtitle}
        </p>
      </section>

      <section className="mx-auto mt-16 grid max-w-375 gap-10 px-5 lg:grid-cols-12 lg:px-12">
        <div className="lg:col-span-7">
          <ContactForm locale={locale} dictionary={dictionary} />
        </div>
        <aside className="space-y-6 lg:col-span-5">
          <div className="lf-card rounded-2xl p-6">
            <p className="lf-mono text-[0.6rem] uppercase tracking-[0.28em] text-primary">
              {dictionary.footer.institutional}
            </p>
            <h3 className="lf-display mt-2 text-2xl text-base-content">
              {dictionary.home.panels.contact.title}
            </h3>
            <p className="mt-3 text-sm text-base-content/75">
              {dictionary.home.panels.contact.subtitle}
            </p>
            <ul className="mt-5 space-y-2 text-sm text-base-content/75">
              <li>{settings.contact_address}</li>
              <li>
                <a className="hover:text-primary" href={`mailto:${settings.contact_email ?? ""}`}>
                  {settings.contact_email}
                </a>
              </li>
            </ul>
          </div>
        </aside>
      </section>
    </main>
  );
}

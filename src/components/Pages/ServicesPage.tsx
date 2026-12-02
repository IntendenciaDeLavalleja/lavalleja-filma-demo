import type { Locale } from "../../lib/i18n";
import { useSiteContent } from "../../lib/siteContent";
import ServicesExplorer from "../Services/ServicesExplorer";

interface Props {
  locale: Locale;
}

export default function ServicesPage({ locale }: Props) {
  const site = useSiteContent(locale);

  if (!site.content) {
    return <main className="pt-24 pb-24 lg:pt-32 lg:pb-32" />;
  }

  const { dictionary } = site.content;

  return (
    <main className="pt-24 pb-24 lg:pt-32 lg:pb-32">
      <section className="mx-auto max-w-375 px-5 lg:px-12">
        <p className="lf-mono text-[0.65rem] uppercase tracking-[0.32em] text-primary">
          {dictionary.nav.services}
        </p>
        <h1 className="lf-display mt-3 text-5xl leading-[0.95] text-base-content md:text-7xl">
          {dictionary.services.title}
        </h1>
        <p className="mt-6 max-w-2xl text-base text-base-content/75">
          {dictionary.services.subtitle}
        </p>
      </section>

      <section className="mx-auto mt-16 max-w-375 px-5 lg:px-12">
        <ServicesExplorer locale={locale} dictionary={dictionary} />
      </section>
    </main>
  );
}

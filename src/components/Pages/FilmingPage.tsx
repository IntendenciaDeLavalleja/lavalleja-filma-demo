import type { Locale } from "../../lib/i18n";
import { useSiteContent } from "../../lib/siteContent";
import FaqAccordion from "../Filming/FaqAccordion";

interface Props {
  locale: Locale;
}

export default function FilmingPage({ locale }: Props) {
  const site = useSiteContent(locale);

  if (!site.content) {
    return <main className="pt-24 pb-24 lg:pt-32 lg:pb-32" />;
  }

  const { dictionary } = site.content;
  const sections = dictionary.filming.sections;
  const sectionEntries = [
    { key: "why", data: sections.why },
    { key: "territory", data: sections.territory },
    { key: "proximity", data: sections.proximity },
    { key: "support", data: sections.support },
    { key: "services", data: sections.services },
    { key: "permits", data: sections.permits },
  ] as const;

  return (
    <main className="pt-24 pb-24 lg:pt-32 lg:pb-32">
      <section className="mx-auto max-w-375 px-5 lg:px-12">
        <p className="lf-mono text-[0.65rem] uppercase tracking-[0.32em] text-primary">
          {dictionary.nav.filming}
        </p>
        <h1 className="lf-display mt-3 text-5xl leading-[0.95] text-base-content md:text-7xl">
          {dictionary.filming.title}
        </h1>
        <p className="mt-6 max-w-2xl text-base text-base-content/75">
          {dictionary.filming.subtitle}
        </p>
      </section>

      <section className="mx-auto mt-20 max-w-375 space-y-16 px-5 lg:px-12">
        {sectionEntries.map((entry) => (
          <article key={entry.key} className="grid gap-6 lg:grid-cols-12 lg:gap-12">
            <h2 className="lf-display text-3xl text-base-content md:text-4xl lg:col-span-4">
              {entry.data.title}
            </h2>
            <p className="text-base text-base-content/80 lg:col-span-8">
              {entry.data.body}
            </p>
          </article>
        ))}
      </section>

      <section className="mx-auto mt-24 max-w-3xl px-5 lg:px-12">
        <h2 className="lf-display text-3xl text-base-content md:text-4xl">
          {dictionary.filming.faq.title}
        </h2>
        <div className="mt-8">
          <FaqAccordion dictionary={dictionary} />
        </div>
      </section>
    </main>
  );
}

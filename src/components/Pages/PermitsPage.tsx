import type { Locale } from "../../lib/i18n";
import { useSiteContent } from "../../lib/siteContent";
import PermitPreForm from "../Permits/PermitPreForm";

interface Props {
  locale: Locale;
}

function filmingHref(locale: Locale): string {
  if (locale === "en") return "/en/filming-in-lavalleja";
  if (locale === "pt") return "/pt/filmar-em-lavalleja";
  return "/es/filmar-en-lavalleja";
}

export default function PermitsPage({ locale }: Props) {
  const site = useSiteContent(locale);

  if (!site.content) {
    return <main className="pt-24 pb-24 lg:pt-32 lg:pb-32" />;
  }

  const { dictionary } = site.content;

  return (
    <main className="pt-24 pb-24 lg:pt-32 lg:pb-32">
      <section className="mx-auto max-w-375 px-5 lg:px-12">
        <p className="lf-mono text-[0.65rem] uppercase tracking-[0.32em] text-primary">
          {dictionary.nav.permits}
        </p>
        <h1 className="lf-display mt-3 text-5xl leading-[0.95] text-base-content md:text-7xl">
          {dictionary.permits.title}
        </h1>
        <p className="mt-6 max-w-2xl text-base text-base-content/75">
          {dictionary.permits.subtitle}
        </p>
      </section>

      <section className="mx-auto mt-16 grid max-w-375 gap-10 px-5 lg:grid-cols-12 lg:px-12">
        <div className="lg:col-span-7">
          <PermitPreForm locale={locale} dictionary={dictionary} />
        </div>
        <aside className="space-y-6 text-sm text-base-content/75 lg:col-span-5">
          <div className="lf-card rounded-2xl p-6">
            <p className="lf-mono text-[0.6rem] uppercase tracking-[0.28em] text-primary">
              {dictionary.permits.step1.eyebrow}
            </p>
            <h3 className="lf-display mt-2 text-2xl text-base-content">
              {dictionary.filming.sections.permits.title}
            </h3>
            <p className="mt-3 text-sm text-base-content/75">
              {dictionary.filming.sections.permits.body}
            </p>
          </div>
          <div className="lf-card rounded-2xl p-6">
            <p className="lf-mono text-[0.6rem] uppercase tracking-[0.28em] text-primary">
              {dictionary.nav.filming}
            </p>
            <h3 className="lf-display mt-2 text-2xl text-base-content">
              {dictionary.filming.faq.title}
            </h3>
            <ul className="mt-4 space-y-3">
              {dictionary.filming.faq.items.slice(0, 3).map((item) => (
                <li key={item.q} className="border-l-2 border-primary/40 pl-4">
                  <p className="text-sm text-base-content">{item.q}</p>
                  <p className="mt-1 text-xs text-base-content/65">{item.a}</p>
                </li>
              ))}
            </ul>
            <a href={filmingHref(locale)} className="lf-btn lf-btn-ghost mt-5 w-full justify-center">
              {dictionary.filming.title}
              <span aria-hidden="true">→</span>
            </a>
          </div>
        </aside>
      </section>
    </main>
  );
}

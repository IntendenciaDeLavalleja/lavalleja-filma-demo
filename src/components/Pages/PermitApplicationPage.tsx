import type { Locale } from "../../lib/i18n";
import { useSiteContent } from "../../lib/siteContent";
import PermitApplicationEntry from "../Permits/PermitApplicationEntry";

interface Props {
  locale: Locale;
}

export default function PermitApplicationPage({ locale }: Props) {
  const site = useSiteContent(locale);

  if (!site.content) {
    return <main className="pt-24 pb-24 lg:pt-32 lg:pb-32" />;
  }

  return (
    <main className="pt-24 pb-24 lg:pt-32 lg:pb-32">
      <section className="mx-auto max-w-375 px-5 lg:px-12">
        <PermitApplicationEntry locale={locale} dictionary={site.content.dictionary} />
      </section>
    </main>
  );
}

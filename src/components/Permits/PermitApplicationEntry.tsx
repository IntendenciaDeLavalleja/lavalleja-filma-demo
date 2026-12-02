import { useEffect, useState } from "react";
import PermitApplicationForm from "./PermitApplicationForm";
import type { Dictionary } from "../../i18n/es";
import type { Locale } from "../../lib/i18n";
import { isStaticDemo } from "../../lib/deployment";

interface Props {
  locale: Locale;
  dictionary: Dictionary;
}

export default function PermitApplicationEntry({ locale, dictionary }: Props) {
  const [token, setToken] = useState<string | null>(null);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    if (isStaticDemo) return;
    const params = new URLSearchParams(window.location.search);
    setToken(params.get("token"));
    setReady(true);
  }, []);

  if (isStaticDemo) return <PermitApplicationForm locale={locale} dictionary={dictionary} />;

  if (!ready) {
    return (
      <div className="lf-card flex items-center justify-center rounded-2xl p-10 text-sm text-base-content/70">
        {dictionary.common.loading}
      </div>
    );
  }

  if (!token) {
    return (
      <div className="lf-card rounded-2xl p-8 text-center">
        <h3 className="lf-display text-3xl text-base-content">
          {dictionary.permits.invalidToken.title}
        </h3>
        <p className="mt-4 text-sm text-base-content/75">
          {dictionary.permits.invalidToken.subtitle}
        </p>
        <a
          href={
            locale === "es"
              ? "/es/permisos/"
              : locale === "en"
              ? "/en/permits/"
              : "/pt/permissoes/"
          }
          className="lf-btn lf-btn-primary mt-6"
        >
          {dictionary.permits.invalidToken.cta}
          <span aria-hidden="true">→</span>
        </a>
      </div>
    );
  }

  return (
    <PermitApplicationForm
      locale={locale}
      dictionary={dictionary}
      token={token}
    />
  );
}

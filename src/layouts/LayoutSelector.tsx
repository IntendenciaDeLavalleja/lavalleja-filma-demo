import { useEffect, useState } from "react";
import BigLayout from "./BigLayout";
import SmallLayout from "./SmallLayout";
import type { Locale } from "../lib/i18n";

interface Props {
  locale: Locale;
  pathname: string;
}

const DESKTOP_QUERY = "(min-width: 1024px)";

export default function LayoutSelector({ locale, pathname }: Props) {
  const [isDesktop, setIsDesktop] = useState<boolean | null>(null);

  useEffect(() => {
    if (typeof window === "undefined") return;
    const mq = window.matchMedia(DESKTOP_QUERY);
    setIsDesktop(mq.matches);
    const handler = (event: MediaQueryListEvent) => setIsDesktop(event.matches);
    if (typeof mq.addEventListener === "function") {
      mq.addEventListener("change", handler);
      return () => mq.removeEventListener("change", handler);
    }
    mq.addListener(handler);
    return () => mq.removeListener(handler);
  }, []);

  if (isDesktop === null) {
    return (
      <div
        aria-hidden="true"
        className="pointer-events-none fixed inset-0 -z-10 bg-base-200"
      />
    );
  }

  return isDesktop ? (
    <BigLayout locale={locale} pathname={pathname} />
  ) : (
    <SmallLayout locale={locale} pathname={pathname} />
  );
}

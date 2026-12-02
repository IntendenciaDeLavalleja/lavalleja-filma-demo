import BigNavbar from "../components/Navbar/BigNavbar";
import type { Locale } from "../lib/i18n";

interface Props {
  locale: Locale;
  pathname: string;
}

export default function BigLayout({ locale, pathname }: Props) {
  return (
    <>
      <BigNavbar locale={locale} pathname={pathname} />
    </>
  );
}

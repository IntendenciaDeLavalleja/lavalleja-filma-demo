import SmallNavbar from "../components/Navbar/SmallNavbar";
import type { Locale } from "../lib/i18n";

interface Props {
  locale: Locale;
  pathname: string;
}

export default function SmallLayout({ locale, pathname }: Props) {
  return (
    <>
      <SmallNavbar locale={locale} pathname={pathname} />
    </>
  );
}

import { localizedRoutes, pathFor, type Locale } from "../../lib/i18n";
import { catalogCopy } from "../Locations/catalogCopy";
import LocationsExplorer from "../Locations/LocationsExplorer";

export default function LocationsPage({ locale }: { locale: Locale }) {
  const copy = catalogCopy[locale];

  return (
    <main className="scout-page" data-catalog-path={pathFor(locale, localizedRoutes[locale].locations)}>
      <div className="scout-container">
        <header className="scout-intro">
          <h1 className="lf-display">{copy.title}</h1>
          <p>{copy.intro}</p>
        </header>
        <LocationsExplorer locale={locale} />
      </div>
    </main>
  );
}

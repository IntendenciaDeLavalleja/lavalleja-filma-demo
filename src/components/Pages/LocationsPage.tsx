import type { Locale } from "../../lib/i18n";
import { catalogCopy } from "../Locations/catalogCopy";
import LocationsExplorer from "../Locations/LocationsExplorer";
import "../Locations/catalog.css";
import "../Locations/archive.css";
import "../Locations/archivePhotos.css";

export default function LocationsPage({ locale }: { locale: Locale }) {
  const copy = catalogCopy[locale];

  return (
    <main className="scout-page">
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

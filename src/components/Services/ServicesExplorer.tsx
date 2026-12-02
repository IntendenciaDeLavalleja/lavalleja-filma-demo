import { useMemo, useState } from "react";
import { motion } from "framer-motion";
import type { Dictionary } from "../../i18n/es";
import {
  fetchServiceCategories,
  fetchServices,
  type ApiCategory,
  type ApiService,
} from "../../lib/api";
import { useAsync } from "../../lib/useAsync";
import { demoCopy, isStaticDemo } from "../../lib/deployment";
import { apiServiceToItem, type AnyLocale } from "../../lib/contentAdapters";
import { localServices, type LocalService, type ServiceCategory } from "../../data/localServices";

interface Props {
  locale: AnyLocale;
  dictionary: Dictionary;
}

const categoryKeys: ServiceCategory[] = [
  "fletes",
  "backline",
  "sonido",
  "iluminacion",
  "catering",
  "alojamiento",
  "guias",
  "seguridad",
  "banos",
  "generadores",
  "talleres",
  "maquillaje",
  "fotoVideo",
  "drones",
  "productoras",
];

export default function ServicesExplorer({ locale, dictionary }: Props) {
  const filters = dictionary.services.filters;

  const apiServices = useAsync<ApiService[]>(
    () => fetchServices(locale).then((r) => r.items ?? []),
    [locale],
    !isStaticDemo,
  );
  const apiCategories = useAsync<ApiCategory[]>(
    () => fetchServiceCategories(locale).then((r) => r.categories ?? []),
    [locale],
    !isStaticDemo,
  );

  const items: LocalService[] = useMemo(() => {
    if (isStaticDemo) return localServices;
    if (apiServices.data && apiServices.data.length > 0) {
      return apiServices.data.map((svc) =>
        apiServiceToItem(svc, apiCategories.data ?? [])
      );
    }
    return [];
  }, [apiServices.data, apiCategories.data]);

  const localities = useMemo(() => {
    const set = new Set<string>();
    items.forEach((s) => {
      if (s.locality) set.add(s.locality);
    });
    return Array.from(set).sort();
  }, [items]);

  const [category, setCategory] = useState<ServiceCategory | "all">("all");
  const [locality, setLocality] = useState<string>("all");

  const visible = useMemo(() => {
    return items.filter((s) => {
      if (category !== "all" && s.category !== category) return false;
      if (locality !== "all" && s.locality !== locality) return false;
      return true;
    });
  }, [items, category, locality]);

  const presentCategories: ServiceCategory[] = useMemo(() => {
    if (apiCategories.data && apiCategories.data.length > 0) {
      const present = new Set(items.map((s) => s.category));
      return categoryKeys.filter((k) => present.has(k));
    }
    return categoryKeys;
  }, [apiCategories.data, items]);

  const categoryLabel = (key: ServiceCategory) => isStaticDemo
    ? dictionary.services.categories[key]
    : apiCategories.data?.find((item) => item.slug === key)?.name ?? key;

  return (
    <div>
      {isStaticDemo && (
        <p className="mb-6 rounded-lg border border-primary/35 bg-primary/10 px-4 py-3 text-sm text-base-content">
          {demoCopy[locale].serviceExamples}
        </p>
      )}
      <div className="space-y-4">
        <div>
          <p className="lf-mono text-[0.6rem] uppercase tracking-[0.25em] text-base-content/50">
            {filters.category}
          </p>
          <div className="mt-3 flex flex-wrap gap-2">
            <SelectChip
              active={category === "all"}
              onClick={() => setCategory("all")}
              label={filters.all}
            />
            {presentCategories.map((key) => (
              <SelectChip
                key={key}
                active={category === key}
                onClick={() => setCategory(key)}
                label={categoryLabel(key)}
              />
            ))}
          </div>
        </div>

        <div>
          <p className="lf-mono text-[0.6rem] uppercase tracking-[0.25em] text-base-content/50">
            {filters.locality}
          </p>
          <div className="mt-3 flex flex-wrap gap-2">
            <SelectChip
              active={locality === "all"}
              onClick={() => setLocality("all")}
              label={filters.all}
            />
            {localities.map((loc) => (
              <SelectChip
                key={loc}
                active={locality === loc}
                onClick={() => setLocality(loc)}
                label={loc}
              />
            ))}
          </div>
        </div>
      </div>

      {apiServices.error && (
        <p className="mt-4 text-xs text-warning-content/80">
          No se pudo contactar al servidor ({apiServices.error}).
        </p>
      )}

      <div className="lf-divider my-8" />

      <div className="grid gap-5 md:grid-cols-2">
        {visible.map((service) => (
          <ServiceCard
            key={service.id}
            service={service}
            dictionary={dictionary}
            locale={locale}
            categoryLabel={categoryLabel(service.category)}
          />
        ))}
      </div>

      {visible.length === 0 && (
        <p className="py-10 text-center text-sm text-base-content/55">—</p>
      )}
    </div>
  );
}

function ServiceCard({
  service,
  dictionary,
  locale,
  categoryLabel,
}: {
  service: LocalService;
  dictionary: Dictionary;
  locale: AnyLocale;
  categoryLabel: string;
}) {
  return (
    <motion.article
      initial={isStaticDemo ? false : { opacity: 0, y: 12 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, margin: "-40px" }}
      transition={{ duration: 0.4 }}
      className="lf-card flex flex-col gap-4 rounded-2xl p-6"
    >
      <div className="flex items-start justify-between gap-3">
        <div>
          <h3 className="lf-display text-2xl text-base-content">{service.name}</h3>
          <p className="lf-mono text-[0.65rem] uppercase tracking-[0.25em] text-primary">
            {categoryLabel} · {service.locality}
          </p>
        </div>
        {!isStaticDemo && (
          <span
            className={
              "lf-chip " +
              (service.verified
                ? "border-success/50 bg-success/10 text-success-content/90"
                : "border-warning/50 bg-warning/10 text-warning-content/90")
            }
          >
            {service.verified ? dictionary.services.verified : dictionary.services.pending}
          </span>
        )}
      </div>

      <p className="text-sm text-base-content/80">
        {service.description[locale] || service.description.es}
      </p>

      <div className="flex flex-wrap gap-1.5">
        {service.tags.map((tag) => (
          <span key={tag} className="lf-chip">
            {tag}
          </span>
        ))}
      </div>

      {!isStaticDemo && (
        <div className="space-y-1 border-t border-white/5 pt-4 text-xs text-base-content/70">
          <p>
            <span className="text-base-content/45">{dictionary.contact.fields.name}:</span>{" "}
            {service.contact}
          </p>
          {service.phone && (
            <p>
              <span className="text-base-content/45">Tel:</span> {service.phone}
            </p>
          )}
          {service.email && (
            <p>
              <span className="text-base-content/45">Email:</span>{" "}
              <a href={`mailto:${service.email}`} className="text-primary hover:underline">
                {service.email}
              </a>
            </p>
          )}
          {service.website && (
            <p>
              <span className="text-base-content/45">Web:</span>{" "}
              <a href={service.website} target="_blank" rel="noreferrer" className="text-primary hover:underline">
                {service.website}
              </a>
            </p>
          )}
        </div>
      )}

      {!isStaticDemo && service.email && (
        <a
          href={`mailto:${service.email}`}
          className="lf-btn lf-btn-ghost mt-2 w-full justify-center"
        >
          {dictionary.services.contactCta}
          <span aria-hidden="true">→</span>
        </a>
      )}
    </motion.article>
  );
}

function SelectChip({
  active,
  onClick,
  label,
}: {
  active: boolean;
  onClick: () => void;
  label: string;
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={
        "lf-mono rounded-full border px-3.5 py-1.5 text-[0.6rem] uppercase tracking-[0.2em] transition-colors " +
        (active
          ? "border-primary bg-primary text-primary-content"
          : "border-white/10 bg-base-300/60 text-base-content/70 hover:text-base-content")
      }
    >
      {label}
    </button>
  );
}

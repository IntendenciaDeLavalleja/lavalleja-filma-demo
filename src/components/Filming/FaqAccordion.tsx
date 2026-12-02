import type { Dictionary } from "../../i18n/es";

export default function FaqAccordion({ dictionary }: { dictionary: Dictionary }) {
  return (
    <div className="space-y-3">
      {dictionary.filming.faq.items.map((item, index) => (
        <details key={item.q} name="filming-faq" open={index === 0}
          className="group overflow-hidden rounded-2xl border border-white/5 bg-white/5">
          <summary className="flex w-full cursor-pointer list-none items-center justify-between gap-4 px-6 py-5 text-left [&::-webkit-details-marker]:hidden">
            <span className="lf-display text-lg text-base-content md:text-xl">{item.q}</span>
            <span aria-hidden="true" className="lf-mono text-base text-base-content/70 transition-transform group-open:rotate-45 group-open:text-primary">
              +
            </span>
          </summary>
          <p className="px-6 pb-6 text-sm text-base-content/80">{item.a}</p>
        </details>
      ))}
    </div>
  );
}

import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import type { Dictionary } from "../../i18n/es";

interface FaqItem {
  q: string;
  a: string;
}

interface Props {
  dictionary: Dictionary;
}

export default function FaqAccordion({ dictionary }: Props) {
  const items = dictionary.filming.faq.items as FaqItem[];
  const [open, setOpen] = useState<number | null>(0);

  return (
    <div className="space-y-3">
      {items.map((item, index) => {
        const isOpen = open === index;
        return (
          <div
            key={item.q}
            className="overflow-hidden rounded-2xl border border-white/5 bg-white/5"
          >
            <button
              type="button"
              onClick={() => setOpen(isOpen ? null : index)}
              className="flex w-full items-center justify-between gap-4 px-6 py-5 text-left"
              aria-expanded={isOpen}
            >
              <span className="lf-display text-lg text-base-content md:text-xl">
                {item.q}
              </span>
              <span
                className={
                  "lf-mono text-base transition-transform " +
                  (isOpen ? "rotate-45 text-primary" : "text-base-content/55")
                }
                aria-hidden="true"
              >
                +
              </span>
            </button>
            <AnimatePresence initial={false}>
              {isOpen && (
                <motion.div
                  key="content"
                  initial={{ height: 0, opacity: 0 }}
                  animate={{ height: "auto", opacity: 1 }}
                  exit={{ height: 0, opacity: 0 }}
                  transition={{ duration: 0.3 }}
                  className="overflow-hidden"
                >
                  <p className="px-6 pb-6 text-sm text-base-content/80">{item.a}</p>
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        );
      })}
    </div>
  );
}

import { useState } from "react";
import { motion } from "framer-motion";
import type { Locale } from "../../lib/i18n";
import type { HomePanelKey } from "../../data/homePanels";
import { locationPhotoPreview } from "../../data/locationPhotos";
import { useHomePanels } from "./useHomePanels";

interface Props {
  locale: Locale;
}

const activeContent = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: {
      delay: 0.12,
      duration: 0.55,
      ease: [0.22, 1, 0.36, 1] as [number, number, number, number],
      staggerChildren: 0.08,
      delayChildren: 0.04,
    },
  },
};

const activeItem = {
  hidden: { opacity: 0, y: 14, filter: "blur(6px)" },
  visible: {
    opacity: 1,
    y: 0,
    filter: "blur(0px)",
    transition: { duration: 0.58, ease: [0.22, 1, 0.36, 1] as [number, number, number, number] },
  },
};

const compactContent = {
  hidden: { opacity: 0, y: 10 },
  visible: {
    opacity: 1,
    y: 0,
    transition: { delay: 0.06, duration: 0.36, ease: [0.22, 1, 0.36, 1] as [number, number, number, number] },
  },
};

export default function BigHome({ locale }: Props) {
  const { dictionary, panels, panelContent } = useHomePanels(locale);
  const [active, setActive] = useState<HomePanelKey>("lavalleja");
  const discover = dictionary.home.cta;
  const apply = dictionary.home.ctaApply;

  return (
    <section
      className="relative flex h-screen w-full overflow-hidden bg-base-300"
      aria-label={dictionary.nav.home}
    >
      {panels.map((panel, index) => {
        const isActive = active === panel.key;
        const content = panelContent[panel.key] || panelContent.lavalleja;
        return (
          <motion.div
            key={panel.key}
            className={
              "group relative h-full cursor-pointer overflow-hidden transition-shadow duration-700 " +
              (isActive
                ? "shadow-[0_0_0_1px_rgba(255,255,255,0.14),0_24px_80px_rgba(0,0,0,0.35)]"
                : "shadow-none")
            }
            initial={{ flex: 1 }}
            animate={{ flex: isActive ? 2.6 : 1 }}
            transition={{ duration: 0.85, ease: [0.22, 1, 0.36, 1] as [number, number, number, number] }}
            onMouseEnter={() => setActive(panel.key)}
            onFocus={() => setActive(panel.key)}
            tabIndex={0}
            style={{ zIndex: isActive ? 10 : 1 }}
          >
            <motion.img
              src={panel.image}
              srcSet={`${locationPhotoPreview(panel.image)} 768w, ${panel.image} 1920w`}
              sizes="(min-width: 1024px) 160vh, (min-width: 768px) 690px, 100vw"
              width={1920} height={1080}
              loading={index === 0 ? "eager" : "lazy"}
              fetchPriority={index === 0 ? "high" : undefined}
              alt=""
              aria-hidden="true"
              className="absolute inset-0 h-full w-full object-cover"
              initial={{ scale: 1 }}
              animate={{
                scale: isActive ? 1.05 : 1.15,
                filter: isActive ? "brightness(1) saturate(1.04)" : "brightness(0.28) saturate(0.88)",
              }}
              transition={{ duration: 1.2, ease: [0.22, 1, 0.36, 1] as [number, number, number, number] }}
            />

            <div
              className={
                isActive
                  ? "absolute inset-0 lf-shutter-open-shade"
                  : "absolute inset-0 bg-linear-to-b from-black/40 via-black/55 to-black/85"
              }
            />

            <div className="absolute inset-0 z-10 flex flex-col justify-end p-10">
              {isActive ? (
                <motion.div
                  key={`${panel.key}-active`}
                  variants={activeContent}
                  initial="hidden"
                  animate="visible"
                  className="max-w-md"
                >
                  <motion.p
                    variants={activeItem}
                    className="lf-mono inline-block rounded-sm bg-black/70 px-1.5 py-0.5 text-[0.65rem] uppercase tracking-[0.32em] text-[#ffd4a4]"
                  >
                    {content.eyebrow}
                  </motion.p>
                  <motion.h2
                    variants={activeItem}
                    className="lf-display mt-4 text-5xl leading-[0.95] lf-text-shadow"
                  >
                    {content.title}
                  </motion.h2>
                  <motion.p
                    variants={activeItem}
                    className="mt-5 max-w-md text-base text-base-content/85"
                  >
                    {content.subtitle}
                  </motion.p>
                  <motion.a
                    variants={activeItem}
                    href={panel.href[locale]}
                    className="lf-btn lf-btn-primary mt-8"
                  >
                    {panel.cta === "apply" ? apply : discover}
                    <span aria-hidden="true">→</span>
                  </motion.a>
                </motion.div>
              ) : (
                <motion.div
                  key={`${panel.key}-inactive`}
                  variants={compactContent}
                  initial="hidden"
                  animate="visible"
                >
                  <p className="lf-mono text-[0.6rem] uppercase tracking-[0.32em] text-base-content/55">
                    0{index + 1}
                  </p>
                  <h3 className="lf-display mt-3 text-3xl leading-tight text-base-content/85">
                    {content.eyebrow}
                  </h3>
                </motion.div>
              )}
            </div>

            <a
              href={panel.href[locale]}
              className="absolute inset-0 z-20"
              aria-label={content.title}
            />
          </motion.div>
        );
      })}
    </section>
  );
}

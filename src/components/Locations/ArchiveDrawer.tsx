import { useEffect, useId, useRef, type CSSProperties, type ReactNode } from "react";
import { AnimatePresence, motion, useIsPresent, useReducedMotion } from "framer-motion";
import type { CatalogCopy } from "./catalogCopy";
import { activateFolderSelection } from "./folderSelection";

interface Folder {
  category: string;
  count: number;
}

interface Props {
  folders: Folder[];
  category: string | null;
  onChoose: (category: string | null) => void;
  copy: CatalogCopy;
  children: ReactNode;
}

const cardStock = [
  { color: "#d6b87e", tab: "3%" },
  { color: "#a1ac82", tab: "8%" },
  { color: "#c39377", tab: "26%" },
  { color: "#93a8a0", tab: "44%" },
  { color: "#b1a089", tab: "60%" },
];
const ease = [0.22, 1, 0.36, 1] as const;

function OpenFile({ children, reduced }: { children: ReactNode; reduced: boolean }) {
  const present = useIsPresent();
  return (
    <motion.div className="archive-open-file" inert={!present}
      initial="filed" animate="open" exit="filed"
      variants={{
        filed: { opacity: 0, transition: { duration: reduced ? 0 : .21, delay: reduced ? 0 : .08 } },
        open: { opacity: 1, transition: { duration: reduced ? 0 : .15 } },
      }}>
      <motion.div className="archive-papers" variants={{
        filed: { y: reduced ? 0 : -42, scaleX: reduced ? 1 : .975, opacity: 0, transition: { duration: reduced ? 0 : .25, ease } },
        open: { y: 0, scaleX: 1, opacity: 1, transition: { duration: reduced ? 0 : .49, delay: reduced ? 0 : .07, ease } },
      }}>{children}</motion.div>
      <motion.div aria-hidden="true" className="archive-turning-cover" variants={{
        filed: { rotateX: 0, opacity: 1, transition: { duration: reduced ? 0 : .23, ease } },
        open: { rotateX: -91, opacity: 0, transition: { duration: reduced ? 0 : .48, ease, opacity: { delay: reduced ? 0 : .25, duration: reduced ? 0 : .12 } } },
      }} />
    </motion.div>
  );
}

export default function ArchiveDrawer({ folders, category, onChoose, copy, children }: Props) {
  const id = useId();
  const drawer = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (drawer.current) activateFolderSelection(drawer.current);
  }, []);
  const reduced = !!useReducedMotion();
  const index = folders.findIndex(folder => folder.category === (category ?? ""));
  const front = index < 0 ? 0 : index;
  const order = [...folders.keys()].filter(i => i !== front).concat(front);
  return (
    <div ref={drawer} className="archive-drawer" style={{ "--file-color": cardStock[front % cardStock.length].color } as CSSProperties}>
      <div className="archive-index" role="group" aria-label={copy.filter}>
        {order.map((i, position) => {
          const { category: choice, count } = folders[i];
          const stock = cardStock[i % cardStock.length];
          const active = category === choice;
          return (
            <motion.div key={choice} className="archive-index-row" layout={reduced ? false : "position"}
              transition={{ layout: { duration: .46, ease } }}
              style={{ "--file-color": stock.color, "--tab-offset": stock.tab, zIndex: position + 1 } as CSSProperties}>
              <button type="button" className="archive-folder" id={`${id}-tab-${i}`}
                aria-expanded={active} aria-controls={`${id}-contents`}
                onClick={() => onChoose(active ? null : choice)}>
                <span className="archive-stock" aria-hidden="true" />
                <span className="archive-ear"><span className="archive-tab-label">{choice || copy.all}</span></span>
                <span className="archive-tally"><span>{count} {count === 1 ? copy.location : copy.locations}</span>
                  <span className="archive-fold-indicator" aria-hidden="true">{active ? "−" : "+"}</span>
                </span>
              </button>
            </motion.div>
          );
        })}
      </div>
      <div className="archive-pocket" id={`${id}-contents`} role="region" aria-labelledby={`${id}-tab-${front}`}>
        <AnimatePresence initial={false} mode="wait">
          {category !== null && <OpenFile key={category} reduced={reduced}>{children}</OpenFile>}
        </AnimatePresence>
      </div>
    </div>
  );
}

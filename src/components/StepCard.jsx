import { AnimatePresence, motion } from "framer-motion";

export default function StepCard({ step, isOpen, onToggle }) {
  return (
    <div className="glass-panel overflow-hidden rounded-[24px]">
      <button
        type="button"
        onClick={onToggle}
        className="flex w-full items-center justify-between gap-4 px-5 py-4 text-left"
      >
        <div className="flex items-center gap-4">
          <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-sky-100 font-sans text-sm font-semibold text-sky-700">
            {String(step.id).padStart(2, "0")}
          </div>
          <div>
            <div className="font-sans text-lg font-semibold text-slate-900">{step.title}</div>
            <div className="text-sm text-slate-500">Tap to expand</div>
          </div>
        </div>
        <div className="text-sm text-slate-500">{isOpen ? "Hide" : "View"}</div>
      </button>

      <AnimatePresence initial={false}>
        {isOpen ? (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: "auto", opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.28, ease: "easeOut" }}
          >
            <div className="border-t border-sky-100 px-5 pb-5 pt-4 text-sm leading-7 text-slate-600">
              {step.desc}
            </div>
          </motion.div>
        ) : null}
      </AnimatePresence>
    </div>
  );
}

import { motion } from "framer-motion";

export default function Flow({ items = [] }) {
  const flowItems = items.filter(Boolean);

  return (
    <div className="glass-panel rounded-[28px] p-6">
      <div className="space-y-4">
        <p className="section-title">Learning Flow</p>
        <div className="flex flex-wrap items-center gap-3">
          {flowItems.map((item, index) => (
            <motion.div
              key={`${item}-${index}`}
              initial={{ opacity: 0, x: -12 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.35, delay: index * 0.07 }}
              className="flex items-center gap-3"
            >
              <div className="rounded-2xl border border-sky-200/20 bg-sky-200/10 px-4 py-3 font-sans text-sm font-semibold text-white">
                {item}
              </div>
              {index < flowItems.length - 1 ? (
                <div className="text-xl text-sky-200/70">-&gt;</div>
              ) : null}
            </motion.div>
          ))}
        </div>
      </div>
    </div>
  );
}

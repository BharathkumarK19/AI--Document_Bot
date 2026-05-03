import { motion } from "framer-motion";

export default function TopicHeader({ topic, source, confidence, overview }) {
  return (
    <motion.section
      initial={{ opacity: 0, y: 18 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
      className="glass-panel rounded-[32px] p-7 sm:p-8"
    >
      <div className="grid gap-6 xl:grid-cols-[1.6fr_0.8fr]">
        <div className="space-y-4">
          <div className="section-title">Topic Header</div>
          <div>
            <h1 className="font-sans text-4xl font-bold text-slate-900 sm:text-5xl">{topic}</h1>
            <p className="mt-4 max-w-3xl text-base leading-8 text-slate-600">{overview}</p>
          </div>
        </div>

        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-1">
          <div className="rounded-[24px] border border-slate-100 bg-slate-50 p-5">
            <div className="text-xs uppercase tracking-[0.28em] text-slate-500">Source</div>
            <div className="mt-3 font-sans text-xl font-semibold text-slate-900">{source}</div>
          </div>
          <div className="rounded-[24px] border border-sky-200 bg-sky-50 p-5">
            <div className="text-xs uppercase tracking-[0.28em] text-sky-600">Confidence</div>
            <div className="mt-3 font-sans text-xl font-semibold text-slate-900">{confidence}%</div>
          </div>
        </div>
      </div>
    </motion.section>
  );
}

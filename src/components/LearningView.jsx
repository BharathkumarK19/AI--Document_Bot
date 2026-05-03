import { useMemo, useState } from "react";
import { motion } from "framer-motion";

import ConceptMap from "./ConceptMap";
import Flow from "./Flow";
import StepCard from "./StepCard";

function parseFlow(learningFlow) {
  return String(learningFlow || "")
    .split(/->|→/)
    .map((item) => item.trim())
    .filter(Boolean);
}

export default function LearningView({ analysis }) {
  const [openStep, setOpenStep] = useState(1);

  const flowItems = useMemo(() => parseFlow(analysis.learning_flow), [analysis.learning_flow]);

  return (
    <div className="space-y-8">
      <motion.section
        initial={{ opacity: 0, y: 22 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.45 }}
        className="grid gap-6 xl:grid-cols-[1.6fr_0.9fr]"
      >
        <div className="glass-panel rounded-[32px] p-7 sm:p-8">
          <div className="space-y-5">
            <div className="space-y-3">
              <p className="section-title">Learning Visualization</p>
              <h1 className="font-sans text-4xl font-bold text-white sm:text-5xl">
                {analysis.title}
              </h1>
              <p className="max-w-3xl text-base leading-7 text-slate-300">{analysis.overview}</p>
            </div>

            <div className="rounded-[28px] border border-sky-300/20 bg-sky-300/12 p-5 shadow-glow">
              <div className="section-title">Core Insight</div>
              <div className="mt-3 text-balance font-sans text-2xl font-semibold text-white">
                {analysis.core_insight}
              </div>
            </div>
          </div>
        </div>

        <div className="grid gap-6">
          <div className="glass-panel rounded-[28px] p-6">
            <p className="section-title">Meaning</p>
            <div className="mt-4 grid gap-4">
              <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
                <div className="text-xs uppercase tracking-[0.24em] text-slate-400">Input</div>
                <div className="mt-2 font-sans text-lg font-semibold text-white">
                  {analysis.input_type}
                </div>
              </div>
              <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
                <div className="text-xs uppercase tracking-[0.24em] text-slate-400">Output</div>
                <div className="mt-2 font-sans text-lg font-semibold text-white">
                  {analysis.output}
                </div>
              </div>
              <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
                <div className="text-xs uppercase tracking-[0.24em] text-slate-400">Outcome</div>
                <div className="mt-2 text-sm text-slate-300">{analysis.outcome_line}</div>
              </div>
            </div>
          </div>

          <div className="glass-panel rounded-[28px] p-6">
            <p className="section-title">Snapshot</p>
            <div className="mt-4 grid grid-cols-2 gap-4">
              <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
                <div className="text-xs uppercase tracking-[0.24em] text-slate-400">Difficulty</div>
                <div className="mt-2 font-sans text-lg font-semibold text-white">
                  {analysis.difficulty}
                </div>
              </div>
              <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
                <div className="text-xs uppercase tracking-[0.24em] text-slate-400">Usefulness</div>
                <div className="mt-2 font-sans text-lg font-semibold text-white">
                  {analysis.usefulness}
                </div>
              </div>
            </div>
          </div>
        </div>
      </motion.section>

      <Flow items={flowItems} />

      <section className="grid gap-6 xl:grid-cols-[1.2fr_0.8fr]">
        <div className="glass-panel rounded-[28px] p-6">
          <div className="space-y-5">
            <div>
              <p className="section-title">Step Cards</p>
              <h3 className="mt-2 font-sans text-2xl font-semibold text-white">Process breakdown</h3>
            </div>
            <div className="grid gap-4">
              {(analysis.step_by_step || []).map((step) => (
                <StepCard
                  key={step.step}
                  step={step}
                  isOpen={openStep === step.step}
                  onToggle={() => setOpenStep((current) => (current === step.step ? null : step.step))}
                />
              ))}
            </div>
          </div>
        </div>

        <div className="grid gap-6">
          <div className="glass-panel rounded-[28px] p-6">
            <p className="section-title">Analogy</p>
            <div className="mt-4 rounded-[24px] border border-gold/20 bg-gold/10 p-5 text-base leading-7 text-amber-50">
              {analysis.analogy}
            </div>
          </div>

          <div className="glass-panel rounded-[28px] p-6">
            <p className="section-title">Why Useful</p>
            <p className="mt-4 text-sm leading-7 text-slate-300">{analysis.why_useful}</p>
          </div>

          <div className="glass-panel rounded-[28px] p-6">
            <p className="section-title">Next Steps</p>
            <ul className="mt-4 space-y-3 text-sm text-slate-300">
              {(analysis.recommended_next_steps || []).map((step) => (
                <li key={step} className="rounded-2xl border border-white/8 bg-white/5 px-4 py-3">
                  {step}
                </li>
              ))}
            </ul>
          </div>
        </div>
      </section>

      <ConceptMap mapping={analysis.step_mapping || {}} concepts={analysis.key_concepts || []} />
    </div>
  );
}

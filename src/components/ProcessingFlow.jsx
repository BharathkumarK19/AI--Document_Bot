import { AnimatePresence, motion } from "framer-motion";
import { useEffect, useState } from "react";

const defaultSteps = [
  "Input Received",
  "Extracting Content",
  "Chunking",
  "Embeddings",
  "Understanding",
  "Structuring"
];

export default function ProcessingFlow({ isActive, currentStep }) {
  const [visualStep, setVisualStep] = useState(0);

  useEffect(() => {
    if (!isActive) {
      setVisualStep(0);
      return undefined;
    }

    if (typeof currentStep === "number") {
      setVisualStep(currentStep);
      return undefined;
    }

    const intervalId = window.setInterval(() => {
      setVisualStep((prev) => (prev + 1) % defaultSteps.length);
    }, 950);

    return () => window.clearInterval(intervalId);
  }, [currentStep, isActive]);

  return (
    <div className="glass-panel rounded-[28px] p-6 sm:p-8">
      <div className="space-y-6">
        <div className="space-y-2">
          <p className="section-title">Processing Pipeline</p>
          <h2 className="panel-heading">Building your learning workspace</h2>
          <p className="max-w-2xl text-sm text-slate-600">
            Content is being transformed into a structured study experience with a visible,
            step-by-step flow.
          </p>
        </div>

        <div className="grid gap-4 lg:grid-cols-6">
          {defaultSteps.map((step, index) => {
            const isCompleted = visualStep > index;
            const isCurrent = visualStep === index;

            return (
              <motion.div
                key={step}
                initial={{ opacity: 0, y: 16 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.08, duration: 0.35 }}
                className={`relative overflow-hidden rounded-3xl border p-4 ${
                  isCurrent
                    ? "border-sky-300 bg-sky-50 text-slate-900"
                    : isCompleted
                      ? "border-sky-200 bg-white text-slate-900"
                      : "border-slate-200 bg-slate-50 text-slate-500"
                }`}
              >
                <AnimatePresence>
                  {isCurrent ? (
                    <motion.div
                      layoutId="active-step"
                      className="absolute inset-0 bg-gradient-to-br from-sky-100 via-transparent to-white"
                    />
                  ) : null}
                </AnimatePresence>
                <div className="relative space-y-4">
                  <div
                    className={`h-2 w-16 rounded-full ${
                      isCurrent ? "bg-sky-500" : isCompleted ? "bg-sky-300" : "bg-slate-200"
                    }`}
                  />
                  <div className="text-xs uppercase tracking-[0.28em] text-slate-500">
                    {String(index + 1).padStart(2, "0")}
                  </div>
                  <div className="font-sans text-base font-semibold">{step}</div>
                </div>
              </motion.div>
            );
          })}
        </div>

        <div className="overflow-hidden rounded-full bg-sky-100">
          <motion.div
            className="h-3 rounded-full bg-gradient-to-r from-sky-300 via-sky-400 to-sky-500"
            animate={{
              width: `${((visualStep + 1) / defaultSteps.length) * 100}%`
            }}
            transition={{ ease: "easeInOut", duration: 0.45 }}
          />
        </div>
      </div>
    </div>
  );
}

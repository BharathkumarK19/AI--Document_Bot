import { useState } from "react";

import FlowDiagram from "./FlowDiagram";
import StepCard from "./StepCard";
import Suggestions from "./Suggestions";
import TopicHeader from "./TopicHeader";
import UsefulnessPanel from "./UsefulnessPanel";

export default function WorkspaceOverview({
  workspace,
  onSuggestionSelect,
  includeSuggestions = true
}) {
  const [openStep, setOpenStep] = useState(workspace.steps?.[0]?.id || null);
  const steps = workspace.steps || [];

  return (
    <div className="space-y-6">
      <TopicHeader
        topic={workspace.topic}
        source={workspace.source}
        confidence={workspace.confidence}
        overview={workspace.overview}
      />

      <section className="grid gap-6 xl:grid-cols-[1.4fr_0.9fr]">
        <div className="glass-panel rounded-[28px] p-6">
          <div className="space-y-5">
            <div>
              <p className="section-title">Core Insight</p>
              <h2 className="mt-2 font-sans text-3xl font-semibold text-slate-900">{workspace.coreInsight}</h2>
            </div>
            <div className="rounded-[24px] border border-sky-100 bg-sky-50 p-5 text-base leading-7 text-slate-700">
              {workspace.analogy}
            </div>
            <div className="rounded-[24px] border border-slate-100 bg-slate-50 p-5 text-sm leading-7 text-slate-600">
              {workspace.insight}
            </div>
          </div>
        </div>

        <UsefulnessPanel usefulness={workspace.usefulness} />
      </section>

      <FlowDiagram steps={steps} />

      <section className="grid gap-6 xl:grid-cols-[1.15fr_0.85fr]">
        <div className="glass-panel rounded-[28px] p-6">
          <div className="space-y-5">
            <div>
              <p className="section-title">Step Cards</p>
              <h3 className="mt-2 font-sans text-2xl font-semibold text-slate-900">Process breakdown</h3>
            </div>
            <div className="grid gap-4">
              {steps.map((step) => (
                <StepCard
                  key={step.id}
                  step={step}
                  isOpen={openStep === step.id}
                  onToggle={() => setOpenStep((current) => (current === step.id ? null : step.id))}
                />
              ))}
            </div>
          </div>
        </div>

        {includeSuggestions ? (
          <Suggestions questions={workspace.suggestions} onSelect={onSuggestionSelect} />
        ) : (
          <div className="glass-panel rounded-[28px] p-6">
            <div className="space-y-4">
              <p className="section-title">Workspace</p>
              <h3 className="font-sans text-2xl font-semibold text-slate-900">Ready for grounded chat</h3>
              <p className="text-sm leading-7 text-slate-600">
                This workspace already has searchable context behind it, so follow-up questions stay tied to the source material.
              </p>
            </div>
          </div>
        )}
      </section>
    </div>
  );
}

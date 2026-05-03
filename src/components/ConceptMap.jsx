export default function ConceptMap({ mapping = {}, concepts = [] }) {
  const conceptLookup = concepts.reduce((acc, concept) => {
    acc[concept.name] = concept;
    return acc;
  }, {});

  return (
    <div className="glass-panel rounded-[28px] p-6">
      <div className="space-y-5">
        <div>
          <p className="section-title">Concept Grouping</p>
          <h3 className="mt-2 font-sans text-xl font-semibold text-white">Concepts by step</h3>
        </div>

        <div className="grid gap-4 lg:grid-cols-2">
          {Object.entries(mapping).map(([stepTitle, names]) => (
            <div key={stepTitle} className="rounded-[24px] border border-white/10 bg-white/5 p-5">
              <div className="mb-4 flex items-center justify-between">
                <div className="font-sans text-lg font-semibold text-white">{stepTitle}</div>
                <div className="rounded-full border border-sky-300/20 bg-sky-300/10 px-3 py-1 text-xs uppercase tracking-[0.24em] text-sky-100">
                  Step
                </div>
              </div>

              <div className="space-y-3">
                {(Array.isArray(names) ? names : []).map((name) => {
                  const concept = conceptLookup[name];

                  return (
                    <div key={name} className="rounded-2xl border border-white/8 bg-slate-950/30 p-4">
                      <div className="font-sans text-base font-semibold text-white">{name}</div>
                      {concept ? (
                        <div className="mt-2 space-y-2 text-sm text-slate-400">
                          <p>{concept.meaning}</p>
                          <p className="text-slate-300">{concept.importance}</p>
                        </div>
                      ) : (
                        <p className="mt-2 text-sm text-slate-400">Linked concept for this step.</p>
                      )}
                    </div>
                  );
                })}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

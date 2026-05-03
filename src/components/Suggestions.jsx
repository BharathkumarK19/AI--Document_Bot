export default function Suggestions({ questions = [], onSelect, title = "Suggested Questions" }) {
  return (
    <div className="glass-panel rounded-[28px] p-6">
      <div className="space-y-4">
        <div>
          <p className="section-title">Prompts</p>
          <h3 className="mt-2 font-sans text-2xl font-semibold text-slate-900">{title}</h3>
        </div>

        <div className="flex flex-wrap gap-3">
          {questions.map((question) => (
            <button
              key={question}
              type="button"
              onClick={() => onSelect?.(question)}
              className="rounded-full border border-sky-200 bg-sky-50 px-4 py-2 text-sm font-medium text-sky-700 transition hover:border-sky-300 hover:bg-sky-100"
            >
              {question}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}

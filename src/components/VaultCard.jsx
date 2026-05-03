export default function VaultCard({ item, onOpen }) {
  return (
    <button
      type="button"
      onClick={onOpen}
      className="glass-panel group rounded-[28px] p-6 text-left transition hover:-translate-y-1 hover:border-sky-300 hover:bg-sky-50"
    >
      <div className="space-y-4">
        <div className="flex items-start justify-between gap-4">
          <div className="font-sans text-xl font-semibold text-slate-900">{item.topic}</div>
          <div className="rounded-full border border-sky-100 bg-sky-50 px-3 py-1 text-xs uppercase tracking-[0.24em] text-sky-700">
            {item.source}
          </div>
        </div>
        <p className="text-sm leading-7 text-slate-600">{item.core_insight}</p>
        <div className="flex items-center justify-between text-sm text-slate-500">
          <span>{item.usefulness?.score || 0}% useful</span>
          <span className="font-sans font-semibold text-sky-600 transition group-hover:text-sky-700">
            Open workspace
          </span>
        </div>
      </div>
    </button>
  );
}

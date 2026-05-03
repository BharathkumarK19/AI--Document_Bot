export default function UsefulnessPanel({ usefulness }) {
  const reasoning = usefulness?.reasoning || [];

  return (
    <div className="glass-panel rounded-[28px] p-6">
      <div className="space-y-4">
        <div>
          <p className="section-title">Usefulness</p>
          <h3 className="mt-2 font-sans text-2xl font-semibold text-slate-900">
            {usefulness?.score || 0}% useful for learning
          </h3>
        </div>

        <div className="overflow-hidden rounded-full bg-sky-100">
          <div
            className="h-3 rounded-full bg-gradient-to-r from-sky-300 via-sky-400 to-sky-500"
            style={{ width: `${usefulness?.score || 0}%` }}
          />
        </div>

        <div className="space-y-3">
          {reasoning.map((item) => (
            <div
              key={item}
              className="rounded-2xl border border-sky-100 bg-sky-50 px-4 py-3 text-sm text-slate-700"
            >
              {item}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

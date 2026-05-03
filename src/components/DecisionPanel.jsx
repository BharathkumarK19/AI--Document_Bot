import { motion } from "framer-motion";

export default function DecisionPanel({
  onAccept,
  onReject,
  isSaving,
  saveError
}) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 18 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.35 }}
      className="glass-panel rounded-[28px] p-6"
    >
      <div className="space-y-5">
        <div>
          <p className="section-title">Decision Panel</p>
          <h3 className="mt-2 font-sans text-2xl font-semibold text-slate-900">
            Save this preview as an interactive vault?
          </h3>
        </div>

        <div className="flex flex-col gap-3 sm:flex-row">
          <button
            type="button"
            onClick={onAccept}
            disabled={isSaving}
            className="flex-1 rounded-2xl bg-sky-500 px-5 py-4 font-sans text-base font-semibold text-white transition hover:bg-sky-600 disabled:cursor-not-allowed disabled:bg-sky-300"
          >
            {isSaving ? "Saving to vault..." : "Accept"}
          </button>
          <button
            type="button"
            onClick={onReject}
            className="flex-1 rounded-2xl border border-slate-200 bg-white px-5 py-4 font-sans text-base font-semibold text-slate-700 transition hover:bg-slate-50"
          >
            Reject
          </button>
        </div>

        <div className="rounded-2xl border border-sky-100 bg-sky-50 px-4 py-3 text-sm text-slate-600">
          Preview chat is already active. Accept saves embeddings plus metadata and gives this workspace a reusable ID for the vault.
        </div>

        {saveError ? (
          <div className="rounded-2xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">
            {saveError}
          </div>
        ) : null}
      </div>
    </motion.div>
  );
}

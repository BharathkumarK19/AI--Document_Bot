import { useState } from "react";
import { AnimatePresence, motion } from "framer-motion";

export default function ChatPanel({
  chatHistory,
  onAsk,
  suggestions = [],
  disabled = false,
  isLoading = false,
  errorMessage = "",
  onRetry,
  canRetry = false,
  statusLabel = "Ask questions immediately while your workspace is still in preview."
}) {
  const [question, setQuestion] = useState("");

  const submitQuestion = async (nextQuestion) => {
    const value = (nextQuestion ?? question).trim();
    if (!value || disabled || isLoading) {
      return;
    }

    try {
      await onAsk(value);
      setQuestion("");
    } catch {
      setQuestion(value);
    }
  };

  return (
    <div className="glass-panel flex h-full min-h-[620px] flex-col rounded-[32px] p-6">
      <div className="space-y-2">
        <p className="section-title">Vault Chat</p>
        <h3 className="font-sans text-2xl font-semibold text-slate-900">Ask the knowledge vault</h3>
        <p className="text-sm leading-7 text-slate-600">{statusLabel}</p>
      </div>

      <div className="mt-5 flex flex-wrap gap-2">
        {suggestions.map((item) => (
          <button
            key={item}
            type="button"
            onClick={() => {
              setQuestion(item);
              submitQuestion(item);
            }}
            disabled={disabled || isLoading}
            className="rounded-full border border-sky-200 bg-sky-50 px-3 py-2 text-xs font-medium text-sky-700 transition hover:border-sky-300 hover:bg-sky-100 disabled:opacity-50"
          >
            {item}
          </button>
        ))}
      </div>

      <div className="mt-5 flex-1 space-y-4 overflow-y-auto rounded-[24px] border border-sky-100 bg-white p-4 shadow-[inset_0_1px_0_rgba(255,255,255,0.8)]">
        {chatHistory.length ? (
          chatHistory.map((message) => (
            <div
              key={message.id}
              className={`rounded-[22px] px-4 py-3 shadow-sm ${
                message.role === "user"
                  ? "ml-8 border border-sky-200 bg-sky-50 text-slate-900"
                  : "mr-8 border border-slate-200 bg-slate-50 text-slate-800"
              }`}
            >
              <div className="text-xs uppercase tracking-[0.24em] text-slate-500">
                {message.role === "user" ? "You" : "Vault"}
              </div>
              <div className="mt-2 text-sm leading-7">{message.content}</div>
              {message.sources?.length ? (
                <div className="mt-3 space-y-2">
                  {message.sources.map((source, index) => (
                    <div key={`${message.id}-${index}`} className="rounded-2xl bg-white px-3 py-2 text-xs text-slate-500 shadow-sm">
                      {source.snippet}
                    </div>
                  ))}
                </div>
              ) : null}
            </div>
          ))
        ) : (
          <div className="flex h-full items-center justify-center rounded-[22px] border border-dashed border-sky-200 bg-sky-50/60 px-6 text-center text-sm text-slate-500">
            Ask for a simple explanation, a real-world example, or a step-by-step breakdown.
          </div>
        )}

        <AnimatePresence>
          {isLoading ? (
            <motion.div
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: 8 }}
              className="mr-8 rounded-[22px] border border-sky-100 bg-sky-50 px-4 py-3 text-sm text-slate-700"
            >
              <div className="flex items-center gap-2">
                <span className="h-2 w-2 animate-pulse rounded-full bg-sky-400" />
                <span className="h-2 w-2 animate-pulse rounded-full bg-sky-500 [animation-delay:120ms]" />
                <span className="h-2 w-2 animate-pulse rounded-full bg-sky-600 [animation-delay:240ms]" />
                <span className="ml-2">Grounding answer in your workspace context...</span>
              </div>
            </motion.div>
          ) : null}
        </AnimatePresence>
      </div>

      {errorMessage ? (
        <div className="mt-4 rounded-2xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">
          <div>{errorMessage}</div>
          {canRetry ? (
            <button
              type="button"
              onClick={onRetry}
              className="mt-3 rounded-xl border border-rose-300 bg-white px-3 py-2 font-medium text-rose-700 transition hover:bg-rose-100"
            >
              Retry last question
            </button>
          ) : null}
        </div>
      ) : null}

      <form
        className="mt-5 flex gap-3"
        onSubmit={(event) => {
          event.preventDefault();
          submitQuestion();
        }}
      >
        <input
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          placeholder={disabled ? "Chat is temporarily unavailable" : "Ask a question about this topic"}
          disabled={disabled || isLoading}
          className="flex-1 rounded-2xl border border-sky-200 bg-white px-4 py-4 text-slate-900 outline-none transition placeholder:text-slate-400 focus:border-sky-400 focus:ring-2 focus:ring-sky-200 disabled:cursor-not-allowed disabled:bg-slate-50 disabled:opacity-60"
        />
        <button
          type="submit"
          disabled={disabled || isLoading}
          className="rounded-2xl bg-sky-500 px-5 py-4 font-sans font-semibold text-white transition hover:bg-sky-600 disabled:cursor-not-allowed disabled:bg-sky-300"
        >
          Ask
        </button>
      </form>
    </div>
  );
}

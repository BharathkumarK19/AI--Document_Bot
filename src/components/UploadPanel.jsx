import { motion } from "framer-motion";
import { useMemo, useState } from "react";

const modeOptions = [
  { id: "file", label: "File Upload", hint: "PDF, DOCX, or TXT" },
  { id: "url", label: "URL Source", hint: "Web page or YouTube" },
  { id: "text", label: "Direct Text", hint: "Paste notes or a prompt" }
];

const sourceOptions = {
  file: [
    { id: "pdf", label: "PDF" },
    { id: "docx", label: "DOCX" },
    { id: "txt", label: "TXT" }
  ],
  url: [
    { id: "web", label: "Web" },
    { id: "youtube", label: "YouTube" }
  ],
  text: [
    { id: "text", label: "Text Query" }
  ]
};

export default function UploadPanel({ onSubmit, isLoading, extractedTopic }) {
  const [mode, setMode] = useState("file");
  const [sourceType, setSourceType] = useState("pdf");
  const [file, setFile] = useState(null);
  const [url, setUrl] = useState("");
  const [text, setText] = useState("");
  const [error, setError] = useState("");

  const availableSources = useMemo(() => sourceOptions[mode], [mode]);

  const handleModeChange = (nextMode) => {
    setMode(nextMode);
    setSourceType(sourceOptions[nextMode][0].id);
    setError("");
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError("");

    if (mode === "file" && !file) {
      setError("Select a file before continuing.");
      return;
    }

    if (mode === "url" && !url.trim()) {
      setError("Paste a valid URL before continuing.");
      return;
    }

    if (mode === "text" && !text.trim()) {
      setError("Paste some text before continuing.");
      return;
    }

    await onSubmit({
      sourceType,
      file,
      url: url.trim(),
      text: text.trim()
    });
  };

  return (
    <motion.form
      initial={{ opacity: 0, y: 24 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.45, ease: "easeOut" }}
      onSubmit={handleSubmit}
      className="glass-panel relative overflow-hidden rounded-[28px] p-6 sm:p-8"
    >
      <div className="absolute inset-x-0 top-0 h-px bg-gradient-to-r from-transparent via-sky-400 to-transparent" />
      <div className="space-y-8">
        <div className="space-y-3">
          <p className="section-title">Input Workspace</p>
          <div className="flex flex-col gap-3 sm:flex-row">
            {modeOptions.map((option) => (
              <button
                key={option.id}
                type="button"
                onClick={() => handleModeChange(option.id)}
                className={`rounded-2xl border px-4 py-3 text-left transition ${
                  mode === option.id
                    ? "border-sky-300 bg-sky-50 text-slate-900"
                    : "border-slate-200 bg-white text-slate-600 hover:border-sky-200 hover:bg-sky-50"
                }`}
              >
                <div className="font-sans text-base font-semibold">{option.label}</div>
                <div className="mt-1 text-sm text-slate-500">{option.hint}</div>
              </button>
            ))}
          </div>
        </div>

        <div className="space-y-3">
          <label className="text-sm font-medium text-slate-700">Source Type</label>
          <div className="grid gap-3 sm:grid-cols-3">
            {availableSources.map((option) => (
              <button
                key={option.id}
                type="button"
                onClick={() => setSourceType(option.id)}
                className={`rounded-2xl border px-4 py-3 text-left transition ${
                  sourceType === option.id
                    ? "border-sky-300 bg-sky-50 text-slate-900"
                    : "border-slate-200 bg-white text-slate-600 hover:border-sky-200"
                }`}
              >
                {option.label}
              </button>
            ))}
          </div>
        </div>

        {mode === "file" ? (
          <div className="space-y-3">
            <label className="text-sm font-medium text-slate-700">Upload File</label>
            <label className="flex min-h-40 cursor-pointer flex-col items-center justify-center rounded-[24px] border border-dashed border-sky-200 bg-sky-50/60 p-6 text-center transition hover:border-sky-300 hover:bg-sky-50">
              <span className="font-sans text-lg font-semibold text-slate-900">
                {file ? file.name : "Drop a file or click to browse"}
              </span>
              <span className="mt-2 text-sm text-slate-500">
                Ingest source material and build a queryable learning workspace
              </span>
              <input
                type="file"
                accept=".pdf,.doc,.docx,.txt"
                className="hidden"
                onChange={(event) => setFile(event.target.files?.[0] || null)}
              />
            </label>
          </div>
        ) : null}

        {mode === "url" ? (
          <div className="space-y-3">
            <label htmlFor="workspace-url" className="text-sm font-medium text-slate-700">
              Source URL
            </label>
            <input
              id="workspace-url"
              type="url"
              value={url}
              onChange={(event) => setUrl(event.target.value)}
              placeholder="https://example.com/article or https://youtube.com/watch?v=..."
              className="w-full rounded-2xl border border-sky-200 bg-white px-4 py-4 text-slate-900 outline-none transition placeholder:text-slate-400 focus:border-sky-400 focus:ring-2 focus:ring-sky-200"
            />
          </div>
        ) : null}

        {mode === "text" ? (
          <div className="space-y-3">
            <label htmlFor="workspace-text" className="text-sm font-medium text-slate-700">
              Learning Prompt
            </label>
            <textarea
              id="workspace-text"
              value={text}
              onChange={(event) => setText(event.target.value)}
              placeholder="Paste a concept, transcript, notes, or a question you want turned into a learning vault."
              className="min-h-40 w-full rounded-2xl border border-sky-200 bg-white px-4 py-4 text-slate-900 outline-none transition placeholder:text-slate-400 focus:border-sky-400 focus:ring-2 focus:ring-sky-200"
            />
          </div>
        ) : null}

        {extractedTopic ? (
          <div className="rounded-[24px] border border-sky-200 bg-sky-50 p-4">
            <div className="text-xs uppercase tracking-[0.28em] text-sky-600">Detected Topic</div>
            <div className="mt-2 font-sans text-xl font-semibold text-slate-900">{extractedTopic.topic}</div>
            <div className="mt-2 text-sm text-slate-600">
              Source: {extractedTopic.source} · Confidence: {extractedTopic.confidence}%
            </div>
          </div>
        ) : null}

        {error ? (
          <div className="rounded-2xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">
            {error}
          </div>
        ) : null}

        <button
          type="submit"
          disabled={isLoading}
          className="inline-flex w-full items-center justify-center rounded-2xl bg-sky-500 px-5 py-4 font-sans text-base font-semibold text-white transition hover:bg-sky-600 disabled:cursor-not-allowed disabled:bg-sky-300"
        >
          {isLoading ? "Building your knowledge vault..." : "Generate Learning Workspace"}
        </button>
      </div>
    </motion.form>
  );
}

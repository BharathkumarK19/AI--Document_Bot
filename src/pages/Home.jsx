import { motion } from "framer-motion";
import { useState } from "react";
import { useNavigate } from "react-router-dom";

import ProcessingFlow from "../components/ProcessingFlow";
import UploadPanel from "../components/UploadPanel";
import { processContent } from "../services/api";
import { useWorkspace } from "../state/WorkspaceContext";

export default function Home() {
  const navigate = useNavigate();
  const { setPreview } = useWorkspace();
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [showPipeline, setShowPipeline] = useState(false);
  const [error, setError] = useState("");
  const [previewTopic, setPreviewTopic] = useState(null);

  const handleSubmit = async (payload) => {
    setIsSubmitting(true);
    setShowPipeline(true);
    setError("");

    try {
      const result = await processContent(payload);
      setPreview(result);
      setPreviewTopic({
        topic: result.topic,
        source: result.source,
        confidence: result.confidence
      });
      navigate("/viewer");
    } catch (requestError) {
      const message = requestError.response?.data?.detail
        || requestError.response?.data?.message
        || (requestError.code === "ERR_NETWORK"
          ? "Could not reach the backend. Make sure FastAPI is running on port 8001 and restart Vite."
          : requestError.message)
        || "Something went wrong while building the workspace.";
      setError(message);
      setShowPipeline(false);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="space-y-8">
      <motion.section
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.45 }}
        className="grid gap-8 xl:grid-cols-[1.05fr_0.95fr]"
      >
        <div className="space-y-6">
          <div className="glass-panel rounded-[32px] p-7 sm:p-8">
            <div className="space-y-5">
              <p className="section-title">AI Learning Workspace</p>
              <h1 className="max-w-3xl font-sans text-5xl font-bold leading-tight text-slate-900 sm:text-6xl">
                Turn raw content into a live, chat-ready knowledge vault.
              </h1>
              <p className="max-w-2xl text-base leading-8 text-slate-600">
                Upload a PDF, paste a YouTube URL, or drop in text. VectorVault extracts the
                topic, builds a dynamic diagram, scores usefulness, and lets you ask questions
                before or after you accept the workspace.
              </p>
              <div className="grid gap-4 sm:grid-cols-3">
                {[
                  ["Instant", "Preview chat is available the moment the output is generated."],
                  ["Grounded", "Answers stay tied to draft or saved workspace context."],
                  ["Visual", "Sky-blue diagrams and guided steps make topics easier to explore."]
                ].map(([title, copy]) => (
                  <div key={title} className="rounded-[24px] border border-sky-100 bg-sky-50 p-4">
                    <div className="font-sans text-lg font-semibold text-slate-900">{title}</div>
                    <div className="mt-2 text-sm text-slate-600">{copy}</div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {error ? (
            <div className="rounded-[24px] border border-rose-200 bg-rose-50 px-5 py-4 text-sm text-rose-700">
              {error}
            </div>
          ) : null}
        </div>

        <UploadPanel onSubmit={handleSubmit} isLoading={isSubmitting} extractedTopic={previewTopic} />
      </motion.section>

      {showPipeline ? <ProcessingFlow isActive={showPipeline} /> : null}
    </div>
  );
}

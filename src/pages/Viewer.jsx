import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import ChatPanel from "../components/ChatPanel";
import DecisionPanel from "../components/DecisionPanel";
import WorkspaceOverview from "../components/WorkspaceOverview";
import { acceptWorkspace, askVault } from "../services/api";
import { useWorkspace } from "../state/WorkspaceContext";

function makeChatMessage(role, content, sources = []) {
  return {
    id: `${role}-${Date.now()}-${Math.random().toString(16).slice(2)}`,
    role,
    content,
    sources
  };
}

export default function Viewer() {
  const navigate = useNavigate();
  const { state, appendMessage, setWorkspace, clearWorkspace } = useWorkspace();
  const [saveError, setSaveError] = useState("");
  const [chatError, setChatError] = useState("");
  const [lastFailedQuestion, setLastFailedQuestion] = useState("");
  const [isSaving, setIsSaving] = useState(false);
  const [isAsking, setIsAsking] = useState(false);

  useEffect(() => {
    if (!state.topic || !state.draftId) {
      navigate("/");
    }
  }, [state.topic, state.draftId, navigate]);

  if (!state.topic || !state.draftId) {
    return null;
  }

  const runQuestion = async (question, shouldAppendUser = true) => {
    setIsAsking(true);
    setChatError("");
    setLastFailedQuestion("");

    if (shouldAppendUser) {
      appendMessage(makeChatMessage("user", question));
    }

    try {
      const response = await askVault({
        draftId: state.draftId,
        workspaceId: state.workspaceId || null,
        question
      });

      appendMessage(makeChatMessage("assistant", response.answer, response.sources || []));
    } catch (error) {
      const message =
        error.response?.data?.detail ||
        error.message ||
        "The vault could not answer right now. Please retry.";
      setChatError(message);
      setLastFailedQuestion(question);
      throw error;
    } finally {
      setIsAsking(false);
    }
  };

  const handleAccept = async () => {
    setIsSaving(true);
    setSaveError("");

    try {
      const workspace = await acceptWorkspace(state.draftId);
      setWorkspace(workspace);
      navigate(`/workspace/${workspace.workspace_id}`);
    } catch (error) {
      setSaveError(
        error.response?.data?.detail ||
          error.message ||
          "Could not save this workspace right now."
      );
    } finally {
      setIsSaving(false);
    }
  };

  const handleReject = () => {
    clearWorkspace();
    navigate("/");
  };

  return (
    <div className="space-y-6">
      <div className="grid gap-6 xl:grid-cols-[1.2fr_0.95fr]">
        <WorkspaceOverview workspace={state} includeSuggestions={false} />
        <ChatPanel
          chatHistory={state.chatHistory}
          suggestions={state.suggestions}
          onAsk={runQuestion}
          isLoading={isAsking}
          errorMessage={chatError}
          onRetry={() => runQuestion(lastFailedQuestion, false)}
          canRetry={Boolean(lastFailedQuestion) && !isAsking}
          statusLabel="Preview chat is already live. Explore the topic now, then accept when you want to save it."
        />
      </div>

      <DecisionPanel
        onAccept={handleAccept}
        onReject={handleReject}
        isSaving={isSaving}
        saveError={saveError}
      />
    </div>
  );
}

import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";

import ChatPanel from "../components/ChatPanel";
import WorkspaceOverview from "../components/WorkspaceOverview";
import { askVault, fetchWorkspace } from "../services/api";
import { useWorkspace } from "../state/WorkspaceContext";

function makeChatMessage(role, content, sources = []) {
  return {
    id: `${role}-${Date.now()}-${Math.random().toString(16).slice(2)}`,
    role,
    content,
    sources
  };
}

export default function WorkspacePage() {
  const navigate = useNavigate();
  const { workspaceId } = useParams();
  const { state, hydrateWorkspace, appendMessage, replaceChat } = useWorkspace();
  const [chatError, setChatError] = useState("");
  const [lastFailedQuestion, setLastFailedQuestion] = useState("");
  const [isAsking, setIsAsking] = useState(false);

  useEffect(() => {
    let isMounted = true;

    if (!workspaceId) {
      navigate("/vault");
      return undefined;
    }

    if (state.workspaceId === workspaceId && state.topic) {
      return undefined;
    }

    fetchWorkspace(workspaceId)
      .then((workspace) => {
        if (isMounted) {
          hydrateWorkspace(workspace);
          replaceChat([]);
        }
      })
      .catch(() => {
        if (isMounted) {
          navigate("/vault");
        }
      });

    return () => {
      isMounted = false;
    };
  }, [workspaceId, state.workspaceId, state.topic, hydrateWorkspace, navigate, replaceChat]);

  const runQuestion = async (question, shouldAppendUser = true) => {
    setIsAsking(true);
    setChatError("");
    setLastFailedQuestion("");

    if (shouldAppendUser) {
      appendMessage(makeChatMessage("user", question));
    }

    try {
      const response = await askVault({ workspaceId, question });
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

  if (!state.topic || !workspaceId) {
    return null;
  }

  return (
    <div className="grid gap-6 xl:grid-cols-[1.25fr_0.9fr]">
      <WorkspaceOverview
        workspace={state}
        includeSuggestions={false}
        onSuggestionSelect={runQuestion}
      />

      <ChatPanel
        chatHistory={state.chatHistory}
        suggestions={state.suggestions}
        onAsk={runQuestion}
        isLoading={isAsking}
        errorMessage={chatError}
        onRetry={() => runQuestion(lastFailedQuestion, false)}
        canRetry={Boolean(lastFailedQuestion) && !isAsking}
        statusLabel="This saved workspace can answer grounded questions anytime."
      />
    </div>
  );
}

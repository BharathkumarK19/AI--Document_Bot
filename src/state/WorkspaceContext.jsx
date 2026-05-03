import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState
} from "react";

const STORAGE_KEY = "vectorvault-current-workspace";

const defaultState = {
  topic: "",
  source: "",
  confidence: 0,
  overview: "",
  insight: "",
  analogy: "",
  coreInsight: "",
  steps: [],
  chatHistory: [],
  usefulness: { score: 0, reasoning: [] },
  suggestions: [],
  workspaceId: "",
  draftId: "",
  sourceValue: ""
};

const WorkspaceContext = createContext(null);

function normalizeWorkspace(data = {}) {
  return {
    topic: data.topic || "",
    source: data.source || "",
    confidence: data.confidence || 0,
    overview: data.overview || "",
    insight: data.insight || "",
    analogy: data.analogy || "",
    coreInsight: data.core_insight || data.coreInsight || "",
    steps: Array.isArray(data.steps) ? data.steps : [],
    chatHistory: Array.isArray(data.chatHistory) ? data.chatHistory : [],
    usefulness: data.usefulness || { score: 0, reasoning: [] },
    suggestions: Array.isArray(data.suggestions) ? data.suggestions : [],
    workspaceId: data.workspace_id || data.workspaceId || "",
    draftId: data.draft_id || data.draftId || "",
    sourceValue: data.source_value || data.sourceValue || ""
  };
}

function readStoredState() {
  const raw = window.localStorage.getItem(STORAGE_KEY);
  if (!raw) {
    return defaultState;
  }

  try {
    return {
      ...defaultState,
      ...JSON.parse(raw)
    };
  } catch {
    return defaultState;
  }
}

export function WorkspaceProvider({ children }) {
  const [state, setState] = useState(readStoredState);

  useEffect(() => {
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
  }, [state]);

  const setPreview = useCallback((data) => {
    setState((current) => ({
      ...current,
      ...normalizeWorkspace(data),
      chatHistory: []
    }));
  }, []);

  const setWorkspace = useCallback((data) => {
    const normalized = normalizeWorkspace(data);

    setState((current) => ({
      ...current,
      ...normalized,
      chatHistory:
        current.workspaceId === normalized.workspaceId || current.draftId === normalized.draftId
          ? current.chatHistory
          : []
    }));
  }, []);

  const appendMessage = useCallback((message) => {
    setState((current) => ({
      ...current,
      chatHistory: [...current.chatHistory, message]
    }));
  }, []);

  const replaceChat = useCallback((history) => {
    setState((current) => ({
      ...current,
      chatHistory: history
    }));
  }, []);

  const hydrateWorkspace = useCallback((data) => {
    setState((current) => ({
      ...current,
      ...normalizeWorkspace(data)
    }));
  }, []);

  const clearWorkspace = useCallback(() => {
    setState(defaultState);
  }, []);

  const value = useMemo(
    () => ({
      state,
      setPreview,
      setWorkspace,
      appendMessage,
      replaceChat,
      hydrateWorkspace,
      clearWorkspace
    }),
    [state, setPreview, setWorkspace, appendMessage, replaceChat, hydrateWorkspace, clearWorkspace]
  );

  return <WorkspaceContext.Provider value={value}>{children}</WorkspaceContext.Provider>;
}

export function useWorkspace() {
  const context = useContext(WorkspaceContext);
  if (!context) {
    throw new Error("useWorkspace must be used inside WorkspaceProvider.");
  }
  return context;
}

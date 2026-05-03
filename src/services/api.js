import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "/api",
  timeout: 120000
});

function buildFormData(payload) {
  const formData = new FormData();
  formData.append("source_type", payload.sourceType);

  if (payload.file) {
    formData.append("file", payload.file);
  }

  if (payload.url) {
    formData.append("url", payload.url);
  }

  if (payload.text) {
    formData.append("text", payload.text);
  }

  return formData;
}

export async function extractTopic(payload) {
  const { data } = await api.post("/extract-topic", buildFormData(payload), {
    headers: { "Content-Type": "multipart/form-data" }
  });
  return data;
}

export async function processContent(payload) {
  const { data } = await api.post("/process-content", buildFormData(payload), {
    headers: { "Content-Type": "multipart/form-data" }
  });
  return data;
}

export async function acceptWorkspace(draftId) {
  const { data } = await api.post("/accept-workspace", { draft_id: draftId });
  return data;
}

export async function askVault({ workspaceId = null, draftId = null, question }) {
  const { data } = await api.post("/ask-vault", {
    workspace_id: workspaceId,
    draft_id: draftId,
    question
  });
  return data;
}

export async function fetchWorkspace(workspaceId) {
  const { data } = await api.get(`/workspace/${workspaceId}`);
  return data;
}

export async function fetchWorkspaces() {
  const { data } = await api.get("/workspaces");
  return data.items || [];
}

export async function evaluateUsefulness(payload) {
  const { data } = await api.post("/evaluate-usefulness", payload);
  return data;
}

export async function suggestQuestions(payload) {
  const { data } = await api.post("/suggest-questions", payload);
  return data;
}

export default api;

const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";

async function request(path, init) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!res.ok) {
    throw new Error(`API error ${res.status}: ${await res.text()}`);
  }
  return res.json();
}

export const api = {
  scenarios: () => request("/scenarios"),
  listConversations: () => request("/conversations"),
  getConversation: (id) => request(`/conversations/${id}`),
  startConversation: (taskId) =>
    request("/conversations", {
      method: "POST",
      body: JSON.stringify({ task_id: taskId }),
    }),
};

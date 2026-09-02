const API_BASE = "";

export const API_ENDPOINTS = {
  chat: `${API_BASE}/api/chat`,
  conversations: `${API_BASE}/api/conversations`,
  conversationById: (id) => `${API_BASE}/api/conversations/${id}`,
  clearConversations: `${API_BASE}/api/conversations/clear`,
  messageById: (id) => `${API_BASE}/api/messages/${id}`,
  upload: `${API_BASE}/api/uploads`,
  voiceSession: `${API_BASE}/api/voice/session`,
  voiceStream: `${API_BASE}/api/voice/stream`,
  connectors: `${API_BASE}/api/connectors`,
  connectorToggle: (id) => `${API_BASE}/api/connectors/${id}/toggle`,
  settings: `${API_BASE}/api/settings`,
};

async function request(url, options = {}) {
  const res = await fetch(url, options);
  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(text || `Request failed: ${res.status}`);
  }
  return res.json();
}

export async function sendMessage(payload) {
  return request(API_ENDPOINTS.chat, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export async function fetchConversations() {
  return request(API_ENDPOINTS.conversations);
}

export async function fetchConversation(id) {
  return request(API_ENDPOINTS.conversationById(id));
}

export async function updateMessage(id, payload) {
  return request(API_ENDPOINTS.messageById(id), {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export async function deleteConversation(id) {
  return request(API_ENDPOINTS.conversationById(id), { method: "DELETE" });
}

export async function clearConversationHistory() {
  return request(API_ENDPOINTS.clearConversations, { method: "DELETE" });
}

export async function uploadAttachment(file) {
  const form = new FormData();
  form.append("file", file);
  return request(API_ENDPOINTS.upload, { method: "POST", body: form });
}

export async function startVoiceSession() {
  return request(API_ENDPOINTS.voiceSession, { method: "POST" });
}

export async function fetchConnectors() {
  return request(API_ENDPOINTS.connectors);
}

export async function toggleConnector(id) {
  return request(API_ENDPOINTS.connectorToggle(id), { method: "POST" });
}

export async function fetchSettings() {
  return request(API_ENDPOINTS.settings);
}

export function getVoiceWebSocketUrl() {
  const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
  return `${protocol}//localhost:8000/api/voice/stream`;
}

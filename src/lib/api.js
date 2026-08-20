/**
 * BOTEDGE API CLIENT
 * -----------------------------------------------------------------------------
 * Single integration layer for the future backend.
 * Components should call functions from this file instead of calling fetch()
 * directly. Every function below is intentionally unconnected.
 */

export const API_ENDPOINTS = {
  chat: "/api/chat",
  conversations: "/api/conversations",
  conversationById: (id) => `/api/conversations/${id}`,
  clearConversations: "/api/conversations/clear",
  messageById: (id) => `/api/messages/${id}`,
  upload: "/api/uploads",
  user: "/api/user",
  voiceSession: "/api/voice/session",
  voiceStream: "/api/voice/stream",
  transcription: "/api/voice/transcribe",
};

export async function sendMessage(payload) {
  // Expected frontend payload shape:
  // {
  //   content,
  //   attachments: [{ id, name, size, type, previewUrl? }],
  //   pastedTexts: [{ id, content }]
  // }
  // API CONSUMPTION POINT:
  // const response = await fetch(API_ENDPOINTS.chat, {
  //   method: "POST",
  //   headers: { "Content-Type": "application/json" },
  //   body: JSON.stringify(payload),
  // });
  // if (!response.ok) throw new Error("Unable to send message");
  // return response.json();
  void payload;
  throw new Error("BOTEDGE chat backend is not connected yet.");
}

export async function fetchConversations() {
  // API CONSUMPTION POINT:
  // return fetch(API_ENDPOINTS.conversations).then((response) => response.json());
  throw new Error("BOTEDGE conversations backend is not connected yet.");
}

export async function fetchConversation(id) {
  // API CONSUMPTION POINT:
  // return fetch(API_ENDPOINTS.conversationById(id)).then((response) => response.json());
  void id;
  throw new Error("BOTEDGE conversation backend is not connected yet.");
}

export async function updateMessage(id, payload) {
  // API CONSUMPTION POINT:
  // return fetch(API_ENDPOINTS.messageById(id), {
  //   method: "PATCH",
  //   headers: { "Content-Type": "application/json" },
  //   body: JSON.stringify(payload),
  // }).then((response) => response.json());
  void id;
  void payload;
  throw new Error("BOTEDGE message update backend is not connected yet.");
}

export async function deleteConversation(id) {
  // API CONSUMPTION POINT:
  // return fetch(API_ENDPOINTS.conversationById(id), { method: "DELETE" });
  void id;
  throw new Error("BOTEDGE conversation delete backend is not connected yet.");
}

export async function clearConversationHistory() {
  // API CONSUMPTION POINT:
  // return fetch(API_ENDPOINTS.clearConversations, { method: "DELETE" });
  throw new Error("BOTEDGE history clear backend is not connected yet.");
}

export async function uploadAttachment(file) {
  // API CONSUMPTION POINT:
  // const form = new FormData();
  // form.append("file", file);
  // return fetch(API_ENDPOINTS.upload, { method: "POST", body: form });
  void file;
  throw new Error("BOTEDGE upload backend is not connected yet.");
}

export async function startVoiceSession() {
  // API CONSUMPTION POINT:
  // Create the provider voice session and return its session credentials here.
  throw new Error("BOTEDGE voice backend is not connected yet.");
}

export async function streamVoiceAudio(audioChunk) {
  // API CONSUMPTION POINT:
  // Send/stream encoded audio to API_ENDPOINTS.voiceStream here.
  void audioChunk;
  throw new Error("BOTEDGE voice stream backend is not connected yet.");
}

export async function transcribeAudio(audioBlob) {
  // API CONSUMPTION POINT:
  // Use this when dictation moves from the browser Web Speech API to your backend STT provider.
  // const form = new FormData();
  // form.append("audio", audioBlob);
  // return fetch(API_ENDPOINTS.transcription, { method: "POST", body: form });
  void audioBlob;
  throw new Error("BOTEDGE transcription backend is not connected yet.");
}

"use client";

import { createContext, useContext, useEffect, useMemo, useState } from "react";

const ChatContext = createContext(null);
const STORAGE_KEY = "botedge-chat-state-v6";
const LEGACY_STORAGE_KEYS = ["botedge-chat-state-v5", "botedge-chat-state-v4"];

function uid(prefix = "id") {
  if (typeof crypto !== "undefined" && crypto.randomUUID)
    return crypto.randomUUID();
  return `${prefix}-${Date.now()}-${Math.random().toString(36).slice(2)}`;
}

function createAssistantPlaceholder() {
  return {
    id: uid("assistant"),
    role: "assistant",
    content: "",
    status: "thinking",
    createdAt: new Date().toISOString(),
    attachments: [],
  };
}

function getPrototypeReply() {
  return "Hi! I’m BOTEDGE, your AI assistant for ideas, answers, problem-solving, and getting things done. How can I help today?";
}

function titleFromMessage(content, attachments = [], pastedTexts = []) {
  const source =
    content.trim() ||
    attachments[0]?.name ||
    (pastedTexts.length ? "Pasted text" : "New conversation");
  return source.length > 38 ? `${source.slice(0, 38)}…` : source;
}

function safeMessagesForStorage(messagesByConversation) {
  return Object.fromEntries(
    Object.entries(messagesByConversation).map(([conversationId, messages]) => [
      conversationId,
      (messages || []).map((message) => ({
        ...message,
        attachments: (message.attachments || []).map((attachment) => ({
          ...attachment,
          // Blob URLs die after refresh and large data URLs can make localStorage
          // fail. Keep only small data-image previews in this frontend prototype.
          previewUrl:
            typeof attachment.previewUrl === "string" &&
            attachment.previewUrl.startsWith("data:image/") &&
            attachment.previewUrl.length < 350_000
              ? attachment.previewUrl
              : null,
        })),
      })),
    ]),
  );
}

function readSavedState() {
  const keys = [STORAGE_KEY, ...LEGACY_STORAGE_KEYS];
  for (const key of keys) {
    try {
      const raw = window.localStorage.getItem(key);
      if (!raw) continue;
      const saved = JSON.parse(raw);
      return { saved, sourceKey: key };
    } catch (error) {
      console.warn(`BOTEDGE could not read chat history from ${key}.`, error);
    }
  }
  return { saved: null, sourceKey: null };
}

export function ChatProvider({ children }) {
  // Start empty instead of rendering mock chats first. This prevents the sidebar
  // from flashing demo/recent chats for a moment and then removing them after
  // localStorage hydration completes.
  const [conversations, setConversations] = useState([]);
  const [messagesByConversation, setMessagesByConversation] = useState({});
  const [activeConversationId, setActiveConversationId] = useState(null);
  const [hydrated, setHydrated] = useState(false);

  useEffect(() => {
    // API CONSUMPTION POINT:
    // For production, replace browser history restoration with fetchConversations()
    // and fetchConversation() from src/lib/api.js after authentication is added.
    const { saved, sourceKey } = readSavedState();
    if (saved) {
      const restoredConversations = Array.isArray(saved.conversations)
        ? saved.conversations
        : [];
      const restoredMessages =
        saved.messagesByConversation &&
        typeof saved.messagesByConversation === "object"
          ? saved.messagesByConversation
          : {};
      setConversations(restoredConversations);
      setMessagesByConversation(restoredMessages);
      if (
        saved.activeConversationId &&
        restoredConversations.some(
          (conversation) => conversation.id === saved.activeConversationId,
        )
      ) {
        setActiveConversationId(saved.activeConversationId);
      }

      // Quietly migrate v5/v4 history to the stable v6 structure.
      if (sourceKey && sourceKey !== STORAGE_KEY) {
        try {
          window.localStorage.setItem(
            STORAGE_KEY,
            JSON.stringify({
              conversations: restoredConversations,
              messagesByConversation: safeMessagesForStorage(restoredMessages),
              activeConversationId: saved.activeConversationId || null,
            }),
          );
        } catch (error) {
          console.warn(
            "BOTEDGE could not migrate previous chat history.",
            error,
          );
        }
      }
    }
    setHydrated(true);
  }, []);

  useEffect(() => {
    if (!hydrated) return;
    try {
      window.localStorage.setItem(
        STORAGE_KEY,
        JSON.stringify({
          conversations,
          messagesByConversation: safeMessagesForStorage(
            messagesByConversation,
          ),
          activeConversationId,
        }),
      );
    } catch (error) {
      console.warn("BOTEDGE chat history could not be saved locally.", error);
    }
  }, [conversations, messagesByConversation, activeConversationId, hydrated]);

  const activeMessages = useMemo(
    () =>
      activeConversationId
        ? messagesByConversation[activeConversationId] || []
        : [],
    [activeConversationId, messagesByConversation],
  );

  const newChat = () => setActiveConversationId(null);
  const selectConversation = (id) => setActiveConversationId(id);

  const resolveAssistantMessage = (conversationId, assistantId) => {
    window.setTimeout(() => {
      setMessagesByConversation((current) => ({
        ...current,
        [conversationId]: (current[conversationId] || []).map((message) =>
          message.id === assistantId
            ? { ...message, status: "complete", content: getPrototypeReply() }
            : message,
        ),
      }));
    }, 1050);
  };

  const sendMessage = ({ content, attachments = [], pastedTexts = [] }) => {
    const clean = content.trim();
    if (!clean && attachments.length === 0 && pastedTexts.length === 0) return;

    const conversationId = activeConversationId || uid("conversation");
    const userMessage = {
      id: uid("message"),
      role: "user",
      content: clean,
      createdAt: new Date().toISOString(),
      attachments,
      pastedTexts,
    };
    const assistantMessage = createAssistantPlaceholder();

    setMessagesByConversation((current) => ({
      ...current,
      [conversationId]: [
        ...(current[conversationId] || []),
        userMessage,
        assistantMessage,
      ],
    }));

    const title = titleFromMessage(clean, attachments, pastedTexts);
    const preview =
      clean ||
      (attachments.length
        ? `Attached ${attachments.length} file${attachments.length === 1 ? "" : "s"}`
        : `Added ${pastedTexts.length} pasted text item${pastedTexts.length === 1 ? "" : "s"}`);

    setConversations((current) => {
      const existing = current.find((item) => item.id === conversationId);
      const updated = {
        id: conversationId,
        title: existing?.title || title,
        preview,
        updatedAt: new Date().toISOString(),
      };
      return [updated, ...current.filter((item) => item.id !== conversationId)];
    });

    setActiveConversationId(conversationId);

    // API CONSUMPTION POINT:
    // Replace the thinking placeholder + timeout below with sendMessage() from src/lib/api.js.
    // Stream tokens into the matching assistant message when your backend supports streaming.
    resolveAssistantMessage(conversationId, assistantMessage.id);
  };

  const retryAssistantMessage = (assistantMessageId) => {
    if (!activeConversationId) return;
    const conversationId = activeConversationId;

    setMessagesByConversation((current) => ({
      ...current,
      [conversationId]: (current[conversationId] || []).map((message) =>
        message.id === assistantMessageId
          ? { ...message, status: "thinking", content: "" }
          : message,
      ),
    }));

    // API CONSUMPTION POINT:
    // Call your retry/regenerate chat endpoint here and replace this local prototype response.
    resolveAssistantMessage(conversationId, assistantMessageId);
  };

  const editUserMessage = (messageId, content) => {
    if (!activeConversationId) return;
    const clean = content.trim();
    const conversationId = activeConversationId;

    setMessagesByConversation((current) => ({
      ...current,
      [conversationId]: (current[conversationId] || []).map((message) =>
        message.id === messageId && message.role === "user"
          ? { ...message, content: clean, editedAt: new Date().toISOString() }
          : message,
      ),
    }));

    setConversations((current) =>
      current.map((conversation) =>
        conversation.id === conversationId
          ? {
              ...conversation,
              preview: clean || conversation.preview,
              updatedAt: new Date().toISOString(),
            }
          : conversation,
      ),
    );

    // API CONSUMPTION POINT:
    // Persist edits with your future update-message endpoint here.
  };

  const editUserPastedText = (messageId, pasteId, content) => {
    if (!activeConversationId) return;
    const conversationId = activeConversationId;
    const clean = content.trim();

    setMessagesByConversation((current) => ({
      ...current,
      [conversationId]: (current[conversationId] || []).map((message) => {
        if (message.id !== messageId || message.role !== "user") return message;
        const nextPastes = (message.pastedTexts || [])
          .map((paste) =>
            paste.id === pasteId ? { ...paste, content: clean } : paste,
          )
          .filter((paste) => paste.content.trim());
        return {
          ...message,
          pastedTexts: nextPastes,
          editedAt: new Date().toISOString(),
        };
      }),
    }));

    // API CONSUMPTION POINT:
    // Persist pasted-text attachment edits through your future message update endpoint here.
  };

  const deleteConversation = (conversationId) => {
    setConversations((current) =>
      current.filter((conversation) => conversation.id !== conversationId),
    );
    setMessagesByConversation((current) => {
      const next = { ...current };
      delete next[conversationId];
      return next;
    });
    setActiveConversationId((current) =>
      current === conversationId ? null : current,
    );

    // API CONSUMPTION POINT:
    // Replace this local deletion with deleteConversation(conversationId) in src/lib/api.js.
  };

  const clearChatHistory = () => {
    setConversations([]);
    setMessagesByConversation({});
    setActiveConversationId(null);

    // API CONSUMPTION POINT:
    // Replace this local clear action with your backend history-clearing endpoint if supported.
  };

  return (
    <ChatContext.Provider
      value={{
        conversations,
        activeConversationId,
        activeMessages,
        hydrated,
        newChat,
        selectConversation,
        sendMessage,
        retryAssistantMessage,
        editUserMessage,
        editUserPastedText,
        deleteConversation,
        clearChatHistory,
      }}
    >
      {children}
    </ChatContext.Provider>
  );
}

export function useChat() {
  const value = useContext(ChatContext);
  if (!value) throw new Error("useChat must be used inside ChatProvider");
  return value;
}

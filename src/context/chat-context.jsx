"use client";

import { createContext, useContext, useEffect, useMemo, useState } from "react";
import {
  sendMessage as apiSendMessage,
  fetchConversations,
  deleteConversation as apiDeleteConversation,
  clearConversationHistory as apiClearHistory,
  updateMessage as apiUpdateMessage,
} from "@/lib/api";

const ChatContext = createContext(null);
const STORAGE_KEY = "botedge-chat-state-v6";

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
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (!raw) return { saved: null };
    return { saved: JSON.parse(raw) };
  } catch {
    return { saved: null };
  }
}

export function ChatProvider({ children }) {
  const [conversations, setConversations] = useState([]);
  const [messagesByConversation, setMessagesByConversation] = useState({});
  const [activeConversationId, setActiveConversationId] = useState(null);
  const [hydrated, setHydrated] = useState(false);

  useEffect(() => {
    const { saved } = readSavedState();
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
    }
    setHydrated(true);

    fetchConversations()
      .then((serverConversations) => {
        if (Array.isArray(serverConversations) && serverConversations.length > 0) {
          setConversations(serverConversations);
        }
      })
      .catch(() => {});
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
    } catch {}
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

    apiSendMessage({
      content: clean,
      attachments,
      pastedTexts,
      conversationId,
    })
      .then((response) => {
        setMessagesByConversation((current) => ({
          ...current,
          [response.conversationId || conversationId]: (
            current[conversationId] || []
          ).map((msg) =>
            msg.id === assistantMessage.id
              ? {
                  ...msg,
                  id: response.message.id,
                  content: response.message.content,
                  status: "complete",
                  createdAt: response.message.createdAt,
                }
              : msg,
          ),
        }));

        if (response.conversationId && response.conversationId !== conversationId) {
          setConversations((current) =>
            current.map((c) =>
              c.id === conversationId ? { ...c, id: response.conversationId } : c,
            ),
          );
          setActiveConversationId(response.conversationId);
        }
      })
      .catch((err) => {
        setMessagesByConversation((current) => ({
          ...current,
          [conversationId]: (current[conversationId] || []).map((msg) =>
            msg.id === assistantMessage.id
              ? {
                  ...msg,
                  content: `Error: ${err.message || "Failed to get response."}`,
                  status: "error",
                }
              : msg,
          ),
        }));
      });
  };

  const retryAssistantMessage = (assistantMessageId) => {
    if (!activeConversationId) return;
    const conversationId = activeConversationId;
    const messages = messagesByConversation[conversationId] || [];
    const assistantIndex = messages.findIndex((m) => m.id === assistantMessageId);
    if (assistantIndex < 1) return;

    const lastUserMessage = messages
      .slice(0, assistantIndex)
      .reverse()
      .find((m) => m.role === "user");
    if (!lastUserMessage) return;

    setMessagesByConversation((current) => ({
      ...current,
      [conversationId]: (current[conversationId] || []).map((message) =>
        message.id === assistantMessageId
          ? { ...message, status: "thinking", content: "" }
          : message,
      ),
    }));

    apiSendMessage({
      content: lastUserMessage.content,
      attachments: lastUserMessage.attachments || [],
      pastedTexts: lastUserMessage.pastedTexts || [],
      conversationId,
    })
      .then((response) => {
        setMessagesByConversation((current) => ({
          ...current,
          [conversationId]: (current[conversationId] || []).map((msg) =>
            msg.id === assistantMessageId
              ? {
                  ...msg,
                  id: response.message.id,
                  content: response.message.content,
                  status: "complete",
                  createdAt: response.message.createdAt,
                }
              : msg,
          ),
        }));
      })
      .catch((err) => {
        setMessagesByConversation((current) => ({
          ...current,
          [conversationId]: (current[conversationId] || []).map((msg) =>
            msg.id === assistantMessageId
              ? {
                  ...msg,
                  content: `Error: ${err.message || "Failed to get response."}`,
                  status: "error",
                }
              : msg,
          ),
        }));
      });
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

    apiUpdateMessage(messageId, { content: clean }).catch(() => {});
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

    const currentMessages = messagesByConversation[conversationId] || [];
    const targetMessage = currentMessages.find((m) => m.id === messageId);
    if (targetMessage) {
      const updatedPastes = (targetMessage.pastedTexts || [])
        .map((paste) =>
          paste.id === pasteId ? { ...paste, content: clean } : paste,
        )
        .filter((paste) => paste.content.trim());
      apiUpdateMessage(messageId, { pastedTexts: updatedPastes }).catch(() => {});
    }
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

    apiDeleteConversation(conversationId).catch(() => {});
  };

  const clearChatHistory = () => {
    setConversations([]);
    setMessagesByConversation({});
    setActiveConversationId(null);

    apiClearHistory().catch(() => {});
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

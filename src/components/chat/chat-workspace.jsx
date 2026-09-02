"use client";

import { useEffect, useRef, useState } from "react";
import { ChatMessage } from "@/components/chat/chat-message";
import { PromptComposer } from "@/components/chat/prompt-composer";
import { VoiceChatPanel } from "@/components/chat/voice-chat-panel";
import { WelcomePanel } from "@/components/chat/welcome-panel";
import { useChat } from "@/context/chat-context";
import { uploadAttachment } from "@/lib/api";

function draftId(prefix = "draft") {
  if (typeof crypto !== "undefined" && crypto.randomUUID) return crypto.randomUUID();
  return `${prefix}-${Date.now()}-${Math.random().toString(36).slice(2)}`;
}

function filePreview(file) {
  if (!file.type?.startsWith("image/")) return Promise.resolve(null);

  // Small images use a data URL so the visual preview can survive the local
  // prototype history. Larger images use an object URL to avoid filling localStorage.
  if (file.size > 1.5 * 1024 * 1024) return Promise.resolve(URL.createObjectURL(file));

  return new Promise((resolve) => {
    const reader = new FileReader();
    reader.onload = () => resolve(typeof reader.result === "string" ? reader.result : null);
    reader.onerror = () => resolve(URL.createObjectURL(file));
    reader.readAsDataURL(file);
  });
}

export function ChatWorkspace() {
  const {
    activeConversationId,
    activeMessages,
    sendMessage,
    retryAssistantMessage,
    editUserMessage,
    editUserPastedText,
  } = useChat();
  const [input, setInput] = useState("");
  const [attachments, setAttachments] = useState([]);
  const [pastedTexts, setPastedTexts] = useState([]);
  const [voiceOpen, setVoiceOpen] = useState(false);
  const bottomRef = useRef(null);

  const hasMessages = activeMessages.length > 0;

  useEffect(() => {
    setInput("");
    setAttachments([]);
    setPastedTexts([]);
  }, [activeConversationId]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [activeMessages.length, activeMessages.at(-1)?.status]);

  const submit = () => {
    if (!input.trim() && attachments.length === 0 && pastedTexts.length === 0) return;

    sendMessage({
      content: input,
      attachments: attachments.map((item) => ({
        id: item.id,
        name: item.name,
        size: item.size,
        type: item.type,
        lastModified: item.lastModified,
        previewUrl: item.previewUrl,
      })),
      pastedTexts: pastedTexts.map((paste) => ({
        id: paste.id,
        content: paste.content,
      })),
    });

    setInput("");
    setAttachments([]);
    setPastedTexts([]);
  };

  const addFiles = async (files) => {
    const prepared = await Promise.all(files.map(async (file) => ({
      id: draftId("file"),
      sourceFile: file,
      name: file.name,
      size: file.size,
      type: file.type,
      lastModified: file.lastModified,
      previewUrl: await filePreview(file),
    })));

    setAttachments((current) => [...current, ...prepared]);

    for (const item of prepared) {
      uploadAttachment(item.sourceFile)
        .then((result) => {
          setAttachments((current) =>
            current.map((a) =>
              a.id === item.id
                ? { ...a, id: result.id, name: result.name, size: result.size, type: result.type, previewUrl: result.previewUrl || a.previewUrl }
                : a,
            ),
          );
        })
        .catch(() => {});
    }
  };

  const removeFile = (index) => {
    setAttachments((current) => current.filter((_, itemIndex) => itemIndex !== index));
  };

  const addPastedText = (content) => {
    const cleaned = content.trim();
    if (!cleaned) return;
    setPastedTexts((current) => [
      ...current,
      { id: draftId("paste"), content: cleaned },
    ]);
  };

  const updatePastedText = (id, content) => {
    setPastedTexts((current) => current.map((paste) => (
      paste.id === id ? { ...paste, content } : paste
    )));
  };

  const removePastedText = (id) => {
    setPastedTexts((current) => current.filter((paste) => paste.id !== id));
  };

  const composerProps = {
    value: input,
    onChange: setInput,
    onSubmit: submit,
    attachments,
    onFiles: addFiles,
    onRemoveFile: removeFile,
    pastedTexts,
    onAddPastedText: addPastedText,
    onUpdatePastedText: updatePastedText,
    onRemovePastedText: removePastedText,
    onVoice: () => setVoiceOpen(true),
  };

  return (
    <div className="relative flex h-full min-h-0 min-w-0 flex-col">
      {!hasMessages ? (
        <div className="botedge-scrollbar min-h-0 min-w-0 flex-1 overflow-y-auto overflow-x-hidden">
          <WelcomePanel onSuggestion={setInput} />
          <div className="mx-auto w-full max-w-3xl px-5 pb-8 sm:px-8">
            <PromptComposer {...composerProps} />
            <p className="mt-3 text-center text-[10px] leading-4 text-slate-400">
              BOTEDGE can make mistakes. Verify important information.
            </p>
          </div>
        </div>
      ) : (
        <>
          <div className="botedge-scrollbar min-h-0 min-w-0 flex-1 overflow-y-auto overflow-x-hidden px-5 py-6 sm:px-8">
            <div className="mx-auto flex w-full max-w-3xl min-w-0 flex-col gap-6 pb-8">
              {activeMessages.map((message, index) => (
                <ChatMessage
                  key={message.id}
                  message={message}
                  previousMessage={index > 0 ? activeMessages[index - 1] : null}
                  onRetry={retryAssistantMessage}
                  onEditUserMessage={editUserMessage}
                  onEditUserPaste={editUserPastedText}
                />
              ))}
              <div ref={bottomRef} />
            </div>
          </div>

          <div className="shrink-0 border-t border-slate-200/70 bg-[#f7f8fb]/90 px-5 py-4 backdrop-blur-xl dark:border-white/[0.08] dark:bg-[#0a0e15]/90 sm:px-8">
            <div className="mx-auto w-full max-w-3xl min-w-0">
              <PromptComposer compact {...composerProps} />
            </div>
          </div>
        </>
      )}

      <VoiceChatPanel open={voiceOpen} onClose={() => setVoiceOpen(false)} />
    </div>
  );
}

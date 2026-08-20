"use client";

import { useEffect, useRef, useState } from "react";
import {
  AlertCircle,
  ArrowUp,
  AudioLines,
  Check,
  ClipboardPaste,
  FilePenLine,
  FileText,
  ImageIcon,
  Maximize2,
  Mic,
  Minimize2,
  Plus,
  Trash2,
  X,
} from "lucide-react";
import { SoundReactiveWaveform } from "@/components/chat/sound-reactive-waveform";

function prettySize(bytes) {
  if (!bytes) return "0 KB";
  if (bytes < 1024 * 1024) return `${Math.max(1, Math.round(bytes / 1024))} KB`;
  return `${(bytes / 1024 / 1024).toFixed(1)} MB`;
}

function pastedLabel(text) {
  const words = text.trim().split(/\s+/).filter(Boolean).length;
  const lines = text.split("\n").length;
  return `${words.toLocaleString()} word${words === 1 ? "" : "s"} · ${lines} line${lines === 1 ? "" : "s"}`;
}

const LONG_PASTE_CHARACTERS = 500;
const LONG_PASTE_LINES = 6;
const COLLAPSED_TEXTAREA_LINES = 6;
const MAX_TEXTAREA_LINES = 11;
const TEXTAREA_LINE_HEIGHT = 24;
const TEXTAREA_VERTICAL_PADDING = 10;
const TEXTAREA_COLLAPSED_MAX_HEIGHT = COLLAPSED_TEXTAREA_LINES * TEXTAREA_LINE_HEIGHT + TEXTAREA_VERTICAL_PADDING;
const TEXTAREA_MAX_HEIGHT = MAX_TEXTAREA_LINES * TEXTAREA_LINE_HEIGHT + TEXTAREA_VERTICAL_PADDING;

function AttachmentDraftTile({ file, onRemove }) {
  const isImage = file.type?.startsWith("image/") || Boolean(file.previewUrl);

  return (
    <div className="group flex h-14 min-w-0 max-w-[260px] items-center gap-2 rounded-2xl border border-slate-200 bg-slate-50 p-1.5 pr-2 text-slate-700 dark:border-white/10 dark:bg-white/[0.05] dark:text-slate-200">
      <div className="flex h-11 w-11 shrink-0 items-center justify-center overflow-hidden rounded-xl bg-white text-[#1576FF] shadow-sm dark:bg-white/[0.06]">
        {isImage && file.previewUrl ? (
          <img src={file.previewUrl} alt={file.name} className="h-full w-full object-cover" />
        ) : isImage ? (
          <ImageIcon size={18} />
        ) : (
          <FileText size={18} />
        )}
      </div>
      <div className="min-w-0 flex-1">
        <div className="truncate text-[11px] font-semibold">{file.name}</div>
        <div className="mt-0.5 text-[10px] text-slate-400">{prettySize(file.size)}</div>
      </div>
      <button
        type="button"
        onClick={onRemove}
        className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full text-slate-400 transition hover:bg-slate-200 hover:text-slate-800 dark:hover:bg-white/10 dark:hover:text-white"
        aria-label={`Remove ${file.name}`}
      >
        <X size={13} />
      </button>
    </div>
  );
}

function PastedDraftTile({ paste, onOpen, onRemove }) {
  return (
    <div className="group flex h-14 min-w-0 max-w-[280px] items-center gap-2 rounded-2xl border border-slate-200 bg-slate-50 p-1.5 pr-2 text-slate-700 dark:border-white/10 dark:bg-white/[0.05] dark:text-slate-200">
      <button
        type="button"
        onClick={onOpen}
        className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-[#1576FF]/10 text-[#1576FF] transition hover:bg-[#1576FF]/15"
        aria-label="Edit pasted text"
      >
        <ClipboardPaste size={18} />
      </button>
      <button type="button" onClick={onOpen} className="min-w-0 flex-1 text-left" title="Open pasted text editor">
        <div className="flex items-center gap-1.5">
          <span className="truncate text-[11px] font-semibold">Pasted text</span>
          <FilePenLine size={12} className="shrink-0 text-slate-400" />
        </div>
        <div className="mt-0.5 truncate text-[10px] text-slate-400">{pastedLabel(paste.content)}</div>
      </button>
      <button
        type="button"
        onClick={onRemove}
        className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full text-slate-400 transition hover:bg-slate-200 hover:text-slate-800 dark:hover:bg-white/10 dark:hover:text-white"
        aria-label="Remove pasted text"
      >
        <X size={13} />
      </button>
    </div>
  );
}

export function PromptComposer({
  value,
  onChange,
  onSubmit,
  attachments,
  onFiles,
  onRemoveFile,
  pastedTexts = [],
  onAddPastedText,
  onUpdatePastedText,
  onRemovePastedText,
  onVoice,
  compact = false,
}) {
  const fileRef = useRef(null);
  const textareaRef = useRef(null);
  const recognitionRef = useRef(null);
  const dictationBaseRef = useRef("");
  const dictationActiveRef = useRef(false);
  const toastTimerRef = useRef(null);
  const [isDictating, setIsDictating] = useState(false);
  const [dictatedText, setDictatedText] = useState("");
  const [dictationError, setDictationError] = useState("");
  const [silenceWarning, setSilenceWarning] = useState(false);
  const [isExpanded, setIsExpanded] = useState(false);
  const [toast, setToast] = useState(null);
  const [editingPasteId, setEditingPasteId] = useState(null);
  const [pasteDraft, setPasteDraft] = useState("");

  useEffect(() => {
    return () => {
      dictationActiveRef.current = false;
      recognitionRef.current?.abort?.();
      if (toastTimerRef.current) window.clearTimeout(toastTimerRef.current);
    };
  }, []);

  useEffect(() => {
    const textarea = textareaRef.current;
    if (!textarea || isDictating) return;

    textarea.style.height = "0px";
    const allowedMaxHeight = isExpanded ? TEXTAREA_MAX_HEIGHT : TEXTAREA_COLLAPSED_MAX_HEIGHT;
    const naturalHeight = Math.min(textarea.scrollHeight, allowedMaxHeight);
    const minimumHeight = isExpanded ? TEXTAREA_MAX_HEIGHT : compact ? 56 : 72;
    textarea.style.height = `${Math.max(naturalHeight, minimumHeight)}px`;
    textarea.style.overflowY = textarea.scrollHeight > allowedMaxHeight ? "auto" : "hidden";
  }, [value, isExpanded, compact, isDictating]);

  const showToast = (message) => {
    setToast(message);
    if (toastTimerRef.current) window.clearTimeout(toastTimerRef.current);
    toastTimerRef.current = window.setTimeout(() => setToast(null), 2600);
  };

  const submit = (event) => {
    event.preventDefault();
    if (!value.trim() && attachments.length === 0 && pastedTexts.length === 0) return;
    onSubmit();
  };

  const handleKeyDown = (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      if (value.trim() || attachments.length > 0 || pastedTexts.length > 0) onSubmit();
    }
  };

  const handleFile = (event) => {
    const selected = Array.from(event.target.files || []);
    if (!selected.length) return;

    const known = new Set(attachments.map((file) => `${file.name}::${file.size}::${file.lastModified || ""}`));
    const unique = [];
    const duplicates = [];

    selected.forEach((file) => {
      const key = `${file.name}::${file.size}::${file.lastModified || ""}`;
      if (known.has(key)) {
        duplicates.push(file);
        return;
      }
      known.add(key);
      unique.push(file);
    });

    if (unique.length) onFiles(unique);

    if (duplicates.length === 1) {
      showToast(`“${duplicates[0].name}” has already been uploaded.`);
    } else if (duplicates.length > 1) {
      showToast(`${duplicates.length} of those files have already been uploaded.`);
    }

    // API CONSUMPTION POINT:
    // Later call uploadAttachment(file) from src/lib/api.js for each unique selected file.
    event.target.value = "";
  };

  const handlePaste = (event) => {
    const text = event.clipboardData?.getData("text/plain") || "";
    if (!text) return;

    const isLongPaste = text.length >= LONG_PASTE_CHARACTERS || text.split("\n").length >= LONG_PASTE_LINES;
    if (!isLongPaste) return;

    event.preventDefault();
    onAddPastedText?.(text);
    showToast("Long text added as pasted text. Click it to edit.");
  };

  const openPasteEditor = (paste) => {
    setEditingPasteId(paste.id);
    setPasteDraft(paste.content);
  };

  const closePasteEditor = () => {
    setEditingPasteId(null);
    setPasteDraft("");
  };

  const savePasteEditor = () => {
    const cleaned = pasteDraft.trim();
    if (!cleaned) {
      onRemovePastedText?.(editingPasteId);
    } else {
      onUpdatePastedText?.(editingPasteId, cleaned);
    }
    closePasteEditor();
  };

  const startDictation = () => {
    setDictationError("");
    setSilenceWarning(false);
    dictationActiveRef.current = true;
    dictationBaseRef.current = value.trim();
    setDictatedText("");
    setIsDictating(true);

    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      setDictationError("Voice dictation is not supported in this browser.");
      return;
    }

    const recognition = new SpeechRecognition();
    recognition.continuous = true;
    recognition.interimResults = true;
    recognition.lang = "en-US";

    recognition.onresult = (event) => {
      let transcript = "";
      for (let index = 0; index < event.results.length; index += 1) {
        transcript += event.results[index][0]?.transcript || "";
      }
      setDictatedText(transcript.trim());
    };

    recognition.onerror = (event) => {
      if (event.error !== "aborted" && event.error !== "no-speech") {
        setDictationError(event.error === "not-allowed" ? "Microphone access was blocked." : "Voice dictation had a problem. Try again.");
      }
    };

    recognition.onend = () => {
      if (!dictationActiveRef.current) return;
      try {
        recognition.start();
      } catch {
        // Some browsers restart SpeechRecognition asynchronously. The audio
        // meter keeps the visual state alive while the browser recovers.
      }
    };

    recognitionRef.current = recognition;
    try {
      recognition.start();
    } catch {
      setDictationError("Could not start voice dictation.");
    }

    // API CONSUMPTION POINT:
    // Browser SpeechRecognition is used for this frontend prototype.
    // Replace it later with transcribeAudio() in src/lib/api.js if your backend/provider handles STT.
  };

  const cancelDictation = () => {
    dictationActiveRef.current = false;
    recognitionRef.current?.abort?.();
    recognitionRef.current = null;
    setIsDictating(false);
    setDictatedText("");
    setDictationError("");
    setSilenceWarning(false);
  };

  const acceptDictation = () => {
    dictationActiveRef.current = false;
    recognitionRef.current?.stop?.();
    recognitionRef.current = null;
    const combined = [dictationBaseRef.current, dictatedText].filter(Boolean).join(" ").trim();
    onChange(combined);
    setIsDictating(false);
    setDictatedText("");
    setDictationError("");
    setSilenceWarning(false);
  };

  const canSubmit = Boolean(value.trim() || attachments.length > 0 || pastedTexts.length > 0);

  return (
    <>
      <form
        onSubmit={submit}
        className={`relative w-full min-w-0 rounded-[24px] border border-slate-200 bg-white/95 p-3 shadow-soft backdrop-blur-xl transition-[min-height] duration-200 dark:border-white/10 dark:bg-[#171c25]/95 ${compact ? "" : "sm:p-4"}`}
      >
        {toast && (
          <div className="pointer-events-none fixed right-4 top-4 z-[90] flex max-w-[calc(100vw-2rem)] items-center gap-2 rounded-xl border border-slate-200 bg-white px-3.5 py-2.5 text-xs font-medium text-slate-700 shadow-xl dark:border-white/10 dark:bg-[#171c25] dark:text-slate-100 sm:right-6 sm:top-6">
            <AlertCircle size={16} className="shrink-0 text-[#1576FF]" />
            <span className="text-safe">{toast}</span>
          </div>
        )}

        {(attachments.length > 0 || pastedTexts.length > 0) && (
          <div className="mb-2 flex min-w-0 flex-wrap gap-2 px-1">
            {attachments.map((file, index) => (
              <AttachmentDraftTile
                key={file.id || `${file.name}-${file.size}-${file.lastModified || index}`}
                file={file}
                onRemove={() => onRemoveFile(index)}
              />
            ))}
            {pastedTexts.map((paste) => (
              <PastedDraftTile
                key={paste.id}
                paste={paste}
                onOpen={() => openPasteEditor(paste)}
                onRemove={() => onRemovePastedText?.(paste.id)}
              />
            ))}
          </div>
        )}

        {isDictating ? (
          <div className="relative flex min-h-[78px] min-w-0 items-center gap-3 rounded-[22px] bg-slate-950 px-3 text-white dark:bg-[#222222] sm:px-4">
            <button
              type="button"
              onClick={() => fileRef.current?.click()}
              className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full text-white/45 transition hover:bg-white/10 hover:text-white"
              aria-label="Attach file"
            >
              <Plus size={22} />
            </button>

            <div className="relative flex min-w-0 flex-1 items-center overflow-hidden px-2">
              <div className="absolute inset-x-0 h-px bg-white/10" />
              <SoundReactiveWaveform
                active={isDictating}
                bars={46}
                minHeight={3}
                maxHeight={38}
                className="relative z-10 h-11 flex-1 text-white"
                barClassName="bg-white/70"
                silenceTimeoutMs={20000}
                onSilenceChange={setSilenceWarning}
              />
            </div>

            <button
              type="button"
              onClick={cancelDictation}
              className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full text-white transition hover:bg-white/10"
              aria-label="Cancel dictation"
            >
              <X size={23} />
            </button>
            <button
              type="button"
              onClick={acceptDictation}
              className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full text-white transition hover:bg-white/10"
              aria-label="Use dictated text"
            >
              <Check size={24} />
            </button>

            {silenceWarning && !dictationError && (
              <div className="absolute left-1/2 top-[calc(100%+10px)] z-20 -translate-x-1/2 whitespace-nowrap rounded-full border border-slate-200 bg-white px-3 py-1.5 text-[11px] font-medium text-slate-600 shadow-lg dark:border-white/10 dark:bg-[#171c25] dark:text-slate-200">
                I can’t hear any sound. Are you still talking?
              </div>
            )}

            {dictationError && (
              <div className="absolute left-1/2 top-[calc(100%+10px)] z-20 -translate-x-1/2 whitespace-nowrap rounded-full bg-rose-500 px-3 py-1.5 text-[11px] font-medium text-white shadow-lg">{dictationError}</div>
            )}
          </div>
        ) : (
          <>
            <div className="relative min-w-0">
              <textarea
                ref={textareaRef}
                value={value}
                onChange={(event) => onChange(event.target.value)}
                onKeyDown={handleKeyDown}
                onPaste={handlePaste}
                rows={1}
                placeholder="Ask BOTEDGE anything…"
                className="botedge-scrollbar text-safe min-h-[56px] w-full resize-none bg-transparent px-1 py-1 pr-11 text-sm leading-6 text-slate-800 outline-none placeholder:text-slate-400 dark:text-slate-100 dark:placeholder:text-slate-500 sm:text-[15px]"
                style={{ maxHeight: `${isExpanded ? TEXTAREA_MAX_HEIGHT : TEXTAREA_COLLAPSED_MAX_HEIGHT}px` }}
              />

              <button
                type="button"
                onClick={() => setIsExpanded((current) => !current)}
                className="absolute right-0 top-0 flex h-8 w-8 items-center justify-center rounded-full text-slate-400 transition hover:bg-slate-100 hover:text-slate-800 dark:text-slate-500 dark:hover:bg-white/[0.06] dark:hover:text-white"
                aria-label={isExpanded ? "Collapse input" : "Expand input"}
                title={isExpanded ? "Collapse input" : "Expand input"}
              >
                {isExpanded ? <Minimize2 size={16} /> : <Maximize2 size={16} />}
              </button>
            </div>

            <div className="mt-2 flex min-w-0 items-center justify-between gap-2">
              <button
                type="button"
                onClick={() => fileRef.current?.click()}
                className="inline-flex h-9 shrink-0 items-center gap-2 rounded-full border border-slate-200 px-2.5 text-xs font-medium text-slate-500 transition hover:bg-slate-100 hover:text-slate-900 dark:border-white/10 dark:text-slate-400 dark:hover:bg-white/[0.06] dark:hover:text-white sm:px-3"
                aria-label="Attach file"
              >
                <Plus size={16} />
                <span className="hidden sm:inline">Attach</span>
              </button>

              <div className="flex shrink-0 items-center gap-1.5">
                <button
                  type="button"
                  onClick={startDictation}
                  className="flex h-9 w-9 items-center justify-center rounded-full text-slate-500 transition hover:bg-slate-100 hover:text-slate-900 dark:text-slate-400 dark:hover:bg-white/[0.07] dark:hover:text-white"
                  aria-label="Dictate message"
                  title="Dictate"
                >
                  <Mic size={18} />
                </button>

                {canSubmit ? (
                  <button
                    type="submit"
                    className="flex h-10 w-10 items-center justify-center rounded-full bg-slate-950 text-white shadow-lg transition hover:scale-[1.04] dark:bg-white dark:text-slate-950"
                    aria-label="Send message"
                  >
                    <ArrowUp size={18} strokeWidth={2.5} />
                  </button>
                ) : (
                  <button
                    type="button"
                    onClick={onVoice}
                    className="flex h-10 w-10 items-center justify-center rounded-full bg-slate-950 text-white shadow-lg transition hover:scale-[1.04] dark:bg-white dark:text-slate-950"
                    aria-label="Start voice chat"
                    title="Voice chat"
                  >
                    <AudioLines size={18} strokeWidth={2.3} />
                  </button>
                )}
              </div>
            </div>
          </>
        )}

        <input ref={fileRef} type="file" multiple className="hidden" onChange={handleFile} />
      </form>

      {editingPasteId && (
        <div className="fixed inset-0 z-[100] flex min-h-0 flex-col bg-[#f7f8fb] dark:bg-[#0a0e15]">
          <header className="flex h-16 shrink-0 items-center justify-between border-b border-slate-200 bg-white/90 px-4 backdrop-blur-xl dark:border-white/10 dark:bg-[#0d121b]/90 sm:px-6">
            <div className="flex min-w-0 items-center gap-3">
              <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-[#1576FF]/10 text-[#1576FF]">
                <ClipboardPaste size={18} />
              </div>
              <div className="min-w-0">
                <div className="text-sm font-semibold text-slate-900 dark:text-white">Edit pasted text</div>
                <div className="truncate text-[11px] text-slate-400">{pastedLabel(pasteDraft)}</div>
              </div>
            </div>
            <button
              type="button"
              onClick={closePasteEditor}
              className="flex h-9 w-9 items-center justify-center rounded-full text-slate-500 transition hover:bg-slate-100 hover:text-slate-900 dark:hover:bg-white/[0.06] dark:hover:text-white"
              aria-label="Close pasted text editor"
            >
              <X size={19} />
            </button>
          </header>

          <main className="flex min-h-0 flex-1 overflow-hidden p-4 sm:p-6">
            <div className="mx-auto flex h-full min-h-0 w-full max-w-5xl flex-1">
              <textarea
                autoFocus
                value={pasteDraft}
                onChange={(event) => setPasteDraft(event.target.value)}
                className="botedge-scrollbar text-safe h-full min-h-[60vh] w-full flex-1 resize-none overflow-y-auto rounded-2xl border border-slate-200 bg-white p-5 text-[15px] leading-7 text-slate-800 shadow-sm outline-none transition focus:border-[#1576FF]/40 focus:ring-4 focus:ring-[#1576FF]/[0.06] dark:border-white/10 dark:bg-[#111720] dark:text-slate-100 dark:focus:border-[#1576FF]/40"
                spellCheck="true"
              />
            </div>
          </main>

          <footer className="shrink-0 border-t border-slate-200 bg-white/90 px-4 py-3 backdrop-blur-xl dark:border-white/10 dark:bg-[#0d121b]/90 sm:px-6">
            <div className="mx-auto flex w-full max-w-5xl items-center justify-between gap-3">
              <button
                type="button"
                onClick={() => {
                  onRemovePastedText?.(editingPasteId);
                  closePasteEditor();
                }}
                className="inline-flex h-10 items-center gap-2 rounded-full px-3 text-xs font-medium text-slate-500 transition hover:bg-rose-50 hover:text-rose-600 dark:hover:bg-rose-500/10 dark:hover:text-rose-400"
              >
                <Trash2 size={15} />
                Remove
              </button>
              <div className="flex items-center gap-2">
                <button
                  type="button"
                  onClick={closePasteEditor}
                  className="h-10 rounded-full border border-slate-200 px-4 text-xs font-semibold text-slate-600 transition hover:bg-slate-100 dark:border-white/10 dark:text-slate-300 dark:hover:bg-white/[0.06]"
                >
                  Cancel
                </button>
                <button
                  type="button"
                  onClick={savePasteEditor}
                  className="inline-flex h-10 items-center gap-2 rounded-full bg-[#1576FF] px-4 text-xs font-semibold text-white shadow-lg shadow-[#1576FF]/20 transition hover:brightness-105"
                >
                  <Check size={15} />
                  Save text
                </button>
              </div>
            </div>
          </footer>
        </div>
      )}
    </>
  );
}

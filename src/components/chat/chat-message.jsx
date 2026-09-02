"use client";

import { useEffect, useMemo, useState } from "react";
import {
  Check,
  ClipboardPaste,
  Copy,
  FileText,
  ImageIcon,
  Pencil,
  RotateCcw,
  Share2,
  X,
  Loader2,
  CheckCircle2,
  Circle,
} from "lucide-react";
import ReactMarkdown from "react-markdown";

function countWords(text = "") {
  return text.trim().split(/\s+/).filter(Boolean).length;
}

function UserAssetTile({ file }) {
  const isImage = file.type?.startsWith("image/") || Boolean(file.previewUrl);

  return (
    <div className="flex h-16 min-w-0 max-w-[260px] items-center gap-2 overflow-hidden rounded-2xl border border-white/15 bg-white/10 p-1.5 pr-3 text-white dark:border-slate-950/10 dark:bg-slate-950/[0.05] dark:text-slate-800">
      <div className="flex h-[52px] w-[52px] shrink-0 items-center justify-center overflow-hidden rounded-xl bg-white/10 dark:bg-slate-950/[0.05]">
        {isImage && file.previewUrl ? (
          <img src={file.previewUrl} alt={file.name} className="h-full w-full object-cover" />
        ) : isImage ? (
          <ImageIcon size={20} />
        ) : (
          <FileText size={20} />
        )}
      </div>
      <div className="min-w-0 flex-1">
        <div className="truncate text-xs font-semibold">{file.name}</div>
        <div className="mt-1 truncate text-[10px] opacity-60">{file.type || "File attachment"}</div>
      </div>
    </div>
  );
}

function UserPasteTile({ paste, onOpen }) {
  const words = countWords(paste.content);
  return (
    <button
      type="button"
      onClick={onOpen}
      className="group flex h-16 min-w-0 max-w-[280px] items-center gap-2 rounded-2xl border border-white/15 bg-white/10 p-1.5 pr-3 text-left text-white transition hover:bg-white/15 dark:border-slate-950/10 dark:bg-slate-950/[0.05] dark:text-slate-800 dark:hover:bg-slate-950/[0.08]"
    >
      <span className="flex h-[52px] w-[52px] shrink-0 items-center justify-center rounded-xl bg-white/10 dark:bg-slate-950/[0.05]">
        <ClipboardPaste size={20} />
      </span>
      <span className="min-w-0 flex-1">
        <span className="block truncate text-xs font-semibold">Pasted text</span>
        <span className="mt-1 block text-[10px] opacity-60">{words.toLocaleString()} words · Click to open</span>
      </span>
    </button>
  );
}

function BotAvatar() {
  return (
    <div className="mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center overflow-hidden rounded-full border border-[#1576FF]/15 bg-white shadow-sm dark:border-white/10 dark:bg-white/[0.06]">
      <img src="/botlogo.png" alt="BOTEDGE" className="h-full w-full object-contain p-1" draggable="false" />
    </div>
  );
}

function getStepsForMessage(userMessage = "") {
  const text = userMessage.trim();
  const lower = text.toLowerCase();
  
  const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);

  const extractEntity = (keywords, defaultVal) => {
    for (const kw of keywords) {
      if (lower.includes(kw)) {
        const idx = lower.indexOf(kw);
        return text.slice(idx, idx + kw.length);
      }
    }
    return defaultVal;
  };

  if (lower.includes("opay") || lower.includes("email") || lower.includes("mail") || lower.includes("gmail") || lower.includes("inbox")) {
    const service = lower.includes("opay") ? "OPay" : "Gmail";
    let searchSubject = "matching messages";
    if (lower.includes("last person") || lower.includes("transfer")) {
      searchSubject = "recent transfers";
    } else if (lower.includes("last email") || lower.includes("from")) {
      const fromName = extractEntity(["feranmi", "no-reply"], "emails");
      searchSubject = `messages from ${cap(fromName)}`;
    }
    return [
      `Analyzing request context for ${service} query`,
      `Establishing secure connection to IMAP server`,
      `Searching inbox folder for "${searchSubject}"`,
      `Parsing message headers and extracting text details`
    ];
  }

  if (lower.includes("btc") || lower.includes("bitcoin") || lower.includes("weather") || lower.includes("news") || lower.includes("search") || lower.includes("wikipedia") || lower.includes("github")) {
    let topic = "requested topic";
    if (lower.includes("btc") || lower.includes("bitcoin")) topic = "Bitcoin price";
    else if (lower.includes("weather")) topic = "local weather forecast";
    else if (lower.includes("news")) topic = "current news headlines";
    else {
      const words = text.split(" ");
      if (words.length > 2) {
        topic = `"${words.slice(-2).join(" ")}"`;
      }
    }
    return [
      `Analyzing search intent for ${topic}`,
      `Querying active Web Search connectors`,
      `Parsing real-time DuckDuckGo / Wikipedia / GitHub results`,
      `Extracting and compiling top articles`
    ];
  }

  if (lower.includes("location") || lower.includes("maps") || lower.includes("directions") || lower.includes("route") || lower.includes("distance") || lower.includes("nearby") || lower.includes("place") || lower.includes("restaurant")) {
    let placeType = "nearby points of interest";
    if (lower.includes("restaurant") || lower.includes("hungry") || lower.includes("food")) placeType = "restaurants";
    else if (lower.includes("hotel")) placeType = "hotels";

    let targetLocation = "current coordinates";
    if (lower.includes("lekki")) targetLocation = "Lekki Phase 1";
    else if (lower.includes("ikeja")) targetLocation = "Ikeja";

    return [
      `Parsing geography and routing query`,
      `Fetching geocoding coordinates for ${targetLocation}`,
      `Searching Google Places API for "${placeType}"`,
      `Computing distances and compiling review ratings`
    ];
  }

  if (lower.includes("open") || lower.includes("launch") || lower.includes("close") || lower.includes("app")) {
    const appName = extractEntity(["spotify", "chrome", "safari", "slack", "finder", "terminal", "vscode"], "application");
    return [
      `Validating GUI environment`,
      `Searching system for "${cap(appName)}.app"`,
      `Triggering native AppleScript/launch command`,
      `Verifying application window focus`
    ];
  }

  if (lower.includes("whatsapp") || lower.includes("chat") || lower.includes("message")) {
    return [
      "Analyzing WhatsApp query context",
      "Connecting to Go SQLite database store",
      "Retrieving chat thread history & message logs",
      "Formatting message timestamp structures"
    ];
  }

  if (lower.includes("python") || lower.includes("script") || lower.includes("code") || lower.includes("run") || lower.includes("execute") || lower.includes("command") || lower.includes("terminal")) {
    const isPython = lower.includes("python") || lower.includes("code");
    return [
      `Analyzing ${isPython ? "Python script" : "terminal command"} structure`,
      `Validating process execution directories`,
      `Running process in ${isPython ? "isolated Python environment" : "local zsh terminal session"}`,
      `Reading and compiling console output logs`
    ];
  }

  return [
    "Analyzing input query structure",
    "Retrieving active database memory files",
    "Evaluating context tools and API schemas",
    "Synthesizing customized assistant reply"
  ];
}

function ThinkingState({ userMessage }) {
  const steps = getStepsForMessage(userMessage);
  const [currentStep, setCurrentStep] = useState(0);

  useEffect(() => {
    const intervals = [1800, 2400, 2200];
    let timer;
    
    const runNext = (step) => {
      if (step >= steps.length - 1) return;
      timer = setTimeout(() => {
        setCurrentStep(step + 1);
        runNext(step + 1);
      }, intervals[step] || 2000);
    };

    runNext(0);

    return () => clearTimeout(timer);
  }, [steps]);

  return (
    <div className="flex flex-col gap-2.5 max-w-sm rounded-[24px] border border-slate-100 bg-slate-50/50 p-4 dark:border-white/5 dark:bg-white/[0.02]">
      <div className="flex items-center gap-2 text-[10px] font-bold uppercase tracking-wider text-[#1576FF]">
        <Loader2 className="animate-spin" size={12} />
        <span>Executing Background Tasks</span>
      </div>
      <div className="flex flex-col gap-2 mt-1">
        {steps.map((step, idx) => {
          const isDone = idx < currentStep;
          const isActive = idx === currentStep;
          return (
            <div
              key={idx}
              className={`flex items-start gap-2.5 text-xs transition-all duration-300 ${
                isDone
                  ? "text-slate-400 dark:text-slate-500"
                  : isActive
                  ? "text-slate-800 font-medium dark:text-slate-200"
                  : "text-slate-300 dark:text-slate-600"
              }`}
            >
              <div className="mt-0.5 shrink-0">
                {isDone ? (
                  <CheckCircle2 size={13} className="text-emerald-500 dark:text-emerald-400" />
                ) : isActive ? (
                  <Loader2 size={13} className="animate-spin text-[#1576FF]" />
                ) : (
                  <Circle size={13} className="text-slate-200 dark:text-slate-800" />
                )}
              </div>
              <span className="leading-tight">{step}</span>
            </div>
          );
        })}
      </div>
    </div>
  );
}

function EditMessageModal({ content, onClose, onSave }) {
  const [draft, setDraft] = useState(content || "");

  useEffect(() => {
    setDraft(content || "");
  }, [content]);

  const save = () => {
    onSave?.(draft);
    onClose();
  };

  return (
    <div className="fixed inset-0 z-[125] flex items-center justify-center bg-slate-950/55 p-4 backdrop-blur-md" onMouseDown={onClose}>
      <div
        className="flex max-h-[82vh] w-full max-w-2xl flex-col overflow-hidden rounded-[30px] border border-slate-200 bg-white shadow-2xl dark:border-white/10 dark:bg-[#111720]"
        onMouseDown={(event) => event.stopPropagation()}
      >
        <header className="flex shrink-0 items-center justify-between border-b border-slate-200 px-5 py-4 dark:border-white/10">
          <div>
            <div className="text-sm font-semibold text-slate-900 dark:text-white">Edit message</div>
            <div className="mt-0.5 text-[11px] text-slate-400">Update your message, then save the changes.</div>
          </div>
          <button type="button" onClick={onClose} className="flex h-9 w-9 items-center justify-center rounded-full text-slate-400 hover:bg-slate-100 hover:text-slate-800 dark:hover:bg-white/10 dark:hover:text-white" aria-label="Close message editor">
            <X size={19} />
          </button>
        </header>

        <div className="min-h-0 flex-1 p-5 sm:p-6">
          <textarea
            autoFocus
            value={draft}
            onChange={(event) => setDraft(event.target.value)}
            className="botedge-scrollbar text-safe min-h-[260px] max-h-[55vh] w-full resize-none overflow-y-auto rounded-[22px] border border-slate-200 bg-slate-50 p-4 text-sm leading-7 text-slate-800 outline-none transition focus:border-[#1576FF]/40 focus:ring-4 focus:ring-[#1576FF]/[0.06] dark:border-white/10 dark:bg-[#0d121b] dark:text-slate-100"
            placeholder="Edit your message"
          />
        </div>

        <footer className="flex shrink-0 justify-end gap-2 border-t border-slate-200 px-5 py-3.5 dark:border-white/10">
          <button type="button" onClick={onClose} className="h-10 rounded-full border border-slate-200 px-4 text-xs font-semibold text-slate-600 transition hover:bg-slate-50 dark:border-white/10 dark:text-slate-300 dark:hover:bg-white/10">Cancel</button>
          <button type="button" onClick={save} className="h-10 rounded-full bg-[#1576FF] px-5 text-xs font-semibold text-white shadow-lg shadow-[#1576FF]/20 transition hover:brightness-105">Save changes</button>
        </footer>
      </div>
    </div>
  );
}

function PastedTextModal({ paste, onClose, onSave }) {
  const [editing, setEditing] = useState(false);
  const [draft, setDraft] = useState(paste.content || "");
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    setDraft(paste.content || "");
    setEditing(false);
  }, [paste]);

  const copy = async () => {
    await navigator.clipboard?.writeText(paste.content || "");
    setCopied(true);
    window.setTimeout(() => setCopied(false), 1200);
  };

  const save = () => {
    onSave?.(draft);
    setEditing(false);
    onClose();
  };

  return (
    <div className="fixed inset-0 z-[120] flex items-center justify-center bg-slate-950/55 p-4 backdrop-blur-md" onMouseDown={onClose}>
      <div
        className="flex max-h-[84vh] w-full max-w-3xl flex-col overflow-hidden rounded-[28px] border border-slate-200 bg-white shadow-2xl dark:border-white/10 dark:bg-[#111720]"
        onMouseDown={(event) => event.stopPropagation()}
      >
        <header className="flex shrink-0 items-center justify-between border-b border-slate-200 px-5 py-4 dark:border-white/10">
          <div className="flex min-w-0 items-center gap-3">
            <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-[#1576FF]/10 text-[#1576FF]">
              <ClipboardPaste size={19} />
            </span>
            <div className="min-w-0">
              <div className="text-sm font-semibold text-slate-900 dark:text-white">Pasted text</div>
              <div className="text-[11px] text-slate-400">{countWords(draft).toLocaleString()} words</div>
            </div>
          </div>
          <button type="button" onClick={onClose} className="flex h-9 w-9 items-center justify-center rounded-full text-slate-400 hover:bg-slate-100 hover:text-slate-800 dark:hover:bg-white/10 dark:hover:text-white" aria-label="Close pasted text">
            <X size={19} />
          </button>
        </header>

        <div className="botedge-scrollbar min-h-0 flex-1 overflow-y-auto p-5 sm:p-6">
          {editing ? (
            <textarea
              autoFocus
              value={draft}
              onChange={(event) => setDraft(event.target.value)}
              className="botedge-scrollbar text-safe min-h-[52vh] w-full resize-none rounded-2xl border border-slate-200 bg-slate-50 p-4 text-sm leading-7 text-slate-800 outline-none focus:border-[#1576FF]/40 focus:ring-4 focus:ring-[#1576FF]/[0.06] dark:border-white/10 dark:bg-[#0d121b] dark:text-slate-100"
            />
          ) : (
            <div className="text-safe min-h-[180px] whitespace-pre-wrap text-sm leading-7 text-slate-700 dark:text-slate-200">{paste.content}</div>
          )}
        </div>

        <footer className="flex shrink-0 items-center justify-between gap-3 border-t border-slate-200 px-5 py-3.5 dark:border-white/10">
          <button type="button" onClick={copy} className="inline-flex h-9 items-center gap-2 rounded-full px-3 text-xs font-medium text-slate-500 hover:bg-slate-100 hover:text-slate-800 dark:hover:bg-white/10 dark:hover:text-white">
            {copied ? <Check size={15} /> : <Copy size={15} />}
            {copied ? "Copied" : "Copy"}
          </button>
          <div className="flex items-center gap-2">
            {editing ? (
              <>
                <button type="button" onClick={() => { setDraft(paste.content || ""); setEditing(false); }} className="h-9 rounded-full border border-slate-200 px-4 text-xs font-semibold text-slate-600 hover:bg-slate-50 dark:border-white/10 dark:text-slate-300 dark:hover:bg-white/10">Cancel</button>
                <button type="button" onClick={save} className="h-9 rounded-full bg-[#1576FF] px-4 text-xs font-semibold text-white shadow-lg shadow-[#1576FF]/20">Save changes</button>
              </>
            ) : (
              <button type="button" onClick={() => setEditing(true)} className="inline-flex h-9 items-center gap-2 rounded-full bg-[#1576FF] px-4 text-xs font-semibold text-white shadow-lg shadow-[#1576FF]/20">
                <Pencil size={14} /> Edit text
              </button>
            )}
          </div>
        </footer>
      </div>
    </div>
  );
}

export function ChatMessage({ message, previousMessage, onRetry, onEditUserMessage, onEditUserPaste }) {
  const isUser = message.role === "user";
  const [copied, setCopied] = useState(false);
  const [editingUser, setEditingUser] = useState(false);
  const [activePaste, setActivePaste] = useState(null);

  const clipboardText = useMemo(() => {
    const pasted = (message.pastedTexts || []).map((item) => item.content).filter(Boolean);
    return [message.content, ...pasted].filter(Boolean).join("\n\n");
  }, [message.content, message.pastedTexts]);

  const copyResponse = async () => {
    if (!clipboardText) return;
    await navigator.clipboard?.writeText(clipboardText);
    setCopied(true);
    window.setTimeout(() => setCopied(false), 1400);
  };

  const shareResponse = async () => {
    if (!clipboardText) return;
    if (navigator.share) {
      try {
        await navigator.share({ title: "BOTEDGE response", text: clipboardText });
        return;
      } catch (error) {
        if (error?.name === "AbortError") return;
      }
    }
    await navigator.clipboard?.writeText(clipboardText);
    setCopied(true);
    window.setTimeout(() => setCopied(false), 1400);
  };

  if (isUser) {
    return (
      <>
        <div className="flex min-w-0 justify-end">
          <div className="min-w-0 max-w-[90%] sm:max-w-[80%]">
            <div className="min-w-0 overflow-hidden rounded-[28px] bg-slate-900 px-4 py-3 text-sm leading-6 text-white dark:bg-white dark:text-slate-950 sm:px-5">
              {(message.attachments?.length > 0 || message.pastedTexts?.length > 0) && (
                <div className={`${message.content ? "mb-3" : ""} flex min-w-0 flex-wrap gap-2`}>
                  {message.attachments?.map((file) => (
                    <UserAssetTile key={`${message.id}-${file.id || file.name}-${file.size}`} file={file} />
                  ))}
                  {message.pastedTexts?.map((paste) => (
                    <UserPasteTile key={`${message.id}-${paste.id}`} paste={paste} onOpen={() => setActivePaste(paste)} />
                  ))}
                </div>
              )}

              {message.content && <div className="text-safe whitespace-pre-wrap">{message.content}</div>}
            </div>

            <div className="mt-1.5 flex items-center justify-end gap-0.5 text-slate-400 dark:text-slate-500">
              <button type="button" onClick={copyResponse} className="rounded-lg p-2 transition hover:bg-slate-100 hover:text-slate-800 dark:hover:bg-white/[0.06] dark:hover:text-white" aria-label="Copy your message" title="Copy">
                {copied ? <Check size={16} /> : <Copy size={16} />}
              </button>
              <button type="button" onClick={() => setEditingUser(true)} className="rounded-lg p-2 transition hover:bg-slate-100 hover:text-slate-800 dark:hover:bg-white/[0.06] dark:hover:text-white" aria-label="Edit your message" title="Edit">
                <Pencil size={16} />
              </button>
            </div>
          </div>
        </div>

        {editingUser && (
          <EditMessageModal
            content={message.content || ""}
            onClose={() => setEditingUser(false)}
            onSave={(content) => onEditUserMessage?.(message.id, content)}
          />
        )}

        {activePaste && (
          <PastedTextModal
            paste={activePaste}
            onClose={() => setActivePaste(null)}
            onSave={(content) => onEditUserPaste?.(message.id, activePaste.id, content)}
          />
        )}
      </>
    );
  }

  return (
    <div className="flex min-w-0 gap-3">
      <BotAvatar />
      <div className="min-w-0 flex-1 pt-1">
        {message.status === "thinking" ? (
          <ThinkingState userMessage={previousMessage?.content || ""} />
        ) : (
          <>
            <div className="text-safe max-w-full text-sm leading-7 text-slate-700 dark:text-slate-200 markdown-content">
              <ReactMarkdown>{message.content}</ReactMarkdown>
            </div>
            <div className="mt-2.5 flex items-center gap-0.5 text-slate-400 dark:text-slate-500">
              <button type="button" onClick={copyResponse} className="rounded-lg p-2 transition hover:bg-slate-100 hover:text-slate-800 dark:hover:bg-white/[0.06] dark:hover:text-white" aria-label="Copy response" title="Copy">
                {copied ? <Check size={16} /> : <Copy size={16} />}
              </button>
              <button type="button" onClick={shareResponse} className="rounded-lg p-2 transition hover:bg-slate-100 hover:text-slate-800 dark:hover:bg-white/[0.06] dark:hover:text-white" aria-label="Share response" title="Share">
                <Share2 size={16} />
              </button>
              <button type="button" onClick={() => onRetry?.(message.id)} className="rounded-lg p-2 transition hover:bg-slate-100 hover:text-slate-800 dark:hover:bg-white/[0.06] dark:hover:text-white" aria-label="Retry response" title="Retry">
                <RotateCcw size={16} />
              </button>
            </div>
          </>
        )}
      </div>
    </div>
  );
}

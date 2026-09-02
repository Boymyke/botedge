"use client";

import Link from "next/link";
import {
  Braces,
  MessageCirclePlus,
  PanelLeftClose,
  Search,
  Trash2,
  Plug,
} from "lucide-react";
import { useMemo, useState } from "react";
import { useChat } from "@/context/chat-context";

export function Sidebar({ open, onClose }) {
  const {
    conversations,
    activeConversationId,
    hydrated,
    newChat,
    selectConversation,
    deleteConversation,
    clearChatHistory,
  } = useChat();
  const [query, setQuery] = useState("");

  const filtered = useMemo(() => {
    const clean = query.trim().toLowerCase();
    if (!clean) return conversations;
    return conversations.filter((item) =>
      `${item.title} ${item.preview}`.toLowerCase().includes(clean),
    );
  }, [conversations, query]);

  const openConversation = (id) => {
    selectConversation(id);
    onClose();
  };

  const createChat = () => {
    newChat();
    onClose();
  };

  const clearAll = () => {
    if (!conversations.length) return;
    const confirmed = window.confirm("Clear all BOTEDGE chat history? This cannot be undone in this frontend prototype.");
    if (confirmed) clearChatHistory();
  };

  return (
    <>
      {open && (
        <button
          className="fixed inset-0 z-30 bg-black/45 backdrop-blur-sm lg:hidden"
          onClick={onClose}
          aria-label="Close sidebar overlay"
        />
      )}

      <aside
        className={`fixed inset-y-0 left-0 z-40 flex w-[286px] flex-col border-r border-slate-200/80 bg-white/95 p-4 backdrop-blur-2xl transition-transform duration-300 dark:border-white/[0.07] dark:bg-[#10151e]/95 lg:static lg:translate-x-0 ${
          open ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        <div className="mb-5 flex items-center justify-between px-1 pt-1">
          <button type="button" onClick={createChat} className="flex min-w-0 items-center text-left" aria-label="Start a new BOTEDGE chat">
            <span className="block h-[22px] w-[120px]">
              <img src="/BOTEDGE-1.svg" alt="BOTEDGE" className="h-full w-full object-contain object-left dark:hidden" draggable="false" />
              <img src="/BOTEDGE.svg" alt="BOTEDGE" className="hidden h-full w-full object-contain object-left dark:block" draggable="false" />
            </span>
          </button>
          <button
            className="rounded-lg p-2 text-slate-400 hover:bg-slate-100 hover:text-slate-700 dark:hover:bg-white/5 dark:hover:text-white lg:hidden"
            onClick={onClose}
            aria-label="Close sidebar"
          >
            <PanelLeftClose size={18} />
          </button>
        </div>

        <div className="mb-3 flex gap-2">
          <button
            type="button"
            onClick={createChat}
            className="flex h-11 flex-1 items-center gap-3 rounded-xl border border-slate-200 bg-slate-50 px-3 text-sm font-medium text-slate-800 transition hover:border-[#1576FF]/20 hover:bg-slate-100 dark:border-white/[0.08] dark:bg-white/[0.045] dark:text-slate-100 dark:hover:bg-white/[0.07]"
          >
            <MessageCirclePlus size={17} />
            New chat
          </button>
          <Link
            href="/connectors"
            className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl border border-slate-200 bg-slate-50 text-slate-800 transition hover:border-[#1576FF]/20 hover:bg-slate-100 dark:border-white/[0.08] dark:bg-white/[0.045] dark:text-slate-100 dark:hover:bg-white/[0.07]"
            title="Connectors"
          >
            <Plug size={17} />
          </Link>
        </div>

        <div className="relative mb-5">
          <Search className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" size={15} />
          <input
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Search chats"
            className="h-10 w-full rounded-xl border border-transparent bg-transparent pl-9 pr-3 text-sm text-slate-700 outline-none transition placeholder:text-slate-400 focus:border-slate-200 focus:bg-white dark:text-slate-200 dark:focus:border-white/10 dark:focus:bg-white/[0.03]"
          />
        </div>

        <div className="mb-2 flex items-center justify-between gap-2 px-2">
          <span className="text-[10px] font-semibold uppercase tracking-[0.18em] text-slate-400">Recent chats</span>
          {hydrated && conversations.length > 0 && (
            <button
              type="button"
              onClick={clearAll}
              className="inline-flex items-center gap-1 rounded-md px-1.5 py-1 text-[10px] font-medium text-slate-400 transition hover:bg-rose-50 hover:text-rose-600 dark:hover:bg-rose-500/10 dark:hover:text-rose-400"
              title="Clear chat history"
            >
              <Trash2 size={12} />
              Clear
            </button>
          )}
        </div>

        <nav className="botedge-scrollbar min-h-0 flex-1 space-y-1 overflow-y-auto pr-1">
          {!hydrated ? (
            <div className="space-y-2 px-2 py-2" aria-label="Loading recent chats">
              {[0, 1, 2].map((item) => (
                <div key={item} className="h-12 animate-pulse rounded-xl bg-slate-100 dark:bg-white/[0.04]" />
              ))}
            </div>
          ) : filtered.length ? (
            filtered.map((conversation) => (
              <div
                key={conversation.id}
                className={`group relative rounded-xl transition ${
                  activeConversationId === conversation.id
                    ? "bg-[#1576FF]/[0.07] ring-1 ring-inset ring-[#1576FF]/10 dark:bg-[#1576FF]/10"
                    : "hover:bg-slate-100 dark:hover:bg-white/[0.045]"
                }`}
              >
                <button
                  type="button"
                  onClick={() => openConversation(conversation.id)}
                  className="w-full rounded-xl px-3 py-2.5 pr-10 text-left"
                >
                  <div className="truncate text-[13px] font-medium text-slate-700 dark:text-slate-200">{conversation.title}</div>
                  <div className="mt-0.5 truncate text-[11px] text-slate-400">{conversation.preview}</div>
                </button>
                <button
                  type="button"
                  onClick={(event) => {
                    event.stopPropagation();
                    deleteConversation(conversation.id);
                  }}
                  className="absolute right-2 top-1/2 flex h-7 w-7 -translate-y-1/2 items-center justify-center rounded-lg text-slate-400 opacity-0 transition hover:bg-rose-50 hover:text-rose-600 group-hover:opacity-100 focus:opacity-100 dark:hover:bg-rose-500/10 dark:hover:text-rose-400"
                  aria-label={`Delete ${conversation.title}`}
                  title="Delete chat"
                >
                  <Trash2 size={14} />
                </button>
              </div>
            ))
          ) : (
            <p className="px-3 py-4 text-xs text-slate-400">{conversations.length ? "No chats match your search." : "No recent chats yet."}</p>
          )}
        </nav>

        <div className="mt-4 border-t border-slate-200 pt-4 dark:border-white/[0.08]">
          <Link
            href="/api-reference"
            className="flex items-center gap-2 rounded-xl px-3 py-2.5 text-xs font-medium text-slate-500 transition hover:bg-slate-100 hover:text-slate-800 dark:text-slate-400 dark:hover:bg-white/[0.045] dark:hover:text-white"
          >
            <Braces size={15} />
            API reference
          </Link>
        </div>
      </aside>
    </>
  );
}

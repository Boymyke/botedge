import Link from "next/link";
import { ArrowLeft, Braces, CircleDot } from "lucide-react";
import { API_ENDPOINTS } from "@/lib/api";

const rows = [
  ["POST", API_ENDPOINTS.chat, "Send a chat message and receive or stream an assistant response."],
  ["GET", API_ENDPOINTS.conversations, "Fetch the signed-in user's recent conversations."],
  ["GET", "/api/conversations/:id", "Fetch messages for one conversation."],
  ["DELETE", "/api/conversations/:id", "Delete one conversation from recent history."],
  ["DELETE", API_ENDPOINTS.clearConversations, "Clear the signed-in user's complete chat history."],
  ["PATCH", "/api/messages/:id", "Edit a previously sent user message or pasted-text attachment."],
  ["POST", API_ENDPOINTS.upload, "Upload files before attaching them to a message."],
  ["GET", API_ENDPOINTS.user, "Fetch the signed-in user/profile after authentication is added."],
  ["POST", API_ENDPOINTS.voiceSession, "Create a two-way voice conversation session."],
  ["STREAM", API_ENDPOINTS.voiceStream, "Send and receive voice/audio stream data."],
  ["POST", API_ENDPOINTS.transcription, "Optional backend speech-to-text endpoint for dictation."],
];

export default function ApiReferencePage() {
  return (
    <main className="min-h-screen bg-[#f7f8fb] px-5 py-10 text-slate-900 dark:bg-[#0a0e15] dark:text-slate-100 sm:px-8">
      <div className="mx-auto max-w-5xl">
        <Link href="/chat" className="mb-8 inline-flex items-center gap-2 text-sm text-slate-500 transition hover:text-slate-900 dark:text-slate-400 dark:hover:text-white">
          <ArrowLeft size={16} /> Back to chat
        </Link>

        <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-soft dark:border-white/[0.08] dark:bg-white/[0.035] sm:p-8">
          <div className="mb-8 flex items-start gap-4">
            <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-2xl bg-[#1576FF] text-white">
              <Braces size={20} />
            </div>
            <div className="min-w-0">
              <p className="text-xs font-semibold uppercase tracking-[0.18em] text-[#1576FF] dark:text-[#8ab8ff]">Developer handoff</p>
              <h1 className="mt-1 text-safe text-2xl font-semibold tracking-tight sm:text-3xl">BOTEDGE API integration map</h1>
              <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-500 dark:text-slate-400">
                Nothing on this page calls a backend yet. All future integrations are centralized in <code className="rounded bg-slate-100 px-1.5 py-0.5 text-xs dark:bg-white/10">src/lib/api.js</code>.
              </p>
            </div>
          </div>

          <div className="overflow-hidden rounded-2xl border border-slate-200 dark:border-white/[0.08]">
            {rows.map(([method, endpoint, description], index) => (
              <div
                key={`${method}-${endpoint}`}
                className={`grid min-w-0 gap-3 p-4 sm:grid-cols-[90px_1fr_1.6fr] sm:items-center ${index !== rows.length - 1 ? "border-b border-slate-200 dark:border-white/[0.08]" : ""}`}
              >
                <div className="flex items-center gap-2 text-xs font-semibold text-[#1576FF] dark:text-[#8ab8ff]">
                  <CircleDot size={13} /> {method}
                </div>
                <code className="text-safe text-xs font-medium text-slate-800 dark:text-slate-200">{endpoint}</code>
                <p className="text-safe text-xs leading-5 text-slate-500 dark:text-slate-400">{description}</p>
              </div>
            ))}
          </div>

          <div className="mt-6 rounded-2xl border border-[#1576FF]/20 bg-[#1576FF]/[0.06] p-4 text-xs leading-5 text-slate-700 dark:bg-[#1576FF]/10 dark:text-slate-200">
            Search the project for <strong>API CONSUMPTION POINT</strong> to find every intended backend hookup.
          </div>
        </div>
      </div>
    </main>
  );
}

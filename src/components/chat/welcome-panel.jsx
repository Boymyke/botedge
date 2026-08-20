"use client";

import { ArrowUpRight } from "lucide-react";
import { suggestions } from "@/lib/mock-data";

export function WelcomePanel({ onSuggestion }) {
  return (
    <section className="w-full pb-4 pt-3 text-center sm:pt-5 lg:pt-7">
      <div className="mx-auto flex w-full max-w-3xl flex-col items-center px-5 sm:px-8">
        <div className="relative mb-3 flex h-28 w-28 items-center justify-center sm:h-32 sm:w-32">
          <span className="absolute inset-[16%] rounded-full bg-[#1576FF]/14 blur-2xl" />
          <img
            src="/botlogo.png"
            alt="BOTEDGE"
            className="animate-botedge-logo relative z-10 h-[78%] w-[78%] select-none object-contain drop-shadow-[0_10px_34px_rgba(21,118,255,0.22)]"
            draggable="false"
          />
        </div>


        <h1 className="max-w-2xl text-balance text-3xl font-semibold tracking-[-0.04em] text-slate-950 sm:text-4xl md:text-[40px] dark:text-white">
          Bring your ideas to life.
        </h1>
        <p className="mt-2 max-w-xl text-sm leading-6 text-slate-500 sm:text-[15px] dark:text-slate-400">
          Ask questions, think through problems, attach files, dictate a message, or start a voice conversation from one focused workspace.
        </p>

        <div className="mt-7 grid w-full min-w-0 grid-cols-1 gap-3 sm:grid-cols-3">
          {suggestions.map((item) => (
            <button
              type="button"
              key={item.title}
              onClick={() => onSuggestion(item.prompt)}
              className="group min-w-0 overflow-hidden rounded-2xl border border-slate-200 bg-white/80 p-4 text-left shadow-sm transition duration-200 hover:-translate-y-0.5 hover:border-[#1576FF]/35 hover:shadow-soft dark:border-white/[0.08] dark:bg-white/[0.035] dark:hover:border-[#1576FF]/30 dark:hover:bg-white/[0.055]"
            >
              <div className="mb-6 flex min-w-0 items-center justify-between gap-2">
                <span className="truncate text-[10px] font-semibold uppercase tracking-[0.18em] text-[#1576FF] dark:text-[#6ea6ff]">{item.eyebrow}</span>
                <ArrowUpRight size={16} className="shrink-0 text-slate-300 transition group-hover:text-[#1576FF] dark:text-slate-600 dark:group-hover:text-[#6ea6ff]" />
              </div>
              <div className="text-safe text-sm font-semibold text-slate-800 dark:text-slate-100">{item.title}</div>
              <div className="text-safe mt-1 text-xs leading-5 text-slate-400">{item.description}</div>
            </button>
          ))}
        </div>
      </div>
    </section>
  );
}

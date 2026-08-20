"use client";

import { useEffect, useState } from "react";
import { Menu } from "lucide-react";
import { ThemeToggle } from "@/components/ui/theme-toggle";

function formatCurrentDate() {
  return new Intl.DateTimeFormat(undefined, {
    weekday: "long",
    month: "long",
    day: "numeric",
    year: "numeric",
  }).format(new Date());
}

export function Topbar({ onMenu }) {
  const [currentDate, setCurrentDate] = useState("");

  useEffect(() => {
    setCurrentDate(formatCurrentDate());
    const timer = window.setInterval(() => setCurrentDate(formatCurrentDate()), 60_000);
    return () => window.clearInterval(timer);
  }, []);

  return (
    <header className="flex h-[66px] shrink-0 items-center justify-between border-b border-slate-200/70 px-4 sm:px-6 lg:border-b-0 lg:px-8 dark:border-white/[0.07]">
      <div className="flex min-w-0 items-center gap-3">
        <button
          type="button"
          onClick={onMenu}
          className="rounded-xl p-2 text-slate-500 transition hover:bg-slate-100 dark:text-slate-400 dark:hover:bg-white/5 lg:hidden"
          aria-label="Open sidebar"
        >
          <Menu size={19} />
        </button>
        <div className="min-w-0">
          <div className="h-[18px] w-[98px] sm:w-[112px]">
            <img src="/BOTEDGE-1.svg" alt="BOTEDGE" className="h-full w-full object-contain object-left dark:hidden" />
            <img src="/BOTEDGE.svg" alt="BOTEDGE" className="hidden h-full w-full object-contain object-left dark:block" />
          </div>
          <p className="mt-1 hidden truncate text-[11px] text-slate-400 sm:block">
            {currentDate || "Today"}
          </p>
        </div>
      </div>
      <ThemeToggle />
    </header>
  );
}

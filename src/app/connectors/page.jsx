"use client";

import Link from "next/link";
import { useState, useMemo, useEffect } from "react";
import {
  ArrowLeft,
  Plug,
  Search,
  CheckCircle2,
  Loader2,
  Brain,
  Globe,
  Mail,
  HardDrive,
  Map,
  Slack,
  MessageCircle,
  FileText,
  Monitor,
  X,
} from "lucide-react";
import { fetchConnectors, toggleConnector } from "@/lib/api";

const CATEGORIES = ["All", "System", "Web", "Communication", "Utility"];

const ICON_MAP = {
  Brain: Brain,
  Globe: Globe,
  Mail: Mail,
  HardDrive: HardDrive,
  Map: Map,
  Slack: Slack,
  MessageCircle: MessageCircle,
  FileText: FileText,
  Monitor: Monitor,
};

export default function ConnectorsPage() {
  const [connectors, setConnectors] = useState([]);
  const [search, setSearch] = useState("");
  const [activeCategory, setActiveCategory] = useState("All");
  const [loadingStates, setLoadingStates] = useState({});
  const [activeWhatsAppModal, setActiveWhatsAppModal] = useState(false);

  useEffect(() => {
    fetchConnectors()
      .then((data) => {
        if (Array.isArray(data)) setConnectors(data);
      })
      .catch(() => {});
  }, []);

  const handleConnect = async (id) => {
    setLoadingStates((prev) => ({ ...prev, [id]: true }));

    try {
      const result = await toggleConnector(id);
      setConnectors((prev) =>
        prev.map((item) =>
          item.id === id ? { ...item, status: result.status } : item,
        ),
      );
      if (id === "whatsapp" && result.status === "connected") {
        setActiveWhatsAppModal(true);
      }
    } catch {
      setConnectors((prev) =>
        prev.map((item) => {
          if (item.id !== id) return item;
          return {
            ...item,
            status: item.status === "connected" ? "not_connected" : "connected",
          };
        }),
      );
    } finally {
      setLoadingStates((prev) => ({ ...prev, [id]: false }));
    }
  };

  const filteredConnectors = useMemo(() => {
    return connectors.filter((item) => {
      const matchesSearch =
        item.name.toLowerCase().includes(search.toLowerCase()) ||
        item.description.toLowerCase().includes(search.toLowerCase());
      const matchesCategory = activeCategory === "All" || item.category === activeCategory;
      return matchesSearch && matchesCategory;
    });
  }, [connectors, search, activeCategory]);

  return (
    <main className="min-h-screen bg-[#f7f8fb] px-5 py-10 text-slate-900 dark:bg-[#0a0e15] dark:text-slate-100 sm:px-8">
      <div className="mx-auto max-w-5xl">
        <Link
          href="/chat"
          className="mb-8 inline-flex items-center gap-2 text-sm text-slate-500 transition hover:text-slate-900 dark:text-slate-400 dark:hover:text-white"
        >
          <ArrowLeft size={16} /> Back to chat
        </Link>

        <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-soft dark:border-white/[0.08] dark:bg-white/[0.035] sm:p-8">
          <div className="mb-8 flex items-start gap-4">
            <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-2xl bg-[#1576FF] text-white">
              <Plug size={20} />
            </div>
            <div className="min-w-0">
              <p className="text-xs font-semibold uppercase tracking-[0.18em] text-[#1576FF] dark:text-[#8ab8ff]">
                Integrations
              </p>
              <h1 className="mt-1 text-safe text-2xl font-semibold tracking-tight sm:text-3xl">
                Data Connectors
              </h1>
              <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-500 dark:text-slate-400">
                Connect BOTEDGE to your files, databases, and collaboration platforms to enable indexing and context-aware chat.
              </p>
            </div>
          </div>

          <div className="mb-8 flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
            <div className="relative flex-1 max-w-md">
              <Search
                className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-slate-400"
                size={16}
              />
              <input
                type="text"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search connectors..."
                className="h-10 w-full rounded-xl border border-slate-200 bg-slate-50 pl-10 pr-4 text-sm text-slate-700 outline-none transition placeholder:text-slate-400 focus:border-[#1576FF]/40 focus:bg-white dark:border-white/[0.08] dark:bg-white/[0.03] dark:text-slate-200 dark:focus:border-[#1576FF]/40 dark:focus:bg-white/[0.05]"
              />
            </div>

            <div className="flex flex-wrap gap-1.5">
              {CATEGORIES.map((category) => (
                <button
                  key={category}
                  type="button"
                  onClick={() => setActiveCategory(category)}
                  className={`rounded-lg px-3 py-1.5 text-xs font-medium transition ${
                    activeCategory === category
                      ? "bg-[#1576FF] text-white"
                      : "bg-slate-50 text-slate-600 hover:bg-slate-100 dark:bg-white/[0.03] dark:text-slate-300 dark:hover:bg-white/[0.06]"
                  }`}
                >
                  {category}
                </button>
              ))}
            </div>
          </div>

          {filteredConnectors.length > 0 ? (
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
              {filteredConnectors.map((item) => {
                const IconComponent = ICON_MAP[item.icon] || Plug;
                const isLoading = loadingStates[item.id];
                const isConnected = item.status === "connected";

                return (
                  <div
                    key={item.id}
                    className="group flex flex-col justify-between rounded-2xl border border-slate-200 bg-white p-5 transition duration-200 hover:-translate-y-0.5 hover:border-[#1576FF]/20 hover:shadow-soft dark:border-white/[0.08] dark:bg-white/[0.025] dark:hover:border-[#1576FF]/25"
                  >
                    <div>
                      <div className="mb-4 flex items-center justify-between">
                        <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-slate-50 text-slate-600 dark:bg-white/[0.04] dark:text-slate-300">
                          <IconComponent size={18} />
                        </div>
                        {isConnected && (
                          <span className="inline-flex items-center gap-1 rounded-full bg-emerald-50 px-2 py-0.5 text-[10px] font-semibold text-emerald-600 dark:bg-emerald-500/10 dark:text-emerald-400">
                            <CheckCircle2 size={10} /> Active
                          </span>
                        )}
                      </div>
                      <h3 className="text-sm font-semibold text-slate-800 dark:text-slate-100">
                        {item.name}
                      </h3>
                      <p className="mt-1.5 text-xs leading-5 text-slate-400 dark:text-slate-400">
                        {item.description}
                      </p>
                    </div>

                    <div className="mt-6 flex items-center justify-between border-t border-slate-100 pt-4 dark:border-white/[0.05]">
                      <span className="text-[10px] font-semibold uppercase tracking-[0.08em] text-slate-400">
                        {item.category}
                      </span>
                      {item.id === "whatsapp" && isConnected ? (
                        <div className="flex gap-2">
                          <button
                            type="button"
                            onClick={() => setActiveWhatsAppModal(true)}
                            className="flex h-8 items-center justify-center rounded-lg bg-[#1576FF]/10 px-3 text-xs font-semibold text-[#1576FF] hover:bg-[#1576FF]/20 dark:bg-[#1576FF]/20 dark:text-[#8ab8ff] dark:hover:bg-[#1576FF]/30"
                          >
                            Manage
                          </button>
                          <button
                            type="button"
                            onClick={() => handleConnect(item.id)}
                            disabled={isLoading}
                            className="flex h-8 items-center justify-center rounded-lg bg-rose-50 px-3 text-xs font-semibold text-rose-600 hover:bg-rose-100 dark:bg-rose-500/10 dark:text-rose-400 dark:hover:bg-rose-500/20"
                          >
                            {isLoading ? <Loader2 size={13} className="animate-spin" /> : "Disable"}
                          </button>
                        </div>
                      ) : (
                        <button
                          type="button"
                          onClick={() => handleConnect(item.id)}
                          disabled={isLoading}
                          className={`flex h-8 min-w-[80px] items-center justify-center rounded-lg px-3 text-xs font-semibold transition ${
                            isConnected
                              ? "bg-rose-50 text-rose-600 hover:bg-rose-100 dark:bg-rose-500/10 dark:text-rose-400 dark:hover:bg-rose-500/20"
                              : "bg-[#1576FF]/10 text-[#1576FF] hover:bg-[#1576FF]/20 dark:bg-[#1576FF]/20 dark:text-[#8ab8ff] dark:hover:bg-[#1576FF]/30"
                          }`}
                        >
                          {isLoading ? (
                            <Loader2 size={13} className="animate-spin" />
                          ) : isConnected ? (
                            "Disconnect"
                          ) : (
                            "Connect"
                          )}
                        </button>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          ) : (
            <div className="py-12 text-center">
              <p className="text-sm text-slate-400">No connectors match your current criteria.</p>
            </div>
          )}
        </div>
      </div>
      <WhatsAppSetupModal
        isOpen={activeWhatsAppModal}
        onClose={() => setActiveWhatsAppModal(false)}
      />
    </main>
  );
}

function WhatsAppSetupModal({ isOpen, onClose }) {
  const [waStatus, setWaStatus] = useState({ enabled: false, status: "disconnected", qr_code: null, profile: null });
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!isOpen) return;
    const fetchStatus = () => {
      fetch("/api/connectors/whatsapp/status")
        .then((res) => res.json())
        .then((data) => setWaStatus(data))
        .catch(() => {});
    };
    fetchStatus();
    const timer = setInterval(fetchStatus, 2000);
    return () => clearInterval(timer);
  }, [isOpen]);

  const handleLogout = async () => {
    setLoading(true);
    try {
      await fetch("/api/connectors/whatsapp/logout", { method: "POST" });
    } catch (err) {}
    setLoading(false);
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-[125] flex items-center justify-center bg-slate-950/50 p-4 backdrop-blur-md" onMouseDown={onClose}>
      <div
        className="flex max-h-[85vh] w-full max-w-md flex-col overflow-hidden rounded-[30px] border border-slate-200 bg-white p-6 shadow-2xl dark:border-white/10 dark:bg-[#111720]"
        onMouseDown={(e) => e.stopPropagation()}
      >
        <header className="flex items-center justify-between border-b border-slate-100 pb-4 dark:border-white/5">
          <div>
            <h2 className="text-base font-bold text-slate-900 dark:text-white">WhatsApp Integration Setup</h2>
            <p className="text-[10px] text-slate-400 mt-0.5">Manage session and pairing status</p>
          </div>
          <button type="button" onClick={onClose} className="rounded-full p-1.5 text-slate-400 hover:bg-slate-100 hover:text-slate-800 dark:hover:bg-white/5 dark:hover:text-white">
            <X size={18} />
          </button>
        </header>

        <div className="flex-1 py-6 text-center">
          {waStatus.status === "pairing" && waStatus.qr_code ? (
            <div className="flex flex-col items-center gap-4">
              <div className="rounded-2xl border border-slate-100 bg-white p-3 shadow-md dark:border-white/5">
                <img
                  src={`https://api.qrserver.com/v1/create-qr-code/?size=240x240&data=${encodeURIComponent(waStatus.qr_code)}`}
                  alt="WhatsApp Pairing QR"
                  className="h-60 w-60 object-contain"
                />
              </div>
              <div>
                <p className="text-sm font-semibold text-slate-850 dark:text-slate-200">Scan QR Code to Link Account</p>
                <p className="mt-1.5 text-xs text-slate-400 max-w-xs leading-relaxed">
                  Open WhatsApp on your phone, go to **Settings &gt; Linked Devices**, tap **Link a Device**, and scan this QR code.
                </p>
              </div>
            </div>
          ) : waStatus.status === "syncing" ? (
            <div className="flex flex-col items-center gap-4 py-8">
              <div className="relative flex h-14 w-14 items-center justify-center">
                <Loader2 size={32} className="animate-spin text-[#1576FF]" />
              </div>
              <div>
                <p className="text-sm font-semibold text-slate-850 dark:text-slate-200">Syncing Messages...</p>
                <p className="mt-1 text-xs text-slate-400 max-w-xs leading-relaxed">
                  BotEdge is downloading your message database from the cloud. This might take a few moments.
                </p>
              </div>
            </div>
          ) : waStatus.status === "connected" || waStatus.status === "sync_complete" ? (
            <div className="flex flex-col items-center gap-4 py-6">
              <div className="flex h-14 w-14 items-center justify-center rounded-full bg-emerald-50 text-emerald-500 dark:bg-emerald-500/10">
                <CheckCircle2 size={32} />
              </div>
              <div>
                <p className="text-sm font-semibold text-slate-850 dark:text-slate-200">Connected Successfully</p>
                {waStatus.profile?.phone && (
                  <p className="mt-1 text-xs text-[#1576FF] font-medium">Account Phone: +{waStatus.profile.phone}</p>
                )}
                <p className="mt-2 text-xs text-slate-400 max-w-xs leading-relaxed">
                  WhatsApp connector is active and listening for queries.
                </p>
              </div>
              <button
                type="button"
                onClick={handleLogout}
                disabled={loading}
                className="mt-4 flex h-9 items-center justify-center rounded-xl bg-rose-50 px-4 text-xs font-semibold text-rose-600 hover:bg-rose-100 disabled:opacity-50 dark:bg-rose-500/10 dark:text-rose-400 dark:hover:bg-rose-500/20"
              >
                {loading ? <Loader2 size={14} className="animate-spin" /> : "Disconnect Account"}
              </button>
            </div>
          ) : (
            <div className="flex flex-col items-center gap-4 py-8">
              <Loader2 size={24} className="animate-spin text-slate-400" />
              <p className="text-xs text-slate-450 dark:text-slate-500">Starting WhatsApp synchronization service...</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

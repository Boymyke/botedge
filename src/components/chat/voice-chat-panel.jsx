"use client";

import { AudioLines, Mic, MicOff, PhoneOff, X } from "lucide-react";
import { useCallback, useEffect, useRef, useState } from "react";
import { SoundReactiveWaveform } from "@/components/chat/sound-reactive-waveform";
import { getVoiceWebSocketUrl } from "@/lib/api";

export function VoiceChatPanel({ open, onClose }) {
  const [muted, setMuted] = useState(false);
  const [silenceWarning, setSilenceWarning] = useState(false);
  const [connected, setConnected] = useState(false);
  const wsRef = useRef(null);
  const audioContextRef = useRef(null);
  const streamRef = useRef(null);
  const processorRef = useRef(null);

  const cleanup = useCallback(() => {
    if (processorRef.current) {
      processorRef.current.disconnect();
      processorRef.current = null;
    }
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((t) => t.stop());
      streamRef.current = null;
    }
    if (audioContextRef.current) {
      audioContextRef.current.close().catch(() => {});
      audioContextRef.current = null;
    }
    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }
    setConnected(false);
  }, []);

  useEffect(() => {
    if (!open) {
      cleanup();
      setSilenceWarning(false);
      return;
    }

    const wsUrl = getVoiceWebSocketUrl();
    const ws = new WebSocket(wsUrl);
    ws.binaryType = "arraybuffer";
    wsRef.current = ws;

    ws.onopen = async () => {
      setConnected(true);
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        streamRef.current = stream;

        const ctx = new AudioContext({ sampleRate: 16000 });
        audioContextRef.current = ctx;

        const source = ctx.createMediaStreamSource(stream);
        const processor = ctx.createScriptProcessor(4096, 1, 1);
        processorRef.current = processor;

        processor.onaudioprocess = (e) => {
          if (muted || !ws || ws.readyState !== WebSocket.OPEN) return;
          const float32 = e.inputBuffer.getChannelData(0);
          const int16 = new Int16Array(float32.length);
          for (let i = 0; i < float32.length; i++) {
            const s = Math.max(-1, Math.min(1, float32[i]));
            int16[i] = s < 0 ? s * 0x8000 : s * 0x7fff;
          }
          ws.send(int16.buffer);
        };

        source.connect(processor);
        processor.connect(ctx.destination);
      } catch {}
    };

    ws.onmessage = (event) => {
      if (event.data instanceof ArrayBuffer) {
        const ctx = audioContextRef.current;
        if (!ctx) return;
        const int16 = new Int16Array(event.data);
        const float32 = new Float32Array(int16.length);
        for (let i = 0; i < int16.length; i++) {
          float32[i] = int16[i] / 0x8000;
        }
        const buffer = ctx.createBuffer(1, float32.length, 16000);
        buffer.copyToChannel(float32, 0);
        const source = ctx.createBufferSource();
        source.buffer = buffer;
        source.connect(ctx.destination);
        source.start();
      }
    };

    ws.onclose = () => setConnected(false);
    ws.onerror = () => {};

    return () => cleanup();
  }, [open, cleanup]);

  useEffect(() => {
    if (!open || muted) setSilenceWarning(false);
  }, [open, muted]);

  if (!open) return null;

  return (
    <div className="absolute inset-0 z-30 flex items-center justify-center bg-white/92 p-4 backdrop-blur-2xl dark:bg-black/94">
      <button type="button" onClick={onClose} className="absolute right-5 top-5 flex h-10 w-10 items-center justify-center rounded-full text-slate-500 transition hover:bg-slate-100 dark:text-slate-400 dark:hover:bg-white/10" aria-label="Close voice chat">
        <X size={20} />
      </button>

      <div className="flex w-full max-w-lg flex-col items-center text-center">
        <div className="relative flex h-36 w-36 items-center justify-center sm:h-40 sm:w-40">
          <span className="voice-halo absolute inset-4 rounded-full bg-[#1576FF]/18 blur-3xl" />
          <img src="/botlogo.png" alt="BOTEDGE" className="animate-botedge-logo relative z-10 h-[72%] w-[72%] object-contain drop-shadow-[0_14px_42px_rgba(21,118,255,0.28)]" draggable="false" />
        </div>

        <p className="mt-3 text-xs font-semibold uppercase tracking-[0.2em] text-[#1576FF]">Voice chat</p>
        <h2 className="mt-2 text-2xl font-semibold tracking-tight text-slate-950 dark:text-white">
          {connected ? "BOTEDGE is listening" : "Connecting…"}
        </h2>
        <p className="mt-2 max-w-sm text-sm leading-6 text-slate-500 dark:text-slate-400">
          {connected
            ? "Speak naturally. BOTEDGE will respond with voice and can use all connected tools."
            : "Establishing voice session with backend…"}
        </p>

        <div className="relative mt-7 flex h-12 w-full max-w-sm items-center overflow-hidden">
          <div className="absolute inset-x-0 h-px bg-slate-200 dark:bg-white/10" />
          <SoundReactiveWaveform
            active={!muted && connected}
            bars={48}
            minHeight={3}
            maxHeight={38}
            silenceTimeoutMs={20000}
            onSilenceChange={setSilenceWarning}
            className="relative z-10 h-12 w-full text-[#1576FF]"
            barClassName="bg-[#1576FF]"
          />
        </div>
        <p className="mt-2 text-[10px] text-slate-400">The waveform keeps flowing right-to-left; your voice controls the peaks.</p>

        {silenceWarning && !muted && (
          <div className="mt-4 rounded-full border border-slate-200 bg-white px-4 py-2 text-xs font-medium text-slate-600 shadow-sm dark:border-white/10 dark:bg-white/[0.06] dark:text-slate-200">
            I can't hear any sound. Are you still talking?
          </div>
        )}

        <div className="mt-8 flex items-center justify-center gap-4">
          <button
            type="button"
            onClick={() => setMuted((value) => !value)}
            className="flex h-12 w-12 items-center justify-center rounded-full border border-slate-200 bg-white text-slate-800 shadow-sm transition hover:bg-slate-50 dark:border-white/10 dark:bg-white/10 dark:text-white dark:hover:bg-white/15"
            aria-label={muted ? "Unmute" : "Mute"}
          >
            {muted ? <MicOff size={19} /> : <Mic size={19} />}
          </button>
          <div className="flex h-12 items-center gap-2 rounded-full border border-[#1576FF]/20 bg-[#1576FF]/[0.08] px-4 text-xs font-medium text-[#1576FF] dark:bg-[#1576FF]/10 dark:text-[#8ab8ff]">
            <AudioLines size={17} /> {muted ? "Muted" : connected ? "Voice active" : "Connecting…"}
          </div>
          <button
            type="button"
            onClick={onClose}
            className="flex h-12 w-12 items-center justify-center rounded-full bg-rose-500 text-white shadow-lg transition hover:bg-rose-400"
            aria-label="End voice chat"
          >
            <PhoneOff size={19} />
          </button>
        </div>
      </div>
    </div>
  );
}

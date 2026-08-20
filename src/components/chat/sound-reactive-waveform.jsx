"use client";

import { useEffect, useMemo, useRef, useState } from "react";

/**
 * Continuously flowing microphone waveform.
 *
 * The line always travels right -> left. During silence, low idle dots keep
 * moving. Microphone energy changes the height of the bars that enter from
 * the right, so speech produces the larger peaks.
 */
export function SoundReactiveWaveform({
  active = true,
  bars = 42,
  minHeight = 3,
  maxHeight = 34,
  threshold = 0.035,
  silenceTimeoutMs = 20000,
  className = "",
  barClassName = "bg-current/60",
  onPermissionError,
  onSilenceChange,
}) {
  const baseline = useMemo(() => Array.from({ length: bars }, () => minHeight), [bars, minHeight]);
  const [levels, setLevels] = useState(baseline);
  const frameRef = useRef(null);
  const streamRef = useRef(null);
  const audioContextRef = useRef(null);
  const lastSoundAtRef = useRef(0);
  const silenceShownRef = useRef(false);

  useEffect(() => {
    setLevels(baseline);
  }, [baseline]);

  useEffect(() => {
    if (!active || typeof window === "undefined") {
      silenceShownRef.current = false;
      onSilenceChange?.(false);
      return undefined;
    }

    let cancelled = false;
    let currentRms = 0;
    let lastShift = 0;
    let idleStep = 0;
    lastSoundAtRef.current = performance.now();
    silenceShownRef.current = false;
    onSilenceChange?.(false);

    async function startMeter() {
      try {
        const stream = await navigator.mediaDevices?.getUserMedia?.({ audio: true });
        if (!stream || cancelled) {
          stream?.getTracks?.().forEach((track) => track.stop());
          return;
        }

        streamRef.current = stream;
        const AudioContext = window.AudioContext || window.webkitAudioContext;
        if (!AudioContext) return;

        const audioContext = new AudioContext();
        audioContextRef.current = audioContext;
        if (audioContext.state === "suspended") await audioContext.resume().catch(() => {});

        const analyser = audioContext.createAnalyser();
        analyser.fftSize = 256;
        analyser.smoothingTimeConstant = 0.76;
        const source = audioContext.createMediaStreamSource(stream);
        source.connect(analyser);
        const samples = new Uint8Array(analyser.fftSize);

        const readLevel = (timestamp) => {
          if (cancelled) return;

          analyser.getByteTimeDomainData(samples);
          let sum = 0;
          for (let index = 0; index < samples.length; index += 1) {
            const centered = (samples[index] - 128) / 128;
            sum += centered * centered;
          }
          currentRms = Math.sqrt(sum / samples.length);

          if (currentRms > threshold) {
            lastSoundAtRef.current = timestamp;
            if (silenceShownRef.current) {
              silenceShownRef.current = false;
              onSilenceChange?.(false);
            }
          } else if (
            !silenceShownRef.current
            && timestamp - lastSoundAtRef.current >= silenceTimeoutMs
          ) {
            silenceShownRef.current = true;
            onSilenceChange?.(true);
          }

          // The waveform never freezes: a new bar enters on the right every
          // ~58ms and all existing bars shift one position to the left.
          if (timestamp - lastShift >= 58) {
            lastShift = timestamp;
            idleStep += 1;

            const hasVoice = currentRms > threshold;
            const normalized = hasVoice
              ? Math.min(1, (currentRms - threshold) / 0.2)
              : 0;

            const idlePulse = minHeight + 0.7 + ((Math.sin(idleStep * 0.7) + 1) * 0.55);
            const voiceHeight = minHeight + 4 + normalized * (maxHeight - minHeight - 4);
            const nextHeight = Math.min(maxHeight, hasVoice ? voiceHeight : idlePulse);

            setLevels((current) => [...current.slice(1), nextHeight]);
          }

          frameRef.current = window.requestAnimationFrame(readLevel);
        };

        frameRef.current = window.requestAnimationFrame(readLevel);
      } catch (error) {
        onPermissionError?.(error);
      }
    }

    startMeter();

    return () => {
      cancelled = true;
      if (frameRef.current) window.cancelAnimationFrame(frameRef.current);
      streamRef.current?.getTracks?.().forEach((track) => track.stop());
      streamRef.current = null;
      audioContextRef.current?.close?.()?.catch?.(() => {});
      audioContextRef.current = null;
      silenceShownRef.current = false;
      onSilenceChange?.(false);
    };
  }, [active, maxHeight, minHeight, onPermissionError, onSilenceChange, silenceTimeoutMs, threshold]);

  return (
    <div className={`flex min-w-0 items-center justify-end gap-[3px] overflow-hidden ${className}`} aria-hidden="true">
      {levels.map((height, index) => (
        <span
          key={index}
          className={`w-[3px] shrink-0 rounded-full transition-[height,opacity] duration-75 ${barClassName}`}
          style={{
            height: `${height}px`,
            opacity: height <= minHeight + 2 ? 0.38 : 0.9,
          }}
        />
      ))}
    </div>
  );
}

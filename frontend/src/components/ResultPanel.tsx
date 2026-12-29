import { useEffect, useRef, useState } from "react";
import { synthesizeVoiceSummary } from "../api";
import { UI_COPY } from "../i18n";
import { AnalyzeResponse, RedFlagSignal, RiskLevel } from "../types";

interface ResultPanelProps {
  result: AnalyzeResponse;
  clientElapsedMs: number;
}

const RISK_STYLES: Record<
  RiskLevel,
  { border: string; badgeBg: string; dot: string; headingText: string }
> = {
  High: {
    border: "border-rose-500/60",
    badgeBg: "bg-rose-500/20 text-rose-200 border-rose-500/50",
    dot: "bg-rose-400",
    headingText: "text-rose-200",
  },
  Medium: {
    border: "border-amber-400/60",
    badgeBg: "bg-amber-400/20 text-amber-200 border-amber-400/50",
    dot: "bg-amber-400",
    headingText: "text-amber-200",
  },
  Low: {
    border: "border-sky-400/50",
    badgeBg: "bg-sky-500/20 text-sky-200 border-sky-400/40",
    dot: "bg-sky-300",
    headingText: "text-sky-200",
  },
};

const SIGNAL_STYLES: Record<RedFlagSignal, string> = {
  Urgency: "bg-amber-500/20 text-amber-200 border-amber-400/40",
  Impersonation: "bg-rose-500/20 text-rose-200 border-rose-400/40",
  Secrecy: "bg-purple-500/20 text-purple-200 border-purple-400/40",
  "Payment Demand": "bg-red-500/25 text-red-200 border-red-400/50",
  "Suspicious Link": "bg-orange-500/20 text-orange-200 border-orange-400/40",
};

export function ResultPanel({ result, clientElapsedMs }: ResultPanelProps) {
  const copy = UI_COPY[result.language];
  const style = RISK_STYLES[result.risk_level];
  const totalSeconds = (clientElapsedMs / 1000).toFixed(2);

  // On-demand voice state (never fetched automatically on render)
  const [isLoadingAudio, setIsLoadingAudio] = useState(false);
  const [audioUrl, setAudioUrl] = useState<string | null>(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [ttsTimingMs, setTtsTimingMs] = useState<number | null>(null);
  const [ttsError, setTtsError] = useState<string | null>(null);
  const audioRef = useRef<HTMLAudioElement | null>(null);

  // Reset audio state whenever a new analysis result arrives
  useEffect(() => {
    if (audioRef.current) {
      audioRef.current.pause();
    }
    setAudioUrl((prev) => {
      if (prev) URL.revokeObjectURL(prev);
      return null;
    });
    setIsPlaying(false);
    setIsLoadingAudio(false);
    setTtsTimingMs(null);
    setTtsError(null);
  }, [result.summary_text, result.language]);

  // Revoke object URL on unmount or replacement
  useEffect(() => {
    return () => {
      if (audioUrl) {
        URL.revokeObjectURL(audioUrl);
      }
    };
  }, [audioUrl]);

  const handleListenClick = async () => {
    setTtsError(null);

    // If audio is already generated in memory for this summary, toggle play/pause
    if (audioUrl && audioRef.current) {
      if (isPlaying) {
        audioRef.current.pause();
        setIsPlaying(false);
      } else {
        try {
          if (audioRef.current.ended) {
            audioRef.current.currentTime = 0;
          }
          await audioRef.current.play();
          setIsPlaying(true);
        } catch {
          setTtsError(copy.voiceErrorFallback);
        }
      }
      return;
    }

    // First tap: fetch spoken summary on demand from Cloud Text-to-Speech
    setIsLoadingAudio(true);
    try {
      const { audioBlob, serverElapsedMs, clientElapsedMs: ttsClientMs } =
        await synthesizeVoiceSummary({
          text: result.summary_text,
          language: result.language,
        });

      const nextUrl = URL.createObjectURL(audioBlob);
      setAudioUrl(nextUrl);
      setTtsTimingMs(serverElapsedMs ?? ttsClientMs);

      // Play once the audio element binds to the new Blob URL
      window.setTimeout(async () => {
        if (!audioRef.current) return;
        try {
          await audioRef.current.play();
          setIsPlaying(true);
        } catch {
          // If browser blocks programmatic play, native controls remain available
          setIsPlaying(false);
        }
      }, 0);
    } catch (err) {
      setTtsError(err instanceof Error ? err.message : copy.voiceErrorFallback);
    } finally {
      setIsLoadingAudio(false);
    }
  };

  const listenButtonLabel = isLoadingAudio
    ? copy.generatingVoiceBtn
    : isPlaying
    ? copy.pauseVoiceBtn
    : audioUrl
    ? copy.replayVoiceBtn
    : copy.listenBtn;

  return (
    <section
      aria-labelledby="result-verdict-heading"
      className={`rounded-2xl border ${style.border} bg-navy-900 p-4 sm:p-5 space-y-4 shadow-lg`}
    >
      {/* Risk Level Badge + Category + Observed Time */}
      <div className="space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <span
            className={`inline-flex items-center gap-2 rounded-full border px-3 py-1 text-xs font-bold uppercase tracking-wide ${style.badgeBg}`}
          >
            <span className={`h-2.5 w-2.5 rounded-full ${style.dot}`} aria-hidden="true" />
            {result.risk_level} Risk
          </span>

          <span className="rounded-lg bg-navy-950 px-2.5 py-1 text-xs text-slate-300 border border-navy-700">
            {copy.observedTimeLabel}:{" "}
            <strong className="text-white">{totalSeconds}s</strong>{" "}
            <span className="text-slate-400">
              ({copy.serverTimeShort} {result.response_time_ms} ms)
            </span>
          </span>
        </div>

        <div>
          <h2
            id="result-verdict-heading"
            className={`text-lg font-bold leading-snug ${style.headingText}`}
          >
            {copy.riskHeadings[result.risk_level]}
          </h2>
          <p className="mt-1 text-sm text-slate-300">
            <span className="text-slate-400">{copy.categoryLabel}: </span>
            <strong className="text-white">
              {copy.scamTypeLabels[result.scam_type]}
            </strong>
          </p>
        </div>
      </div>

      {/* Plain-Language Summary + On-Demand Listen Control */}
      <div className="rounded-xl bg-navy-950/90 border border-navy-700 p-3.5 space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h3 className="text-xs font-semibold uppercase tracking-wide text-amber-300">
            {copy.summaryHeading}
          </h3>

          <button
            type="button"
            disabled={isLoadingAudio}
            onClick={handleListenClick}
            className="min-h-[40px] inline-flex items-center gap-2 rounded-xl border border-amber-400/60 bg-amber-400/15 px-3.5 py-1.5 text-xs font-bold text-amber-200 hover:bg-amber-400/25 disabled:opacity-60 transition-colors focus:outline-none focus:ring-2 focus:ring-amber-400"
          >
            <span aria-hidden="true">{isPlaying ? "❚❚" : "▶"}</span>
            {listenButtonLabel}
          </button>
        </div>

        <p className="text-base leading-relaxed text-slate-100">
          {result.summary_text}
        </p>

        {!audioUrl && !ttsError && (
          <p className="text-xs text-slate-400">{copy.voiceOnDemandHint}</p>
        )}

        {audioUrl && (
          <div className="space-y-1.5 pt-1">
            <audio
              ref={audioRef}
              controls
              src={audioUrl}
              onPlay={() => setIsPlaying(true)}
              onPause={() => setIsPlaying(false)}
              onEnded={() => setIsPlaying(false)}
              className="w-full"
            />
            {ttsTimingMs !== null && (
              <p className="text-xs text-slate-400">
                {copy.voiceReadyLabel} ({ttsTimingMs} ms)
              </p>
            )}
          </div>
        )}

        {ttsError && (
          <p
            role="alert"
            className="rounded-lg border border-rose-500/40 bg-rose-950/40 px-3 py-2 text-xs text-rose-200"
          >
            {ttsError}
          </p>
        )}
      </div>

      {/* Optional Google Safe Browsing URL Check (plain text only — never clickable) */}
      {result.url_checks?.status === "checked" &&
        result.url_checks.checked_count > 0 &&
        (result.url_checks.flagged_urls.length > 0 ? (
          <div className="rounded-xl border border-rose-500/70 bg-rose-950/45 p-3.5 space-y-2.5">
            <h3 className="text-sm font-bold text-rose-200">
              {copy.safeBrowsingFlaggedTitle}
            </h3>
            <p className="text-xs text-rose-100/90">
              {copy.safeBrowsingFlaggedNote}
            </p>
            <ul className="space-y-2">
              {result.url_checks.flagged_urls.map((item, idx) => (
                <li
                  key={`${item.url}-${idx}`}
                  className="rounded-lg border border-rose-500/40 bg-navy-950/90 px-3 py-2 space-y-1"
                >
                  <code className="block break-all text-xs text-rose-200">
                    {item.url}
                  </code>
                  <div className="flex flex-wrap gap-1.5">
                    {item.threat_types.map((threat) => (
                      <span
                        key={threat}
                        className="rounded bg-rose-500/25 px-2 py-0.5 text-[11px] font-bold uppercase text-rose-200"
                      >
                        {threat}
                      </span>
                    ))}
                  </div>
                </li>
              ))}
            </ul>
          </div>
        ) : (
          <p className="rounded-xl border border-navy-700 bg-navy-950/70 px-3.5 py-2.5 text-xs leading-relaxed text-slate-300">
            {copy.safeBrowsingNoMatchNote} ({result.url_checks.checked_count})
          </p>
        ))}
        
      {/* Highlighted Red Flags */}
      <div className="space-y-2.5">
        <h3 className="text-sm font-semibold text-white">
          {copy.redFlagsHeading} ({result.red_flags.length})
        </h3>

        {result.red_flags.length === 0 ? (
          <p className="rounded-xl border border-navy-700 bg-navy-950/70 p-3.5 text-sm text-slate-300">
            {copy.noRedFlagsNote}
          </p>
        ) : (
          <ul className="space-y-2.5">
            {result.red_flags.map((flag, idx) => (
              <li
                key={`${flag.signal}-${idx}`}
                className="rounded-xl border border-navy-700 bg-navy-950/80 p-3.5 space-y-2"
              >
                <span
                  className={`inline-block rounded-md border px-2.5 py-0.5 text-xs font-semibold ${SIGNAL_STYLES[flag.signal]}`}
                >
                  {copy.signalLabels[flag.signal]}
                </span>
                <p className="rounded-lg bg-navy-900/90 px-3 py-2 text-xs sm:text-sm text-slate-200 border-l-2 border-amber-400/70">
                  <span className="text-slate-400">{copy.evidenceLabel}: </span>
                  &ldquo;{flag.evidence}&rdquo;
                </p>
                <p className="text-sm leading-snug text-slate-200">
                  {flag.why_it_matters}
                </p>
              </li>
            ))}
          </ul>
        )}
      </div>

      {/* AI Risk-Indicator Caveat */}
      <p className="rounded-xl border border-navy-700 bg-navy-950/60 px-3.5 py-2.5 text-xs leading-relaxed text-slate-300">
        {result.caveat}
      </p>
    </section>
  );
}
import { ChangeEvent, FormEvent, useEffect, useRef, useState } from "react";
import { UiStrings } from "../i18n";
import { InputMode } from "../types";

const MAX_UPLOAD_BYTES = 10 * 1024 * 1024;
const MAX_TEXT_CHARS = 8000;

interface MultimodalInputProps {
  copy: UiStrings;
  isSubmitting: boolean;
  onSubmit: (payload: { text?: string; file?: File | null }) => void;
}

export function MultimodalInput({
  copy,
  isSubmitting,
  onSubmit,
}: MultimodalInputProps) {
  const [mode, setMode] = useState<InputMode>("screenshot");
  const [text, setText] = useState("");
  const [screenshotFile, setScreenshotFile] = useState<File | null>(null);
  const [screenshotPreviewUrl, setScreenshotPreviewUrl] = useState<string | null>(null);

  const [audioFile, setAudioFile] = useState<File | null>(null);
  const [audioPreviewUrl, setAudioPreviewUrl] = useState<string | null>(null);

  const [isRecording, setIsRecording] = useState(false);
  const [recordingSeconds, setRecordingSeconds] = useState(0);
  const [localError, setLocalError] = useState<string | null>(null);

  const imageInputRef = useRef<HTMLInputElement | null>(null);
  const audioInputRef = useRef<HTMLInputElement | null>(null);
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const mediaStreamRef = useRef<MediaStream | null>(null);
  const chunksRef = useRef<Blob[]>([]);
  const timerRef = useRef<number | null>(null);

  const supportsRecording =
    typeof window !== "undefined" &&
    "MediaRecorder" in window &&
    !!navigator.mediaDevices?.getUserMedia;

  // Manage screenshot object URL lifecycle
  useEffect(() => {
    if (!screenshotFile) {
      setScreenshotPreviewUrl(null);
      return;
    }
    const url = URL.createObjectURL(screenshotFile);
    setScreenshotPreviewUrl(url);
    return () => URL.revokeObjectURL(url);
  }, [screenshotFile]);

  // Manage audio object URL lifecycle
  useEffect(() => {
    if (!audioFile) {
      setAudioPreviewUrl(null);
      return;
    }
    const url = URL.createObjectURL(audioFile);
    setAudioPreviewUrl(url);
    return () => URL.revokeObjectURL(url);
  }, [audioFile]);

  // Stop microphone streams on unmount
  useEffect(() => {
    return () => {
      if (timerRef.current) {
        window.clearInterval(timerRef.current);
      }
      mediaStreamRef.current?.getTracks().forEach((track) => track.stop());
    };
  }, []);

  const formatSeconds = (total: number) => {
    const mins = Math.floor(total / 60);
    const secs = total % 60;
    return `${String(mins).padStart(2, "0")}:${String(secs).padStart(2, "0")}`;
  };

  const handleScreenshotChange = (e: ChangeEvent<HTMLInputElement>) => {
    setLocalError(null);
    const chosen = e.target.files?.[0];
    if (!chosen) return;
    if (chosen.size > MAX_UPLOAD_BYTES) {
      setLocalError(copy.validationFileTooLarge);
      e.target.value = "";
      return;
    }
    setScreenshotFile(chosen);
  };

  const handleAudioFileChange = (e: ChangeEvent<HTMLInputElement>) => {
    setLocalError(null);
    const chosen = e.target.files?.[0];
    if (!chosen) return;
    if (chosen.size > MAX_UPLOAD_BYTES) {
      setLocalError(copy.validationFileTooLarge);
      e.target.value = "";
      return;
    }
    setAudioFile(chosen);
  };

  const startRecording = async () => {
    setLocalError(null);
    if (!supportsRecording) {
      setLocalError(copy.micUnsupported);
      return;
    }

    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      mediaStreamRef.current = stream;

      const preferredMime = MediaRecorder.isTypeSupported("audio/webm;codecs=opus")
        ? "audio/webm;codecs=opus"
        : MediaRecorder.isTypeSupported("audio/webm")
        ? "audio/webm"
        : "";

      const recorder = preferredMime
        ? new MediaRecorder(stream, { mimeType: preferredMime })
        : new MediaRecorder(stream);

      chunksRef.current = [];
      recorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          chunksRef.current.push(event.data);
        }
      };

      recorder.onstop = () => {
        const rawMime = recorder.mimeType || "audio/webm";
        const baseMime = rawMime.split(";")[0] || "audio/webm";
        const ext = baseMime.includes("mp4")
          ? "m4a"
          : baseMime.includes("ogg")
          ? "ogg"
          : "webm";

        const blob = new Blob(chunksRef.current, { type: baseMime });
        if (blob.size > MAX_UPLOAD_BYTES) {
          setLocalError(copy.validationFileTooLarge);
        } else if (blob.size > 0) {
          const recordedFile = new File([blob], `voice-note.${ext}`, {
            type: baseMime,
          });
          setAudioFile(recordedFile);
        }
        stream.getTracks().forEach((track) => track.stop());
        mediaStreamRef.current = null;
      };

      mediaRecorderRef.current = recorder;
      recorder.start();
      setRecordingSeconds(0);
      setIsRecording(true);
      timerRef.current = window.setInterval(() => {
        setRecordingSeconds((prev) => prev + 1);
      }, 1000);
    } catch {
      setLocalError(copy.micPermissionDenied);
    }
  };

  const stopRecording = () => {
    if (timerRef.current) {
      window.clearInterval(timerRef.current);
      timerRef.current = null;
    }
    if (mediaRecorderRef.current && mediaRecorderRef.current.state !== "inactive") {
      mediaRecorderRef.current.stop();
    }
    setIsRecording(false);
  };

  const handleModeSwitch = (nextMode: InputMode) => {
    if (isRecording) {
      stopRecording();
    }
    setLocalError(null);
    setMode(nextMode);
  };

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    setLocalError(null);

    if (isRecording) {
      stopRecording();
      return;
    }

    if (mode === "screenshot") {
      if (!screenshotFile) {
        setLocalError(copy.validationNeedInput);
        return;
      }
      onSubmit({ file: screenshotFile });
      return;
    }

    if (mode === "text") {
      if (!text.trim()) {
        setLocalError(copy.validationNeedInput);
        return;
      }
      onSubmit({ text: text.trim() });
      return;
    }

    if (!audioFile) {
      setLocalError(copy.validationNeedInput);
      return;
    }
    onSubmit({ file: audioFile });
  };

  const canSubmit =
    !isSubmitting &&
    !isRecording &&
    ((mode === "screenshot" && !!screenshotFile) ||
      (mode === "text" && text.trim().length > 0) ||
      (mode === "voice" && !!audioFile));

  return (
    <form
      onSubmit={handleSubmit}
      className="rounded-2xl border border-navy-700 bg-navy-900 p-4 sm:p-5 space-y-4 shadow-lg"
    >
      <div className="space-y-2.5">
        <h2 className="text-base font-semibold text-white">{copy.inputSectionTitle}</h2>

        {/* Mode selector tabs */}
        <div role="tablist" className="grid grid-cols-3 gap-1.5 rounded-xl bg-navy-950 p-1">
          {(
            [
              { id: "screenshot", label: copy.tabScreenshot },
              { id: "text", label: copy.tabText },
              { id: "voice", label: copy.tabVoice },
            ] as { id: InputMode; label: string }[]
          ).map((tab) => {
            const active = mode === tab.id;
            return (
              <button
                key={tab.id}
                type="button"
                role="tab"
                aria-selected={active}
                disabled={isSubmitting}
                onClick={() => handleModeSwitch(tab.id)}
                className={`min-h-[44px] rounded-lg px-2 py-2 text-sm font-medium transition-colors focus:outline-none focus:ring-2 focus:ring-amber-400 ${
                  active
                    ? "bg-navy-800 text-amber-300 border border-amber-400/40"
                    : "text-slate-300 hover:text-white"
                }`}
              >
                {tab.label}
              </button>
            );
          })}
        </div>
      </div>

      {/* Screenshot Panel */}
      {mode === "screenshot" && (
        <div className="space-y-3">
          <input
            ref={imageInputRef}
            type="file"
            accept="image/png,image/jpeg,image/webp"
            onChange={handleScreenshotChange}
            disabled={isSubmitting}
            className="sr-only"
            id="screenshot-upload-input"
          />

          {!screenshotFile ? (
            <div className="rounded-xl border-2 border-dashed border-navy-700 bg-navy-950/70 p-6 text-center space-y-3">
              <p className="text-sm text-slate-200">{copy.screenshotPrompt}</p>
              <p className="text-xs text-slate-400">{copy.screenshotHint}</p>
              <button
                type="button"
                disabled={isSubmitting}
                onClick={() => imageInputRef.current?.click()}
                className="min-h-[44px] inline-flex items-center justify-center rounded-xl border border-amber-400/60 bg-navy-800 px-5 py-2.5 text-sm font-semibold text-amber-300 hover:bg-navy-700 transition-colors"
              >
                {copy.chooseScreenshotBtn}
              </button>
            </div>
          ) : (
            <div className="rounded-xl border border-navy-700 bg-navy-950 p-3 space-y-3">
              {screenshotPreviewUrl && (
                <img
                  src={screenshotPreviewUrl}
                  alt="Selected screenshot preview"
                  className="max-h-64 w-full rounded-lg object-contain bg-black/30"
                />
              )}
              <div className="flex items-center justify-between gap-2 text-xs text-slate-300">
                <span className="truncate">{screenshotFile.name}</span>
                <div className="flex shrink-0 gap-2">
                  <button
                    type="button"
                    disabled={isSubmitting}
                    onClick={() => imageInputRef.current?.click()}
                    className="rounded-lg border border-navy-700 px-3 py-1.5 text-xs font-medium text-slate-200 hover:bg-navy-800"
                  >
                    {copy.replaceFileBtn}
                  </button>
                  <button
                    type="button"
                    disabled={isSubmitting}
                    onClick={() => {
                      setScreenshotFile(null);
                      if (imageInputRef.current) imageInputRef.current.value = "";
                    }}
                    className="rounded-lg border border-rose-500/40 px-3 py-1.5 text-xs font-medium text-rose-300 hover:bg-rose-950/40"
                  >
                    {copy.removeFileBtn}
                  </button>
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Text Panel */}
      {mode === "text" && (
        <div className="space-y-2">
          <label htmlFor="scam-text-input" className="block text-sm text-slate-200">
            {copy.textLabel}
          </label>
          <textarea
            id="scam-text-input"
            rows={5}
            maxLength={MAX_TEXT_CHARS}
            disabled={isSubmitting}
            value={text}
            onChange={(e) => {
              setLocalError(null);
              setText(e.target.value);
            }}
            placeholder={copy.textPlaceholder}
            className="w-full rounded-xl border border-navy-700 bg-navy-950 p-3.5 text-base text-white placeholder:text-slate-500 focus:border-amber-400 focus:outline-none focus:ring-2 focus:ring-amber-400/30"
          />
          <p className="text-right text-xs text-slate-400">
            {text.length} / {MAX_TEXT_CHARS} {copy.charsCount}
          </p>
        </div>
      )}

      {/* Voice Note Panel */}
      {mode === "voice" && (
        <div className="space-y-3">
          <input
            ref={audioInputRef}
            type="file"
            accept="audio/mpeg,audio/mp3,audio/wav,audio/ogg,audio/webm,audio/mp4,audio/m4a,audio/aac"
            onChange={handleAudioFileChange}
            disabled={isSubmitting || isRecording}
            className="sr-only"
            id="voice-upload-input"
          />

          <div className="rounded-xl border-2 border-dashed border-navy-700 bg-navy-950/70 p-5 text-center space-y-3">
            <p className="text-sm text-slate-200">{copy.voiceUploadPrompt}</p>
            <p className="text-xs text-slate-400">{copy.voiceHint}</p>

            <div className="flex flex-col sm:flex-row items-center justify-center gap-3 pt-1">
              <button
                type="button"
                disabled={isSubmitting || isRecording}
                onClick={() => audioInputRef.current?.click()}
                className="min-h-[44px] w-full sm:w-auto rounded-xl border border-amber-400/60 bg-navy-800 px-4 py-2.5 text-sm font-semibold text-amber-300 hover:bg-navy-700 disabled:opacity-50"
              >
                {copy.chooseAudioBtn}
              </button>

              <span className="text-xs uppercase tracking-wide text-slate-400">
                {copy.orDivider}
              </span>

              {!isRecording ? (
                <button
                  type="button"
                  disabled={isSubmitting || !supportsRecording}
                  onClick={startRecording}
                  className="min-h-[44px] w-full sm:w-auto rounded-xl border border-navy-700 bg-navy-800 px-4 py-2.5 text-sm font-semibold text-white hover:bg-navy-700 disabled:opacity-50"
                >
                  {copy.startRecordingBtn}
                </button>
              ) : (
                <button
                  type="button"
                  onClick={stopRecording}
                  className="min-h-[44px] w-full sm:w-auto rounded-xl bg-rose-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-rose-500"
                >
                  {copy.stopRecordingBtn} ({formatSeconds(recordingSeconds)})
                </button>
              )}
            </div>

            {isRecording && (
              <p className="text-xs font-medium text-rose-300 animate-pulse">
                {copy.recordingInProgress} {formatSeconds(recordingSeconds)}
              </p>
            )}
            {!supportsRecording && (
              <p className="text-xs text-slate-400">{copy.micUnsupported}</p>
            )}
          </div>

          {audioFile && audioPreviewUrl && (
            <div className="rounded-xl border border-navy-700 bg-navy-950 p-3 space-y-2.5">
              <audio controls src={audioPreviewUrl} className="w-full" />
              <div className="flex items-center justify-between gap-2 text-xs text-slate-300">
                <span className="truncate">{audioFile.name}</span>
                <button
                  type="button"
                  disabled={isSubmitting}
                  onClick={() => {
                    setAudioFile(null);
                    if (audioInputRef.current) audioInputRef.current.value = "";
                  }}
                  className="rounded-lg border border-rose-500/40 px-3 py-1.5 text-xs font-medium text-rose-300 hover:bg-rose-950/40"
                >
                  {copy.removeFileBtn}
                </button>
              </div>
            </div>
          )}
        </div>
      )}

      {localError && (
        <div
          role="alert"
          className="rounded-xl border border-rose-500/50 bg-rose-950/40 px-3.5 py-2.5 text-sm text-rose-200"
        >
          {localError}
        </div>
      )}

      <div className="space-y-2 pt-1">
        <button
          type="submit"
          disabled={!canSubmit}
          className="min-h-[48px] w-full rounded-xl bg-amber-400 px-5 py-3 text-base font-bold text-navy-950 shadow transition-colors hover:bg-amber-300 disabled:cursor-not-allowed disabled:bg-navy-700 disabled:text-slate-400"
        >
          {isSubmitting ? copy.checkingBtn : copy.checkMessageBtn}
        </button>

        {isSubmitting && (
          <p className="text-center text-xs text-amber-200/90" aria-live="polite">
            {copy.loadingNote}
          </p>
        )}
      </div>
    </form>
  );
}
import { useEffect, useRef, useState } from "react";
import { analyzeSubmission } from "./api";
import { ActionComplaintPanel } from "./components/ActionComplaintPanel";
import { LanguageSelector } from "./components/LanguageSelector";
import { MultimodalInput } from "./components/MultimodalInput";
import { PreUploadDisclosure } from "./components/PreUploadDisclosure";
import { ResultPanel } from "./components/ResultPanel";
import { UI_COPY } from "./i18n";
import { AnalyzeResponse, LanguageCode } from "./types";

export default function App() {
  const [language, setLanguage] = useState<LanguageCode>("en");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [apiError, setApiError] = useState<string | null>(null);
  const [lastResult, setLastResult] = useState<{
    response: AnalyzeResponse;
    clientElapsedMs: number;
  } | null>(null);

  const topRef = useRef<HTMLDivElement | null>(null);
  const resultRef = useRef<HTMLDivElement | null>(null);

  const copy = UI_COPY[language];

  useEffect(() => {
    if (lastResult) {
      resultRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }, [lastResult]);

  const handleAnalyze = async (payload: { text?: string; file?: File | null }) => {
    setApiError(null);
    setLastResult(null);
    setIsSubmitting(true);

    try {
      const { data, clientElapsedMs } = await analyzeSubmission({
        language,
        text: payload.text,
        file: payload.file,
      });
      setLastResult({ response: data, clientElapsedMs });
    } catch (err) {
      setApiError(
        err instanceof Error
          ? err.message
          : "Could not complete the risk check right now. Please try again."
      );
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleReset = () => {
    setLastResult(null);
    setApiError(null);
    topRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
  };

  return (
    <div ref={topRef} className="min-h-screen bg-navy-950 text-slate-100">
      <div className="mx-auto flex max-w-xl flex-col gap-4 px-4 py-5 sm:py-7">
        {/* Header + Language Toggle */}
        <header className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-xs font-bold uppercase tracking-widest text-amber-400">
              ScamShield
            </p>
            <p className="text-sm text-slate-300 mt-0.5">{copy.brandSubline}</p>
          </div>
          <LanguageSelector
            value={language}
            label={copy.languageLabel}
            disabled={isSubmitting}
            onChange={(nextLang) => {
              setLanguage(nextLang);
              setApiError(null);
            }}
          />
        </header>

        {/* Pre-Upload Privacy Disclosure — strictly BEFORE upload controls */}
        <PreUploadDisclosure copy={copy} />

        {/* Multimodal Upload & Text-First Results */}
        <main className="space-y-4">
          <MultimodalInput
            copy={copy}
            isSubmitting={isSubmitting}
            onSubmit={handleAnalyze}
          />

          {apiError && (
            <div
              role="alert"
              className="rounded-2xl border border-rose-500/50 bg-rose-950/40 p-4 text-sm text-rose-200"
            >
              {apiError}
            </div>
          )}

          {lastResult && (
            <div ref={resultRef} className="space-y-4">
              <ResultPanel
                result={lastResult.response}
                clientElapsedMs={lastResult.clientElapsedMs}
              />
              <ActionComplaintPanel
                result={lastResult.response}
                onReset={handleReset}
              />
            </div>
          )}
        </main>

        <footer className="pt-2 text-center text-xs text-slate-400">
          {copy.footerRule}
        </footer>
      </div>
    </div>
  );
}
import { useEffect, useState } from "react";
import { UI_COPY } from "../i18n";
import { AnalyzeResponse } from "../types";

interface ActionComplaintPanelProps {
  result: AnalyzeResponse;
  onReset: () => void;
}

function formatComplaintDraft(raw: string): string {
  // Convert single-line pipe-delimited drafts into readable lines for pasting
  if (!raw.includes("\n") && raw.includes(" | ")) {
    return raw
      .split(/\s*\|\s*/)
      .map((line) => line.trim())
      .filter(Boolean)
      .join("\n");
  }
  return raw.trim();
}

export function ActionComplaintPanel({
  result,
  onReset,
}: ActionComplaintPanelProps) {
  const copy = UI_COPY[result.language];
  const [checkedSteps, setCheckedSteps] = useState<boolean[]>([]);
  const [copyStatus, setCopyStatus] = useState<"idle" | "copied" | "failed">("idle");

  const formattedDraft = formatComplaintDraft(result.complaint_draft);

  useEffect(() => {
    setCheckedSteps(result.next_steps.map(() => false));
    setCopyStatus("idle");
  }, [result]);

  const toggleStep = (index: number) => {
    setCheckedSteps((prev) =>
      prev.map((val, idx) => (idx === index ? !val : val))
    );
  };

  const handleCopyDraft = async () => {
    try {
      if (navigator.clipboard?.writeText) {
        await navigator.clipboard.writeText(formattedDraft);
      } else {
        const temp = document.createElement("textarea");
        temp.value = formattedDraft;
        temp.setAttribute("readonly", "");
        temp.style.position = "absolute";
        temp.style.left = "-9999px";
        document.body.appendChild(temp);
        temp.select();
        const ok = document.execCommand("copy");
        document.body.removeChild(temp);
        if (!ok) {
          throw new Error("Copy failed");
        }
      }
      setCopyStatus("copied");
      window.setTimeout(() => setCopyStatus("idle"), 3000);
    } catch {
      setCopyStatus("failed");
    }
  };

  return (
    <section
      aria-labelledby="action-panel-heading"
      className="rounded-2xl border border-navy-700 bg-navy-900 p-4 sm:p-5 space-y-5 shadow-lg"
    >
      {/* Pause, Verify, Report Checklist */}
      <div className="space-y-2.5">
        <div>
          <h2
            id="action-panel-heading"
            className="text-base font-bold text-white"
          >
            {copy.actionSectionHeading}
          </h2>
          <p className="text-xs text-slate-400">{copy.actionSectionSubline}</p>
        </div>

        <ol className="space-y-2">
          {result.next_steps.map((step, index) => {
            const done = checkedSteps[index] ?? false;
            return (
              <li key={index}>
                <label className="flex cursor-pointer items-start gap-3 rounded-xl border border-navy-700 bg-navy-950/80 p-3 hover:border-amber-400/40 transition-colors">
                  <input
                    type="checkbox"
                    checked={done}
                    onChange={() => toggleStep(index)}
                    className="mt-1 h-4 w-4 shrink-0 rounded border-navy-700 accent-amber-400"
                  />
                  <span
                    className={`text-sm leading-snug ${
                      done ? "line-through text-slate-400" : "text-slate-100"
                    }`}
                  >
                    <strong className="text-amber-300 mr-1.5">{index + 1}.</strong>
                    {step}
                  </span>
                </label>
              </li>
            );
          })}
        </ol>
      </div>

      {/* Already Paid? Call 1930 Prominent Prompt */}
      <div className="rounded-xl border border-rose-500/50 bg-rose-950/35 p-4 space-y-3">
        <div className="space-y-1">
          <h3 className="text-sm font-bold text-rose-200">
            {copy.alreadyPaidHeading}
          </h3>
          <p className="text-sm leading-snug text-rose-100/90">
            {result.already_paid_guidance}
          </p>
        </div>

        <div className="flex flex-col sm:flex-row gap-2.5">
          <a
            href="tel:1930"
            className="min-h-[46px] flex-1 inline-flex items-center justify-center rounded-xl bg-rose-600 px-4 py-2.5 text-sm font-bold text-white shadow hover:bg-rose-500 transition-colors"
          >
            {copy.call1930Btn}
          </a>
          <a
            href="https://cybercrime.gov.in"
            target="_blank"
            rel="noopener noreferrer"
            className="min-h-[46px] flex-1 inline-flex items-center justify-center rounded-xl border border-rose-300/40 bg-navy-950/70 px-4 py-2.5 text-sm font-semibold text-rose-100 hover:bg-navy-900 transition-colors"
          >
            {copy.openPortalBtn}
          </a>
        </div>
      </div>

      {/* Copyable Masked Complaint Draft */}
      <div className="space-y-2.5">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h3 className="text-sm font-semibold text-white">
            {copy.complaintHeading}
          </h3>
          <button
            type="button"
            onClick={handleCopyDraft}
            className={`min-h-[40px] rounded-xl px-4 py-2 text-xs font-bold transition-colors ${
              copyStatus === "copied"
                ? "bg-emerald-500 text-navy-950"
                : "bg-amber-400 text-navy-950 hover:bg-amber-300"
            }`}
          >
            {copyStatus === "copied" ? copy.copiedDraftBtn : copy.copyDraftBtn}
          </button>
        </div>

        <p className="text-xs text-slate-400">{copy.complaintMaskingNote}</p>
        {result.pii_masking && (
          <p className="text-[11px] text-slate-400">
            Masking:{" "}
            <span className="font-semibold text-slate-200">
              {result.pii_masking.provider === "cloud_sdp"
                ? "Google Cloud SDP"
                : "Local Pattern Masking"}
            </span>
          </p>
        )}
        <pre className="max-h-72 overflow-y-auto whitespace-pre-wrap break-words rounded-xl border border-navy-700 bg-navy-950 p-3.5 font-sans text-sm leading-relaxed text-slate-200 select-all">
          {formattedDraft}
        </pre>

        {copyStatus === "failed" && (
          <p role="alert" className="text-xs text-rose-300">
            {copy.copyFailedNote}
          </p>
        )}
      </div>

      {/* Reset Action */}
      <div className="pt-1">
        <button
          type="button"
          onClick={onReset}
          className="min-h-[44px] w-full rounded-xl border border-navy-700 bg-navy-950 px-4 py-2.5 text-sm font-semibold text-slate-200 hover:bg-navy-800 transition-colors"
        >
          {copy.newCheckBtn}
        </button>
      </div>
    </section>
  );
}
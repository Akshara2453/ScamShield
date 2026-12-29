import { UiStrings } from "../i18n";

interface PreUploadDisclosureProps {
  copy: UiStrings;
}

export function PreUploadDisclosure({ copy }: PreUploadDisclosureProps) {
  return (
    <section
      aria-labelledby="privacy-disclosure-heading"
      className="rounded-2xl border border-amber-400/35 bg-navy-900/95 p-4 shadow-sm"
    >
      <div className="flex items-start gap-3">
        <span
          aria-hidden="true"
          className="mt-0.5 flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-amber-400/20 text-amber-300 text-xs font-bold"
        >
          i
        </span>
        <div className="space-y-2">
          <h2
            id="privacy-disclosure-heading"
            className="text-sm font-semibold text-amber-300"
          >
            {copy.disclosureTitle}
          </h2>
          <ul className="space-y-1.5 text-sm leading-snug text-slate-200 list-disc pl-4">
            {copy.disclosurePoints.map((point, index) => (
              <li key={index}>{point}</li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  );
}
import { LANGUAGE_OPTIONS } from "../i18n";
import { LanguageCode } from "../types";

interface LanguageSelectorProps {
  value: LanguageCode;
  label: string;
  disabled?: boolean;
  onChange: (lang: LanguageCode) => void;
}

export function LanguageSelector({
  value,
  label,
  disabled = false,
  onChange,
}: LanguageSelectorProps) {
  return (
    <div role="radiogroup" aria-label={label} className="inline-flex rounded-xl bg-navy-900 p-1 border border-navy-700">
      {LANGUAGE_OPTIONS.map((opt) => {
        const active = opt.code === value;
        return (
          <button
            key={opt.code}
            type="button"
            role="radio"
            aria-checked={active}
            disabled={disabled}
            onClick={() => onChange(opt.code)}
            className={`min-h-[40px] px-3 py-1.5 rounded-lg text-sm font-semibold transition-colors focus:outline-none focus:ring-2 focus:ring-amber-400 ${
              active
                ? "bg-amber-400 text-navy-950 shadow-sm"
                : "text-slate-300 hover:text-white"
            } ${disabled ? "opacity-60 cursor-not-allowed" : ""}`}
          >
            {opt.nativeLabel}
          </button>
        );
      })}
    </div>
  );
}
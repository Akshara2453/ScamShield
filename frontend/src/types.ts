export type LanguageCode = "en" | "hi" | "te";

export type InputMode = "screenshot" | "text" | "voice";

export type RiskLevel = "High" | "Medium" | "Low";

export type ScamType =
  | "Digital Arrest"
  | "Fake KYC"
  | "UPI Payment Trap"
  | "Investment Offer"
  | "Other"
  | "None Detected";

export type RedFlagSignal =
  | "Urgency"
  | "Impersonation"
  | "Secrecy"
  | "Payment Demand"
  | "Suspicious Link";

export interface RedFlag {
  signal: RedFlagSignal;
  evidence: string;
  why_it_matters: string;
}

export interface AnalyzeResponse {
  language: LanguageCode;
  risk_level: RiskLevel;
  scam_type: ScamType;
  red_flags: RedFlag[];
  summary_text: string;
  next_steps: string[];
  already_paid_guidance: string;
  complaint_draft: string;
  caveat: string;
  response_time_ms: number;
}

export interface FlaggedUrl {
  url: string;
  threat_types: string[];
}

export interface UrlCheckSummary {
  status: "no_urls" | "checked" | "disabled" | "error";
  checked_count: number;
  flagged_urls: FlaggedUrl[];
}
export interface PiiMaskingSummary {
  provider: "cloud_sdp" | "local_fallback";
  masked_items_count: number;
}

export interface AnalyzeResponse {
  language: LanguageCode;
  risk_level: RiskLevel;
  scam_type: ScamType;
  red_flags: RedFlag[];
  summary_text: string;
  next_steps: string[];
  already_paid_guidance: string;
  complaint_draft: string;
  caveat: string;
  response_time_ms: number;
  url_checks?: UrlCheckSummary;
  pii_masking?: PiiMaskingSummary;
}
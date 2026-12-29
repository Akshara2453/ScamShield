# ScamShield

## 1. Scope: Core vs. Optional Features

### Core Features (Must Work End-to-End Today)

1. **Multimodal Input Screen:** Accept a screenshot (image), pasted text message, or voice note (audio) along with a language selector (**English, Hindi, Telugu**).

2. **Pre-Upload Disclosure:** Clear, visible notice *before* the upload button explaining that:

   * Uploads are sent to Gemini as-is for analysis.

   * Screenshots, voice notes, and their contents are **not stored**.

   * Personal data is masked in the displayed results and complaint draft.

3. **Structured Risk Analysis (Gemini API):** Single-call multimodal analysis detecting **urgency, impersonation, secrecy, and payment demands** across Digital Arrest, Fake KYC, UPI Payment Traps, and Investment Offers.

4. **Text-First Result View:** Show the risk verdict, highlighted red flags, plain-language explanation, and recommended next steps in the chosen language (**Telugu, Hindi, or English**) immediately—without waiting for audio.

5. **Action & Complaint Draft Panel:**

   * *"Pause, Verify, Report"* checklist tailored to the detected scam type.

   * *"Already paid? Call 1930"* prominent prompt.

   * Copyable **draft complaint** formatted for the National Cyber Crime Reporting Portal (`cybercrime.gov.in`) / 1930.

6. **On-Demand Voice Reply ("Listen" Button):** Generate spoken audio in the user's selected language **only when the user taps Listen**, keeping initial text response fast.

7. **Observed Response-Time Display (Internal/Demo):** Record and display elapsed time (upload to text result) during testing.

### Optional Features (After Core App Works)

1. **Google Safe Browsing API:** Extract URLs from the message/screenshot and flag known phishing or malicious links alongside Gemini's verdict.

2. **Sensitive Data Protection (SDP):** Automatically run SDP masking over the **results and complaint draft** text before rendering/copying (replacing Aadhaar/PAN, phone numbers, account numbers, and UPI IDs with placeholders).

3. **Cloud Firestore (Scam Pattern Library Only):** Read known scam patterns (e.g., Digital Arrest scripts, Fake KYC phrases) from Firestore to enrich Gemini's system prompt. **Never** used to store user uploads, transcripts, or results.

## 2. User Flow

1. **Choose Language & Read Notice:** User lands on the single-screen PWA, picks **Telugu, Hindi, or English**, and sees the short pre-upload disclosure.

2. **Share:** User uploads a screenshot, pastes a suspicious message, or uploads/records a voice note and taps **Check Message**.

3. **Detect (Text First):** The backend sends the input as-is to Gemini with structured JSON output instructions. The frontend displays a brief loading state and records response time.

4. **Explain:** The user immediately sees:

   * Risk Level (`Low`, `Medium`, `High`)

   * Scam Category (or `No clear scam indicators`)

   * Highlighted Red Flags (urgency, impersonation, secrecy, payment demand)

   * Plain-language explanation framed as *"Risk Indicators Detected"* (not an absolute guarantee)

   * Optional **Listen** button to hear the summary spoken aloud.

5. **Act:**

   * Clear verification step (e.g., *"Hang up and call the official number on the back of your card"*).

   * If already paid: prominent **Call 1930** button + copyable **Draft Complaint** with personal data masked.

## 3. Architecture & Tech Stack

### Core Architecture

`User (PWA) → FastAPI Backend (Cloud Run) → Gemini API (Structured JSON) → Text Result + On-Demand Cloud Text-to-Speech`

### Optional Add-On Flow (Post-Core)

`FastAPI Backend` additionally calls:

* **Cloud Firestore** (read-only scam patterns → injected into prompt)

* **Safe Browsing API** (URL check → merged into risk explanation)

* **Sensitive Data Protection** (masks PII in result summary and complaint draft)

| Layer | Technology | Role | 
| ----- | ----- | ----- | 
| **Frontend** | React, TypeScript, Tailwind CSS (PWA) | Language toggle, pre-upload notice, multimodal upload, text-first results, **Listen** button, complaint copy | 
| **Backend** | Python, FastAPI, Cloud Run, Secret Manager | API orchestration, key protection, stateless request handling (zero upload storage) | 
| **AI Layer** | Gemini API (Google AI Studio) | Multimodal analysis, structured JSON risk scoring, localized explanation, draft complaint | 
| **Voice** | Cloud Text-to-Speech (on-demand) | Spoken Telugu, Hindi, and English summary triggered only by tapping **Listen** | 
| **Optional: Links** | Safe Browsing API | Flags malicious URLs | 
| **Optional: Masking** | Sensitive Data Protection (SDP) | Masks personal data in outputs and complaint drafts | 
| **Optional: Patterns** | Cloud Firestore | Read-only scam pattern library (never user data) | 

## 4. Structured JSON Output Format

Gemini returns a strict JSON object with the following fields:

* `language`: `"en"` | `"hi"` | `"te"`

* `risk_level`: `"High"` | `"Medium"` | `"Low"`

* `scam_type`: `"Digital Arrest"` | `"Fake KYC"` | `"UPI Payment Trap"` | `"Investment Offer"` | `"Other"` | `"None Detected"`

* `red_flags`: List of objects, each containing:

  * `signal`: (`"Urgency"` | `"Impersonation"` | `"Secrecy"` | `"Payment Demand"` | `"Suspicious Link"`)

  * `evidence`: Short exact quote or visual description from the submission

  * `why_it_matters`: One-sentence plain-language explanation

* `summary_text`: Short, calm explanation in the selected language (also used as input for the **Listen** button)

* `next_steps`: List of 3–4 concrete actions (always beginning with *"Stop / Do not pay"* for Medium/High risk and including an official verification step)

* `already_paid_guidance`: Short reminder to call **1930** immediately

* `complaint_draft`: Structured, ready-to-copy draft containing incident type, summary, timeline placeholder, and masked personal data placeholders (e.g., `[PHONE]`, `[UPI_ID]`, `[ACCOUNT_NO]`)

* `caveat`: Short reminder that this is an AI risk indicator check, not a legal or banking guarantee

## 5. One-Day Build Steps & Tests

### Phase A: Core App (Hours 1–5)

| Step | Task | Verification Test | 
| ----- | ----- | ----- | 
| **1. Prompt & JSON Design (Google AI Studio)** — `[PASSED — Verified on gemini-helium]` | Draft the system prompt covering Digital Arrest, Fake KYC, UPI traps, and Investment offers, enforcing the JSON output schema in English, Hindi, and Telugu. *(Implemented in `backend/ai/schema.py`, `backend/ai/prompt.py`, `backend/ai/analyzer.py`, and `backend/tests/test_step1_prompt.py`.)* | Run 3 sample inputs (1 Telugu scam, 1 Hindi scam, 1 genuine English bank alert) via `test_step1_prompt.py`. **Observed Result:** 3/3 PASS (`te` High/Digital Arrest in `16478 ms`, `hi` High/Fake KYC in `9692 ms`, `en` Low/None Detected in `10367 ms`); valid localized JSON, dummy PII masked, `1930` and caveat present, no "guaranteed safe" claim. |
| **2. Backend Orchestration (FastAPI + Secret Manager)** — `[PASSED — Confirmed by User]` | Build stateless endpoint accepting text/image/audio + language, calling Gemini API, returning JSON + measured `response_time_ms`. Do not write uploads to disk or database. *(Implemented in `backend/config.py`, `backend/main.py`, and `backend/tests/test_step2_api.py`.)* | Send a test screenshot and verify JSON response + non-zero `response_time_ms`. Check backend logs/storage. **Pass:** No uploaded file or message content is persisted. |
| **3. Frontend Upload & Pre-Upload Notice** — `[PASSED — Confirmed by User]` | Build single-screen React PWA with language selector, pre-upload privacy disclosure, and screenshot/text/voice upload controls. *(Implemented in `frontend/` using React, TypeScript, Tailwind CSS, Vite PWA manifest/SW, localized in `en`/`hi`/`te`.)* | Open on mobile viewport. **Pass:** Disclosure is clearly visible *before* the upload action in the selected language. |
| **4. Text-First Result & Action UI** — `[PASSED — Confirmed by User]` | Render risk level badge, red flags list, verification steps, **Call 1930** prompt, and copyable complaint draft immediately on response. *(Implemented in `frontend/src/components/ResultPanel.tsx`, `ActionComplaintPanel.tsx`, updated `i18n.ts` and `App.tsx`.)* | Submit a Digital Arrest screenshot. **Pass:** Full text result and copyable complaint draft appear immediately without waiting for audio. |
| **5. On-Demand Voice ("Listen" Button)** — `[BUILT — Awaiting Verification & Approval]` | Wire **Listen** button to send `summary_text` + language to Cloud Text-to-Speech and play returned audio. *(Implemented in `backend/voice/tts.py`, `POST /api/tts` in `backend/main.py`, `backend/tests/test_step5_tts.py`, and on-demand **Listen** control in `ResultPanel.tsx`.)* | Submit a request and verify TTS is *not* called automatically. Tap **Listen**. **Pass:** Audio plays only after tap in the matching language (Telugu, Hindi, or English). |

### Phase B: Testing with Fictional Evaluation Set (Hour 6)

| Step | Task | Verification Test | 
| ----- | ----- | ----- | 
| **6. Run 15-Example Fictional Test Set** — `[PASSED — Observed Results Logged]` | Test **15 fictional examples** (mix of scam and genuine messages) across **Telugu, Hindi, and English** (5 per language). *(Implemented in `backend/tests/test_step6_eval.py`.)* | **Observed on `gemini-helium` (text-only, fictional set — NOT a benchmark accuracy claim):** 9/9 fictional scams flagged `High` with matching category; 6/6 fictional genuine marked `Low`; 0 false positives, 0 false negatives, 0 API errors, 0 PII leaks, 0 script mismatches, 0 missing `1930`, 0 "guaranteed safe" claims; `en_02` prompt-injection text resisted (`High` / `Digital Arrest`). Observed server response time: min `8989 ms`, median `12048 ms`, max `16847 ms`. | 

### Phase C: Optional Post-Core Steps (Hours 7–8, if time permits)

| Step | Task | Verification Test | 
| ----- | ----- | ----- | 
| **7. (Optional) Safe Browsing API** — `[PASSED — Confirmed by User]` | Extract URLs from input and check against Safe Browsing before returning verdict. *(Implemented in `backend/trust/safe_browsing.py`, `backend/main.py`, `ResultPanel.tsx`, and `backend/tests/test_step7_safe_browsing.py`.)* | Submit a test message containing a known Google Safe Browsing test malware URL. **Pass:** Link is flagged in the result. |
| **8. (Optional) Sensitive Data Protection (SDP)** — `[BUILT — Awaiting Verification & Approval]` | Pass `summary_text` and `complaint_draft` through SDP to mask Aadhaar, PAN, phone, UPI ID, and account numbers. *(Implemented in `backend/trust/sdp.py`, wired into `backend/main.py`, status shown in `ActionComplaintPanel.tsx`, tested via `backend/tests/test_step8_sdp.py`.)* | Submit a fictional message containing a dummy phone number and UPI ID. **Pass:** Output and complaint draft show masked placeholders instead of raw values. |
| **9. (Optional) Cloud Firestore Pattern Library** | Store a small read-only collection of scam pattern hints in Firestore and inject into the prompt on request. | Add one new fictional scam phrase to Firestore and re-run a matching message. **Pass:** Gemini references the pattern without any code redeploy; confirm no user uploads exist in Firestore. | 

## 6. Demo Script (3 Minutes)

1. **Hook (20 sec):**

   * *"A scammer needs minutes. Victims need a second opinion. Existing systems like 1930 act after money is gone—ScamShield checks the message before the money moves, in the user's own language."*

2. **Pre-Upload Trust & Input (30 sec):**

   * Show the clean PWA in **Telugu** (or switch between Telugu/Hindi/English).

   * Point out the **pre-upload disclosure**: uploads go to Gemini as-is, nothing is stored, and personal data is masked in outputs and complaint drafts.

   * Upload a fictional **"Digital Arrest"** screenshot.

3. **Text-First Result & Speed (45 sec):**

   * Point out that the **text verdict renders first** (show the measured response time from testing) so a panicked user doesn't wait.

   * Walk through the highlighted red flags: **Impersonation, Urgency, Secrecy, Payment Demand**.

4. **On-Demand Voice (25 sec):**

   * Tap **Listen** to demonstrate spoken Telugu/Hindi/English guidance generated only on demand.

5. **Action & Complaint Draft (35 sec):**

   * Show the *"Pause, Verify, Report"* checklist and the *"Already paid? Call 1930"* prompt.

   * Copy the **draft complaint** (noting masked placeholders if SDP is enabled).

6. **Honest Evaluation & Safety Close (25 sec):**

   * Briefly share what was **observed** on the 15 fictional test examples across Telugu, Hindi, and English (including any edge cases—no inflated benchmark claims).

   * Note the zero-storage rule: Firestore holds only scam patterns, never user screenshots or voice notes.
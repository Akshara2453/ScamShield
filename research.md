# ScamShield Finance — Research Brief

## 1. The Problem

Cyber-enabled financial fraud in India operates at high speed and relies on psychological manipulation—**urgency, impersonation, secrecy, and payment demands**—leaving victims only minutes to decide before funds move irreversibly. Existing enforcement and recovery mechanisms are largely **reactive** (acting *after* a transaction occurs). ScamShield targets the intervention gap: **"check the message BEFORE the money moves, in the user's own language."**

### Deck Statistics & Verification Status

| Metric (from `ScamShield.pdf`) | Deck Value | Verification Status | Notes & Source | 
| ----- | ----- | ----- | ----- | 
| Reported lost to cyber fraud in India (2025) | ₹22,495 Cr | **Verified** | Matches MHA/I4C 2025 provisional data cited in press ([ThePrint](https://theprint.in/india/cybercrime-saw-24-spike-in-2025-indians-lost-rs-22495-crore-mainly-in-investment-scams/2859930/), [PIB](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2301973&lang=2&reg=48)). Note: MHA flags its figures as dynamic. | 
| Cyber fraud complaints in India (2025) | 28.15 lakh | **Verified** | Matches total cybercrime complaints recorded in 2025, up from 22.68 lakh in 2024 ([ThePrint](https://theprint.in/india/cybercrime-saw-24-spike-in-2025-indians-lost-rs-22495-crore-mainly-in-investment-scams/2859930/)). *Nuance:* Parliamentary replies also cite **24,02,579** specifically as *financial-fraud* complaints in 2025 ([GetNyay / Rajya Sabha PRID 2226441](https://getnyay.in/data/cyber-fraud)). | 
| Reported lost in Telangana (Jan–Sep 2026) | ₹881.72 Cr | **Verified** | Reported by the Telangana Cyber Security Bureau (TGCSB), down 20% from ₹1,104.42 Cr in Jan–Sep 2025 ([The New Indian Express](https://www.newindianexpress.com/states/telangana/2026/Nov/02/cybercrime-losses-in-telangana-dip-20-per-cent), [Siasat](https://www.siasat.com/telangana-cybercrime-losses-fall-to-rs-881-crore-in-9-months-3568403/)). | 

### Why Recovery Alone Isn't Enough

* Between FY 2023–24 and FY 2025–26, out of over ₹56,087 Cr reported lost, roughly **16.2%** (₹9,079 Cr) was marked as lien and only **~0.37%** (₹206 Cr) was refunded ([GetNyay](https://getnyay.in/data/cyber-fraud)).

* Only **~3.0%** of National Cyber Crime Reporting Portal (NCRP) complaints convert into formal police FIRs (2021–2025 aggregates) ([GetNyay](https://getnyay.in/data/cyber-fraud)).

## 2. Target Users

Based on the deck's emphasis on **Telugu, Hindi, and English** text + voice replies and simple 4-step UX (*Share → Detect → Explain → Act*), ScamShield serves users who are most vulnerable during high-panic moments or who prefer non-English/voice-first interfaces:

1. **Senior Citizens (High-Value Targets)**

   * In 2025, senior citizens filed **1,03,488** financial-fraud complaints totaling **₹4,005.12 Cr**—an average loss of **₹3,87,013 per complaint**, far higher than the national average of ₹93,629 ([GetNyay](https://getnyay.in/data/cyber-fraud)).

   * Highly susceptible to "digital arrest" intimidation and fake KYC calls; strongly benefit from spoken voice explanations in their native language.

2. **Women & Household Financial Decision-Makers**

   * Filed **4,63,114** financial-fraud complaints in 2025 totaling **₹3,764.51 Cr** (average ₹81,287 per complaint) ([GetNyay](https://getnyay.in/data/cyber-fraud)).

3. **Regional-Language & Tier-2/3 Smartphone Users**

   * Users comfortable with WhatsApp, UPI, and voice notes in **Telugu or Hindi** who may struggle with English-only banking warnings or complex cybercrime reporting portals.

4. **Family "Second Opinion" Helpers (Secondary Users)**

   * Adult children or trusted relatives who often receive forwarded screenshots from panicked parents asking, *"Is this real?"*

> **Unverified Assumption:** The deck assumes users in panic will voluntarily open a Progressive Web App (PWA), upload a screenshot/voice note, and wait for an AI verdict *before* paying. Behavioural adoption during high-stress coercion (e.g., live video calls during digital arrests) is **unverified** and requires user testing.

## 3. Common Scam Types in India (Deck Scope vs. National Data)

The ScamShield deck specifically highlights four scam categories:

| Scam Type (in Deck) | How It Works | National Share / Data | 
| ----- | ----- | ----- | 
| **Investment Offers ("Too-good-to-be-true")** | Fake stock tips, WhatsApp/Telegram trading groups, guaranteed high-return crypto/IPO apps. | **>75% of total money lost** and **35% of reported cases** in India in 2025 ([ThePrint](https://theprint.in/india/cybercrime-saw-24-spike-in-2025-indians-lost-rs-22495-crore-mainly-in-investment-scams/2859930/)). | 
| **Digital Arrest** | Scammers impersonate police, CBI, ED, or customs via video call, claim the victim's parcel/Aadhaar is linked to crime, demand secrecy, and coerce transfers. | **9% of total money lost** and **6% of reported cases** in India in 2025 ([ThePrint](https://theprint.in/india/cybercrime-saw-24-spike-in-2025-indians-lost-rs-22495-crore-mainly-in-investment-scams/2859930/)). | 
| **Fake KYC** | Urgent SMS/WhatsApp claiming a bank account, SIM, or electricity connection will be blocked unless the user clicks a phishing link or installs a remote-access app. | *No claim made about share of all fraud.* | 
| **UPI Payment Traps** | Fake collect requests, malicious QR codes ("scan to receive money"), or spoofed payment screenshots. | *No claim made about share of all fraud.* | 

*Note on Omitted High-Volume Scam:* **Sextortion** accounted for **19% of reported cases** (4% of money lost) in 2025 ([ThePrint](https://theprint.in/india/cybercrime-saw-24-spike-in-2025-indians-lost-rs-22495-crore-mainly-in-investment-scams/2859930/)), though it is not explicitly listed in ScamShield's deck.

## 4. Existing Solutions & Gaps

| Solution / Initiative | What It Does | Key Gaps ScamShield Aims to Fill | 
| ----- | ----- | ----- | 
| **Helpline 1930 & NCRP (`cybercrime.gov.in`)** | MHA/I4C's post-fraud reporting and bank-account freeze mechanism (saved >₹7,130 Cr to Dec 2025; >₹11,158 Cr to June 2026) ([GetNyay](https://getnyay.in/data/cyber-fraud)). | **Reactive:** Activated *after* money is lost. Complex forms in English/Hindi create friction for panicked or regional-language users. ScamShield adds pre-payment checks + a **draft complaint** generator. | 
| **Sanchar Saathi / Chakshu Portal (DoT)** | Allows citizens to report suspected fraud calls, SMS, and WhatsApp messages. | **Reporting-focused, not real-time coaching:** Does not analyze screenshots/voice notes to give the user an immediate, plain-language risk verdict and spoken guidance. | 
| **TGCSB / Police Awareness Campaigns** | Regional outreach such as *"Pause. Think. Verify."* and *"Fraud ka Fullstop"* (24,886 programmes in Telangana up to Oct 2026) ([Siasat](https://www.siasat.com/telangana-cybercrime-losses-fall-to-rs-881-crore-in-9-months-3568403/)). | **Static education:** Hard to recall during high-adrenaline panic. ScamShield operationalizes *"Pause. Think. Verify."* at the moment of doubt. | 
| **Banking / UPI Warnings & Safe Browsing** | Pop-up warnings on UPI apps, SMS headers, and browser link checks. | **Siloed:** Cannot inspect cross-channel social engineering (e.g., a WhatsApp voice note paired with a fake police ID screenshot). | 

## 5. Privacy, Safety & Design Decisions

ScamShield's architecture (Page 3) uses **React PWA → FastAPI on Cloud Run → Gemini API (structured JSON) + Google Safe Browsing + Sensitive Data Protection (SDP) + Cloud Firestore + Cloud Text-to-Speech**. Because users upload screenshots, messages, and voice notes—which frequently contain **Aadhaar/PAN numbers, bank account details, UPI IDs, phone numbers, and family photos**—the following decisions govern the build:

1. **Data Flow & Personal Data Masking (Decided)**

   * Uploads are sent to the **Gemini API** for analysis as they are.

   * **Sensitive Data Protection (SDP)** masks personal data in the **displayed results and generated complaint draft**.

   * Users are **explicitly informed before they upload** that their submission goes to Gemini for analysis and that personal data is masked in the outputs.

2. **Data Retention (Decided)**

   * ScamShield **does not store** user screenshots, voice notes, or their contents.

   * **Cloud Firestore** is used **only** for the scam pattern library.

3. **DPDP Act 2023 & DPDP Rules 2025 Compliance**

   * Under India's **Digital Personal Data Protection (DPDP) Act, 2023** and the **DPDP Rules, 2025** (phased rollout toward full compliance by May 2027), collecting digital personal data requires clear, itemized **consent notices**, strict purpose limitation, data erasure upon consent withdrawal, and breach reporting ([MeitY PDF](https://www.meity.gov.in/static/uploads/2024/06/2bf1f0e9f04e6fb4f8fef35e82c42aa5.pdf), [EY India](https://www.ey.com/en_in/insights/cybersecurity/decoding-the-digital-personal-data-protection-act-2023)).

   * Processing regional-language screenshots means the pre-upload disclosure and consent notice should also be available in **Telugu and Hindi**.

4. **AI False Negatives & False Positives**

   * **False Negative (High Safety Risk):** If Gemini labels a sophisticated scam as "Low Risk," a victim may proceed with the payment with *increased* false confidence.

   * **False Positive:** Flagging legitimate bank/government alerts as scams causes alarm and erodes trust.

   * **Mitigation:** Frame verdicts as *"Risk Indicators Detected"* rather than absolute guarantees, and always include official verification steps (e.g., call the bank's official number on the back of your card).

5. **Prompt Injection & Adversarial Inputs**

   * Scammers could embed hidden instructions inside screenshots or messages to manipulate Gemini's JSON risk score (*unverified vulnerability until red-teamed*).

6. **Speed & Voice Synthesis (Decided)**

   * To minimize wait time during high-panic moments, ScamShield **shows the text result first** and generates voice via Cloud Text-to-Speech **only when the user taps Listen**.

   * End-to-end **response time will be measured during testing** rather than claimed upfront.

## 6. Evaluation Plan & Open Questions

* **No Benchmark Accuracy Claims (Decided):** ScamShield makes **no claims** about benchmark accuracy figures.

* **Fictional Test Set (Decided):** Create and run a test set of **15 fictional examples** (a mix of **scam and genuine** messages) across **Telugu, Hindi, and English**, and report **only what we observe** (including false positives, false negatives, and measured response times).

* **Remaining Open Item:** Red-teaming for prompt injection embedded inside screenshots or text messages.
import { LanguageCode, RedFlagSignal, RiskLevel, ScamType } from "./types";

export interface UiStrings {
  brandSubline: string;
  languageLabel: string;
  disclosureTitle: string;
  disclosurePoints: [string, string, string];
  inputSectionTitle: string;
  tabScreenshot: string;
  tabText: string;
  tabVoice: string;
  screenshotPrompt: string;
  screenshotHint: string;
  chooseScreenshotBtn: string;
  replaceFileBtn: string;
  removeFileBtn: string;
  textLabel: string;
  textPlaceholder: string;
  charsCount: string;
  voiceUploadPrompt: string;
  voiceHint: string;
  chooseAudioBtn: string;
  orDivider: string;
  startRecordingBtn: string;
  stopRecordingBtn: string;
  recordingInProgress: string;
  micUnsupported: string;
  micPermissionDenied: string;
  checkMessageBtn: string;
  checkingBtn: string;
  loadingNote: string;
  validationNeedInput: string;
  validationFileTooLarge: string;
  // Step 4: Result & Action UI
  resultHeading: string;
  riskHeadings: Record<RiskLevel, string>;
  scamTypeLabels: Record<ScamType, string>;
  signalLabels: Record<RedFlagSignal, string>;
  categoryLabel: string;
  observedTimeLabel: string;
  serverTimeShort: string;
  summaryHeading: string;
  redFlagsHeading: string;
  noRedFlagsNote: string;
  evidenceLabel: string;
  actionSectionHeading: string;
  actionSectionSubline: string;
  alreadyPaidHeading: string;
  call1930Btn: string;
  openPortalBtn: string;
  complaintHeading: string;
  complaintMaskingNote: string;
  copyDraftBtn: string;
  copiedDraftBtn: string;
  copyFailedNote: string;
  newCheckBtn: string;
  footerRule: string;
  // Step 5: On-Demand Voice ("Listen" Button)
  listenBtn: string;
  generatingVoiceBtn: string;
  pauseVoiceBtn: string;
  replayVoiceBtn: string;
  voiceOnDemandHint: string;
  voiceReadyLabel: string;
  voiceErrorFallback: string;
  // Step 7: Safe Browsing Link Check
  safeBrowsingFlaggedTitle: string;
  safeBrowsingFlaggedNote: string;
  safeBrowsingNoMatchNote: string;
}

export const LANGUAGE_OPTIONS: { code: LanguageCode; nativeLabel: string }[] = [
  { code: "en", nativeLabel: "English" },
  { code: "hi", nativeLabel: "हिन्दी" },
  { code: "te", nativeLabel: "తెలుగు" },
];

export const UI_COPY: Record<LanguageCode, UiStrings> = {
  en: {
    brandSubline: "Check the message before the money moves.",
    languageLabel: "Choose language",
    disclosureTitle: "Before you upload — Privacy Notice",
    disclosurePoints: [
      "Your screenshot, message, or voice note is sent to Gemini as-is to check for scam risk indicators.",
      "ScamShield does not store your screenshots, voice notes, or message contents.",
      "Personal details (phone numbers, UPI IDs, account numbers) are masked in the displayed results and complaint draft.",
    ],
    inputSectionTitle: "Share what looks suspicious",
    tabScreenshot: "Screenshot",
    tabText: "Message Text",
    tabVoice: "Voice Note",
    screenshotPrompt: "Upload a screenshot of the SMS, WhatsApp chat, or payment screen",
    screenshotHint: "PNG, JPG, or WebP · Max 10 MB",
    chooseScreenshotBtn: "Choose Screenshot",
    replaceFileBtn: "Change",
    removeFileBtn: "Remove",
    textLabel: "Paste the suspicious SMS, WhatsApp message, or call script",
    textPlaceholder:
      'Example: "Your bank KYC will be blocked today. Click this link and enter OTP..."',
    charsCount: "characters",
    voiceUploadPrompt: "Upload a voice note or record one below",
    voiceHint: "MP3, WAV, M4A, OGG, or WebM · Max 10 MB",
    chooseAudioBtn: "Upload Voice Note",
    orDivider: "or",
    startRecordingBtn: "Record Voice Note",
    stopRecordingBtn: "Stop Recording",
    recordingInProgress: "Recording...",
    micUnsupported:
      "Voice recording is not supported in this browser. Please upload an audio file instead.",
    micPermissionDenied:
      "Microphone access was blocked. Allow microphone permission or upload an audio file.",
    checkMessageBtn: "Check Message",
    checkingBtn: "Checking for scam indicators...",
    loadingNote: "Reviewing risk indicators. Please pause before making any payment.",
    validationNeedInput:
      "Please upload a screenshot, paste a message, or add a voice note first.",
    validationFileTooLarge:
      "File exceeds the 10 MB limit. Please select a smaller file.",
    resultHeading: "Risk Indicator Result",
    riskHeadings: {
      High: "High Risk Indicators Detected",
      Medium: "Medium Risk Indicators Detected",
      Low: "Low Risk — No Clear Scam Indicators",
    },
    scamTypeLabels: {
      "Digital Arrest": "Digital Arrest",
      "Fake KYC": "Fake KYC",
      "UPI Payment Trap": "UPI Payment Trap",
      "Investment Offer": "Investment Offer",
      Other: "Other Suspicious Pattern",
      "None Detected": "No clear scam indicators",
    },
    signalLabels: {
      Urgency: "Urgency",
      Impersonation: "Impersonation",
      Secrecy: "Secrecy",
      "Payment Demand": "Payment Demand",
      "Suspicious Link": "Suspicious Link",
    },
    categoryLabel: "Pattern",
    observedTimeLabel: "Observed response time",
    serverTimeShort: "server",
    summaryHeading: "What we spotted",
    redFlagsHeading: "Highlighted Red Flags",
    noRedFlagsNote:
      "No common manipulation signals (urgency, impersonation, secrecy, payment demand, or suspicious link) were spotted. Still verify directly through official channels.",
    evidenceLabel: "In message",
    actionSectionHeading: "Pause, Verify, Report",
    actionSectionSubline: "Tap each step as you complete it.",
    alreadyPaidHeading: "Already paid or shared OTP / UPI PIN?",
    call1930Btn: "Call 1930 Now",
    openPortalBtn: "Open cybercrime.gov.in",
    complaintHeading: "Draft Complaint (for 1930 / cybercrime.gov.in)",
    complaintMaskingNote:
      "Personal details are masked with placeholders like [PHONE], [UPI_ID], and [ACCOUNT_NO]. Fill in your real details only on the official portal.",
    copyDraftBtn: "Copy Complaint Draft",
    copiedDraftBtn: "Copied to Clipboard",
    copyFailedNote: "Could not copy automatically. Please select and copy the text above.",
    newCheckBtn: "Check Another Message",
    footerRule: "AI risk-indicator check only — never a guarantee of safety.",
    listenBtn: "Listen",
    generatingVoiceBtn: "Generating voice...",
    pauseVoiceBtn: "Pause",
    replayVoiceBtn: "Listen Again",
    voiceOnDemandHint: "Tap Listen to hear this summary aloud in English.",
    voiceReadyLabel: "Voice generated on demand",
    voiceErrorFallback:
      "Could not play voice reply right now. You can still follow the written guidance above.",
    safeBrowsingFlaggedTitle: "Unsafe Link Flagged (Google Safe Browsing)",
    safeBrowsingFlaggedNote:
      "Do NOT tap or open this link. It matched a known threat list.",
    safeBrowsingNoMatchNote:
      "Link check: no known threat matched in Google Safe Browsing. Brand-new phishing links may not be listed yet — still avoid unexpected links.",
  },
  hi: {
    brandSubline: "पैसे भेजने से पहले संदेश की जांच करें।",
    languageLabel: "भाषा चुनें",
    disclosureTitle: "अपलोड करने से पहले — गोपनीयता सूचना",
    disclosurePoints: [
      "धोखाधड़ी के जोखिम संकेतों की जांच के लिए आपका स्क्रीनशॉट, संदेश या वॉइस नोट जैसा है वैसा ही Gemini को भेजा जाता है।",
      "ScamShield आपके स्क्रीनशॉट, वॉइस नोट या संदेश की सामग्री को सेव (स्टोर) नहीं करता है।",
      "दिखाए गए परिणाम और शिकायत ड्राफ्ट में व्यक्तिगत जानकारी (फोन नंबर, UPI ID, खाता संख्या) छिपा (मास्क) दी जाती है।",
    ],
    inputSectionTitle: "संदिग्ध संदेश साझा करें",
    tabScreenshot: "स्क्रीनशॉट",
    tabText: "मैसेज टेक्स्ट",
    tabVoice: "वॉइस नोट",
    screenshotPrompt: "SMS, WhatsApp चैट या पेमेंट स्क्रीन का स्क्रीनशॉट अपलोड करें",
    screenshotHint: "PNG, JPG या WebP · अधिकतम 10 MB",
    chooseScreenshotBtn: "स्क्रीनशॉट चुनें",
    replaceFileBtn: "बदलें",
    removeFileBtn: "हटाएं",
    textLabel: "संदिग्ध SMS, WhatsApp संदेश या कॉल की बात यहाँ पेस्ट करें",
    textPlaceholder:
      'उदाहरण: "आपका बैंक KYC आज बंद हो जाएगा। इस लिंक पर क्लिक करें और OTP दर्ज करें..."',
    charsCount: "अक्षर",
    voiceUploadPrompt: "वॉइस नोट अपलोड करें या नीचे रिकॉर्ड करें",
    voiceHint: "MP3, WAV, M4A, OGG या WebM · अधिकतम 10 MB",
    chooseAudioBtn: "वॉइस नोट अपलोड करें",
    orDivider: "या",
    startRecordingBtn: "वॉइस नोट रिकॉर्ड करें",
    stopRecordingBtn: "रिकॉर्डिंग रोकें",
    recordingInProgress: "रिकॉर्डिंग जारी है...",
    micUnsupported:
      "इस ब्राउज़र में वॉइस रिकॉर्डिंग उपलब्ध नहीं है। कृपया ऑडियो फ़ाइल अपलोड करें।",
    micPermissionDenied:
      "माइक्रोफ़ोन की अनुमति नहीं मिली। कृपया अनुमति दें या ऑडियो फ़ाइल अपलोड करें।",
    checkMessageBtn: "संदेश जांचें",
    checkingBtn: "धोखाधड़ी के संकेतों की जांच हो रही है...",
    loadingNote: "जोखिम संकेतों की जांच चल रही है। कृपया अभी कोई भुगतान न करें।",
    validationNeedInput:
      "कृपया पहले स्क्रीनशॉट अपलोड करें, संदेश पेस्ट करें या वॉइस नोट जोड़ें।",
    validationFileTooLarge: "फ़ाइल 10 MB से बड़ी है। कृपया छोटी फ़ाइल चुनें।",
    resultHeading: "जोखिम संकेत परिणाम",
    riskHeadings: {
      High: "उच्च जोखिम के संकेत मिले (High Risk)",
      Medium: "मध्यम जोखिम के संकेत मिले (Medium Risk)",
      Low: "कम जोखिम — कोई स्पष्ट धोखाधड़ी संकेत नहीं",
    },
    scamTypeLabels: {
      "Digital Arrest": "डिजिटल अरेस्ट (Digital Arrest)",
      "Fake KYC": "नकली KYC (Fake KYC)",
      "UPI Payment Trap": "UPI पेमेंट जाल",
      "Investment Offer": "निवेश ऑफर (Investment Offer)",
      Other: "अन्य संदिग्ध पैटर्न",
      "None Detected": "कोई स्पष्ट धोखाधड़ी संकेत नहीं",
    },
    signalLabels: {
      Urgency: "जल्दबाज़ी / दबाव",
      Impersonation: "नकली पहचान",
      Secrecy: "गुप्त रखने का दबाव",
      "Payment Demand": "पैसे / OTP की मांग",
      "Suspicious Link": "संदिग्ध लिंक",
    },
    categoryLabel: "श्रेणी",
    observedTimeLabel: "देखा गया प्रतिक्रिया समय",
    serverTimeShort: "सर्वर",
    summaryHeading: "संदेश में क्या दिखा",
    redFlagsHeading: "प्रमुख चेतावनी संकेत (Red Flags)",
    noRedFlagsNote:
      "इस संदेश में जल्दबाज़ी, नकली पहचान, गोपनीयता, भुगतान मांग या संदिग्ध लिंक जैसे आम संकेत नहीं मिले। फिर भी आधिकारिक माध्यम से जांच जरूर करें।",
    evidenceLabel: "संदेश में",
    actionSectionHeading: "रुकें, जांचें, रिपोर्ट करें",
    actionSectionSubline: "पूरा होने पर हर कदम पर टिक करें।",
    alreadyPaidHeading: "क्या आपने पहले ही पैसे भेज दिए या OTP / UPI PIN बता दिया?",
    call1930Btn: "अभी 1930 पर कॉल करें",
    openPortalBtn: "cybercrime.gov.in खोलें",
    complaintHeading: "शिकायत ड्राफ्ट (1930 / cybercrime.gov.in के लिए)",
    complaintMaskingNote:
      "व्यक्तिगत जानकारी [PHONE], [UPI_ID] और [ACCOUNT_NO] जैसे प्लेसहोल्डर से छिपाई गई है। असली विवरण केवल आधिकारिक पोर्टल पर भरें।",
    copyDraftBtn: "शिकायत ड्राफ्ट कॉपी करें",
    copiedDraftBtn: "कॉपी हो गया",
    copyFailedNote: "स्वतः कॉपी नहीं हो सका। कृपया ऊपर का टेक्स्ट चुनकर कॉपी करें।",
    newCheckBtn: "दूसरा संदेश जांचें",
    footerRule: "यह केवल AI जोखिम-संकेत जांच है — सुरक्षा की गारंटी नहीं।",
    listenBtn: "सुनें (Listen)",
    generatingVoiceBtn: "आवाज़ तैयार हो रही है...",
    pauseVoiceBtn: "रोकें",
    replayVoiceBtn: "फिर से सुनें",
    voiceOnDemandHint: "यह सारांश हिंदी में सुनने के लिए 'सुनें' पर टैप करें।",
    voiceReadyLabel: "आवाज़ तैयार है",
    voiceErrorFallback:
      "अभी ऑडियो नहीं चलाया जा सका। आप ऊपर दिया गया लिखित मार्गदर्शन पढ़ सकते हैं।",
    safeBrowsingFlaggedTitle: "असुरक्षित लिंक चिह्नित (Google Safe Browsing)",
    safeBrowsingFlaggedNote:
      "इस लिंक पर क्लिक न करें और न ही इसे खोलें। यह ज्ञात खतरे की सूची से मेल खाता है।",
    safeBrowsingNoMatchNote:
      "लिंक जांच: Google Safe Browsing में कोई ज्ञात खतरा नहीं मिला। नए फ़िशिंग लिंक सूची में नहीं हो सकते — अनजान लिंक खोलने से बचें।",
  },
  te: {
    brandSubline: "డబ్బు పంపే ముందే సందేశాన్ని తనిఖీ చేయండి.",
    languageLabel: "భాషను ఎంచుకోండి",
    disclosureTitle: "అప్‌లోడ్ చేసే ముందు — గోప్యతా సమాచారం",
    disclosurePoints: [
      "మోసపు ప్రమాద సంకేతాలను తనిఖీ చేయడానికి మీ స్క్రీన్‌షాట్, సందేశం లేదా వాయిస్ నోట్ ఉన్నది ఉన్నట్లుగా Gemini కు పంపబడుతుంది.",
      "ScamShield మీ స్క్రీన్‌షాట్‌లు, వాయిస్ నోట్‌లు లేదా సందేశాల వివరాలను ఎక్కడా స్టోర్ చేయదు.",
      "చూపించే ఫలితాలు మరియు ఫిర్యాదు డ్రాఫ్ట్‌లో మీ వ్యక్తిగత వివరాలు (ఫోన్ నంబర్, UPI ID, ఖాతా నంబర్) మాస్క్ చేయబడతాయి.",
    ],
    inputSectionTitle: "అనుమానాస్పద సందేశాన్ని పంచుకోండి",
    tabScreenshot: "స్క్రీన్‌షాట్",
    tabText: "మెసేజ్ టెక్స్ట్",
    tabVoice: "వాయిస్ నోట్",
    screenshotPrompt:
      "SMS, WhatsApp చాట్ లేదా పేమెంట్ స్క్రీన్ యొక్క స్క్రీన్‌షాట్ అప్‌లోడ్ చేయండి",
    screenshotHint: "PNG, JPG లేదా WebP · గరిష్టం 10 MB",
    chooseScreenshotBtn: "స్క్రీన్‌షాట్ ఎంచుకోండి",
    replaceFileBtn: "మార్చండి",
    removeFileBtn: "తొలగించండి",
    textLabel:
      "అనుమానాస్పద SMS, WhatsApp సందేశం లేదా కాల్ వివరాలను ఇక్కడ పేస్ట్ చేయండి",
    textPlaceholder:
      'ఉదాహరణ: "మీ బ్యాంక్ KYC ఈరోజే బ్లాక్ అవుతుంది. ఈ లింక్ క్లిక్ చేసి OTP నమోదు చేయండి..."',
    charsCount: "అక్షరాలు",
    voiceUploadPrompt: "వాయిస్ నోట్ అప్‌లోడ్ చేయండి లేదా కింద రికార్డ్ చేయండి",
    voiceHint: "MP3, WAV, M4A, OGG లేదా WebM · గరిష్టం 10 MB",
    chooseAudioBtn: "వాయిస్ నోట్ అప్‌లోడ్ చేయండి",
    orDivider: "లేదా",
    startRecordingBtn: "వాయిస్ నోట్ రికార్డ్ చేయండి",
    stopRecordingBtn: "రికార్డింగ్ ఆపండి",
    recordingInProgress: "రికార్డింగ్ జరుగుతోంది...",
    micUnsupported:
      "ఈ బ్రౌజర్‌లో వాయిస్ రికార్డింగ్ సపోర్ట్ లేదు. దయచేసి ఆడియో ఫైల్ అప్‌లోడ్ చేయండి.",
    micPermissionDenied:
      "మైక్రోఫోన్ అనుమతి నిరాకరించబడింది. అనుమతి ఇవ్వండి లేదా ఆడియో ఫైల్ అప్‌లోడ్ చేయండి.",
    checkMessageBtn: "సందేశాన్ని తనిఖీ చేయండి",
    checkingBtn: "మోసపు సంకేతాలను తనిఖీ చేస్తున్నాము...",
    loadingNote:
      "ప్రమాద సంకేతాలను పరిశీలిస్తున్నాము. దయచేసి ఇప్పుడు ఎలాంటి డబ్బు పంపకండి.",
    validationNeedInput:
      "దయచేసి ముందుగా స్క్రీన్‌షాట్ అప్‌లోడ్ చేయండి, మెసేజ్ పేస్ట్ చేయండి లేదా వాయిస్ నోట్ జోడించండి.",
    validationFileTooLarge:
      "ఫైల్ 10 MB పరిమితిని మించింది. దయచేసి చిన్న ఫైల్ ఎంచుకోండి.",
    resultHeading: "ప్రమాద సంకేతాల ఫలితం",
    riskHeadings: {
      High: "అధిక ప్రమాద సంకేతాలు కనిపించాయి (High Risk)",
      Medium: "మధ్యస్థ ప్రమాద సంకేతాలు కనిపించాయి (Medium Risk)",
      Low: "తక్కువ ప్రమాదం — స్పష్టమైన మోసపు సంకేతాలు లేవు",
    },
    scamTypeLabels: {
      "Digital Arrest": "డిజిటల్ అరెస్ట్ (Digital Arrest)",
      "Fake KYC": "నకిలీ KYC (Fake KYC)",
      "UPI Payment Trap": "UPI పేమెంట్ వల",
      "Investment Offer": "పెట్టుబడి ఆఫర్ (Investment Offer)",
      Other: "ఇతర అనుమానాస్పద నమూనా",
      "None Detected": "స్పష్టమైన మోసపు సంకేతాలు లేవు",
    },
    signalLabels: {
      Urgency: "తొందరపాటు / ఒత్తిడి",
      Impersonation: "నకిలీ అధికారి నటన",
      Secrecy: "రహస్యంగా ఉంచమనడం",
      "Payment Demand": "డబ్బు / OTP డిమాండ్",
      "Suspicious Link": "అనుమానాస్పద లింక్",
    },
    categoryLabel: "వర్గం",
    observedTimeLabel: "నమోదైన స్పందన సమయం",
    serverTimeShort: "సర్వర్",
    summaryHeading: "మేము గుర్తించిన అంశాలు",
    redFlagsHeading: "ముఖ్య హెచ్చరిక సంకేతాలు (Red Flags)",
    noRedFlagsNote:
      "ఈ సందేశంలో తొందరపాటు, నకిలీ అధికారి నటన, రహస్యం, డబ్బు డిమాండ్ లేదా అనుమానాస్పద లింక్ వంటి సంకేతాలు కనిపించలేదు. అయినా అధికారిక మార్గాల ద్వారా తప్పక ధృవీకరించుకోండి.",
    evidenceLabel: "సందేశంలో",
    actionSectionHeading: "ఆగండి, ధృవీకరించండి, రిపోర్ట్ చేయండి",
    actionSectionSubline: "పూర్తి చేసిన ప్రతి అడుగుపై టిక్ చేయండి.",
    alreadyPaidHeading: "ఇప్పటికే డబ్బు పంపారా లేదా OTP / UPI PIN పంచుకున్నారా?",
    call1930Btn: "ఇప్పుడే 1930 కు కాల్ చేయండి",
    openPortalBtn: "cybercrime.gov.in తెరవండి",
    complaintHeading: "ఫిర్యాదు డ్రాఫ్ట్ (1930 / cybercrime.gov.in కోసం)",
    complaintMaskingNote:
      "వ్యక్తిగత వివరాలు [PHONE], [UPI_ID], [ACCOUNT_NO] వంటి ప్లేస్‌హోల్డర్లతో మాస్క్ చేయబడ్డాయి. అసలు వివరాలను అధికారిక పోర్టల్‌లో మాత్రమే నమోదు చేయండి.",
    copyDraftBtn: "ఫిర్యాదు డ్రాఫ్ట్ కాపీ చేయండి",
    copiedDraftBtn: "కాపీ చేయబడింది",
    copyFailedNote:
      "ఆటోమేటిక్‌గా కాపీ కాలేదు. దయచేసి పై టెక్స్ట్‌ను ఎంచుకుని కాపీ చేయండి.",
    newCheckBtn: "మరొక సందేశాన్ని తనిఖీ చేయండి",
    footerRule: "ఇది AI ప్రమాద-సంకేత తనిఖీ మాత్రమే — భద్రతకు హామీ కాదు.",
    listenBtn: "వినండి (Listen)",
    generatingVoiceBtn: "వాయిస్ సిద్ధమవుతోంది...",
    pauseVoiceBtn: "పాజ్ చేయండి",
    replayVoiceBtn: "మళ్లీ వినండి",
    voiceOnDemandHint: "ఈ సారాంశాన్ని తెలుగులో వినడానికి 'వినండి' పై ట్యాప్ చేయండి.",
    voiceReadyLabel: "వాయిస్ సిద్ధంగా ఉంది",
    voiceErrorFallback:
      "ప్రస్తుతం ఆడియో ప్లే కాలేదు. మీరు పైన ఉన్న రాతపూర్వక సూచనలను అనుసరించవచ్చు.",
    safeBrowsingFlaggedTitle: "ప్రమాదకరమైన లింక్ గుర్తించబడింది (Google Safe Browsing)",
    safeBrowsingFlaggedNote:
      "ఈ లింక్‌ను అస్సలు క్లిక్ చేయకండి లేదా తెరవకండి. ఇది తెలిసిన ప్రమాదకర సైట్ల జాబితాలో ఉంది.",
    safeBrowsingNoMatchNote:
      "లింక్ తనిఖీ: Google Safe Browsing లో తెలిసిన ప్రమాదం ఏదీ కనిపించలేదు. కొత్త ఫిషింగ్ లింక్‌లు ఇంకా జాబితాలో ఉండకపోవచ్చు — అనుమానాస్పద లింక్‌లను తెరవకండి.",
  },
};
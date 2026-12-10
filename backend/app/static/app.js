const API = '/api/v1';

const I18N = {
  en: {
    workspace: 'WORKSPACE',
    loadDemo: 'Demo Data',
    aiPanel: 'AI Panel',
    customizeAvatar: 'Customize Avatar',
    signOut: 'Sign Out',
    navAvatar: '3D AI Manager',
    navDashboard: 'AI Dashboard',
    navBilling: 'Billing & POS',
    navInventory: 'Inventory',
    navCustomers: 'Customers & Udhaar',
    navSuppliers: 'Suppliers',
    navExpenses: 'Expenses',
    navWhatsapp: 'WhatsApp Connect',
    navApprovals: 'Approval Inbox',
    navReports: 'Sales & Reports',
    navAutomation: 'Automation',
    navActivity: 'AI Activity',
    navSettings: 'Settings',
    promptSales: "Today's Sales",
    promptStock: 'Low Stock',
    prompt1000: 'Explain ₹1,000 Rule',
    promptWa: 'WhatsApp Reminders',
    dashTitle: 'UDYAM AI Dashboard',
    refreshData: 'Refresh Data',
    kpiSales: "Today's Sales",
    kpiDues: 'Money to Collect (Udhaar)',
    kpiLow: 'Low Stock Items',
    kpiHealth: 'Business Health Score',
    salesChartTitle: 'Sales & Collection Visual',
    healthGaugeTitle: 'Business Health & Daily Briefing',
    weeklyCoach: 'Weekly Coach Actions',
    moneyLeaks: 'Money Leak Detector',
    billingTitle: 'Billing & POS',
    addItem: 'Add Item',
    quickAddTitle: 'Add Shop Item / Service to Catalog',
    saveAddCatalog: 'Save Item & Add to Catalog',
    invTitle: 'Inventory & Stock Watch',
    custTitle: 'Customers & Udhaar Credit Ledger',
    supTitle: 'Suppliers & Purchase Orders',
    expTitle: 'Business Expenses',
    waTitle: 'WhatsApp Business Connect & Agent Outbox',
    appTitle: 'AI Approval Inbox (Human-in-the-Loop Gate)',
    repTitle: 'Sales, P&L & Tax Exports',
    autoTitle: 'Automation Rules & Proactive Jobs',
    actTitle: 'AI Activity & Audit Log',
    setTitle: 'Business & Platform Settings',
    readScreen: 'Read Screen',
    speakBtn: 'Speak',
    askAiBtn: 'Ask AI',
    cmdPlaceholder: 'Ask UDYAM AI in English, हिन्दी, ಕನ್ನಡ or தமிழ்...',
  },
  hi: {
    workspace: 'कार्यक्षेत्र',
    loadDemo: 'डेमो डेटा',
    aiPanel: 'AI पैनल',
    customizeAvatar: 'अवतार बदलें',
    signOut: 'लॉग आउट',
    navAvatar: '3D AI मैनेजर',
    navDashboard: 'AI डैशबोर्ड',
    navBilling: 'बिलिंग और POS',
    navInventory: 'इन्वेंटरी / स्टॉक',
    navCustomers: 'ग्राहक और उधार',
    navSuppliers: 'सप्लायर्स',
    navExpenses: 'दुकान खर्च',
    navWhatsapp: 'WhatsApp कनेक्ट',
    navApprovals: 'अनुमोदन इनबॉक्स',
    navReports: 'बिक्री और रिपोर्ट',
    navAutomation: 'ऑटोमेशन नियम',
    navActivity: 'AI गतिविधि लॉग',
    navSettings: 'सेटिंग्स',
    promptSales: 'आज की बिक्री',
    promptStock: 'कम स्टॉक देखें',
    prompt1000: '₹1,000 नियम समझाएं',
    promptWa: 'WhatsApp रिमाइंडर',
    dashTitle: 'UDYAM AI डैशबोर्ड',
    refreshData: 'डेटा रिफ्रेश करें',
    kpiSales: 'आज की बिक्री',
    kpiDues: 'बकाया उधार (लेना बाकी)',
    kpiLow: 'कम स्टॉक आइटम',
    kpiHealth: 'बिज़नेस हेल्थ स्कोर',
    salesChartTitle: 'बिक्री और कलेक्शन ग्राफ',
    healthGaugeTitle: 'बिज़नेस हेल्थ और दैनिक रिपोर्ट',
    weeklyCoach: 'साप्ताहिक सुझाव',
    moneyLeaks: 'नुकसान / लीकेज पहचान',
    billingTitle: 'बिलिंग और POS',
    addItem: 'आइटम जोड़ें',
    quickAddTitle: 'दुकान का नया आइटम / सेवा जोड़ें',
    saveAddCatalog: 'आइटम सेव करें और सूची में जोड़ें',
    invTitle: 'इन्वेंटरी और स्टॉक',
    custTitle: 'ग्राहक और उधार खाता',
    supTitle: 'सप्लायर्स और ऑर्डर',
    expTitle: 'व्यापार खर्च',
    waTitle: 'WhatsApp बिज़नेस कनेक्ट',
    appTitle: 'AI अनुमोदन इनबॉक्स',
    repTitle: 'बिक्री, मुनाफ़ा और टैक्स रिपोर्ट',
    autoTitle: 'ऑटोमेशन नियम और सीमाएं',
    actTitle: 'AI गतिविधि और ऑडिट लॉग',
    setTitle: 'दुकान और प्लेटफॉर्म सेटिंग्स',
    readScreen: 'स्क्रीन सुनें',
    speakBtn: 'बोलें',
    askAiBtn: 'AI से पूछें',
    cmdPlaceholder: 'UDYAM AI से हिन्दी, English, ಕನ್ನಡ या தமிழ் में पूछें...',
  },
  kn: {
    workspace: 'ಕಾರ್ಯಕ್ಷೇತ್ರ',
    loadDemo: 'ಡೆಮೋ ಡೇಟಾ',
    aiPanel: 'AI ಫಲಕ',
    customizeAvatar: 'ಅವತಾರ ಬದಲಿಸಿ',
    signOut: 'ಲಾಗ್ ಔಟ್',
    navAvatar: '3D AI ಮ್ಯಾನೇಜರ್',
    navDashboard: 'AI ಡ್ಯಾಶ್‌ಬೋರ್ಡ್',
    navBilling: 'ಬಿಲ್ಲಿಂಗ್ ಮತ್ತು POS',
    navInventory: 'ಸ್ಟಾಕ್ / ದಾಸ್ತಾನು',
    navCustomers: 'ಗ್ರಾಹಕರು ಮತ್ತು ಉಧಾರ್',
    navSuppliers: 'ಪೂರೈಕೆದಾರರು',
    navExpenses: 'ವ್ಯಾಪಾರ ವೆಚ್ಚಗಳು',
    navWhatsapp: 'WhatsApp ಸಂಪರ್ಕ',
    navApprovals: 'ಅನುಮೋದನೆ ಇನ್‌ಬಾಕ್ಸ್',
    navReports: 'ಮಾರಾಟ ಮತ್ತು ವರದಿ',
    navAutomation: 'ಆಟೋಮೇಷನ್ ನಿಯಮ',
    navActivity: 'AI ಚಟುವಟಿಕೆ',
    navSettings: 'ಸೆಟ್ಟಿಂಗ್‌ಗಳು',
    promptSales: 'ಇಂದಿನ ಮಾರಾಟ',
    promptStock: 'ಕಡಿಮೆ ಸ್ಟಾಕ್',
    prompt1000: '₹1,000 ಮಿತಿ ವಿವರಿಸಿ',
    promptWa: 'WhatsApp ಜ್ಞಾಪನೆ',
    dashTitle: 'UDYAM AI ಡ್ಯಾಶ್‌ಬೋರ್ಡ್',
    refreshData: 'ಡೇಟಾ ರಿಫ್ರೆಶ್',
    kpiSales: 'ಇಂದಿನ ಮಾರಾಟ',
    kpiDues: 'ಬಾಕಿ ಉಧಾರ್ ಹಣ',
    kpiLow: 'ಕಡಿಮೆ ಸ್ಟಾಕ್ ವಸ್ತುಗಳು',
    kpiHealth: 'ವ್ಯಾಪಾರ ಆರೋಗ್ಯ ಅಂಕ',
    salesChartTitle: 'ಮಾರಾಟ ಮತ್ತು ಸಂಗ್ರಹ ಚಿತ್ರ',
    healthGaugeTitle: 'ವ್ಯಾಪಾರ ಆರೋಗ್ಯ ಮತ್ತು ಮಾಹಿತಿ',
    weeklyCoach: 'ವಾರದ ಸಲಹೆಗಳು',
    moneyLeaks: 'ನಷ್ಟ ಪತ್ತೆ',
    billingTitle: 'ಬಿಲ್ಲಿಂಗ್ ಮತ್ತು POS',
    addItem: 'ವಸ್ತು ಸೇರಿಸಿ',
    quickAddTitle: 'ಹೊಸ ವಸ್ತು / ಸೇವೆ ಸೇರಿಸಿ',
    saveAddCatalog: 'ವಸ್ತು ಉಳಿಸಿ ಮತ್ತು ಪಟ್ಟಿಗೆ ಸೇರಿಸಿ',
    invTitle: 'ದಾಸ್ತಾನು ನಿರ್ವಹಣೆ',
    custTitle: 'ಗ್ರಾಹಕರು ಮತ್ತು ಉಧಾರ್ ಖಾತೆ',
    supTitle: 'ಪೂರೈಕೆದಾರರು',
    expTitle: 'ವೆಚ್ಚಗಳು',
    waTitle: 'WhatsApp ವ್ಯಾಪಾರ ಸಂಪರ್ಕ',
    appTitle: 'AI ಅನುಮೋದನೆ ಪಟ್ಟಿ',
    repTitle: 'ಮಾರಾಟ ಮತ್ತು ತೆರಿಗೆ ವರದಿ',
    autoTitle: 'ಆಟೋಮೇಷನ್ ನಿಯಮಗಳು',
    actTitle: 'AI ಲಾಗ್‌ಗಳು',
    setTitle: 'ಅಂಗಡಿ ಸೆಟ್ಟಿಂಗ್‌ಗಳು',
    readScreen: 'ಪರದೆ ಓದಿ',
    speakBtn: 'ಮಾತನಾಡಿ',
    askAiBtn: 'AI ಕೇಳಿ',
    cmdPlaceholder: 'UDYAM AI ನಲ್ಲಿ ಕನ್ನಡ, English, हिन्दी ಯಲ್ಲಿ ಕೇಳಿ...',
  },
  ta: {
    workspace: 'பணியிடம்',
    loadDemo: 'மாதிரி தரவு',
    aiPanel: 'AI பலகம்',
    customizeAvatar: 'அவதார் மாற்று',
    signOut: 'வெளியேறு',
    navAvatar: '3D AI மேலாளர்',
    navDashboard: 'AI முகப்பு',
    navBilling: 'பில்லிங் & POS',
    navInventory: 'சரக்கு இருப்பு',
    navCustomers: 'வாடிக்கையாளர் கடன்',
    navSuppliers: 'சப்ளையர்கள்',
    navExpenses: 'செலவுகள்',
    navWhatsapp: 'WhatsApp இணைப்பு',
    navApprovals: 'ஒப்புதல் பட்டியல்',
    navReports: 'விற்பனை அறிக்கை',
    navAutomation: 'தானியங்கி விதிகள்',
    navActivity: 'AI செயல்பாடு',
    navSettings: 'அமைப்புகள்',
    promptSales: 'இன்றைய விற்பனை',
    promptStock: 'குறைந்த சரக்கு',
    prompt1000: '₹1,000 வரம்பு விளக்கு',
    promptWa: 'WhatsApp நினைவூட்டல்',
    dashTitle: 'UDYAM AI முகப்பு',
    refreshData: 'புதுப்பி',
    kpiSales: 'இன்றைய விற்பனை',
    kpiDues: 'வரவேண்டிய கடன்',
    kpiLow: 'குறைந்த சரக்கு',
    kpiHealth: 'வணிக ஆரோக்கியம்',
    salesChartTitle: 'விற்பனை & வசூல் வரைபடம்',
    healthGaugeTitle: 'வணிக ஆரோக்கியம்',
    weeklyCoach: 'வாராந்திர ஆலோசனை',
    moneyLeaks: 'பண இழப்பு கண்டறிதல்',
    billingTitle: 'பில்லிங் & POS',
    addItem: 'பொருள் சேர்',
    quickAddTitle: 'புதிய பொருள் / சேவை சேர்க்கவும்',
    saveAddCatalog: 'பொருளை சேமித்து பட்டியலில் சேர்',
    invTitle: 'சரக்கு நிர்வாகம்',
    custTitle: 'வாடிக்கையாளர் கடன் கணக்கு',
    supTitle: 'சப்ளையர்கள்',
    expTitle: 'செலவுகள்',
    waTitle: 'WhatsApp வணிக இணைப்பு',
    appTitle: 'AI ஒப்புதல் பட்டியல்',
    repTitle: 'விற்பனை & வரி அறிக்கை',
    autoTitle: 'தானியங்கி விதிகள்',
    actTitle: 'AI பதிவுகள்',
    setTitle: 'வணிக அமைப்புகள்',
    readScreen: 'திரை வாசி',
    speakBtn: 'பேசு',
    askAiBtn: 'AI கேள்',
    cmdPlaceholder: 'UDYAM AI-யிடம் தமிழ், English, हिन्दी-ல் கேளுங்கள்...',
  },
};

const state = {
  token: localStorage.getItem('udyam_token') || '',
  sbToken: localStorage.getItem('udyam_sb_token') || '',
  userId: localStorage.getItem('udyam_uid') || '',
  businessType: localStorage.getItem('udyam_btype') || 'kirana',
  businessName: localStorage.getItem('udyam_bname') || 'Bharat Enterprises',
  language: localStorage.getItem('udyam_lang') || 'en',
  avatarGender: localStorage.getItem('udyam_av_gender') || 'male',
  avatarName: localStorage.getItem('udyam_av_name') || '',
  auraColor: localStorage.getItem('udyam_av_aura') || 'rgba(245, 158, 11, 0.35)',
  voiceMode: localStorage.getItem('udyam_voice_mode') || 'Browser HD',
  jarvis: false,
  aiPanelOpen: false,
  isLoginMode: false,
  activeView: 'avatar',
  payMethod: 'cash',
  searchQuery: '',
  products: [],
  customers: [],
  invoices: [],
  summary: { today_sales: 0, money_to_collect: 0, low_stock_count: 0, expiring_soon_count: 0 },
  healthScore: 85,
  briefingText: '',
  cart: {},
  tiltX: 0,
  tiltY: 0,
  deps: null,
  supabaseUrl: '',
  supabaseAnonKey: '',
  aiPaused: false,
};

const $ = (id) => document.getElementById(id);
const val = (id) => ($(id)?.value || '').trim();

function esc(str) {
  return String(str ?? '').replace(/[&<>"']/g, (m) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
  }[m]));
}

function showToast(msg, isErr = false) {
  const rack = $('toast-rack');
  if (!rack) return;
  const el = document.createElement('div');
  el.className = 'toast' + (isErr ? ' err' : '');
  el.textContent = msg;
  rack.appendChild(el);
  setTimeout(() => el.remove(), 3600);
}

async function apiFetch(path, opts = {}) {
  const headers = { ...(opts.headers || {}) };
  if (state.token) headers.Authorization = 'Bearer ' + state.token;
  if (opts.json !== undefined) {
    headers['Content-Type'] = 'application/json';
    opts.body = JSON.stringify(opts.json);
  }
  const res = await fetch(API + path, { ...opts, headers });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.message || err.detail || `Request failed (${res.status})`);
  }
  return res;
}

/* ---------- 3D ROTATING EARTH GLOBE ON LOGIN PAGE ---------- */
function initEarth3D() {
  const canvas = $('earth-canvas');
  const stage = $('earth-stage');
  if (!canvas || !stage) return;
  const ctx = canvas.getContext('2d');
  const W = canvas.width;
  const H = canvas.height;
  const cx = W / 2;
  const cy = H / 2;
  const R = 148;

  // Generate procedural globe lattice points with realistic continental clusters (India, Eurasia, Americas, Africa, Australia)
  const pts = [];
  const blobs = [
    [22, 78, 22], [35, 100, 26], [52, 90, 32], [50, 22, 24],
    [12, 20, 28], [-15, 25, 18], [40, -100, 30], [-14, -58, 24], [-25, 134, 18],
  ];
  for (let lat = -78; lat <= 78; lat += 6) {
    const step = Math.max(6, Math.round(7 / Math.max(0.25, Math.cos((lat * Math.PI) / 180))));
    for (let lon = -180; lon < 180; lon += step) {
      let isLand = false;
      for (const [blat, blon, rad] of blobs) {
        const d = Math.hypot(lat - blat, ((lon - blon + 540) % 360) - 180);
        if (d < rad + Math.sin(lat * 0.3 + lon * 0.2) * 5) {
          isLand = true;
          break;
        }
      }
      pts.push({
        lat: (lat * Math.PI) / 180,
        lon: (lon * Math.PI) / 180,
        isLand,
        isIndia: lat > 8 && lat < 33 && lon > 68 && lon < 92,
      });
    }
  }

  let rotLon = -1.25; // Start facing India!
  let rotLat = 0.22;
  let dragging = false;
  let px = 0;
  let py = 0;

  stage.addEventListener('pointerdown', (e) => { dragging = true; px = e.clientX; py = e.clientY; });
  window.addEventListener('pointerup', () => { dragging = false; });
  window.addEventListener('pointermove', (e) => {
    if (!dragging) return;
    rotLon += (e.clientX - px) * 0.008;
    rotLat = Math.max(-0.8, Math.min(0.8, rotLat + (e.clientY - py) * 0.006));
    px = e.clientX;
    py = e.clientY;
  });

  function draw() {
    if (!$('login-page')?.classList.contains('hidden')) {
      if (!dragging) rotLon += 0.005;
      ctx.clearRect(0, 0, W, H);

      // Outer atmospheric glow
      const glow = ctx.createRadialGradient(cx, cy, R * 0.85, cx, cy, R * 1.32);
      glow.addColorStop(0, 'rgba(245, 158, 11, 0.16)');
      glow.addColorStop(0.55, 'rgba(99, 102, 241, 0.22)');
      glow.addColorStop(1, 'rgba(12, 15, 29, 0)');
      ctx.fillStyle = glow;
      ctx.beginPath();
      ctx.arc(cx, cy, R * 1.32, 0, Math.PI * 2);
      ctx.fill();

      // Shaded ocean sphere
      const ocean = ctx.createRadialGradient(cx - R * 0.35, cy - R * 0.35, R * 0.12, cx, cy, R);
      ocean.addColorStop(0, '#1e2f64');
      ocean.addColorStop(0.65, '#101836');
      ocean.addColorStop(1, '#080c1c');
      ctx.fillStyle = ocean;
      ctx.beginPath();
      ctx.arc(cx, cy, R, 0, Math.PI * 2);
      ctx.fill();

      // Project 3D globe points
      const cosA = Math.cos(rotLat);
      const sinA = Math.sin(rotLat);
      for (const p of pts) {
        const l = p.lon + rotLon;
        const x0 = Math.cos(p.lat) * Math.sin(l);
        const y0 = Math.sin(p.lat);
        const z0 = Math.cos(p.lat) * Math.cos(l);
        const y1 = y0 * cosA - z0 * sinA;
        const z1 = y0 * sinA + z0 * cosA;
        if (z1 < -0.05) continue;

        const sx = cx + x0 * R;
        const sy = cy - y1 * R;
        const depth = Math.max(0.15, z1);
        if (p.isIndia) {
          ctx.fillStyle = `rgba(245, 158, 11, ${0.55 + depth * 0.45})`;
          ctx.fillRect(sx - 1.7, sy - 1.7, 3.4, 3.4);
        } else if (p.isLand) {
          ctx.fillStyle = `rgba(129, 140, 248, ${0.35 + depth * 0.55})`;
          ctx.fillRect(sx - 1.3, sy - 1.3, 2.6, 2.6);
        } else {
          ctx.fillStyle = `rgba(56, 189, 248, ${0.06 + depth * 0.08})`;
          ctx.fillRect(sx, sy, 1.2, 1.2);
        }
      }

      // Orbiting golden commerce ring
      ctx.save();
      ctx.translate(cx, cy);
      ctx.rotate(-0.32);
      ctx.strokeStyle = 'rgba(245, 158, 11, 0.35)';
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.ellipse(0, 0, R * 1.22, R * 0.32, 0, 0, Math.PI * 2);
      ctx.stroke();
      const satX = Math.cos(rotLon * 2.1) * R * 1.22;
      const satY = Math.sin(rotLon * 2.1) * R * 0.32;
      ctx.fillStyle = '#fbbf24';
      ctx.beginPath();
      ctx.arc(satX, satY, 4.2, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }
    requestAnimationFrame(draw);
  }
  requestAnimationFrame(draw);
}

/* ---------- 4-LANGUAGE FULL UI TRANSLATION ---------- */
function applyTranslations() {
  const dict = I18N[state.language] || I18N.en;
  document.documentElement.lang = state.language;
  document.querySelectorAll('[data-i18n]').forEach((el) => {
    const key = el.getAttribute('data-i18n');
    if (dict[key]) el.textContent = dict[key];
  });
  const cmd = $('cmd-input');
  if (cmd && dict.cmdPlaceholder) cmd.placeholder = dict.cmdPlaceholder;
  if ($('top-lang')) $('top-lang').value = state.language;
  if ($('login-lang')) $('login-lang').value = state.language;
}

async function changeLanguage(lang) {
  state.language = lang;
  localStorage.setItem('udyam_lang', lang);
  applyTranslations();
  updateShellChrome();
  showToast(`Language switched to ${lang.toUpperCase()}`);
  if (state.token) {
    apiFetch('/business', { method: 'PATCH', json: { language: lang } }).catch(() => {});
  }
}

/* ---------- 3D AVATAR STAGE, JARVIS & READ SCREEN ---------- */
function applyAvatarVisuals() {
  const gender = state.avatarGender === 'female' ? 'female' : 'male';
  const img = $('avatar-img');
  if (img) img.src = `/avatars/${gender}.jpg`;
  $('gender-male')?.classList.toggle('active', gender === 'male');
  $('gender-female')?.classList.toggle('active', gender === 'female');
  $('mod-male')?.classList.toggle('active', gender === 'male');
  $('mod-female')?.classList.toggle('active', gender === 'female');

  const defaultName = gender === 'female' ? 'Diya AI' : 'Aarav AI';
  $('avatar-display-name').textContent = state.avatarName || defaultName;
  if ($('av-custom-name')) $('av-custom-name').value = state.avatarName || defaultName;
  if ($('av-aura-color')) $('av-aura-color').value = state.auraColor;
  if ($('av-voice-mode')) $('av-voice-mode').value = state.voiceMode;
  document.documentElement.style.setProperty('--avatar-aura', state.auraColor);
}

function setAvatarGender(gender) {
  state.avatarGender = gender;
  state.avatarName = gender === 'female' ? 'Diya AI' : 'Aarav AI';
  localStorage.setItem('udyam_av_gender', gender);
  localStorage.setItem('udyam_av_name', state.avatarName);
  applyAvatarVisuals();
}

function updateAvatarSettings() {
  state.avatarName = val('av-custom-name') || (state.avatarGender === 'female' ? 'Diya AI' : 'Aarav AI');
  state.auraColor = $('av-aura-color').value;
  state.voiceMode = $('av-voice-mode').value;
  localStorage.setItem('udyam_av_name', state.avatarName);
  localStorage.setItem('udyam_av_aura', state.auraColor);
  localStorage.setItem('udyam_voice_mode', state.voiceMode);
  applyAvatarVisuals();
}

function setAvatarState(mode, label) {
  const chip = $('avatar-status-chip');
  const card = $('avatar-card');
  if (chip) chip.className = 'status-chip ' + (mode === 'idle' ? '' : mode);
  if ($('avatar-status-text')) $('avatar-status-text').textContent = label;
  if (card) card.classList.toggle('speaking', mode === 'speaking' || mode === 'listening');
}

function resetAvatarTilt() {
  state.tiltX = 0;
  state.tiltY = 0;
  $('avatar-card').style.transform = 'rotateX(0deg) rotateY(0deg)';
  $('drag-hud-hint').textContent = 'Drag to rotate · EN / HI / KN / TA';
}

function initAvatarDrag() {
  const vp = $('avatar-viewport');
  if (!vp) return;
  let dragging = false;
  let sx = 0;
  let sy = 0;
  vp.addEventListener('pointerdown', (e) => {
    dragging = true; sx = e.clientX; sy = e.clientY; vp.setPointerCapture(e.pointerId);
  });
  vp.addEventListener('pointermove', (e) => {
    if (!dragging) return;
    const dx = e.clientX - sx;
    const dy = e.clientY - sy;
    sx = e.clientX; sy = e.clientY;
    state.tiltY = Math.max(-28, Math.min(28, state.tiltY + dx * 0.25));
    state.tiltX = Math.max(-20, Math.min(20, state.tiltX - dy * 0.25));
    $('avatar-card').style.transform = `rotateX(${state.tiltX.toFixed(1)}deg) rotateY(${state.tiltY.toFixed(1)}deg)`;
    $('drag-hud-hint').textContent = `3D Angle ${state.tiltY.toFixed(0)}° / ${state.tiltX.toFixed(0)}°`;
  });
  const stop = () => { dragging = false; };
  vp.addEventListener('pointerup', stop);
  vp.addEventListener('pointercancel', stop);
}

function speakText(text, onDone = null) {
  if (!('speechSynthesis' in window) || state.voiceMode === 'Muted') {
    if (onDone) onDone();
    return;
  }
  try {
    window.speechSynthesis.cancel();
    const clean = text.replace(/[{}`*#]/g, '').slice(0, 420);
    const utter = new SpeechSynthesisUtterance(clean);
    const langMap = { en: 'en-IN', hi: 'hi-IN', kn: 'kn-IN', ta: 'ta-IN' };
    utter.lang = langMap[state.language] || 'en-IN';
    utter.rate = 1.02;
    utter.pitch = state.avatarGender === 'female' ? 1.08 : 0.95;
    utter.onstart = () => setAvatarState('speaking', 'Speaking · Voice Active');
    utter.onend = () => {
      setAvatarState('idle', 'Idle · Ready');
      if (onDone) onDone();
    };
    utter.onerror = () => setAvatarState('idle', 'Idle · Ready');
    window.speechSynthesis.speak(utter);
  } catch {
    if (onDone) onDone();
  }
}

function readScreenAloud() {
  const sec = $('view-' + state.activeView);
  if (!sec) return;
  let speech = '';
  if (state.activeView === 'avatar') {
    speech = $('stage-ai-reply')?.textContent?.trim() ||
      `${state.businessName}. Today's sales are ${state.summary.today_sales} rupees. Pending Udhaar is ${state.summary.money_to_collect} rupees.`;
  } else if (state.activeView === 'dashboard') {
    speech = `Dashboard for ${state.businessName}. Today's sales ${$('kpi-sales').textContent}. Money to collect ${$('kpi-dues').textContent}. Low stock items ${$('kpi-low').textContent}. Health score ${$('kpi-health').textContent}. ${$('dash-briefing').textContent}`;
  } else {
    const title = sec.querySelector('.view-title')?.textContent || state.activeView;
    const rawText = sec.innerText.replace(/\s+/g, ' ').trim().slice(0, 260);
    speech = `${title}. ${rawText}`;
  }
  showToast('Reading current screen aloud...');
  speakText(speech);
}

let recognition = null;
function toggleVoiceInput(autoSend = true) {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) {
    showToast('Voice mic requires Chrome/Edge. You can type below!', true);
    return;
  }
  if (recognition) {
    recognition.stop();
    recognition = null;
    $('mic-btn').classList.remove('listening');
    setAvatarState('idle', 'Idle · Ready');
    return;
  }
  recognition = new SR();
  const langMap = { en: 'en-IN', hi: 'hi-IN', kn: 'kn-IN', ta: 'ta-IN' };
  recognition.lang = langMap[state.language] || 'en-IN';
  recognition.interimResults = false;
  $('mic-btn').classList.add('listening');
  setAvatarState('listening', 'Listening · Speak Now');

  recognition.onresult = (e) => {
    const transcript = e.results[0]?.[0]?.transcript || '';
    if (transcript) {
      $('cmd-input').value = transcript;
      if (autoSend) sendChat(transcript);
    }
  };
  recognition.onend = () => {
    recognition = null;
    $('mic-btn').classList.remove('listening');
    if ($('avatar-status-text').textContent.startsWith('Listening')) {
      setAvatarState('idle', 'Idle · Ready');
    }
  };
  recognition.onerror = () => {
    recognition = null;
    $('mic-btn').classList.remove('listening');
    setAvatarState('idle', 'Idle · Ready');
  };
  recognition.start();
}

function toggleJarvis() {
  state.jarvis = !state.jarvis;
  $('btn-jarvis').classList.toggle('active', state.jarvis);
  if (state.jarvis) {
    switchView('avatar');
    const greeting = `Namaste! ${state.avatarName || 'UDYAM JARVIS'} is online for ${state.businessName}. Today's sales are ₹${state.summary.today_sales}, and pending Udhaar is ₹${state.summary.money_to_collect}. Ask me anything!`;
    const replyBox = $('stage-ai-reply');
    replyBox.classList.remove('hidden');
    replyBox.innerHTML = `<strong>${esc(state.avatarName || 'UDYAM JARVIS')}:</strong> ${esc(greeting)}`;
    speakText(greeting, () => {
      if (state.jarvis && (window.SpeechRecognition || window.webkitSpeechRecognition)) {
        toggleVoiceInput(true);
      }
    });
  } else {
    window.speechSynthesis?.cancel();
    if (recognition) recognition.stop();
    setAvatarState('idle', 'Idle · Ready');
  }
}

/* ---------- NAVIGATION & SHELL ---------- */
function toggleSidebar() { $('sidebar').classList.toggle('open'); }
function toggleAiPanel() {
  state.aiPanelOpen = !state.aiPanelOpen;
  $('ai-panel').classList.toggle('hidden', !state.aiPanelOpen);
  $('workspace-grid').classList.toggle('with-ai-panel', state.aiPanelOpen);
  $('btn-ai-panel').classList.toggle('active', state.aiPanelOpen);
}

function switchView(name) {
  state.activeView = name;
  document.querySelectorAll('.main-stage > section').forEach((el) => {
    el.classList.toggle('hidden', el.id !== 'view-' + name);
  });
  document.querySelectorAll('.nav-item').forEach((btn) => {
    btn.classList.toggle('active', btn.dataset.view === name);
  });
  $('sidebar').classList.remove('open');
  if (name === 'activity') loadActivity();
  if (name === 'reports') loadReports();
}

function handleGlobalSearch(q) {
  state.searchQuery = q.trim().toLowerCase();
  renderProducts();
  renderBillingHistory(state.invoices);
}

function openAvatarModal() { $('avatar-modal').classList.remove('hidden'); }
function closeAvatarModal() { $('avatar-modal').classList.add('hidden'); }
function openHelpModal() { $('help-modal').classList.remove('hidden'); }
function closeHelpModal() { $('help-modal').classList.add('hidden'); }
function openDiagnosticsModal() { $('diag-modal').classList.remove('hidden'); }
function closeDiagModal() { $('diag-modal').classList.add('hidden'); }

/* ---------- AUTH & CLOUD SNAPSHOT PERSISTENCE ---------- */
function setAuthMode(login) {
  state.isLoginMode = login;
  $('auth-signup-fields').classList.toggle('hidden', login);
  $('auth-tab-signup').classList.toggle('active', !login);
  $('auth-tab-login').classList.toggle('active', login);
  $('auth-submit-btn').textContent = login ? 'Login & Restore My Data' : 'Create Account & Enter UDYAM';
}

function enterWorkspaceUI() {
  $('login-page').classList.add('hidden');
  $('app-shell').classList.remove('hidden');
  applyTranslations();
  updateShellChrome();
}

function showLoginUI() {
  $('app-shell').classList.add('hidden');
  $('login-page').classList.remove('hidden');
  applyTranslations();
}

async function backupSnapshot() {
  if (!state.token) return;
  try {
    const snap = await apiFetch('/workspace/snapshot').then((r) => r.json());
    localStorage.setItem(`udyam_snap_${state.userId}`, JSON.stringify(snap));
    if (state.sbToken && state.supabaseUrl && state.supabaseAnonKey) {
      await fetch(`${state.supabaseUrl}/rest/v1/workspace_snapshots`, {
        method: 'POST',
        headers: {
          apikey: state.supabaseAnonKey,
          Authorization: `Bearer ${state.sbToken}`,
          'Content-Type': 'application/json',
          Prefer: 'resolution=merge-duplicates',
        },
        body: JSON.stringify({
          user_id: state.userId,
          email: localStorage.getItem('udyam_email') || 'owner@udyam.in',
          snapshot: snap,
          updated_at: new Date().toISOString(),
        }),
      }).catch(() => {});
    }
  } catch {}
}

async function restoreSnapshotIfEmpty() {
  if (!state.token) return;
  try {
    const prods = await apiFetch('/products?limit=5').then((r) => r.json());
    if ((prods.items || []).length > 0) return;

    let snap = null;
    if (state.sbToken && state.supabaseUrl && state.supabaseAnonKey) {
      const rows = await fetch(
        `${state.supabaseUrl}/rest/v1/workspace_snapshots?user_id=eq.${state.userId}&select=snapshot`,
        { headers: { apikey: state.supabaseAnonKey, Authorization: `Bearer ${state.sbToken}` } }
      ).then((r) => r.json()).catch(() => []);
      if (Array.isArray(rows) && rows[0]?.snapshot) snap = rows[0].snapshot;
    }
    if (!snap) {
      const raw = localStorage.getItem(`udyam_snap_${state.userId}`);
      if (raw) snap = JSON.parse(raw);
    }
    if (snap) {
      await apiFetch('/workspace/rehydrate', { method: 'POST', json: snap });
    }
  } catch {}
}

async function applyAuthSuccess(data, emailUsed = '') {
  state.token = data.access_token;
  state.userId = data.user_id;
  state.businessType = data.business_type || state.businessType;
  state.language = data.language || state.language;
  localStorage.setItem('udyam_token', state.token);
  localStorage.setItem('udyam_uid', state.userId);
  localStorage.setItem('udyam_btype', state.businessType);
  localStorage.setItem('udyam_lang', state.language);
  if (emailUsed) localStorage.setItem('udyam_email', emailUsed);
  enterWorkspaceUI();
  await restoreSnapshotIfEmpty();
  await loadAll();
}

async function submitEmailAuth() {
  const errEl = $('auth-err');
  errEl.textContent = '';
  try {
    const email = val('auth-email');
    const password = val('auth-pass');
    if (!email || password.length < 6) throw new Error('Enter valid email and password (min 6 chars).');
    const seedChecked = $('auth-seed-demo')?.checked ?? true;
    const res = state.isLoginMode
      ? await apiFetch('/auth/login', { method: 'POST', json: { identifier: email, password } })
      : await apiFetch('/auth/signup', {
          method: 'POST',
          json: {
            email,
            password,
            owner_name: val('auth-owner') || 'Shop Owner',
            business_name: val('auth-bname') || 'My UDYAM Business',
            business_type: $('auth-btype').value,
            language: state.language,
            apply_starter_catalog: seedChecked,
          },
        });
    await applyAuthSuccess(await res.json(), email);
  } catch (e) {
    errEl.textContent = e.message;
  }
}

async function demoLogin() {
  const errEl = $('auth-err');
  errEl.textContent = '';
  const btype = $('auth-btype')?.value || 'kirana';
  const bname = val('auth-bname') || 'Bharat Enterprises';
  try {
    let data;
    try {
      data = await apiFetch('/auth/login', {
        method: 'POST',
        json: { identifier: 'demo@udyam.in', password: 'DemoOwner#2026' },
      }).then((r) => r.json());
    } catch {
      data = await apiFetch('/auth/signup', {
        method: 'POST',
        json: {
          email: 'demo@udyam.in',
          password: 'DemoOwner#2026',
          owner_name: val('auth-owner') || 'Ameet',
          business_name: bname,
          business_type: btype,
          language: state.language,
          apply_starter_catalog: true,
        },
      }).then((r) => r.json());
    }
    await applyAuthSuccess(data, 'demo@udyam.in');
    if (state.products.length === 0) {
      await apiFetch('/workspace/seed-demo?force=false', { method: 'POST' });
      await loadAll();
    }
    showToast('Welcome to UDYAM Demo Showcase!');
  } catch (e) {
    errEl.textContent = e.message;
  }
}

async function startGoogleSignIn() {
  const errEl = $('auth-err');
  errEl.textContent = '';
  try {
    const cfg = await apiFetch('/auth/public-config').then((r) => r.json());
    state.supabaseUrl = cfg.supabase_url || '';
    state.supabaseAnonKey = cfg.supabase_anon_key || '';
    if (cfg.supabase_url && cfg.supabase_anon_key) {
      const sbSettings = await fetch(`${cfg.supabase_url}/auth/v1/settings`, {
        headers: { apikey: cfg.supabase_anon_key },
      }).then((r) => r.json()).catch(() => ({}));
      if (sbSettings.external && sbSettings.external.google) {
        localStorage.setItem('udyam_pending_btype', $('auth-btype').value || 'kirana');
        localStorage.setItem('udyam_pending_bname', val('auth-bname') || 'My UDYAM Business');
        localStorage.setItem('udyam_pending_lang', state.language || 'en');
        localStorage.setItem('udyam_pending_seed', $('auth-seed-demo')?.checked ? 'true' : 'false');
        const redirectTo = encodeURIComponent(window.location.origin + '/');
        window.location.href = `${cfg.supabase_url}/auth/v1/authorize?provider=google&redirect_to=${redirectTo}`;
        return;
      }
    }
    const email = prompt('Enter your Google email to verify:');
    if (!email || !email.includes('@')) return;
    const res = await apiFetch('/auth/google', {
      method: 'POST',
      json: {
        email: email.trim(),
        name: val('auth-owner') || email.split('@')[0],
        business_name: val('auth-bname') || 'My UDYAM Business',
        business_type: $('auth-btype').value || 'kirana',
        language: state.language,
        apply_starter_catalog: $('auth-seed-demo')?.checked ?? true,
      },
    });
    await applyAuthSuccess(await res.json(), email.trim());
  } catch (e) {
    errEl.textContent = e.message;
  }
}

async function handleOAuthCallback() {
  if (!window.location.hash.includes('access_token=')) return false;
  const params = new URLSearchParams(window.location.hash.slice(1));
  const sbToken = params.get('access_token');
  if (!sbToken) return false;
  history.replaceState(null, '', window.location.pathname);
  state.sbToken = sbToken;
  localStorage.setItem('udyam_sb_token', sbToken);
  try {
    const res = await apiFetch('/auth/supabase-session', {
      method: 'POST',
      json: {
        supabase_access_token: sbToken,
        business_type: localStorage.getItem('udyam_pending_btype') || 'kirana',
        business_name: localStorage.getItem('udyam_pending_bname') || 'My UDYAM Business',
        language: localStorage.getItem('udyam_pending_lang') || 'en',
        apply_starter_catalog: localStorage.getItem('udyam_pending_seed') || 'true',
      },
    });
    await applyAuthSuccess(await res.json());
    return true;
  } catch (e) {
    $('auth-err').textContent = 'Google Sign-In failed: ' + e.message;
    return false;
  }
}

function logout() {
  localStorage.removeItem('udyam_token');
  localStorage.removeItem('udyam_uid');
  localStorage.removeItem('udyam_sb_token');
  state.token = '';
  state.sbToken = '';
  state.userId = '';
  showLoginUI();
}

function updateShellChrome() {
  const bMap = {
    kirana: 'Kirana & Grocery', pharmacy: 'Pharmacy & Medical', restaurant: 'Restaurant & Cafe',
    salon: 'Salon & Wellness', boutique: 'Boutique & Apparel', electronics: 'Electronics & Mobile',
    hardware: 'Hardware & Building', stationery: 'Stationery & Books', wholesale: 'Wholesale B2B', general: 'General Business',
  };
  const todayStr = new Date().toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' });
  if ($('topbar-subtitle')) $('topbar-subtitle').textContent = `${bMap[state.businessType] || 'All Businesses'} · ${todayStr}`;
  if ($('top-shop-name')) $('top-shop-name').textContent = state.businessName;
  if ($('ai-panel-uid')) $('ai-panel-uid').textContent = state.userId ? `User ${state.userId.slice(0, 8)}...` : 'Sign in';
}

/* ---------- VISUAL CHARTS & DASHBOARD RENDERERS ---------- */
function renderDashboardVisuals(sum, healthScore) {
  const sales = Number(sum.today_sales || 0);
  const dues = Number(sum.money_to_collect || 0);
  const collected = Math.max(0, sales - dues);
  const maxVal = Math.max(sales, collected, dues, 100);
  const bars = [
    { label: 'Total Sales', val: sales, color: '#f59e0b' },
    { label: 'Collected', val: collected, color: '#10b981' },
    { label: 'Pending Udhaar', val: dues, color: '#f43f5e' },
  ];
  $('dash-chart-svg').innerHTML = `
    <div style="display:grid;gap:10px;padding-top:6px">
      ${bars.map((b) => `
        <div>
          <div class="row-between" style="font-size:12px;margin-bottom:4px">
            <span>${b.label}</span><strong>₹${b.val.toFixed(0)}</strong>
          </div>
          <div class="progress-track" style="height:10px">
            <div style="height:100%;width:${Math.max(4, (b.val / maxVal) * 100).toFixed(1)}%;background:${b.color};border-radius:999px"></div>
          </div>
        </div>`).join('')}
    </div>`;

  const score = Math.max(0, Math.min(100, Number(healthScore || 0)));
  const r = 34;
  const circ = 2 * Math.PI * r;
  const offset = circ - (score / 100) * circ;
  $('dash-ring-svg').innerHTML = `
    <svg width="88" height="88" viewBox="0 0 88 88" style="flex-shrink:0">
      <circle cx="44" cy="44" r="${r}" stroke="#283358" stroke-width="8" fill="none"/>
      <circle cx="44" cy="44" r="${r}" stroke="${score >= 70 ? '#10b981' : '#f59e0b'}" stroke-width="8"
        stroke-dasharray="${circ.toFixed(1)}" stroke-dashoffset="${offset.toFixed(1)}"
        stroke-linecap="round" fill="none" transform="rotate(-90 44 44)"/>
      <text x="44" y="49" text-anchor="middle" fill="#f8fafc" font-size="16" font-weight="800">${score}</text>
    </svg>`;
}

/* ---------- DATA LOADING & RENDERING ---------- */
async function checkHealthDeps() {
  try {
    const [depsRes, cfgRes] = await Promise.all([
      fetch(API + '/health/deps').then((r) => r.json()),
      fetch(API + '/auth/public-config').then((r) => r.json()),
    ]);
    state.supabaseUrl = cfgRes.supabase_url || '';
    state.supabaseAnonKey = cfgRes.supabase_anon_key || '';
    state.deps = depsRes.dependencies || {};
    const dbKind = state.deps.database_backend || 'unknown';
    const isPg = dbKind === 'postgresql' || Boolean(state.sbToken);
    const pill = $('bottom-issue-pill');
    pill.className = 'issue-pill' + (isPg ? ' healthy' : '');
    $('issue-label').textContent = dbKind === 'postgresql' ? 'Supabase DB Live' : (state.sbToken ? 'Cloud Sync Active' : 'Local Sync Mode');

    $('deps-status-list').innerHTML = Object.entries(state.deps).map(([k, v]) =>
      `<div class="row-between" style="padding:6px 0;border-bottom:1px solid var(--border)">
        <span>${esc(k)}</span>
        <span class="badge ${String(v).includes('connected') || String(v).includes('configured') || v === 'postgresql' ? 'badge-ok' : 'badge-warn'}">${esc(v)}</span>
      </div>`
    ).join('');

    $('diag-body').innerHTML = `<span class="badge badge-ok" style="margin-bottom:8px">UDYAM Cloud Sync Active</span>
      <p style="margin-bottom:8px">Database dialect: <b>${esc(dbKind)}</b> · Auth: <b>${esc(state.deps.supabase_auth)}</b> · Snapshot Backup: <b>Enabled</b>.</p>
      <p class="view-sub">Items, customers, suppliers, expenses, and WhatsApp state auto-sync after every change and restore automatically on re-login.</p>`;
  } catch {}
}

async function refreshAllWithFeedback() {
  const btn = $('btn-refresh-dash');
  if (btn) btn.textContent = 'Refreshing...';
  await loadAll();
  if (btn) btn.textContent = (I18N[state.language] || I18N.en).refreshData;
  showToast('✓ Dashboard & catalog refreshed');
}

async function seedDemoDataNow() {
  if (!state.token) return;
  try {
    const res = await apiFetch('/workspace/seed-demo?force=true', { method: 'POST' }).then((r) => r.json());
    await backupSnapshot();
    await loadAll();
    showToast(`✓ Loaded ${res.products} sample items, ${res.customers} customers & ${res.invoices} bills!`);
  } catch (e) {
    showToast(e.message, true);
  }
}

async function loadAll() {
  await checkHealthDeps();
  if (!state.token) return;
  try {
    const [biz, sum, brief, health, prodRes, invRes, custRes, appRes, leakRes, coach, supRes, poRes, expRes, rulesRes, intRes, msgsRes] = await Promise.all([
      apiFetch('/business').then((r) => r.json()).catch(() => null),
      apiFetch('/dashboard/summary').then((r) => r.json()),
      apiFetch('/briefing').then((r) => r.json()),
      apiFetch('/reports/health-score').then((r) => r.json()).catch(() => ({ score: 85 })),
      apiFetch('/products?limit=100').then((r) => r.json()),
      apiFetch('/invoices?limit=25').then((r) => r.json()),
      apiFetch('/customers?limit=50').then((r) => r.json()),
      apiFetch('/agent/actions?status=pending_approval').then((r) => r.json()).catch(() => []),
      apiFetch('/reports/leaks').then((r) => r.json()).catch(() => []),
      apiFetch('/weekly-coach').then((r) => r.json()).catch(() => ({ actions: [] })),
      apiFetch('/suppliers').then((r) => r.json()).catch(() => []),
      apiFetch('/purchase-orders').then((r) => r.json()).catch(() => []),
      apiFetch('/expenses').then((r) => r.json()).catch(() => []),
      apiFetch('/autonomy-rules').then((r) => r.json()).catch(() => []),
      apiFetch('/integrations').then((r) => r.json()).catch(() => []),
      apiFetch('/comms/messages').then((r) => r.json()).catch(() => []),
    ]);

    if (biz) {
      state.businessName = biz.name;
      state.businessType = biz.business_type;
      state.language = biz.language;
      state.aiPaused = !!biz.ai_paused;
      $('set-biz-name').value = biz.name || '';
      $('set-biz-type').value = biz.business_type || 'kirana';
      $('set-upi').value = biz.upi_id || '';
      $('set-spend-limit').value = biz.spend_limit ?? 5000;
      $('ai-pause-btn').textContent = state.aiPaused ? 'Resume AI' : 'Pause AI';
      applyTranslations();
      updateShellChrome();
    }

    state.summary = sum;
    state.healthScore = Number(health.score || 0);
    state.briefingText = brief.briefing || '';
    $('kpi-sales').textContent = '₹' + sum.today_sales;
    $('kpi-dues').textContent = '₹' + sum.money_to_collect;
    $('kpi-low').textContent = sum.low_stock_count;
    $('kpi-health').textContent = `${state.healthScore}/100`;
    $('dash-briefing').textContent = brief.briefing || 'Ready for operations.';
    $('dash-shop-meta').textContent = `${state.businessName} · ${state.businessType.toUpperCase()}`;
    renderDashboardVisuals(sum, state.healthScore);

    const coachList = coach.actions || [];
    $('dash-coach').innerHTML = coachList.length
      ? coachList.map((a) => `<div style="padding:5px 0;border-bottom:1px solid var(--border)">• ${esc(a)}</div>`).join('')
      : 'Add sales and inventory data to unlock weekly coach insights.';

    $('dash-leaks').innerHTML = leakRes.length
      ? leakRes.map((l) => `<div class="row-between" style="padding:7px 0;border-bottom:1px solid var(--border)"><span>${esc(l.detail)}</span><span class="badge badge-bad">₹${l.rupee_impact}</span></div>`).join('')
      : 'No money leaks detected.';

    const appCount = appRes.length;
    $('approvals-badge').textContent = String(appCount);
    $('approvals-badge').classList.toggle('hidden', appCount === 0);
    $('side-app-badge').textContent = appCount ? String(appCount) : 'Gate';

    state.products = prodRes.items || [];
    state.customers = custRes.items || [];
    state.invoices = invRes.items || [];
    renderProducts();
    renderBillingHistory(state.invoices);
    renderCustomers();
    renderSuppliersAndPOs(supRes, poRes);
    renderExpenses(expRes);
    renderApprovals(appRes);
    renderRules(rulesRes);
    renderWhatsappOutbox(msgsRes);

    const wa = intRes.find((x) => x.name === 'whatsapp');
    if (wa) {
      $('wa-status').textContent = wa.detail || 'WhatsApp Connected';
      $('wa-status').className = 'badge badge-ok';
    } else {
      $('wa-status').textContent = 'Not connected yet — enter phone above';
      $('wa-status').className = 'badge badge-warn';
    }
  } catch (e) {
    console.error('loadAll error:', e);
  }
}

function renderProducts() {
  const q = state.searchQuery;
  const filtered = state.products.filter((p) => !q || p.name.toLowerCase().includes(q) || (p.sku || '').toLowerCase().includes(q));
  $('pos-item-count').textContent = `${filtered.length} items`;

  $('pos-product-list').innerHTML = filtered.length
    ? filtered.map((p) => `
      <div class="row-between" style="padding:8px 0;border-bottom:1px solid var(--border)">
        <div>
          <strong>${esc(p.name)}</strong>
          <div class="view-sub">₹${p.price} / ${esc(p.unit)} · Stock: ${p.stock_qty}</div>
        </div>
        <div style="display:flex;align-items:center;gap:6px">
          <button class="btn-sm" onclick="cartQty('${p.id}', -1)">−</button>
          <span id="q-${p.id}" style="min-width:22px;text-align:center;font-weight:700">${state.cart[p.id] || 0}</span>
          <button class="btn-sm btn-primary" onclick="cartQty('${p.id}', 1)">+</button>
        </div>
      </div>`).join('')
    : '<div class="view-sub" style="padding:12px 0">No items yet — add an item above or click ✨ Demo Data.</div>';

  $('inv-table-wrap').innerHTML = filtered.length
    ? `<table class="data-table"><thead><tr><th>Product</th><th>Price</th><th>Stock</th><th>Unit</th><th>Actions</th></tr></thead><tbody>
        ${filtered.map((p) => `<tr>
          <td><strong>${esc(p.name)}</strong><div class="view-sub">${esc(p.sku)}</div></td>
          <td>₹${p.price}</td>
          <td><span class="badge ${p.stock_qty <= p.reorder_point ? 'badge-warn' : 'badge-ok'}">${p.stock_qty}</span></td>
          <td>${esc(p.unit)}</td>
          <td style="display:flex;gap:6px">
            <button class="btn-sm" onclick="adjustStock('${p.id}', 5)">+5</button>
            <button class="btn-sm" onclick="adjustStock('${p.id}', -1)">-1</button>
            <button class="btn-sm btn-danger" onclick="removeProduct('${p.id}')">Remove</button>
          </td>
        </tr>`).join('')}
      </tbody></table>`
    : '<div class="view-sub">No products match this view.</div>';

  const poProd = $('po-product-select');
  if (poProd) {
    poProd.innerHTML = '<option value="">Select Product</option>' +
      state.products.map((p) => `<option value="${p.id}">${esc(p.name)} (Stock: ${p.stock_qty})</option>`).join('');
  }
  updateBillTotal();
}

function renderBillingHistory(invoices) {
  const q = state.searchQuery;
  const rows = invoices.filter((i) => !q || i.invoice_no.toLowerCase().includes(q));
  $('bill-history').innerHTML = rows.length
    ? `<table class="data-table"><thead><tr><th>Invoice</th><th>Total</th><th>Method</th><th>Status</th><th>PDF</th></tr></thead><tbody>
      ${rows.map((i) => `<tr>
        <td><strong>${esc(i.invoice_no)}</strong></td>
        <td>₹${i.total}</td>
        <td>${esc(i.payment_method)}</td>
        <td><span class="badge ${i.status === 'paid' ? 'badge-ok' : 'badge-warn'}">${esc(i.status)}</span></td>
        <td><button class="btn-sm" onclick="downloadReport('/invoices/${i.id}/pdf', '${esc(i.invoice_no)}.pdf')">PDF</button></td>
      </tr>`).join('')}</tbody></table>`
    : '<div class="view-sub">No invoices yet.</div>';
}

function renderCustomers() {
  const opts = state.customers.map((c) => `<option value="${c.id}">${esc(c.name)} (${esc(c.phone)})</option>`).join('');
  $('bill-customer-select').innerHTML = '<option value="">Walk-in Customer</option>' + opts;
  $('wa-customer-select').innerHTML = '<option value="">Select Opted-In Customer</option>' + opts;

  $('cust-list').innerHTML = state.customers.length
    ? `<table class="data-table"><thead><tr><th>Customer</th><th>Phone</th><th>Max Udhaar Limit</th><th>Trust Score</th><th>WhatsApp</th></tr></thead><tbody>
      ${state.customers.map((c) => `<tr>
        <td><strong>${esc(c.name)}</strong></td>
        <td>${esc(c.phone)}</td>
        <td><span class="badge badge-cyan">₹${Number(c.credit_limit || 1000).toFixed(0)} Max Limit</span></td>
        <td><span class="badge badge-ok">${c.trust_score || 75}/100</span></td>
        <td><span class="badge ${c.consent_whatsapp ? 'badge-ok' : 'badge-warn'}">${c.consent_whatsapp ? 'Opted In' : 'No Consent'}</span></td>
      </tr>`).join('')}</tbody></table>`
    : '<div class="view-sub">No customers yet.</div>';
}

function renderSuppliersAndPOs(suppliers, pos) {
  $('po-supplier-select').innerHTML = '<option value="">Select Supplier</option>' +
    suppliers.map((s) => `<option value="${s.id}">${esc(s.name)} (${esc(s.phone)})</option>`).join('');

  $('sup-list').innerHTML = suppliers.length
    ? suppliers.map((s) => `<div class="row-between" style="padding:7px 0;border-bottom:1px solid var(--border)"><div><strong>${esc(s.name)}</strong><div class="view-sub">${esc(s.phone)} · Lead ${s.lead_time_days}d</div></div><span class="badge badge-ok">★ ${s.rating}</span></div>`).join('')
    : '<div class="view-sub">No suppliers added yet.</div>';

  $('po-list').innerHTML = pos.length
    ? pos.map((po) => `<div class="row-between" style="padding:7px 0;border-bottom:1px solid var(--border)"><div><strong>PO ₹${po.total}</strong><div class="view-sub">Status: ${esc(po.status)}</div></div>${po.status !== 'received' ? `<button class="btn-sm btn-primary" onclick="receivePO('${po.id}')">Receive Stock</button>` : '<span class="badge badge-ok">Received</span>'}</div>`).join('')
    : '<div class="view-sub">No purchase orders yet.</div>';
}

function renderExpenses(rows) {
  $('exp-list').innerHTML = rows.length
    ? `<table class="data-table"><thead><tr><th>Date</th><th>Category</th><th>Amount</th><th>Notes</th></tr></thead><tbody>
      ${rows.map((e) => `<tr><td>${esc(e.date)}</td><td>${esc(e.category)}</td><td>₹${e.amount}</td><td>${esc(e.notes || '-')}</td></tr>`).join('')}
      </tbody></table>`
    : '<div class="view-sub">No expenses recorded yet.</div>';
}

function renderApprovals(apps) {
  $('approvals-list').innerHTML = apps.length
    ? apps.map((a) => `
      <div class="card" style="background:var(--bg-elevated);margin-bottom:10px">
        <div class="row-between" style="margin-bottom:6px">
          <strong>${esc(a.tool_name)}</strong>
          <span class="badge badge-warn">Confidence ${(Number(a.confidence || 0.85) * 100).toFixed(0)}%</span>
        </div>
        <p class="view-sub" style="margin-bottom:10px">${esc(a.reasoning)}</p>
        <div style="display:flex;gap:8px">
          <button class="btn-sm btn-primary" onclick="decideAction('${a.id}', 'approve')">Approve &amp; Execute</button>
          <button class="btn-sm btn-danger" onclick="decideAction('${a.id}', 'reject')">Reject</button>
        </div>
      </div>`).join('')
    : '<div class="view-sub">No pending approvals. High-risk AI proposals appear here for owner review.</div>';
}

function renderRules(rules) {
  $('rules-list').innerHTML = rules.length
    ? rules.map((r) => `<div class="row-between" style="padding:7px 0;border-bottom:1px solid var(--border)">
      <span><b>${esc(r.action_type)}</b> · Auto-Approve up to <b>₹${r.limit_amount}</b></span>
      ${r.auto_enabled ? `<button class="btn-sm btn-danger" onclick="revokeRule('${r.id}')">Revoke</button>` : '<span class="badge badge-bad">Revoked</span>'}
    </div>`).join('')
    : '<div class="view-sub">No custom autonomy rules yet.</div>';
}

function renderWhatsappOutbox(msgs) {
  $('wa-outbox-list').innerHTML = msgs.length
    ? msgs.map((m) => {
        const cleanPhone = String(m.customer_phone || '').replace(/[^\d]/g, '');
        const waUrl = cleanPhone ? `https://wa.me/${cleanPhone}?text=${encodeURIComponent(m.content)}` : '';
        return `<div class="row-between" style="padding:9px 0;border-bottom:1px solid var(--border)">
          <div style="flex:1">
            <strong>${esc(m.customer_name)}</strong> <span class="view-sub">(${esc(m.customer_phone)})</span>
            <div style="font-size:12.5px;margin-top:3px;color:#cbd5e1">${esc(m.content)}</div>
          </div>
          <div style="display:flex;align-items:center;gap:8px">
            <span class="badge ${m.status === 'sent' ? 'badge-ok' : 'badge-warn'}">${esc(m.status)}</span>
            ${waUrl ? `<a href="${waUrl}" target="_blank" rel="noopener" class="btn-sm btn-primary" style="text-decoration:none">Open WhatsApp</a>` : ''}
          </div>
        </div>`;
      }).join('')
    : '<div class="view-sub">No WhatsApp messages yet.</div>';
}

/* ---------- MUTATION HANDLERS ---------- */
function toggleQuickAddBill() { $('bill-quick-add').classList.toggle('hidden'); }
function setPayMethod(m) {
  state.payMethod = m;
  ['cash', 'upi', 'card', 'credit'].forEach((x) => $('pay-' + x).classList.toggle('active', x === m));
}
function cartQty(id, delta) {
  state.cart[id] = Math.max(0, (state.cart[id] || 0) + delta);
  const el = $('q-' + id);
  if (el) el.textContent = state.cart[id];
  updateBillTotal();
}
function updateBillTotal() {
  let sum = 0;
  state.products.forEach((p) => { sum += (state.cart[p.id] || 0) * p.price * (1 + (p.gst_rate || 0) / 100); });
  $('bill-total').textContent = '₹' + sum.toFixed(2);
}

async function quickAddFromBill() {
  try {
    const name = val('bq-name');
    const price = Number(val('bq-price'));
    const stock = Number(val('bq-stock') || 10);
    const unit = $('bq-unit').value || 'kg';
    if (!name || price <= 0) return showToast('Enter valid item name and price.', true);
    const created = await apiFetch('/products', {
      method: 'POST',
      json: { sku: 'SKU-' + Date.now(), name, price, stock_qty: stock, unit },
    }).then((r) => r.json());
    state.products.unshift(created);
    $('bq-name').value = '';
    $('bq-price').value = '';
    renderProducts();
    await backupSnapshot();
    await loadAll();
    if (!state.products.some((p) => p.id === created.id)) {
      state.products.unshift(created);
      renderProducts();
    }
    showToast(`✓ Added "${created.name}" (₹${created.price} / ${created.unit})`);
  } catch (e) {
    showToast(e.message, true);
  }
}

async function submitAddProduct() {
  try {
    const name = val('inv-name');
    const price = Number(val('inv-price'));
    const cost_price = Number(val('inv-cost') || 0);
    const stock_qty = Number(val('inv-stock') || 0);
    const unit = $('inv-unit').value || 'kg';
    const gst_rate = Number(val('inv-gst') || 0);
    if (!name || price <= 0) return showToast('Enter valid product name and selling price.', true);
    const created = await apiFetch('/products', {
      method: 'POST',
      json: { sku: 'SKU-' + Date.now(), name, price, cost_price, stock_qty, unit, gst_rate },
    }).then((r) => r.json());
    state.products.unshift(created);
    $('inv-name').value = '';
    $('inv-price').value = '';
    $('inv-cost').value = '';
    renderProducts();
    await backupSnapshot();
    await loadAll();
    showToast(`✓ Saved "${created.name}" to inventory`);
  } catch (e) {
    showToast(e.message, true);
  }
}

async function adjustStock(id, delta) {
  try {
    await apiFetch(`/products/${id}/adjust`, { method: 'POST', json: { change_qty: delta, reason: 'manual_adjust' } });
    await backupSnapshot();
    await loadAll();
    showToast('✓ Stock adjusted');
  } catch (e) { showToast(e.message, true); }
}

async function removeProduct(id) {
  try {
    await apiFetch(`/products/${id}`, { method: 'DELETE' });
    await backupSnapshot();
    await loadAll();
    showToast('✓ Item removed');
  } catch (e) { showToast(e.message, true); }
}

async function filterInventory(kind) {
  if (kind === 'all') return loadAll();
  try {
    const map = { low: '/products/alerts/low-stock', expiring: '/products/alerts/expiring', dead: '/products/alerts/dead-stock' };
    state.products = await apiFetch(map[kind]).then((r) => r.json());
    renderProducts();
  } catch (e) { showToast(e.message, true); }
}

async function createBill() {
  try {
    const items = Object.entries(state.cart).filter(([, q]) => q > 0).map(([product_id, qty]) => ({ product_id, qty }));
    if (!items.length) return showToast('Select at least 1 item quantity.', true);
    const customer_id = $('bill-customer-select').value || null;
    await apiFetch('/invoices', {
      method: 'POST',
      json: { customer_id, items, payment_method: state.payMethod, idempotency_key: 'web-' + Date.now() },
    });
    state.cart = {};
    await backupSnapshot();
    await loadAll();
    showToast('✓ Invoice generated & stock updated!');
  } catch (e) { showToast(e.message, true); }
}

async function addCustomer() {
  try {
    const name = val('cust-name');
    const phone = val('cust-phone');
    const credit_limit = Number(val('cust-credit') || 1000);
    if (!name || !phone) return showToast('Enter customer name and phone.', true);
    await apiFetch('/customers', { method: 'POST', json: { name, phone, credit_limit, consent_whatsapp: true } });
    $('cust-name').value = '';
    $('cust-phone').value = '';
    await backupSnapshot();
    await loadAll();
    showToast(`✓ Added customer "${name}" (₹${credit_limit} limit)`);
  } catch (e) { showToast(e.message, true); }
}

async function addSupplier() {
  try {
    const name = val('sup-name');
    const phone = val('sup-phone');
    const lead_time_days = Number(val('sup-lead') || 2);
    if (!name || !phone) return showToast('Enter supplier name and phone.', true);
    await apiFetch('/suppliers', { method: 'POST', json: { name, phone, lead_time_days } });
    $('sup-name').value = '';
    $('sup-phone').value = '';
    await backupSnapshot();
    await loadAll();
    showToast(`✓ Supplier "${name}" saved`);
  } catch (e) { showToast(e.message, true); }
}

async function createPO() {
  try {
    const supplier_id = $('po-supplier-select').value;
    const product_id = $('po-product-select').value;
    const qty = Number(val('po-qty') || 10);
    const cost = Number(val('po-cost') || 50);
    if (!supplier_id || !product_id) return showToast('Select supplier and product.', true);
    await apiFetch('/purchase-orders', { method: 'POST', json: { supplier_id, items: [{ product_id, qty, cost }] } });
    await loadAll();
    showToast('✓ Draft Purchase Order created');
  } catch (e) { showToast(e.message, true); }
}

async function receivePO(id) {
  try {
    await apiFetch(`/purchase-orders/${id}/receive`, { method: 'POST' });
    await backupSnapshot();
    await loadAll();
    showToast('✓ PO received & stock updated');
  } catch (e) { showToast(e.message, true); }
}

async function addExpense() {
  try {
    const category = $('exp-cat').value;
    const amount = Number(val('exp-amt'));
    const notes = val('exp-notes') || null;
    if (!amount || amount <= 0) return showToast('Enter valid expense amount.', true);
    await apiFetch('/expenses', { method: 'POST', json: { category, amount, notes } });
    $('exp-amt').value = '';
    $('exp-notes').value = '';
    await backupSnapshot();
    await loadAll();
    showToast(`✓ Recorded ₹${amount} expense`);
  } catch (e) { showToast(e.message, true); }
}

async function saveWhatsapp() {
  try {
    const phone = val('wa-number');
    if (!phone) return showToast('Enter your WhatsApp phone number.', true);
    const data = await apiFetch('/integrations/whatsapp', { method: 'PUT', json: { config: { phone_number: phone } } }).then((r) => r.json());
    $('wa-status').textContent = data.detail || ('Connected: ' + phone);
    $('wa-status').className = 'badge badge-ok';
    await backupSnapshot();
    showToast(`✓ WhatsApp connected: ${phone}`);
  } catch (e) { showToast(e.message, true); }
}

async function sendWhatsappMsg() {
  try {
    const customer_id = $('wa-customer-select').value;
    const content = val('wa-msg-text');
    if (!customer_id || !content) return showToast('Select customer and enter message.', true);
    const data = await apiFetch('/comms/send', {
      method: 'POST',
      json: { customer_id, channel: 'whatsapp', content, now_hhmm: '11:00' },
    }).then((r) => r.json());
    $('wa-msg-text').value = '';
    await loadAll();
    showToast(`✓ WhatsApp message ${data.status}`);
  } catch (e) { showToast(e.message, true); }
}

async function triggerAiUdhaarReminders() {
  try {
    const res = await apiFetch('/comms/ai-udhaar-reminders', { method: 'POST' }).then((r) => r.json());
    await loadAll();
    showToast(`✓ AI prepared ${res.sent_count} WhatsApp reminder(s)!`);
  } catch (e) { showToast(e.message, true); }
}

async function decideAction(id, verb) {
  try {
    await apiFetch(`/agent/actions/${id}/${verb}`, { method: 'POST' });
    await loadAll();
    showToast(`✓ Action ${verb}d`);
  } catch (e) { showToast(e.message, true); }
}

async function loadReports() {
  if (!state.token) return;
  try {
    const pnl = await apiFetch('/reports/pnl?days=30').then((r) => r.json());
    $('rep-rev').textContent = '₹' + (pnl.revenue ?? 0);
    $('rep-cogs').textContent = '₹' + (pnl.cogs ?? 0);
    $('rep-exp').textContent = '₹' + (pnl.expenses ?? 0);
    $('rep-net').textContent = '₹' + (pnl.net_profit ?? 0);
  } catch {}
}

async function runAskSql() {
  try {
    const data = await apiFetch('/reports/ask', { method: 'POST', json: { sql: val('sql-query') } }).then((r) => r.json());
    const rows = data.rows || [];
    if (!rows.length) { $('sql-result').textContent = 'Query returned 0 rows.'; return; }
    const cols = Object.keys(rows[0]);
    $('sql-result').innerHTML = `<table class="data-table"><thead><tr>${cols.map((c) => `<th>${esc(c)}</th>`).join('')}</tr></thead><tbody>
      ${rows.map((r) => `<tr>${cols.map((c) => `<td>${esc(r[c])}</td>`).join('')}</tr>`).join('')}
    </tbody></table>`;
  } catch (e) { showToast(e.message, true); }
}

async function createAccLink() {
  try {
    const data = await apiFetch('/accountant-links', { method: 'POST' }).then((r) => r.json());
    $('acc-link-out').textContent = `Read-only Accountant URL: ${window.location.origin}/api/v1/accountant/${data.token}`;
  } catch (e) { showToast(e.message, true); }
}

async function downloadReport(path, filename) {
  try {
    const blob = await apiFetch(path).then((r) => r.blob());
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = filename; a.click();
    URL.revokeObjectURL(url);
  } catch (e) { showToast(e.message, true); }
}

async function toggleAiPause() {
  try {
    const res = await apiFetch('/settings/ai-pause', { method: 'POST', json: { paused: !state.aiPaused } }).then((r) => r.json());
    state.aiPaused = !!res.ai_paused;
    $('ai-pause-btn').textContent = state.aiPaused ? 'Resume AI' : 'Pause AI';
    showToast(state.aiPaused ? 'AI Assistant paused' : '✓ AI Assistant resumed');
  } catch (e) { showToast(e.message, true); }
}

async function saveAutonomyRule() {
  try {
    await apiFetch('/autonomy-rules', {
      method: 'POST',
      json: { action_type: val('rule-action'), auto_enabled: true, limit_amount: Number(val('rule-limit') || 1000) },
    });
    await backupSnapshot();
    await loadAll();
    showToast('✓ Autonomy rule saved');
  } catch (e) { showToast(e.message, true); }
}

async function revokeRule(id) {
  try {
    await apiFetch(`/autonomy-rules/${id}/revoke`, { method: 'POST' });
    await loadAll();
    showToast('✓ Rule revoked');
  } catch (e) { showToast(e.message, true); }
}

async function runJob(name) {
  try {
    const res = await apiFetch(`/jobs/run/${name}`, { method: 'POST' }).then((r) => r.json());
    $('job-output').textContent = JSON.stringify(res);
    await loadAll();
    showToast(`✓ Executed ${name}`);
  } catch (e) { showToast(e.message, true); }
}

async function loadActivity() {
  if (!state.token) return;
  try {
    const [execs, audit] = await Promise.all([
      apiFetch('/agent/actions?status=executed').then((r) => r.json()).catch(() => []),
      apiFetch('/audit-log').then((r) => r.json()).catch(() => []),
    ]);
    $('executed-actions-list').innerHTML = execs.length
      ? execs.map((a) => `<div class="row-between" style="padding:7px 0;border-bottom:1px solid var(--border)"><div><strong>${esc(a.tool_name)}</strong><div class="view-sub">${esc(a.reasoning)}</div></div><button class="btn-sm" onclick="decideAction('${a.id}','undo')">Undo</button></div>`).join('')
      : '<div class="view-sub">No executed AI actions yet.</div>';
    $('audit-log-list').innerHTML = audit.length
      ? audit.map((l) => `<div style="padding:6px 0;border-bottom:1px solid var(--border);font-size:12.5px"><b>${esc(l.action)}</b> · ${esc(l.entity)} <span class="view-sub">${esc(l.timestamp)}</span></div>`).join('')
      : '<div class="view-sub">No audit log entries yet.</div>';
  } catch {}
}

async function saveBusinessSettings() {
  try {
    const updated = await apiFetch('/business', {
      method: 'PATCH',
      json: {
        name: val('set-biz-name'),
        business_type: $('set-biz-type').value,
        language: state.language,
        upi_id: val('set-upi') || null,
        spend_limit: Number(val('set-spend-limit') || 5000),
      },
    }).then((r) => r.json());
    state.businessName = updated.name;
    state.businessType = updated.business_type;
    localStorage.setItem('udyam_btype', state.businessType);
    localStorage.setItem('udyam_bname', state.businessName);
    await backupSnapshot();
    updateShellChrome();
    showToast('✓ Business settings saved!');
  } catch (e) { showToast(e.message, true); }
}

/* ---------- ASK AI SSE STREAM ---------- */
async function sendChat(preset) {
  const input = $('cmd-input');
  const msg = (preset || input.value).trim();
  if (!msg) return;
  if (!state.token) return showLoginUI();
  input.value = '';

  const log = $('ai-panel-log');
  log.innerHTML += `<div class="msg-bubble msg-user">${esc(msg)}</div>`;
  const thinkId = 'think-' + Date.now();
  log.innerHTML += `<div id="${thinkId}" class="msg-bubble msg-ai" style="color:var(--muted)">Thinking...</div>`;
  log.scrollTop = log.scrollHeight;

  const stepsEl = $('ai-steps-bar');
  stepsEl.innerHTML = '';
  const stageReply = $('stage-ai-reply');
  stageReply.classList.remove('hidden');
  stageReply.innerHTML = '<span style="color:var(--muted)">UDYAM AI is thinking...</span>';
  setAvatarState('thinking', 'Thinking · Analyzing Data');

  try {
    const form = new FormData();
    form.append('message', msg);
    const res = await fetch(API + '/chat', {
      method: 'POST',
      headers: { Authorization: 'Bearer ' + state.token },
      body: form,
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.message || err.detail || `Request failed (${res.status})`);
    }

    const reader = res.body.getReader();
    const dec = new TextDecoder();
    let buf = '';
    let ev = 'message';
    let finalAnswer = '';

    const processLine = (rawLine) => {
      const line = rawLine.trim();
      if (line.startsWith('event:')) ev = line.slice(6).trim();
      else if (line.startsWith('data:')) {
        try {
          const d = JSON.parse(line.slice(5).trim());
          if (ev === 'step') stepsEl.innerHTML += `<span class="badge badge-cyan">${esc(d.summary)}</span>`;
          else if (ev === 'answer' || ev === 'approval_required') {
            finalAnswer = d.content || d.summary || '';
            log.innerHTML += `<div class="msg-bubble msg-ai">${esc(finalAnswer)}</div>`;
            stageReply.innerHTML = `<strong>${esc(state.avatarName || 'UDYAM JARVIS')}:</strong> ${esc(finalAnswer)}`;
          } else if (ev === 'error') {
            finalAnswer = d.message || 'AI error.';
            log.innerHTML += `<div class="msg-bubble msg-ai" style="color:#fda4af">${esc(finalAnswer)}</div>`;
            stageReply.innerHTML = `<span style="color:#fda4af">${esc(finalAnswer)}</span>`;
          }
        } catch {}
      }
    };

    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      buf += dec.decode(value, { stream: true });
      const lines = buf.split('\n');
      buf = lines.pop() || '';
      for (const rawLine of lines) processLine(rawLine);
    }
    if (buf.trim()) processLine(buf);

    document.getElementById(thinkId)?.remove();
    log.scrollTop = log.scrollHeight;

    if (finalAnswer) {
      speakText(finalAnswer, () => {
        if (state.jarvis && (window.SpeechRecognition || window.webkitSpeechRecognition)) {
          toggleVoiceInput(true);
        }
      });
    } else {
      setAvatarState('idle', 'Idle · Ready');
    }
    loadAll();
  } catch (e) {
    document.getElementById(thinkId)?.remove();
    const errText = e.message || 'Could not reach AI.';
    log.innerHTML += `<div class="msg-bubble msg-ai" style="color:#fda4af">${esc(errText)}</div>`;
    stageReply.innerHTML = `<span style="color:#fda4af">${esc(errText)}</span>`;
    setAvatarState('idle', 'Idle · Ready');
  }
}

/* ---------- BOOTSTRAP ---------- */
(async function init() {
  initEarth3D();
  applyAvatarVisuals();
  initAvatarDrag();
  applyTranslations();
  await handleOAuthCallback();
  await checkHealthDeps();
  if (state.token) {
    enterWorkspaceUI();
    await restoreSnapshotIfEmpty();
    await loadAll();
  } else {
    showLoginUI();
  }
})();

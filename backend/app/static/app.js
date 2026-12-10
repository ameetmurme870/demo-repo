const API = '/api/v1';

const state = {
  token: localStorage.getItem('udyam_token') || '',
  userId: localStorage.getItem('udyam_uid') || '',
  businessType: localStorage.getItem('udyam_btype') || 'kirana',
  businessName: localStorage.getItem('udyam_bname') || 'My UDYAM Shop',
  language: localStorage.getItem('udyam_lang') || 'en',
  avatarGender: localStorage.getItem('udyam_av_gender') || 'male',
  avatarName: localStorage.getItem('udyam_av_name') || '',
  auraColor: localStorage.getItem('udyam_av_aura') || 'rgba(34, 211, 238, 0.35)',
  voiceMode: localStorage.getItem('udyam_voice_mode') || 'Browser HD',
  jarvis: false,
  aiPanelOpen: false,
  isLoginMode: false,
  payMethod: 'cash',
  invFilter: 'all',
  searchQuery: '',
  products: [],
  customers: [],
  cart: {},
  tiltX: 0,
  tiltY: 0,
  deps: null,
  aiPaused: false,
};

const $ = (id) => document.getElementById(id);
const val = (id) => ($(id)?.value || '').trim();

function esc(str) {
  return String(str ?? '').replace(/[&<>"']/g, (m) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
  }[m]));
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

/* ---------- 3D AVATAR STAGE & VOICE ---------- */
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
  $('av-custom-name').value = state.avatarName || defaultName;
  $('av-aura-color').value = state.auraColor;
  $('av-voice-mode').value = state.voiceMode;
  $('voice-mode-label').textContent = state.voiceMode;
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
  chip.className = 'status-chip ' + (mode === 'idle' ? '' : mode);
  $('avatar-status-text').textContent = label;
  card.classList.toggle('speaking', mode === 'speaking' || mode === 'listening');
}

function resetAvatarTilt() {
  state.tiltX = 0;
  state.tiltY = 0;
  $('avatar-card').style.transform = 'rotateX(0deg) rotateY(0deg)';
  $('drag-hud-hint').textContent = 'Drag to rotate · EN / HI / KN';
}

function initAvatarDrag() {
  const vp = $('avatar-viewport');
  let dragging = false;
  let startX = 0;
  let startY = 0;

  vp.addEventListener('pointerdown', (e) => {
    dragging = true;
    startX = e.clientX;
    startY = e.clientY;
    vp.setPointerCapture(e.pointerId);
  });

  vp.addEventListener('pointermove', (e) => {
    if (!dragging) return;
    const dx = e.clientX - startX;
    const dy = e.clientY - startY;
    startX = e.clientX;
    startY = e.clientY;
    state.tiltY = Math.max(-28, Math.min(28, state.tiltY + dx * 0.25));
    state.tiltX = Math.max(-20, Math.min(20, state.tiltX - dy * 0.25));
    $('avatar-card').style.transform = `rotateX(${state.tiltX.toFixed(1)}deg) rotateY(${state.tiltY.toFixed(1)}deg)`;
    $('drag-hud-hint').textContent = `3D Angle ${state.tiltY.toFixed(0)}° / ${state.tiltX.toFixed(0)}° (dbl-click reset)`;
  });

  const stop = () => { dragging = false; };
  vp.addEventListener('pointerup', stop);
  vp.addEventListener('pointercancel', stop);
}

function speakText(text) {
  if (!('speechSynthesis' in window) || state.voiceMode === 'Muted') return;
  try {
    window.speechSynthesis.cancel();
    const utter = new SpeechSynthesisUtterance(text.replace(/[{}`*]/g, '').slice(0, 320));
    const langMap = { en: 'en-IN', hi: 'hi-IN', kn: 'kn-IN', ta: 'ta-IN' };
    utter.lang = langMap[state.language] || 'en-IN';
    utter.rate = 1.02;
    utter.pitch = state.avatarGender === 'female' ? 1.1 : 0.95;
    utter.onstart = () => setAvatarState('speaking', 'Speaking · Voice Active');
    utter.onend = () => setAvatarState('idle', 'Idle · Ready');
    utter.onerror = () => setAvatarState('idle', 'Idle · Ready');
    window.speechSynthesis.speak(utter);
  } catch {}
}

let recognition = null;
function toggleVoiceInput() {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) return alert('Speech recognition requires Chrome or Edge browser.');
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
      sendChat(transcript);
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
    speakText(`Namaste! ${state.avatarName || 'Vyapaar AI'} JARVIS mode is active for ${state.businessName}.`);
  }
}

/* ---------- NAVIGATION & DRAWERS ---------- */
function toggleSidebar() { $('sidebar').classList.toggle('open'); }
function toggleAiPanel() {
  state.aiPanelOpen = !state.aiPanelOpen;
  $('ai-panel').classList.toggle('hidden', !state.aiPanelOpen);
  $('workspace-grid').classList.toggle('with-ai-panel', state.aiPanelOpen);
  $('btn-ai-panel').classList.toggle('active', state.aiPanelOpen);
}

function switchView(name) {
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
}

/* ---------- AUTH & SUPABASE ---------- */
function openAuthModal() { $('auth-modal').classList.remove('hidden'); }
function closeAuthModal() { $('auth-modal').classList.add('hidden'); }
function openAvatarModal() { $('avatar-modal').classList.remove('hidden'); }
function closeAvatarModal() { $('avatar-modal').classList.add('hidden'); }
function openHelpModal() { $('help-modal').classList.remove('hidden'); }
function closeHelpModal() { $('help-modal').classList.add('hidden'); }
function openDiagnosticsModal() { $('diag-modal').classList.remove('hidden'); }
function closeDiagModal() { $('diag-modal').classList.add('hidden'); }

function setAuthMode(login) {
  state.isLoginMode = login;
  $('auth-signup-fields').classList.toggle('hidden', login);
  $('auth-tab-signup').classList.toggle('active', !login);
  $('auth-tab-login').classList.toggle('active', login);
  $('auth-submit-btn').textContent = login ? 'Login to Workspace' : 'Create Account & Enter Workspace';
}

function applyAuthSuccess(data) {
  state.token = data.access_token;
  state.userId = data.user_id;
  state.businessType = data.business_type || state.businessType;
  state.language = data.language || state.language;
  localStorage.setItem('udyam_token', state.token);
  localStorage.setItem('udyam_uid', state.userId);
  localStorage.setItem('udyam_btype', state.businessType);
  localStorage.setItem('udyam_lang', state.language);
  closeAuthModal();
  updateShellChrome();
  loadAll();
}

async function submitEmailAuth() {
  const errEl = $('auth-err');
  errEl.textContent = '';
  try {
    const email = val('auth-email');
    const password = val('auth-pass');
    if (!email || password.length < 6) throw new Error('Enter a valid email and password (min 6 chars).');
    const res = state.isLoginMode
      ? await apiFetch('/auth/login', { method: 'POST', json: { identifier: email, password } })
      : await apiFetch('/auth/signup', {
          method: 'POST',
          json: {
            email,
            password,
            owner_name: val('auth-owner') || 'Shop Owner',
            business_name: val('auth-bname') || 'My UDYAM Shop',
            business_type: $('auth-btype').value,
            language: $('auth-lang').value,
            apply_starter_catalog: false,
          },
        });
    applyAuthSuccess(await res.json());
  } catch (e) {
    errEl.textContent = e.message;
  }
}

async function demoLogin() {
  const errEl = $('auth-err');
  errEl.textContent = '';
  try {
    const res = await apiFetch('/auth/login', {
      method: 'POST',
      json: { identifier: 'demo@udyam.in', password: 'DemoOwner#2026' },
    });
    applyAuthSuccess(await res.json());
  } catch {
    try {
      const res = await apiFetch('/auth/signup', {
        method: 'POST',
        json: {
          email: 'demo@udyam.in',
          password: 'DemoOwner#2026',
          owner_name: 'Ameet',
          business_name: val('auth-bname') || 'Bharat Kirana & Retail',
          business_type: $('auth-btype').value || 'kirana',
          language: $('auth-lang').value || 'en',
          apply_starter_catalog: false,
        },
      });
      applyAuthSuccess(await res.json());
    } catch (e) {
      errEl.textContent = e.message;
    }
  }
}

async function startGoogleSignIn() {
  const errEl = $('auth-err');
  errEl.textContent = '';
  try {
    const cfg = await apiFetch('/auth/public-config').then((r) => r.json());
    if (cfg.supabase_url && cfg.supabase_anon_key) {
      const sbSettings = await fetch(`${cfg.supabase_url}/auth/v1/settings`, {
        headers: { apikey: cfg.supabase_anon_key },
      }).then((r) => r.json()).catch(() => ({}));
      if (sbSettings.external && sbSettings.external.google) {
        localStorage.setItem('udyam_pending_btype', $('auth-btype').value || 'kirana');
        localStorage.setItem('udyam_pending_bname', val('auth-bname') || 'My UDYAM Shop');
        localStorage.setItem('udyam_pending_lang', $('auth-lang').value || 'en');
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
        business_name: val('auth-bname') || 'My UDYAM Shop',
        business_type: $('auth-btype').value || 'kirana',
        language: $('auth-lang').value || 'en',
        apply_starter_catalog: false,
      },
    });
    applyAuthSuccess(await res.json());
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
  try {
    const res = await apiFetch('/auth/supabase-session', {
      method: 'POST',
      json: {
        supabase_access_token: sbToken,
        business_type: localStorage.getItem('udyam_pending_btype') || 'kirana',
        business_name: localStorage.getItem('udyam_pending_bname') || 'My UDYAM Shop',
        language: localStorage.getItem('udyam_pending_lang') || 'en',
      },
    });
    applyAuthSuccess(await res.json());
    return true;
  } catch (e) {
    openAuthModal();
    $('auth-err').textContent = 'Google Sign-In failed: ' + e.message;
    return false;
  }
}

function logout() {
  localStorage.removeItem('udyam_token');
  localStorage.removeItem('udyam_uid');
  state.token = '';
  state.userId = '';
  updateShellChrome();
  openAuthModal();
}

function updateShellChrome() {
  const bMap = {
    kirana: 'Kirana & Grocery',
    pharmacy: 'Pharmacy & Medical',
    restaurant: 'Restaurant & Cafe',
    salon: 'Salon & Beauty',
    boutique: 'Boutique & Retail',
  };
  const todayStr = new Date().toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' });
  $('topbar-subtitle').textContent = `${bMap[state.businessType] || 'Retail'} · ${todayStr}`;
  $('top-shop-name').textContent = state.businessName;
  $('top-lang').value = state.language;
  $('auth-status-btn').textContent = state.token ? 'Account ✓' : 'Sign In';
  $('ai-panel-uid').textContent = state.userId ? `User ${state.userId.slice(0, 8)}...` : 'Sign in required';
}

/* ---------- DATA LOADING & RENDERING ---------- */
async function checkHealthDeps() {
  try {
    const res = await fetch(API + '/health/deps').then((r) => r.json());
    state.deps = res.dependencies || {};
    const dbKind = state.deps.database_backend || 'unknown';
    const pill = $('bottom-issue-pill');
    const isPg = dbKind === 'postgresql';
    pill.className = 'issue-pill' + (isPg ? ' healthy' : '');
    $('issue-label').textContent = isPg ? 'Supabase DB Live' : '1 Issue · Temp DB';

    const items = Object.entries(state.deps).map(([k, v]) =>
      `<div class="row-between" style="padding:6px 0;border-bottom:1px solid var(--border)">
        <span>${esc(k)}</span>
        <span class="badge ${String(v).includes('connected') || String(v).includes('configured') || v === 'postgresql' ? 'badge-ok' : 'badge-warn'}">${esc(v)}</span>
      </div>`
    ).join('');
    $('deps-status-list').innerHTML = items;

    $('diag-body').innerHTML = isPg
      ? '<span class="badge badge-ok" style="margin-bottom:8px">All Systems Healthy</span><p>Supabase Postgres and Supabase Auth are live and persisting across serverless requests.</p>'
      : `<span class="badge badge-warn" style="margin-bottom:8px">Database Notice</span>
         <p style="margin-bottom:8px">Backend is currently running on <b>SQLite</b> (<code>/tmp</code> on serverless Vercel). On multi-instance serverless hosting, data can reset between cold starts unless <code>SUPABASE_DB_POOLER_URL</code> is configured in Vercel Environment Variables.</p>
         <div style="background:#091221;padding:10px;border-radius:10px;border:1px solid var(--border);font-size:12px">Supabase Auth: <b>${esc(state.deps.supabase_auth)}</b> · LLM: <b>${esc(state.deps.llm)}</b></div>`;
  } catch {}
}

async function loadAll() {
  await checkHealthDeps();
  if (!state.token) return;
  try {
    const [biz, sum, brief, health, prodRes, invRes, custRes, appRes, leakRes, coach, supRes, poRes, expRes, rulesRes, intRes] = await Promise.all([
      apiFetch('/business').then((r) => r.json()).catch(() => null),
      apiFetch('/dashboard/summary').then((r) => r.json()),
      apiFetch('/briefing').then((r) => r.json()),
      apiFetch('/reports/health-score').then((r) => r.json()).catch(() => ({ score: '--' })),
      apiFetch('/products?limit=100').then((r) => r.json()),
      apiFetch('/invoices?limit=20').then((r) => r.json()),
      apiFetch('/customers?limit=50').then((r) => r.json()),
      apiFetch('/agent/actions?status=pending_approval').then((r) => r.json()).catch(() => []),
      apiFetch('/reports/leaks').then((r) => r.json()).catch(() => []),
      apiFetch('/weekly-coach').then((r) => r.json()).catch(() => ({ actions: [] })),
      apiFetch('/suppliers').then((r) => r.json()).catch(() => []),
      apiFetch('/purchase-orders').then((r) => r.json()).catch(() => []),
      apiFetch('/expenses').then((r) => r.json()).catch(() => []),
      apiFetch('/autonomy-rules').then((r) => r.json()).catch(() => []),
      apiFetch('/integrations').then((r) => r.json()).catch(() => []),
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
      updateShellChrome();
    }

    $('kpi-sales').textContent = '₹' + sum.today_sales;
    $('kpi-dues').textContent = '₹' + sum.money_to_collect;
    $('kpi-low').textContent = sum.low_stock_count;
    $('kpi-health').textContent = `${health.score}/100`;
    $('dash-briefing').textContent = brief.briefing || 'Ready for operations.';
    $('dash-shop-meta').textContent = `${state.businessName} · ${state.businessType.toUpperCase()}`;

    const coachList = coach.actions || [];
    $('dash-coach').innerHTML = coachList.length
      ? coachList.map((a) => `<div style="padding:4px 0">• ${esc(a)}</div>`).join('')
      : 'Add sales and inventory data to unlock weekly coach insights.';

    $('dash-leaks').innerHTML = leakRes.length
      ? leakRes.map((l) => `<div class="row-between" style="padding:7px 0;border-bottom:1px solid var(--border)"><span>${esc(l.detail)}</span><span class="badge badge-bad">₹${l.rupee_impact}</span></div>`).join('')
      : 'No money leaks detected.';

    // Badges
    const appCount = appRes.length;
    const badge = $('approvals-badge');
    badge.textContent = String(appCount);
    badge.classList.toggle('hidden', appCount === 0);
    $('side-app-badge').textContent = appCount ? String(appCount) : 'Gate';

    state.products = prodRes.items || [];
    state.customers = custRes.items || [];
    renderProducts();
    renderBillingHistory(invRes.items || []);
    renderCustomers();
    renderSuppliersAndPOs(supRes, poRes);
    renderExpenses(expRes);
    renderApprovals(appRes);
    renderRules(rulesRes);

    const wa = intRes.find((x) => x.name === 'whatsapp');
    if (wa) {
      $('wa-status').textContent = wa.detail || 'WhatsApp Connected';
      $('wa-status').className = 'badge badge-ok';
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
    : '<div class="view-sub" style="padding:12px 0">No items yet — click <b>+ Add Item</b> above to add one.</div>';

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
    ? `<table class="data-table"><thead><tr><th>Customer</th><th>Phone</th><th>Trust</th><th>WhatsApp</th></tr></thead><tbody>
      ${state.customers.map((c) => `<tr>
        <td><strong>${esc(c.name)}</strong></td>
        <td>${esc(c.phone)}</td>
        <td><span class="badge badge-cyan">${c.trust_score || 50}/100</span></td>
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
          <span class="badge badge-warn">Confidence ${(Number(a.confidence || 0.8) * 100).toFixed(0)}%</span>
        </div>
        <p class="view-sub" style="margin-bottom:10px">${esc(a.reasoning)}</p>
        <div style="display:flex;gap:8px">
          <button class="btn-sm btn-primary" onclick="decideAction('${a.id}', 'approve')">Approve &amp; Execute</button>
          <button class="btn-sm btn-danger" onclick="decideAction('${a.id}', 'reject')">Reject</button>
        </div>
      </div>`).join('')
    : '<div class="view-sub">No pending approvals. High-risk AI actions will appear here for confirmation.</div>';
}

function renderRules(rules) {
  $('rules-list').innerHTML = rules.length
    ? rules.map((r) => `<div class="row-between" style="padding:7px 0;border-bottom:1px solid var(--border)">
      <span><b>${esc(r.action_type)}</b> · Limit ₹${r.limit_amount}</span>
      ${r.auto_enabled ? `<button class="btn-sm btn-danger" onclick="revokeRule('${r.id}')">Revoke</button>` : '<span class="badge badge-bad">Revoked</span>'}
    </div>`).join('')
    : '<div class="view-sub">No custom autonomy rules yet.</div>';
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
    if (!name || price <= 0) return alert('Enter valid item name and price.');
    const res = await apiFetch('/products', {
      method: 'POST',
      json: { sku: 'SKU-' + Date.now(), name, price, stock_qty: stock, unit },
    });
    const created = await res.json();
    state.products.unshift(created);
    $('bq-name').value = '';
    $('bq-price').value = '';
    $('bill-quick-add').classList.add('hidden');
    renderProducts();
    loadAll();
  } catch (e) {
    alert(e.message);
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
    if (!name || price <= 0) return alert('Enter valid product name and selling price.');
    const res = await apiFetch('/products', {
      method: 'POST',
      json: { sku: 'SKU-' + Date.now(), name, price, cost_price, stock_qty, unit, gst_rate },
    });
    const created = await res.json();
    state.products.unshift(created);
    $('inv-name').value = '';
    $('inv-price').value = '';
    $('inv-cost').value = '';
    renderProducts();
    loadAll();
  } catch (e) {
    alert(e.message);
  }
}

async function adjustStock(id, delta) {
  try {
    await apiFetch(`/products/${id}/adjust`, { method: 'POST', json: { change_qty: delta, reason: 'manual_adjust' } });
    await loadAll();
  } catch (e) { alert(e.message); }
}

async function removeProduct(id) {
  try {
    await apiFetch(`/products/${id}`, { method: 'DELETE' });
    await loadAll();
  } catch (e) { alert(e.message); }
}

async function filterInventory(kind) {
  state.invFilter = kind;
  if (kind === 'all') return loadAll();
  try {
    const map = { low: '/products/alerts/low-stock', expiring: '/products/alerts/expiring', dead: '/products/alerts/dead-stock' };
    state.products = await apiFetch(map[kind]).then((r) => r.json());
    renderProducts();
  } catch (e) { alert(e.message); }
}

async function createBill() {
  try {
    const items = Object.entries(state.cart).filter(([, q]) => q > 0).map(([product_id, qty]) => ({ product_id, qty }));
    if (!items.length) return alert('Select at least 1 item quantity.');
    const customer_id = $('bill-customer-select').value || null;
    await apiFetch('/invoices', {
      method: 'POST',
      json: { customer_id, items, payment_method: state.payMethod, idempotency_key: 'web-' + Date.now() },
    });
    state.cart = {};
    await loadAll();
    alert('Invoice generated and stock updated!');
  } catch (e) { alert(e.message); }
}

async function addCustomer() {
  try {
    const name = val('cust-name');
    const phone = val('cust-phone');
    const credit_limit = Number(val('cust-credit') || 0);
    if (!name || !phone) return alert('Enter customer name and phone.');
    await apiFetch('/customers', { method: 'POST', json: { name, phone, credit_limit, consent_whatsapp: true } });
    $('cust-name').value = '';
    $('cust-phone').value = '';
    await loadAll();
  } catch (e) { alert(e.message); }
}

async function addSupplier() {
  try {
    const name = val('sup-name');
    const phone = val('sup-phone');
    const lead_time_days = Number(val('sup-lead') || 2);
    if (!name || !phone) return alert('Enter supplier name and phone.');
    await apiFetch('/suppliers', { method: 'POST', json: { name, phone, lead_time_days } });
    $('sup-name').value = '';
    $('sup-phone').value = '';
    await loadAll();
  } catch (e) { alert(e.message); }
}

async function createPO() {
  try {
    const supplier_id = $('po-supplier-select').value;
    const product_id = $('po-product-select').value;
    const qty = Number(val('po-qty') || 10);
    const cost = Number(val('po-cost') || 50);
    if (!supplier_id || !product_id) return alert('Select supplier and product.');
    await apiFetch('/purchase-orders', { method: 'POST', json: { supplier_id, items: [{ product_id, qty, cost }] } });
    await loadAll();
  } catch (e) { alert(e.message); }
}

async function receivePO(id) {
  try {
    await apiFetch(`/purchase-orders/${id}/receive`, { method: 'POST' });
    await loadAll();
  } catch (e) { alert(e.message); }
}

async function addExpense() {
  try {
    const category = $('exp-cat').value;
    const amount = Number(val('exp-amt'));
    const notes = val('exp-notes') || null;
    if (!amount || amount <= 0) return alert('Enter valid expense amount.');
    await apiFetch('/expenses', { method: 'POST', json: { category, amount, notes } });
    $('exp-amt').value = '';
    $('exp-notes').value = '';
    await loadAll();
  } catch (e) { alert(e.message); }
}

async function saveWhatsapp() {
  try {
    const phone = val('wa-number');
    if (!phone) return alert('Enter your WhatsApp phone number.');
    const res = await apiFetch('/integrations/whatsapp', { method: 'PUT', json: { config: { phone_number: phone } } });
    const data = await res.json();
    $('wa-status').textContent = data.detail || ('Connected: ' + phone);
    $('wa-status').className = 'badge badge-ok';
  } catch (e) { alert(e.message); }
}

async function sendWhatsappMsg() {
  try {
    const customer_id = $('wa-customer-select').value;
    const content = val('wa-msg-text');
    if (!customer_id || !content) return alert('Select a customer and enter message.');
    const res = await apiFetch('/comms/send', { method: 'POST', json: { customer_id, channel: 'whatsapp', content } });
    const data = await res.json();
    $('wa-msg-text').value = '';
    alert('WhatsApp message queued/sent: ' + data.status);
  } catch (e) { alert(e.message); }
}

async function decideAction(id, verb) {
  try {
    await apiFetch(`/agent/actions/${id}/${verb}`, { method: 'POST' });
    await loadAll();
  } catch (e) { alert(e.message); }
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
    const sql = val('sql-query');
    const data = await apiFetch('/reports/ask', { method: 'POST', json: { sql } }).then((r) => r.json());
    const rows = data.rows || [];
    if (!rows.length) {
      $('sql-result').textContent = 'Query returned 0 rows.';
      return;
    }
    const cols = Object.keys(rows[0]);
    $('sql-result').innerHTML = `<table class="data-table"><thead><tr>${cols.map((c) => `<th>${esc(c)}</th>`).join('')}</tr></thead><tbody>
      ${rows.map((r) => `<tr>${cols.map((c) => `<td>${esc(r[c])}</td>`).join('')}</tr>`).join('')}
    </tbody></table>`;
  } catch (e) { alert(e.message); }
}

async function createAccLink() {
  try {
    const data = await apiFetch('/accountant-links', { method: 'POST' }).then((r) => r.json());
    $('acc-link-out').textContent = `Read-only Accountant URL: ${window.location.origin}/api/v1/accountant/${data.token}`;
  } catch (e) { alert(e.message); }
}

async function downloadReport(path, filename) {
  try {
    const res = await apiFetch(path);
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  } catch (e) { alert(e.message); }
}

async function toggleAiPause() {
  try {
    const res = await apiFetch('/settings/ai-pause', { method: 'POST', json: { paused: !state.aiPaused } }).then((r) => r.json());
    state.aiPaused = !!res.ai_paused;
    $('ai-pause-btn').textContent = state.aiPaused ? 'Resume AI' : 'Pause AI';
  } catch (e) { alert(e.message); }
}

async function saveAutonomyRule() {
  try {
    await apiFetch('/autonomy-rules', {
      method: 'POST',
      json: { action_type: val('rule-action'), auto_enabled: true, limit_amount: Number(val('rule-limit') || 1000) },
    });
    await loadAll();
  } catch (e) { alert(e.message); }
}

async function revokeRule(id) {
  try {
    await apiFetch(`/autonomy-rules/${id}/revoke`, { method: 'POST' });
    await loadAll();
  } catch (e) { alert(e.message); }
}

async function runJob(name) {
  try {
    const res = await apiFetch(`/jobs/run/${name}`, { method: 'POST' }).then((r) => r.json());
    $('job-output').textContent = JSON.stringify(res);
    await loadAll();
  } catch (e) { alert(e.message); }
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
    updateShellChrome();
    alert('Business settings saved!');
  } catch (e) { alert(e.message); }
}

async function changeLanguage(lang) {
  state.language = lang;
  localStorage.setItem('udyam_lang', lang);
  updateShellChrome();
  if (state.token) {
    apiFetch('/business', { method: 'PATCH', json: { language: lang } }).catch(() => {});
  }
}

/* ---------- ASK AI SSE STREAM ---------- */
async function sendChat(preset) {
  const input = $('cmd-input');
  const msg = (preset || input.value).trim();
  if (!msg) return;
  if (!state.token) {
    openAuthModal();
    return;
  }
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
  stageReply.innerHTML = '<span style="color:var(--muted)">VyapaarAI is thinking...</span>';
  setAvatarState('thinking', 'Thinking · Planning Steps');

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
    if (!res.body) throw new Error('Streaming not supported.');

    const reader = res.body.getReader();
    const dec = new TextDecoder();
    let buf = '';
    let ev = 'message';
    let finalAnswer = '';

    const processLine = (rawLine) => {
      const line = rawLine.trim();
      if (line.startsWith('event:')) {
        ev = line.slice(6).trim();
      } else if (line.startsWith('data:')) {
        try {
          const d = JSON.parse(line.slice(5).trim());
          if (ev === 'step') {
            stepsEl.innerHTML += `<span class="badge badge-cyan">${esc(d.summary)}</span>`;
          } else if (ev === 'answer' || ev === 'approval_required') {
            finalAnswer = d.content || d.summary || '';
            log.innerHTML += `<div class="msg-bubble msg-ai">${esc(finalAnswer)}</div>`;
            stageReply.innerHTML = `<strong>${esc(state.avatarName || 'VyapaarAI')}:</strong> ${esc(finalAnswer)}`;
          } else if (ev === 'error') {
            finalAnswer = d.message || 'AI error.';
            log.innerHTML += `<div class="msg-bubble msg-ai" style="color:#fca5a5">${esc(finalAnswer)}</div>`;
            stageReply.innerHTML = `<span style="color:#fca5a5">${esc(finalAnswer)}</span>`;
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
      if (state.jarvis || state.voiceMode === 'Browser HD') {
        speakText(finalAnswer);
      } else {
        setAvatarState('idle', 'Idle · Ready');
      }
    } else {
      stageReply.textContent = 'Done.';
      setAvatarState('idle', 'Idle · Ready');
    }
    loadAll();
  } catch (e) {
    document.getElementById(thinkId)?.remove();
    const errText = e.message || 'Could not reach AI.';
    log.innerHTML += `<div class="msg-bubble msg-ai" style="color:#fca5a5">${esc(errText)}</div>`;
    stageReply.innerHTML = `<span style="color:#fca5a5">${esc(errText)}</span>`;
    setAvatarState('idle', 'Idle · Ready');
  }
}

/* ---------- BOOTSTRAP ---------- */
(async function init() {
  applyAvatarVisuals();
  initAvatarDrag();
  updateShellChrome();
  await handleOAuthCallback();
  await checkHealthDeps();
  if (state.token) {
    loadAll();
  } else {
    openAuthModal();
  }
})();

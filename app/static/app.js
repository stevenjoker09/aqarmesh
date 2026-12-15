const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => [...document.querySelectorAll(selector)];
const state = { properties: [], clients: [], requests: [], activeTab: "overview" };
const typeNames = {apartment:"شقة",villa:"فيلا",land:"أرض",shop:"محل",office:"مكتب",warehouse:"مستودع",other:"أخرى"};
const transactionNames = {sale:"بيع",rent:"إيجار"};
const statusNames = {available:"متاح",reserved:"محجوز",sold:"مباع",rented:"مؤجر"};
const esc = (value) => String(value ?? "").replace(/[&<>"']/g, (char) => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[char]));
const number = (value) => value === null || value === undefined || value === "" ? "—" : new Intl.NumberFormat("ar-DZ", {maximumFractionDigits: 1}).format(value);

async function api(path, options = {}) {
  const response = await fetch(path, {headers: {"Content-Type":"application/json", ...(options.headers || {})}, ...options});
  const data = response.status === 204 ? null : await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || data.message || `HTTP ${response.status}`);
  return data;
}
function toast(message) {
  const node = $("#toast"); node.textContent = message; node.classList.add("show");
  clearTimeout(toast.timer); toast.timer = setTimeout(() => node.classList.remove("show"), 3200);
}
function formData(form) {
  const result = Object.fromEntries(new FormData(form).entries());
  const numericFields = ["price","area_m2","bedrooms","bathrooms","min_price","max_price","min_area_m2","max_area_m2","min_bedrooms"];
  const optionalSelects = ["property_type","transaction_type"];
  for (const key of numericFields) result[key] = result[key] === "" || result[key] === undefined ? null : Number(result[key]);
  for (const key of optionalSelects) if (result[key] === "") result[key] = null;
  return result;
}
function setMessage(id, message, good = true) {
  const node = $(id); if (!node) return; node.textContent = message; node.style.color = good ? "#28856a" : "#bd5b56";
}
function showTab(tab) {
  state.activeTab = tab;
  $$(".page-section").forEach(node => node.classList.toggle("active", node.id === tab));
  $$(".nav-item").forEach(node => node.classList.toggle("active", node.dataset.tab === tab));
  const active = $(`.nav-item[data-tab="${tab}"]`);
  $("#page-title").textContent = active ? active.textContent.trim() : "نظرة عامة";
}

async function refresh() {
  const [stats, properties, clients, requests] = await Promise.all([
    api("/api/stats"), api("/api/properties"), api("/api/clients"), api("/api/requests")
  ]);
  state.properties = properties; state.clients = clients; state.requests = requests;
  $("#stat-properties").textContent = number(stats.properties);
  $("#stat-available").textContent = number(stats.available_properties);
  $("#stat-clients").textContent = number(stats.clients);
  $("#stat-requests").textContent = number(stats.requests);
  renderProperties(properties); renderClients(clients); renderRequests(requests); populateClientSelect(); populateRequestSelect();
}
function renderProperties(properties) {
  $("#property-count").textContent = `${number(properties.length)} عقار`;
  $("#properties-table").innerHTML = properties.length ? properties.map(item => `<tr>
    <td>${esc(item.title)}</td><td>${esc(typeNames[item.property_type] || item.property_type)} · ${esc(transactionNames[item.transaction_type])}</td>
    <td>${esc(item.wilaya)}${item.city ? `، ${esc(item.city)}` : ""}</td><td>${number(item.price)} ${esc(item.currency)}</td>
    <td>${item.area_m2 ? `${number(item.area_m2)} م²` : "—"}</td><td><span class="status-pill ${item.status === "available" ? "" : "muted"}">${esc(statusNames[item.status] || item.status)}</span></td></tr>`).join("") : `<tr><td colspan="6" class="empty">لا توجد عقارات بعد.</td></tr>`;
}
function renderClients(clients) {
  $("#clients-table").innerHTML = clients.length ? clients.map(item => `<tr>
    <td>${esc(item.name)}</td><td>${esc(item.phone || "—")}</td><td>${esc(item.email || "—")}</td><td>${number(item.request_count)}</td>
    <td><button class="table-action" data-share-client="${esc(item.id)}">إنشاء رابط كتالوج ↗</button></td></tr>`).join("") : `<tr><td colspan="5" class="empty">لا يوجد عملاء بعد.</td></tr>`;
}
function renderRequests(requests) {
  $("#requests-table").innerHTML = requests.length ? requests.map(item => `<tr>
    <td>${esc(item.title)}</td><td>${esc(item.client_name)}</td><td>${esc(typeNames[item.property_type] || "غير محدد")}</td>
    <td>${esc(item.wilaya || "كل المواقع")}${item.city ? `، ${esc(item.city)}` : ""}</td>
    <td>${item.min_price !== null || item.max_price !== null ? `${number(item.min_price)} – ${number(item.max_price)}` : "—"}</td>
    <td><button class="table-action" data-match-request="${esc(item.id)}">عرض المطابقات ↗</button></td></tr>`).join("") : `<tr><td colspan="6" class="empty">لا توجد طلبات بعد.</td></tr>`;
}
function populateClientSelect() {
  const select = $("#request-client"); const previous = select.value;
  select.innerHTML = `<option value="">${state.clients.length ? "اختر العميل" : "أضف عميلاً أولاً"}</option>` + state.clients.map(item => `<option value="${esc(item.id)}">${esc(item.name)}</option>`).join("");
  if (state.clients.some(item => item.id === previous)) select.value = previous;
}
function populateRequestSelect() {
  const select = $("#matching-request"); const previous = select.value;
  select.innerHTML = `<option value="">${state.requests.length ? "اختر طلب البحث" : "لا توجد طلبات"}</option>` + state.requests.map(item => `<option value="${esc(item.id)}">${esc(item.client_name)} — ${esc(item.title)}</option>`).join("");
  if (state.requests.some(item => item.id === previous)) select.value = previous;
}

$(".nav").addEventListener("click", event => { const button = event.target.closest("[data-tab]"); if (button) showTab(button.dataset.tab); });
document.addEventListener("click", async event => {
  const go = event.target.closest("[data-go]"); if (go) showTab(go.dataset.go);
  const match = event.target.closest("[data-match-request]"); if (match) { showTab("matching"); $("#matching-request").value = match.dataset.matchRequest; await runMatching(); }
  const share = event.target.closest("[data-share-client]"); if (share) await createClientShare(share.dataset.shareClient);
});

$("#property-form").addEventListener("submit", async event => {
  event.preventDefault(); const form = event.currentTarget; const data = formData(form);
  try { await api("/api/properties", {method:"POST", body:JSON.stringify(data)}); form.reset(); setMessage("#property-message", "تم حفظ العقار بنجاح."); await refresh(); toast("تمت إضافة العقار."); }
  catch (error) { setMessage("#property-message", error.message, false); }
});
$("#client-form").addEventListener("submit", async event => {
  event.preventDefault(); const form = event.currentTarget;
  try { await api("/api/clients", {method:"POST", body:JSON.stringify(formData(form))}); form.reset(); setMessage("#client-message", "تم حفظ العميل بنجاح."); await refresh(); toast("تمت إضافة العميل."); }
  catch (error) { setMessage("#client-message", error.message, false); }
});
$("#request-form").addEventListener("submit", async event => {
  event.preventDefault(); const form = event.currentTarget;
  try { await api("/api/requests", {method:"POST", body:JSON.stringify(formData(form))}); form.reset(); setMessage("#request-message", "تم حفظ الطلب بنجاح."); await refresh(); toast("تمت إضافة طلب البحث."); }
  catch (error) { setMessage("#request-message", error.message, false); }
});
$("#run-matching").addEventListener("click", runMatching);
async function runMatching() {
  const requestId = $("#matching-request").value; if (!requestId) return toast("اختر طلب بحث أولاً.");
  const results = $("#matching-results"); results.innerHTML = `<div class="empty-state">جارٍ حساب درجات التوافق...</div>`;
  try {
    const payload = await api(`/api/requests/${encodeURIComponent(requestId)}/matches`);
    if (!payload.matches.length) { results.innerHTML = `<div class="empty-state"><span>⌕</span><strong>لا توجد عقارات متاحة بعد</strong><p>أضف عقارات أو عدّل معايير الطلب.</p></div>`; return; }
    results.innerHTML = payload.matches.map(item => `<article class="match-card"><div><h3>${esc(item.title)}</h3><div class="match-meta"><span>${esc(typeNames[item.property_type] || item.property_type)} · ${esc(transactionNames[item.transaction_type])}</span><span>${esc(item.wilaya)}${item.city ? `، ${esc(item.city)}` : ""}</span><span>${number(item.price)} ${esc(item.currency)}</span><span>${item.area_m2 ? `${number(item.area_m2)} م²` : "المساحة غير محددة"}</span></div></div><div class="score-box">${number(item.score)}%<small>درجة التوافق</small></div><div class="criteria">${item.details.map(detail => `<span class="criterion ${detail.score < 60 ? "low" : ""}">${esc(detail.label)}: ${number(detail.score)}%</span>`).join("")}</div></article>`).join("");
  } catch (error) { results.innerHTML = `<div class="empty-state">${esc(error.message)}</div>`; }
}
async function createClientShare(clientId) {
  const requests = state.requests.filter(item => item.client_id === clientId);
  if (!requests.length) return toast("يجب إنشاء طلب بحث لهذا العميل أولاً.");
  const chosen = requests[0];
  try {
    const result = await api(`/api/clients/${encodeURIComponent(clientId)}/shares`, {method:"POST", body:JSON.stringify({request_id:chosen.id})});
    await navigator.clipboard.writeText(result.url).catch(() => {});
    toast("تم إنشاء رابط معاينة محلي. لن يعمل لدى العميل عن بُعد في هذه النسخة.");
    window.prompt("رابط كتالوج العميل:", result.url);
  } catch (error) { toast(error.message); }
}
$("#property-search").addEventListener("input", event => {
  const query = event.target.value.trim().toLocaleLowerCase("ar");
  renderProperties(state.properties.filter(item => [item.title,item.wilaya,item.city].join(" ").toLocaleLowerCase("ar").includes(query)));
});
$("#import-form").addEventListener("submit", async event => {
  event.preventDefault(); const file = $("#csv-file").files[0]; if (!file) return;
  try { const csv = await file.text(); const result = await api("/api/properties/import.csv", {method:"POST", headers:{"Content-Type":"text/csv; charset=utf-8"}, body:csv});
    setMessage("#import-message", `تم استيراد ${result.imported} صفاً، والأخطاء: ${result.error_count}.`, result.error_count === 0);
    if (result.errors.length) console.warn("CSV import errors", result.errors); await refresh();
  } catch (error) { setMessage("#import-message", error.message, false); }
});

refresh().catch(error => toast(`تعذر تحميل البيانات: ${error.message}`));

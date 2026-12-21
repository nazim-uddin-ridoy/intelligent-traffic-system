/**
 * Frontend JavaScript Application for Bangladesh Intelligent Traffic Violation System.
 * Supports Two Distinct Portals:
 * 1. Law Enforcement Admin Command Center (DMP & BRTA)
 * 2. Citizen E-Challan & Fine Settlement Portal
 */

let allViolations = [];
let activeLightState = "RED";
let autoCycleActive = true;
let activeChallanForPay = null;

// Individual Default Sessions so Dashboards are 100% active and working on load
let adminSession = {
  success: true,
  role: "ADMIN",
  user: {
    id: "admin-01",
    name: "SI K. Rahman",
    badge: "DMP-5582",
    station: "Shahbagh Traffic Division (DMP)",
    role: "POLICE_ADMIN"
  }
};

let citizenSession = {
  success: true,
  role: "CITIZEN",
  user: {
    id: "cit-01",
    name: "Mohammad Rafiqul Islam",
    phone: "01711234567",
    vehicle_number: "DHAKA METRO-GA 13-4567",
    role: "CITIZEN_PORTAL"
  }
};

let activePortal = "admin"; // 'admin', 'backend', or 'citizen'
let authRole = null; // null (show Role Gateway) | 'ADMIN' | 'CITIZEN'
let gatewayRole = "admin"; // 'admin' | 'citizen' selected on 1st-step Gateway
let pendingAdminPortal = "admin"; // 'admin' | 'backend' target after Admin login
let adminLoginVisible = false;
let citizenLoginVisible = false;

// Backward compatibility pointer
let currentSession = adminSession;

// Initialization
document.addEventListener("DOMContentLoaded", () => {
  loadSavedSessions();

  const path = window.location.pathname.toLowerCase();
  const hash = window.location.hash.toLowerCase();
  const savedAuthRole = sessionStorage.getItem("active_auth_role");

  if (path.includes("citizen") || path.includes("customer") || hash.includes("citizen")) {
    gatewayRole = "citizen";
    if (savedAuthRole === "CITIZEN") {
      authRole = "CITIZEN";
      activePortal = "citizen";
    }
  } else if (path.includes("backend") || hash.includes("backend")) {
    gatewayRole = "admin";
    pendingAdminPortal = "backend";
    if (savedAuthRole === "ADMIN") {
      authRole = "ADMIN";
      activePortal = "backend";
    }
  } else if (path.includes("dashboard") || path.includes("admin")) {
    gatewayRole = "admin";
    pendingAdminPortal = "admin";
    if (savedAuthRole === "ADMIN") {
      authRole = "ADMIN";
      activePortal = "admin";
    }
  } else {
    // Landing root (/) or /login -> always open cleanly on Step 1 Role Gateway unless active in session
    if (savedAuthRole === "ADMIN") {
      authRole = "ADMIN";
      activePortal = sessionStorage.getItem("active_admin_portal") || "admin";
    } else if (savedAuthRole === "CITIZEN") {
      authRole = "CITIZEN";
      activePortal = "citizen";
    } else {
      authRole = null;
    }
  }

  selectGatewayRole(gatewayRole);
  renderPortalStates();
  loadAllData();
  startClock();
  setupDropzone();

  if (authRole === "CITIZEN" && activePortal === "citizen") {
    citizenSearchChallans();
  } else if (authRole === "ADMIN" && activePortal === "backend") {
    loadSystemLab();
  }

  window.addEventListener("popstate", () => {
    const p = window.location.pathname.toLowerCase();
    if (!authRole) {
      selectGatewayRole(p.includes("citizen") || p.includes("customer") ? "citizen" : "admin");
      renderPortalStates();
      return;
    }
    if (p.includes("citizen") || p.includes("customer")) {
      switchPortal("citizen", false);
    } else if (p.includes("backend")) {
      switchPortal("backend", false);
    } else {
      switchPortal("admin", false);
    }
  });

  // Periodic poll every 3.5 seconds
  setInterval(() => {
    loadAllData(false);
  }, 3500);
});

function loadSavedSessions() {
  try {
    const adminStr = localStorage.getItem("admin_session");
    if (adminStr) {
      const parsed = JSON.parse(adminStr);
      if (parsed && parsed.user) adminSession = parsed;
    }
  } catch (e) {
    console.warn("Admin session parse error", e);
  }

  try {
    const citizenStr = localStorage.getItem("citizen_session");
    if (citizenStr) {
      const parsed = JSON.parse(citizenStr);
      if (parsed && parsed.user) citizenSession = parsed;
    }
  } catch (e) {
    console.warn("Citizen session parse error", e);
  }
}

function selectGatewayRole(role) {
  gatewayRole = role === "citizen" ? "citizen" : "admin";
  const tabAdmin = document.getElementById("gw-tab-admin");
  const tabCitizen = document.getElementById("gw-tab-citizen");
  const adminForm = document.getElementById("admin-login-view");
  const citizenForm = document.getElementById("citizen-login-view");

  if (tabAdmin) tabAdmin.classList.toggle("active", gatewayRole === "admin");
  if (tabCitizen) tabCitizen.classList.toggle("active", gatewayRole === "citizen");
  if (adminForm) adminForm.classList.toggle("hidden", gatewayRole !== "admin");
  if (citizenForm) citizenForm.classList.toggle("hidden", gatewayRole !== "citizen");
}

function renderPortalStates() {
  const switcher = document.getElementById("main-view-switcher");
  const btnNavAdmin = document.getElementById("btn-nav-admin");
  const btnNavCitizen = document.getElementById("btn-nav-citizen");
  const btnNavSystem = document.getElementById("btn-nav-system");
  const btnApiDocs = document.getElementById("btn-nav-apidocs");
  const btnReport = document.getElementById("btn-nav-report");

  const viewGateway = document.getElementById("view-gateway");
  const viewAdmin = document.getElementById("view-admin");
  const viewCitizen = document.getElementById("view-citizen");
  const viewBackend = document.getElementById("view-backend");

  const btnCancelAdmin = document.getElementById("btn-cancel-admin-login");
  const btnCancelCitizen = document.getElementById("btn-cancel-citizen-login");

  const badgeText = document.getElementById("nav-badge-text");
  const userText = document.getElementById("nav-user-text");
  const userIcon = document.getElementById("nav-user-icon");
  const btnNavLogout = document.getElementById("btn-nav-logout");

  // Show Step 1 Role Gateway when signed out or explicitly switching account
  if (!authRole || adminLoginVisible || citizenLoginVisible) {
    if (viewGateway) viewGateway.classList.add("active-view");
    if (viewAdmin) viewAdmin.classList.remove("active-view");
    if (viewCitizen) viewCitizen.classList.remove("active-view");
    if (viewBackend) viewBackend.classList.remove("active-view");

    if (switcher) switcher.classList.add("hidden");
    if (btnApiDocs) btnApiDocs.classList.add("hidden");
    if (btnReport) btnReport.classList.add("hidden");
    if (btnNavLogout) btnNavLogout.style.display = "none";

    if (btnCancelAdmin) btnCancelAdmin.classList.toggle("hidden", authRole !== "ADMIN");
    if (btnCancelCitizen) btnCancelCitizen.classList.toggle("hidden", authRole !== "CITIZEN");

    selectGatewayRole(adminLoginVisible ? "admin" : citizenLoginVisible ? "citizen" : gatewayRole);

    if (badgeText) badgeText.innerText = "PORTAL GATEWAY";
    if (userText) userText.innerText = "Select Role to Sign In";
    if (userIcon) userIcon.innerText = "BD";
    return;
  }

  // Signed in: hide Gateway and show ONLY the authorized role's portal & nav controls
  if (viewGateway) viewGateway.classList.remove("active-view");
  if (btnNavLogout) btnNavLogout.style.display = "inline-flex";

  if (authRole === "ADMIN") {
    if (switcher) switcher.classList.remove("hidden");
    if (btnNavAdmin) {
      btnNavAdmin.classList.remove("hidden");
      btnNavAdmin.classList.toggle("active", activePortal === "admin");
    }
    if (btnNavSystem) {
      btnNavSystem.classList.remove("hidden");
      btnNavSystem.classList.toggle("active", activePortal === "backend");
    }
    if (btnNavCitizen) btnNavCitizen.classList.add("hidden");
    if (btnApiDocs) btnApiDocs.classList.remove("hidden");
    if (btnReport) btnReport.classList.remove("hidden");

    if (viewAdmin) viewAdmin.classList.toggle("active-view", activePortal === "admin");
    if (viewBackend) viewBackend.classList.toggle("active-view", activePortal === "backend");
    if (viewCitizen) viewCitizen.classList.remove("active-view");

    currentSession = adminSession;
    const officerLabel = document.getElementById("admin-officer-label");
    if (officerLabel && adminSession?.user) {
      officerLabel.innerText = `${adminSession.user.name} (${adminSession.user.badge}) - ${adminSession.user.station || "Shahbagh Traffic Division (DMP)"}`;
    }
    if (badgeText) badgeText.innerText = activePortal === "backend" ? "BACKEND CONTROL" : "ADMIN DASHBOARD";
    if (userText && adminSession?.user) {
      userText.innerText = `${adminSession.user.name} (${adminSession.user.badge})`;
    }
    if (userIcon) userIcon.innerText = "DMP";
  } else {
    // Citizen / Vehicle Rider logged in: Citizen Portal ONLY (zero Admin or Backend exposure)
    if (switcher) switcher.classList.add("hidden");
    if (btnNavAdmin) btnNavAdmin.classList.add("hidden");
    if (btnNavSystem) btnNavSystem.classList.add("hidden");
    if (btnNavCitizen) btnNavCitizen.classList.remove("hidden");
    if (btnApiDocs) btnApiDocs.classList.add("hidden");
    if (btnReport) btnReport.classList.add("hidden");

    if (viewCitizen) viewCitizen.classList.add("active-view");
    if (viewAdmin) viewAdmin.classList.remove("active-view");
    if (viewBackend) viewBackend.classList.remove("active-view");

    currentSession = citizenSession;
    const citizenLabel = document.getElementById("citizen-user-label");
    if (citizenLabel && citizenSession?.user) {
      citizenLabel.innerText = `${citizenSession.user.name} (Vehicle: ${citizenSession.user.vehicle_number})`;
    }
    if (badgeText) badgeText.innerText = "CITIZEN PORTAL";
    if (userText && citizenSession?.user) {
      userText.innerText = `${citizenSession.user.name} | ${citizenSession.user.vehicle_number}`;
    }
    if (userIcon) userIcon.innerText = "BD";

    const citizenSearchInput = document.getElementById("citizen-search-input");
    if (citizenSearchInput && citizenSession?.user) {
      citizenSearchInput.value = citizenSession.user.vehicle_number;
    }
  }
}

function startClock() {
  const clockEl = document.getElementById("stream-clock");
  if (!clockEl) return;
  setInterval(() => {
    const now = new Date();
    clockEl.innerText = now.toISOString().replace("T", " ").substring(0, 19) + " BST (UTC+6)";
  }, 1000);
}

// ================= TWO-PANEL SWITCHER =================
function switchPortal(portal, updateUrl = true) {
  if (portal === "citizen") {
    authRole = "CITIZEN";
    activePortal = "citizen";
    sessionStorage.setItem("active_auth_role", "CITIZEN");
  } else if (portal === "backend") {
    authRole = "ADMIN";
    activePortal = "backend";
    sessionStorage.setItem("active_auth_role", "ADMIN");
    sessionStorage.setItem("active_admin_portal", "backend");
  } else {
    authRole = "ADMIN";
    activePortal = "admin";
    sessionStorage.setItem("active_auth_role", "ADMIN");
    sessionStorage.setItem("active_admin_portal", "admin");
  }

  adminLoginVisible = false;
  citizenLoginVisible = false;
  renderPortalStates();

  if (activePortal === "citizen") {
    citizenSearchChallans();
  } else if (activePortal === "backend") {
    loadSystemLab();
  } else {
    loadAllData(false);
  }

  if (updateUrl && window.history && window.history.pushState) {
    const slug = activePortal === "admin" ? "dashboard" : activePortal;
    window.history.pushState({ portal: activePortal }, "", "/" + slug);
  }
}

function openSystemLabView() {
  switchPortal("backend");
}

// Compatibility alias
function switchView(viewName, updateUrl = true) {
  if (viewName === "citizen" || viewName === "customer") {
    switchPortal("citizen", updateUrl);
  } else if (viewName === "detector") {
    switchPortal("admin", updateUrl);
    switchDetailTab("detector");
  } else {
    switchPortal("admin", updateUrl);
  }
}

// ================= ADMIN AUTHENTICATION =================
function showAdminLoginForm() {
  adminLoginVisible = true;
  gatewayRole = "admin";
  renderPortalStates();
}

function cancelAdminLogin() {
  adminLoginVisible = false;
  renderPortalStates();
}

async function submitAdminLogin() {
  const officerIdInput = document.getElementById("admin-officer-id");
  const passwordInput = document.getElementById("admin-password");
  const stationInput = document.getElementById("admin-station");

  const officerId = (officerIdInput && officerIdInput.value.trim()) || "DMP-5582";
  const password = (passwordInput && passwordInput.value.trim()) || "dmp2026";
  const station = (stationInput && stationInput.value) || "Shahbagh Traffic Division (DMP)";

  const btn = document.getElementById("btn-admin-login");
  if (btn) {
    btn.innerHTML = `<span>Authenticating...</span>`;
    btn.disabled = true;
  }

  const officerName = officerId.toLowerCase().includes("admin") ? "HQ Admin Controller" : "SI K. Rahman";
  adminSession = {
    success: true,
    role: "ADMIN",
    user: {
      id: "admin-01",
      name: officerName,
      badge: officerId.toUpperCase(),
      station: station,
      role: "POLICE_ADMIN"
    }
  };
  localStorage.setItem("admin_session", JSON.stringify(adminSession));
  localStorage.setItem("traffic_session", JSON.stringify(adminSession));
  sessionStorage.setItem("active_auth_role", "ADMIN");
  authRole = "ADMIN";
  activePortal = pendingAdminPortal === "backend" ? "backend" : "admin";
  pendingAdminPortal = "admin";
  sessionStorage.setItem("active_admin_portal", activePortal);

  adminLoginVisible = false;
  citizenLoginVisible = false;
  renderPortalStates();
  loadAllData(false);
  if (activePortal === "backend") {
    loadSystemLab();
  }
  if (window.history && window.history.pushState) {
    window.history.pushState({ portal: activePortal }, "", "/" + (activePortal === "backend" ? "backend" : "dashboard"));
  }

  // Background server sync
  try {
    fetch("/api/auth/admin-login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ officer_id: officerId, password: password, station: station })
    }).catch(e => console.warn("Admin login server notify:", e));
  } catch (e) {}

  setTimeout(() => {
    if (btn) {
      btn.innerHTML = `<span>Sign In as Authority Admin</span> &rarr;`;
      btn.disabled = false;
    }
  }, 300);
}

function quickDemoAdminLogin() {
  const officerIdInput = document.getElementById("admin-officer-id");
  const passwordInput = document.getElementById("admin-password");
  if (officerIdInput) officerIdInput.value = "DMP-5582";
  if (passwordInput) passwordInput.value = "dmp2026";
  submitAdminLogin();
}

function logoutAdmin() {
  authRole = null;
  adminLoginVisible = false;
  citizenLoginVisible = false;
  gatewayRole = "admin";
  sessionStorage.removeItem("active_auth_role");
  sessionStorage.removeItem("active_admin_portal");
  if (window.history && window.history.pushState) {
    window.history.pushState({ portal: "gateway" }, "", "/");
  }
  renderPortalStates();
  try {
    fetch("/api/auth/logout", { method: "POST" }).catch(() => {});
  } catch (e) {}
}

// ================= CITIZEN AUTHENTICATION =================
function showCitizenLoginForm() {
  citizenLoginVisible = true;
  gatewayRole = "citizen";
  renderPortalStates();
}

function cancelCitizenLogin() {
  citizenLoginVisible = false;
  renderPortalStates();
  if (authRole === "CITIZEN") {
    citizenSearchChallans();
  }
}

async function submitCitizenLogin() {
  const identInput = document.getElementById("citizen-login-ident");
  const plateInput = document.getElementById("citizen-login-plate");

  const ident = (identInput && identInput.value.trim()) || "01755552877";
  const plate = (plateInput && plateInput.value.trim().toUpperCase()) || "DHAKA METRO-LA 55-2877";

  const btn = document.getElementById("btn-citizen-login");
  if (btn) {
    btn.innerHTML = `<span>Validating Vehicle...</span>`;
    btn.disabled = true;
  }

  // Derive citizen name from plate
  let citizenName = "Mohammad Rafiqul Islam";
  if (plate.includes("LA 55-2877")) citizenName = "Md. Ridoy Hasan";
  else if (plate.includes("GA 31-9957")) citizenName = "Mohammad Tanvir Hossain";
  else if (plate.includes("HA 12")) citizenName = "Tanvir Ahmed";
  else if (plate.includes("LA 45")) citizenName = "Farhana Yasmin";
  else if (plate.includes("CHA 11")) citizenName = "Kamrul Hassan";

  citizenSession = {
    success: true,
    role: "CITIZEN",
    user: {
      id: "cit-01",
      name: citizenName,
      phone: ident,
      vehicle_number: plate,
      role: "CITIZEN_PORTAL"
    }
  };
  localStorage.setItem("citizen_session", JSON.stringify(citizenSession));
  localStorage.setItem("traffic_session", JSON.stringify(citizenSession));
  sessionStorage.setItem("active_auth_role", "CITIZEN");
  authRole = "CITIZEN";
  activePortal = "citizen";

  citizenLoginVisible = false;
  adminLoginVisible = false;
  const citizenSearchInput = document.getElementById("citizen-search-input");
  if (citizenSearchInput) {
    citizenSearchInput.value = plate;
  }

  renderPortalStates();
  citizenSearchChallans();
  if (window.history && window.history.pushState) {
    window.history.pushState({ portal: "citizen" }, "", "/citizen");
  }

  // Background server sync
  try {
    fetch("/api/auth/citizen-login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ phone_or_nid: ident, vehicle_plate: plate })
    }).catch(e => console.warn("Citizen login server notify:", e));
  } catch (e) {}

  setTimeout(() => {
    if (btn) {
      btn.innerHTML = `<span>Sign In as Citizen / Rider</span> &rarr;`;
      btn.disabled = false;
    }
  }, 300);
}

const presetPhones = {
  "DHAKA METRO-LA 55-2877": "01755552877",
  "DHAKA METRO-GA 31-9957": "01712319957",
  "DHAKA METRO-GA 13-4567": "01711234567",
  "DHAKA METRO-HA 12-3456": "01819876543",
  "DHAKA METRO-LA 45-8912": "01912334455",
  "CHATTA METRO-CHA 11-2233": "01610998877"
};

function quickDemoCitizenLogin() {
  const identInput = document.getElementById("citizen-login-ident");
  const plateInput = document.getElementById("citizen-login-plate");
  if (identInput) identInput.value = "01712319957";
  if (plateInput) plateInput.value = "DHAKA METRO-GA 31-9957";
  submitCitizenLogin();
}

function setCitizenPreset(plate) {
  const plateInput = document.getElementById("citizen-login-plate");
  if (plateInput) plateInput.value = plate;
  const identInput = document.getElementById("citizen-login-ident");
  if (identInput && presetPhones[plate]) {
    identInput.value = presetPhones[plate];
  }
}

function logoutCitizen() {
  authRole = null;
  adminLoginVisible = false;
  citizenLoginVisible = false;
  gatewayRole = "citizen";
  sessionStorage.removeItem("active_auth_role");
  sessionStorage.removeItem("active_admin_portal");
  if (window.history && window.history.pushState) {
    window.history.pushState({ portal: "gateway" }, "", "/");
  }
  renderPortalStates();
  try {
    fetch("/api/auth/logout", { method: "POST" }).catch(() => {});
  } catch (e) {}
}

function logoutCurrentPortal() {
  if (authRole === "CITIZEN" || activePortal === "citizen") {
    logoutCitizen();
  } else {
    logoutAdmin();
  }
}

// Backward compatibility aliases
function loginAdmin(officerId, password, station) {
  return submitAdminLogin();
}
function loginCitizen(ident, plate) {
  return submitCitizenLogin();
}
function logoutUser() {
  logoutCurrentPortal();
}

function switchDetailTab(tabId) {
  if (tabId === "system" || tabId === "audit") {
    switchPortal("backend");
    switchSystemSubtab(tabId === "audit" ? "audit" : "database");
    return;
  }

  document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
  document.querySelectorAll(".tab-content").forEach(c => c.classList.remove("active-tab"));

  const matchedBtn = document.querySelector(`.tab-btn[data-tab="${tabId}"]`);
  if (matchedBtn) {
    matchedBtn.classList.add("active");
  } else if (typeof event !== "undefined" && event && event.currentTarget) {
    event.currentTarget.classList.add("active");
  }

  const target = document.getElementById(`tab-${tabId}`);
  if (target) target.classList.add("active-tab");

  if (tabId === "brta") {
    lookupBRTA();
  }
}

// ================= DATA LOADING & RENDERING =================
async function loadAllData(showLoader = true) {
  try {
    const statsRes = await fetch("/api/stats");
    if (statsRes.ok) {
      const stats = await statsRes.json();
      renderKPIs(stats);
      updateTrafficLightUI(stats.camera_status.traffic_light, stats.camera_status.auto_cycle);
      renderAuditLogs(stats.recent_audit_logs || []);
    }

    const viosRes = await fetch("/api/violations?limit=30");
    if (viosRes.ok) {
      allViolations = await viosRes.json();
      renderLiveViolationFeed(allViolations);
      renderViolationsTable(allViolations);
    }
  } catch (err) {
    console.error("Error fetching traffic data:", err);
  }
}

function renderKPIs(stats) {
  if (!stats) return;
  const elTotal = document.getElementById("kpi-total-violations");
  if (elTotal) elTotal.innerText = stats.total_violations || 0;
  const elPending = document.getElementById("kpi-pending-challans");
  if (elPending) elPending.innerText = stats.pending_challans || 0;
  const elUnpaid = document.getElementById("kpi-unpaid-amount");
  if (elUnpaid) elUnpaid.innerText = `৳${(stats.unpaid_revenue || 0).toLocaleString()} Uncollected`;
  const elRevenue = document.getElementById("kpi-total-revenue");
  if (elRevenue) elRevenue.innerText = `৳${(stats.total_revenue || 0).toLocaleString()}`;
  const elPaid = document.getElementById("kpi-paid-challans");
  if (elPaid) elPaid.innerText = `${stats.paid_challans || 0} Paid via MFS`;
}

function renderLiveViolationFeed(violations) {
  const feed = document.getElementById("live-violation-feed");
  if (!feed) return;

  if (!violations || violations.length === 0) {
    feed.innerHTML = `<div class="empty-placeholder">No infractions recorded yet.</div>`;
    return;
  }

  feed.innerHTML = violations.slice(0, 15).map(v => {
    let typeClass = "badge-danger";
    let borderClass = "";
    if (v.violation_type === "No Helmet") { typeClass = "badge-warning"; borderClass = "type-helmet"; }
    else if (v.violation_type === "Triple Riding") { typeClass = "badge-info"; borderClass = "type-triple"; }
    else if (v.violation_type === "Over Speeding") { typeClass = "badge-primary"; borderClass = "type-speed"; }

    const thumbUrl = v.plate_crop ? `/evidence/${v.plate_crop.split(/[\\/]/).pop()}` : `/static/placeholder.jpg`;

    return `
      <div class="violation-card-item ${borderClass}" onclick="openEvidenceModalById('${v.violation_id}')">
        <div class="v-card-thumb">
          <img src="${thumbUrl}" alt="Plate Crop" onerror="this.src='/static/placeholder.jpg'" />
        </div>
        <div class="v-card-info">
          <div class="v-card-top">
            <span class="v-type-badge ${typeClass}">${v.violation_type.toUpperCase()}</span>
            <span class="v-plate">${v.vehicle_number}</span>
          </div>
          <div class="v-meta">
            <span>${v.timestamp ? v.timestamp.split(' ')[1] : ''}</span>
            <span class="v-fine">৳${v.fine_amount || 1000}</span>
          </div>
          <div class="v-meta">
            <span>${v.challan_number || 'CHALLAN-PENDING'}</span>
            <span class="status-pill ${v.payment_status === 'PAID' ? 'status-paid' : 'status-pending'}">
              ${v.payment_status || 'PENDING'}
            </span>
          </div>
        </div>
      </div>
    `;
  }).join("");
}

function renderViolationsTable(violations) {
  const tbody = document.getElementById("violations-table-body");
  if (!tbody) return;

  if (!violations || violations.length === 0) {
    tbody.innerHTML = `<tr><td colspan="9" class="text-center">No violations recorded.</td></tr>`;
    return;
  }

  tbody.innerHTML = violations.map(v => {
    return `
      <tr>
        <td><strong>${v.challan_number || v.violation_id}</strong></td>
        <td class="plate-cell">${v.vehicle_number}</td>
        <td>${v.owner_name || 'Citizen'}</td>
        <td><span class="v-type-badge badge-danger">${v.violation_type}</span></td>
        <td>${v.speed ? v.speed.toFixed(1) : '45.0'} / ${v.speed_limit || 50} km/h</td>
        <td><strong style="color: #EF4444;">৳${v.fine_amount}</strong></td>
        <td>${v.timestamp}</td>
        <td>
          <span class="status-pill ${v.payment_status === 'PAID' ? 'status-paid' : 'status-pending'}">
            ${v.payment_status || 'PENDING'}
          </span>
        </td>
        <td>
          <button class="btn btn-outline btn-sm" onclick="openEvidenceModalById('${v.violation_id}')">View Proof</button>
        </td>
      </tr>
    `;
  }).join("");
}

function filterViolationsTable() {
  const search = document.getElementById("table-search-input").value.toLowerCase();
  const typeFilter = document.getElementById("table-type-filter").value;
  const statusFilter = document.getElementById("table-status-filter").value;

  const filtered = allViolations.filter(v => {
    const matchSearch = (v.vehicle_number && v.vehicle_number.toLowerCase().includes(search)) ||
                        (v.challan_number && v.challan_number.toLowerCase().includes(search)) ||
                        (v.owner_name && v.owner_name.toLowerCase().includes(search));
    const matchType = (typeFilter === "ALL" || v.violation_type === typeFilter);
    const matchStatus = (statusFilter === "ALL" || (v.payment_status || "PENDING") === statusFilter);
    return matchSearch && matchType && matchStatus;
  });

  renderViolationsTable(filtered);
}

function renderAuditLogs(logs) {
  const container = document.getElementById("audit-list-container");
  if (!container) return;

  if (!logs || logs.length === 0) {
    container.innerHTML = `<div class="empty-state">No audit logs available.</div>`;
    return;
  }

  container.innerHTML = logs.map(l => `
    <div class="audit-item">
      <div>
        <span class="audit-actor">[${l.actor}]</span>
        <strong style="margin-left: 8px;">${l.action}</strong>: 
        <span class="audit-details">${l.details}</span>
      </div>
      <div class="audit-time">${l.timestamp}</div>
    </div>
  `).join("");
}

// ================= CONTROLLER INTERACTIONS =================
async function setTrafficLight(state) {
  try {
    const res = await fetch("/api/traffic-light", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ state: state, auto_cycle: false })
    });
    if (res.ok) {
      updateTrafficLightUI(state, false);
    }
  } catch (err) {
    console.error("Failed to update traffic light:", err);
  }
}

async function toggleAutoLight() {
  autoCycleActive = !autoCycleActive;
  try {
    const res = await fetch("/api/traffic-light", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ state: activeLightState, auto_cycle: autoCycleActive })
    });
    if (res.ok) {
      updateTrafficLightUI(activeLightState, autoCycleActive);
    }
  } catch (err) {
    console.error("Failed to toggle auto cycle:", err);
  }
}

function updateTrafficLightUI(state, autoCycle) {
  activeLightState = state;
  autoCycleActive = autoCycle;

  document.getElementById("sig-red")?.classList.toggle("active", state === "RED");
  document.getElementById("sig-yellow")?.classList.toggle("active", state === "YELLOW");
  document.getElementById("sig-green")?.classList.toggle("active", state === "GREEN");
  document.getElementById("sig-auto")?.classList.toggle("active", Boolean(autoCycle));
}

async function triggerScenario(violationType) {
  let samplePlate = "DHAKA METRO-GA 13-4567";
  if (violationType === "No Helmet") samplePlate = "DHAKA METRO-HA 12-3456";
  if (violationType === "Triple Riding") samplePlate = "DHAKA METRO-LA 45-8912";
  if (violationType === "Over Speeding") samplePlate = "CHATTA METRO-CHA 11-2233";

  try {
    const res = await fetch("/api/trigger-violation", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        violation_type: violationType,
        vehicle_plate: samplePlate,
        speed: violationType === "Over Speeding" ? 82.5 : 44.0
      })
    });
    const data = await res.json();
    if (data.success) {
      await loadAllData();
      alert(`[DMP AUTOMATIC ENFORCEMENT]\nViolation Detected: ${violationType}\nVehicle: ${samplePlate}\nBRTA E-Challan: ${data.challan_number}\nPenalty Amount: ৳${data.fine_amount}\nOfficial PDF Generated!`);
    }
  } catch (err) {
    console.error("Scenario trigger failed:", err);
  }
}

async function resetSimulation() {
  await fetch("/api/reset-simulation", { method: "POST" });
  loadAllData();
}

// ================= BRTA REGISTRY QUERY =================
async function lookupBRTA() {
  const query = document.getElementById("brta-search-input").value.trim() || "DHAKA METRO-GA 13-4567";
  const card = document.getElementById("brta-result-card");

  try {
    const res = await fetch(`/api/brta/lookup/${encodeURIComponent(query)}`);
    if (res.ok) {
      const v = await res.json();
      card.classList.remove("hidden");
      card.innerHTML = `
        <div class="rto-item"><label>BRTA REGISTRATION NUMBER:</label><span style="font-family: var(--font-mono); color: #34D399;">${v.reg_number}</span></div>
        <div class="rto-item"><label>REGISTERED OWNER:</label><span>${v.owner_name}</span></div>
        <div class="rto-item"><label>VEHICLE MAKE & MODEL:</label><span>${v.make_model}</span></div>
        <div class="rto-item"><label>VEHICLE CLASS:</label><span>${v.vehicle_type}</span></div>
        <div class="rto-item"><label>CHASSIS NUMBER:</label><span style="font-family: var(--font-mono);">${v.chassis_number || 'BRTA-DHK-CHS-8812'}</span></div>
        <div class="rto-item"><label>ENGINE NUMBER:</label><span style="font-family: var(--font-mono);">${v.engine_number || 'ENG-1102'}</span></div>
        <div class="rto-item"><label>REGISTERED CONTACT:</label><span>${v.owner_phone}</span></div>
        <div class="rto-item"><label>PERMANENT ADDRESS:</label><span>${v.address}</span></div>
        <div class="rto-item"><label>TAX TOKEN VALIDITY:</label><span style="color: #10B981;">Valid Till ${v.tax_token_validity}</span></div>
        <div class="rto-item"><label>FITNESS CERTIFICATE:</label><span style="color: #10B981;">Valid Till ${v.fitness_validity}</span></div>
      `;
    }
  } catch (err) {
    console.error("BRTA query failed:", err);
  }
}

// ================= AI VIDEO DETECTOR FEATURE =================
function setupDropzone() {
  const dropArea = document.getElementById("dropzone-area");
  if (!dropArea) return;

  ['dragenter', 'dragover'].forEach(eventName => {
    dropArea.addEventListener(eventName, (e) => {
      e.preventDefault();
      dropArea.classList.add('highlight');
    }, false);
  });

  ['dragleave', 'drop'].forEach(eventName => {
    dropArea.addEventListener(eventName, (e) => {
      e.preventDefault();
      dropArea.classList.remove('highlight');
    }, false);
  });

  dropArea.addEventListener('drop', (e) => {
    const dt = e.dataTransfer;
    const files = dt.files;
    if (files.length > 0) {
      uploadAndAnalyzeVideo(files[0]);
    }
  }, false);
}

function handleFileSelected(input) {
  if (input.files && input.files.length > 0) {
    uploadAndAnalyzeVideo(input.files[0]);
  }
}

function updateDetectorStages(activeStage) {
  const s1 = document.getElementById("stage-upload");
  const s2 = document.getElementById("stage-vision");
  const s3 = document.getElementById("stage-challan");
  const pills = [s1, s2, s3];
  pills.forEach((el, idx) => {
    if (!el) return;
    el.classList.remove("active", "done");
    const step = idx + 1;
    if (activeStage > 3 || step < activeStage) {
      el.classList.add("done");
    } else if (step === activeStage) {
      el.classList.add("active");
    }
  });
}

async function uploadAndAnalyzeVideo(file) {
  const progressContainer = document.getElementById("upload-progress-container");
  const progressBar = document.getElementById("progress-bar-fill");
  const progressText = document.getElementById("progress-pct-text");
  const statusText = document.getElementById("progress-status-text");
  const resultsSection = document.getElementById("video-results-section");
  const heroCard = document.getElementById("video-action-hero");

  progressContainer.classList.remove("hidden");
  resultsSection.classList.add("hidden");
  if (heroCard) heroCard.classList.add("hidden");

  let pct = 12;
  progressBar.style.width = `${pct}%`;
  progressText.innerText = `${pct}%`;
  statusText.innerText = `Uploading ${file.name} to Vision Core...`;
  updateDetectorStages(1);

  const interval = setInterval(() => {
    if (pct < 90) {
      pct = Math.min(90, pct + (pct < 40 ? 7 : 3));
      progressBar.style.width = `${pct}%`;
      progressText.innerText = `${pct}%`;
      if (pct >= 72) {
        updateDetectorStages(3);
        statusText.innerText = `Extracting ANPR plate & compiling H.264 proof (${pct}%)...`;
      } else if (pct >= 28) {
        updateDetectorStages(2);
        statusText.innerText = `Running YOLOv5n + Tracking on ${file.name} (${pct}%)...`;
      }
    }
  }, 450);

  const formData = new FormData();
  formData.append("file", file);

  try {
    const res = await fetch("/api/upload-video", {
      method: "POST",
      body: formData
    });

    clearInterval(interval);
    const result = await res.json();

    if (result.success) {
      updateDetectorStages(4);
      progressBar.style.width = "100%";
      progressText.innerText = "100%";
      statusText.innerText = `Detection complete in ${result.processing_time_sec || "--"}s — E-Challan Ready.`;

      setTimeout(() => {
        progressContainer.classList.add("hidden");
        displayVideoResults(result);
        loadAllData();
      }, 450);
    } else {
      alert("Analysis failed: " + (result.error || "Unknown error"));
      progressContainer.classList.add("hidden");
    }
  } catch (err) {
    clearInterval(interval);
    console.error("Upload error:", err);
    alert("Video upload failed. Check connection and file format.");
    progressContainer.classList.add("hidden");
  }
}

async function analyzeSampleDhakaVideo() {
  const progressContainer = document.getElementById("upload-progress-container");
  const progressBar = document.getElementById("progress-bar-fill");
  const progressText = document.getElementById("progress-pct-text");
  const statusText = document.getElementById("progress-status-text");
  const resultsSection = document.getElementById("video-results-section");
  const heroCard = document.getElementById("video-action-hero");

  progressContainer.classList.remove("hidden");
  resultsSection.classList.add("hidden");
  if (heroCard) heroCard.classList.add("hidden");

  let pct = 15;
  progressBar.style.width = `${pct}%`;
  progressText.innerText = `${pct}%`;
  statusText.innerText = "Loading Dhaka Traffic Surveillance Feed...";
  updateDetectorStages(1);

  const interval = setInterval(() => {
    if (pct < 90) {
      pct = Math.min(90, pct + 5);
      progressBar.style.width = `${pct}%`;
      progressText.innerText = `${pct}%`;
      updateDetectorStages(pct >= 72 ? 3 : 2);
      statusText.innerText = `AI Detector tracking vehicles & ANPR (${pct}%)...`;
    }
  }, 350);

  try {
    const res = await fetch("/api/sample-video/analyze", { method: "POST" });
    clearInterval(interval);
    const result = await res.json();

    if (result.success) {
      updateDetectorStages(4);
      progressBar.style.width = "100%";
      progressText.innerText = "100%";
      statusText.innerText = "Analysis Complete!";

      setTimeout(() => {
        progressContainer.classList.add("hidden");
        displayVideoResults(result);
        loadAllData();
      }, 400);
    }
  } catch (err) {
    clearInterval(interval);
    console.error("Sample analysis failed:", err);
    progressContainer.classList.add("hidden");
  }
}

async function analyzeCategoryVideo(videoFile, categoryName) {
  const progressContainer = document.getElementById("upload-progress-container");
  const progressBar = document.getElementById("progress-bar-fill");
  const progressText = document.getElementById("progress-pct-text");
  const statusText = document.getElementById("progress-status-text");
  const resultsSection = document.getElementById("video-results-section");
  const heroCard = document.getElementById("video-action-hero");

  if (progressContainer) progressContainer.classList.remove("hidden");
  if (resultsSection) resultsSection.classList.add("hidden");
  if (heroCard) heroCard.classList.add("hidden");

  let pct = 15;
  if (progressBar) progressBar.style.width = `${pct}%`;
  if (progressText) progressText.innerText = `${pct}%`;
  if (statusText) statusText.innerText = `Loading footage: ${categoryName}...`;
  updateDetectorStages(1);

  const interval = setInterval(() => {
    if (pct < 90) {
      pct = Math.min(90, pct + (pct < 40 ? 7 : 3));
      if (progressBar) progressBar.style.width = `${pct}%`;
      if (progressText) progressText.innerText = `${pct}%`;
      if (pct >= 72) {
        updateDetectorStages(3);
        if (statusText) statusText.innerText = `Generating ANPR & E-Challan for ${categoryName} (${pct}%)...`;
      } else {
        updateDetectorStages(2);
        if (statusText) statusText.innerText = `Running AI Vision & Tracking (${pct}%)...`;
      }
    }
  }, 400);

  try {
    const res = await fetch(`/api/sample-video/analyze?video_name=${encodeURIComponent(videoFile)}`, {
      method: "POST"
    });
    clearInterval(interval);
    const result = await res.json();

    if (result.success) {
      updateDetectorStages(4);
      if (progressBar) progressBar.style.width = "100%";
      if (progressText) progressText.innerText = "100%";
      if (statusText) statusText.innerText = `${categoryName} — Analysis Complete!`;

      setTimeout(() => {
        if (progressContainer) progressContainer.classList.add("hidden");
        displayVideoResults(result);
        loadAllData();
      }, 400);
    } else {
      clearInterval(interval);
      alert("Category video analysis failed: " + (result.error || "Unknown error"));
      if (progressContainer) progressContainer.classList.add("hidden");
    }
  } catch (err) {
    clearInterval(interval);
    console.error("Category analysis failed:", err);
    if (progressContainer) progressContainer.classList.add("hidden");
  }
}

function quickPayFromVideo(challanNo, plate, offense, amount) {
  openPaymentModalFor(challanNo, plate, offense, amount);
  setTimeout(() => {
    selectPaymentGateway("bKash");
    proceedToActualGatewayPanel();
    generateAndFillTrxId("BKASH");
  }, 150);
}

let latestUploadedResult = null;

function displayVideoResults(result) {
  const resultsSection = document.getElementById("video-results-section");
  if (resultsSection) resultsSection.classList.remove("hidden");

  // Setup annotated video player
  const videoPlayer = document.getElementById("annotated-video-player");
  const videoSource = document.getElementById("annotated-video-source");
  if (videoSource && videoPlayer) {
    videoSource.src = result.annotated_video_url;
    videoPlayer.load();
    videoPlayer.play().catch(e => console.log("Auto-play blocked:", e));
  }

  // Metadata stats
  const taskBadge = document.getElementById("video-task-id-badge");
  if (taskBadge) taskBadge.innerText = `${result.task_id} (PROCESSED IN ${result.processing_time_sec}s)`;
  const durStat = document.getElementById("video-duration-stat");
  if (durStat) durStat.innerText = `Duration: ${result.duration_seconds}s`;
  const framesStat = document.getElementById("video-frames-stat");
  if (framesStat) framesStat.innerText = `Frames: ${result.total_frames}`;
  const viosStat = document.getElementById("video-vios-count-stat");
  if (viosStat) viosStat.innerText = `Violations Found: ${result.violations_count}`;
  const timelineBadge = document.getElementById("timeline-vios-badge");
  if (timelineBadge) timelineBadge.innerText = `${result.violations_count} INFRACTIONS DETECTED`;

  // Populate AI Detection Efficiency & Model Performance Card
  const effCard = document.getElementById("video-efficiency-card");
  if (effCard && result.efficiency_metrics) {
    const em = result.efficiency_metrics;
    const covEl = document.getElementById("eff-coverage");
    const confEl = document.getElementById("eff-confidence");
    const trkEl = document.getElementById("eff-tracks");
    const fpsEl = document.getElementById("eff-fps");
    const archEl = document.getElementById("eff-model-arch");
    if (covEl) covEl.innerText = `${em.detection_coverage_pct}%`;
    if (confEl) confEl.innerText = `${em.mean_confidence_pct}%`;
    if (trkEl) trkEl.innerText = `${em.moving_violators_tracked} / ${em.active_tracks_count}`;
    if (fpsEl) fpsEl.innerText = `${em.processing_fps} FPS`;
    if (archEl) archEl.innerText = em.model_architecture || "YOLOv5n ONNX + MOT";
    effCard.classList.remove("hidden");
  } else if (effCard) {
    effCard.classList.add("hidden");
  }

  // Populate prominent AI Detection & Case Issuance Hero Banner
  const heroCard = document.getElementById("video-action-hero");
  if (heroCard && result.violations && result.violations.length > 0) {
    const primary = result.violations[0];
    const v = result.primary_violation || primary.violation;
    const c = result.primary_challan || primary.challan;
    const o = result.primary_owner || primary.owner || {};

    const isToyota = (v.vehicle_number || "").includes("31-9957");
    const isBike55 = (v.vehicle_number || "").includes("55-2877");
    const ownerName = o.owner_name || (isBike55 ? "Md. Ridoy Hasan" : (isToyota ? "Mohammad Tanvir Hossain" : "Mohammad Rafiqul Islam"));
    const ownerPhone = o.owner_phone || (isBike55 ? "+880 1755-552877" : (isToyota ? "+880 1712-319957" : "+880 1711-234567"));
    const vehModel = o.make_model || (isBike55 ? "TVS Apache RTR 160 4V (Matte Black)" : (isToyota ? "Toyota Allion A15 (Silver Metallic)" : "Toyota Premio F 1.5"));

    latestUploadedResult = {
      plate: v.vehicle_number,
      owner_name: ownerName,
      owner_phone: ownerPhone,
      challan_number: c.challan_number,
      fine_amount: v.fine_amount,
      violation_type: v.violation_type,
      section_violated: v.section_violated,
      vehicle_model: vehModel
    };
    latestDemoResult = latestUploadedResult;

    const heroPlateText = document.getElementById("hero-plate-text");
    if (heroPlateText) heroPlateText.innerText = v.vehicle_number;

    const heroVehText = document.getElementById("hero-veh-text");
    if (heroVehText) heroVehText.innerText = vehModel;

    const heroOwnerName = document.getElementById("hero-owner-name");
    if (heroOwnerName) heroOwnerName.innerText = ownerName;

    const heroOwnerPhone = document.getElementById("hero-owner-phone");
    if (heroOwnerPhone) heroOwnerPhone.innerText = ownerPhone;

    const heroChallanNo = document.getElementById("hero-challan-no");
    if (heroChallanNo) heroChallanNo.innerText = c.challan_number;

    const heroFineAmount = document.getElementById("hero-fine-amount");
    if (heroFineAmount) heroFineAmount.innerText = `৳${v.fine_amount}`;

    const heroSecBadge = document.getElementById("hero-sec-badge");
    if (heroSecBadge) heroSecBadge.innerText = v.section_violated || "Section 87, Road Transport Act 2018";

    const heroPdfLink = document.getElementById("hero-pdf-link");
    if (heroPdfLink) heroPdfLink.href = `/api/challans/${c.challan_number}/download`;

    const cropImg = document.getElementById("hero-plate-crop-img");
    if (cropImg) {
      if (v.plate_crop) {
        cropImg.src = `/evidence/${v.plate_crop.split(/[\\/]/).pop()}`;
        cropImg.classList.remove("hidden");
      } else if (isBike55) {
        cropImg.src = "/static/assets/plate_la_55_2877.jpg";
        cropImg.classList.remove("hidden");
      } else if (isToyota) {
        cropImg.src = "/static/assets/plate_ga_31_9957.jpg";
        cropImg.classList.remove("hidden");
      } else {
        cropImg.classList.add("hidden");
      }
    }

    heroCard.classList.remove("hidden");
    heroCard.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }

  // Render Chronological Timeline
  const timelineList = document.getElementById("detector-timeline-list");
  if (!result.violations || result.violations.length === 0) {
    if (timelineList) timelineList.innerHTML = `<div class="empty-state">No violations detected in this video file.</div>`;
    return;
  }

  if (timelineList) {
    timelineList.innerHTML = result.violations.map(item => {
      const v = item.violation;
      const c = item.challan;
      const thumbUrl = v.plate_crop ? `/evidence/${v.plate_crop.split(/[\\/]/).pop()}` : `/static/placeholder.jpg`;
      const sec = v.video_timestamp_sec ? `${v.video_timestamp_sec.toFixed(1)}s` : `0.0s`;

      return `
        <div class="timeline-event-card" onclick="openEvidenceModalById('${v.violation_id}')">
          <div class="v-card-thumb">
            <img src="${thumbUrl}" alt="Crop" onerror="this.src='/static/placeholder.jpg'" />
          </div>
          <div class="v-card-info">
            <div class="v-card-top">
              <span class="time-badge">⏱️ ${sec}</span>
              <span class="v-type-badge badge-danger">${v.violation_type.toUpperCase()}</span>
            </div>
            <div style="font-family: var(--font-mono); font-size: 13px; font-weight: 700; color: #FFF; margin-top: 2px;">
              ${v.vehicle_number}
            </div>
            <div class="v-meta">
              <span>${c.challan_number}</span>
              <span class="v-fine">৳${v.fine_amount}</span>
            </div>
            <div style="margin-top: 8px; display: flex; gap: 6px; flex-wrap: wrap;">
              <a href="/api/challans/${c.challan_number}/download" target="_blank" class="btn btn-outline-primary btn-sm" onclick="event.stopPropagation()">
                📄 PDF Challan
              </a>
              <button class="btn btn-success btn-sm" onclick="event.stopPropagation(); quickPayFromVideo('${c.challan_number}', '${v.vehicle_number}', '${v.violation_type}', ${v.fine_amount})">
                💳 Pay Now
              </button>
            </div>
          </div>
        </div>
      `;
    }).join("");
  }
}

async function proceedToCitizenPortalFromUpload() {
  const data = latestUploadedResult || latestDemoResult || {
    plate: "DHAKA METRO-GA 31-9957",
    owner_name: "Mohammad Tanvir Hossain",
    owner_phone: "01712319957",
    challan_number: "DMP-20261105-01-XXXX",
    fine_amount: 1000,
    violation_type: "Signal Jumping"
  };

  // 1. Switch to Citizen Portal
  switchPortal("citizen");

  // 2. Set Citizen Session & Inputs
  const rawPhone = (data.owner_phone || "01712319957").replace("+880 ", "0").replace("-", "").trim();
  citizenSession = {
    success: true,
    role: "CITIZEN",
    user: {
      id: "cit-upload-demo",
      name: data.owner_name,
      phone: rawPhone,
      vehicle_number: data.plate,
      role: "CITIZEN_PORTAL"
    }
  };
  localStorage.setItem("citizen_session", JSON.stringify(citizenSession));

  const identInput = document.getElementById("citizen-login-ident");
  const plateInput = document.getElementById("citizen-login-plate");
  if (identInput) identInput.value = rawPhone;
  if (plateInput) plateInput.value = data.plate;

  citizenLoginVisible = false;
  renderPortalStates();

  // 3. Search challans for this vehicle
  const searchInput = document.getElementById("citizen-search-input");
  if (searchInput) searchInput.value = data.plate;
  await citizenSearchChallans();

  // 4. Highlight the newly generated challan card with glowing border and scroll
  setTimeout(() => {
    const cards = document.querySelectorAll(".citizen-challan-card.unpaid");
    if (cards.length > 0) {
      cards[0].classList.add("challan-new-highlight");
      cards[0].scrollIntoView({ behavior: "smooth", block: "center" });
    }
  }, 400);

  // 5. Update demo hub if present
  const step4 = document.getElementById("demo-step-4");
  if (step4) {
    step4.classList.add("active");
    const btn4 = document.getElementById("btn-run-step4");
    if (btn4) {
      btn4.disabled = false;
      btn4.innerHTML = `🌸 Pay ৳${data.fine_amount} via bKash`;
    }
  }
}

async function handleVivaHubFileUpload(input) {
  if (!input.files || input.files.length === 0) return;
  const file = input.files[0];

  const btnStep1 = document.getElementById("btn-run-step1");
  const btnUpload = document.getElementById("btn-upload-step1");
  if (btnStep1) {
    btnStep1.disabled = true;
    btnStep1.innerHTML = `<span>Scanning...</span> ⏳`;
  }
  if (btnUpload) {
    btnUpload.disabled = true;
    btnUpload.innerHTML = `<span>Processing ${file.name.substring(0, 12)}...</span> ⏳`;
  }

  // Open Scanner Modal immediately previewing the user's actual local video file
  const localBlobUrl = URL.createObjectURL(file);
  openScannerModal("ANPR SCANNING...", "AI VISION CORE", localBlobUrl, true);

  const formData = new FormData();
  formData.append("file", file);

  try {
    const res = await fetch("/api/upload-video", {
      method: "POST",
      body: formData
    });
    const result = await res.json();

    if (result.success && result.violations && result.violations.length > 0) {
      const v = result.primary_violation || result.violations[0].violation;
      const c = result.primary_challan || result.violations[0].challan;
      const o = result.primary_owner || result.violations[0].owner || {};

      const isToyota = (v.vehicle_number || "").includes("31-9957");
      const isBike55 = (v.vehicle_number || "").includes("55-2877");
      const ownerName = o.owner_name || (isBike55 ? "Md. Ridoy Hasan" : (isToyota ? "Mohammad Tanvir Hossain" : "Mohammad Rafiqul Islam"));
      const ownerPhone = o.owner_phone || (isBike55 ? "+880 1755-552877" : (isToyota ? "+880 1712-319957" : "+880 1711-234567"));

      const demoPayload = {
        success: true,
        plate: v.vehicle_number,
        owner_name: ownerName,
        owner_phone: ownerPhone.replace("+880 ", "0").replace("-", "").trim(),
        challan_number: c.challan_number,
        violation_type: v.violation_type,
        fine_amount: v.fine_amount,
        vehicle_model: o.make_model || (isBike55 ? "TVS Apache RTR 160 4V (Matte Black)" : (isToyota ? "Toyota Allion A15 (Silver Metallic)" : "Toyota Premio")),
        location: v.location || "Dhaka Metropolitan Corridor",
        efficiency_metrics: result.efficiency_metrics || null,
        evidence: {
          main: v.evidence_image ? `/evidence/${v.evidence_image.split(/[\\/]/).pop()}` : "/sample-videos/sample_signal_jumping.jpg",
          plate: v.plate_crop ? `/evidence/${v.plate_crop.split(/[\\/]/).pop()}` : (isBike55 ? "/static/assets/plate_la_55_2877.jpg" : "/static/assets/plate_ga_31_9957.jpg")
        },
        video_clip_url: result.annotated_video_url
      };

      latestDemoResult = demoPayload;
      latestUploadedResult = demoPayload;

      // Update Scanner Modal Telemetry fluently
      updateScannerTelemetry(demoPayload);

      // Update Step 1 & Step 2 Cards
      document.getElementById("demo-step-1")?.classList.add("completed");
      const step2 = document.getElementById("demo-step-2");
      if (step2) {
        step2.classList.add("active", "completed");
        const desc2 = document.getElementById("demo-step-2-desc");
        if (desc2) desc2.innerText = `Case registered (${result.processing_time_sec || "--"}s, ${result.efficiency_metrics ? result.efficiency_metrics.detection_coverage_pct + "% coverage" : "verified"}).`;
        document.getElementById("demo-step-2-result")?.classList.remove("hidden");
        const challanEl = document.getElementById("demo-res-challan");
        if (challanEl) challanEl.innerText = c.challan_number;
        const plateEl = document.getElementById("demo-res-plate");
        if (plateEl) plateEl.innerText = v.vehicle_number;
        const fineEl = document.getElementById("demo-res-fine");
        if (fineEl) fineEl.innerText = `৳${v.fine_amount}`;
        const ownerEl = document.getElementById("demo-res-owner");
        if (ownerEl) ownerEl.innerText = ownerName;
      }

      // Unlock Step 3 (Owner Login)
      const step3 = document.getElementById("demo-step-3");
      if (step3) {
        step3.classList.add("active");
        const btn3 = document.getElementById("btn-run-step3");
        if (btn3) {
          btn3.disabled = false;
          btn3.innerHTML = `👤 Log In as ${ownerName.split(' ')[0]} ➔`;
        }
      }

      // Show Feedback Banner
      const banner = document.getElementById("demo-feedback-banner");
      if (banner) {
        banner.classList.remove("hidden");
        const fbText = document.getElementById("demo-feedback-text");
        const covInfo = result.efficiency_metrics ? ` (${result.efficiency_metrics.detection_coverage_pct}% coverage @ ${result.efficiency_metrics.processing_fps} FPS)` : "";
        if (fbText) fbText.innerText = `Detected ${v.violation_type}${covInfo} — Case ${c.challan_number} issued for ${v.vehicle_number} (${ownerName}).`;
        const actBtn = document.getElementById("btn-feedback-action");
        if (actBtn) actBtn.innerText = `Log In as ${ownerName.split(' ')[0]} ➔`;
      }

      // Also populate the full Video Detector workspace in the background
      displayVideoResults(result);
      loadAllData(false);
    } else {
      alert("Video processing completed, but no violations were confirmed. Try another video.");
      closeScannerModal();
    }
  } catch (err) {
    console.error("Upload error:", err);
    alert("Video upload failed. Check connection.");
    closeScannerModal();
  } finally {
    if (btnStep1) {
      btnStep1.disabled = false;
      btnStep1.innerHTML = `▶ Run Detection`;
    }
    if (btnUpload) {
      btnUpload.disabled = false;
      btnUpload.innerHTML = `📁 Upload Video`;
    }
    input.value = "";
  }
}

// ================= EVIDENCE INSPECTION MODAL =================
function openEvidenceModalById(violationId) {
  const v = allViolations.find(x => x.violation_id === violationId);
  if (v) {
    openEvidenceModal(v);
  }
}

function openEvidenceModal(v) {
  document.getElementById("modal-title").innerText = `BRTA Violation Evidence - ${v.violation_id}`;
  document.getElementById("modal-vio-type").innerText = (v.violation_type || "").toUpperCase();

  const getImgUrl = (path) => path ? `/evidence/${path.split(/[\\/]/).pop()}` : `/static/placeholder.jpg`;

  document.getElementById("modal-main-img").src = getImgUrl(v.evidence_image);
  document.getElementById("modal-plate-img").src = getImgUrl(v.plate_crop);
  document.getElementById("modal-face-img").src = getImgUrl(v.face_crop);

  document.getElementById("modal-plate-text").innerText = `BRTA PLATE: ${v.vehicle_number}`;
  document.getElementById("modal-challan-no").innerText = v.challan_number || "PENDING";
  document.getElementById("modal-offense").innerText = v.violation_type;
  document.getElementById("modal-section").innerText = v.section_violated || "Section 87, Road Transport Act 2018";
  document.getElementById("modal-location").innerText = v.location || "Shahbagh Intersection, Dhaka";
  document.getElementById("modal-speed").innerText = `${(v.speed || 45).toFixed(1)} km/h (Limit: ${v.speed_limit || 50} km/h)`;
  document.getElementById("modal-fine").innerText = `৳${v.fine_amount || 1000}`;

  document.getElementById("modal-owner-name").innerText = v.owner_name || "Citizen of Bangladesh";
  document.getElementById("modal-veh-model").innerText = v.make_model || "Motor Vehicle";
  document.getElementById("modal-owner-phone").innerText = v.owner_phone || "+880 1700-000000";
  document.getElementById("modal-owner-address").innerText = v.address || "Dhaka Metropolitan Area";

  // Update Driving License preview in Evidence Modal
  const dlMap = {
    "DHAKA METRO-LA 55-2877": { no: "DK0552877M", name: "Md. Ridoy Hasan", front: "/static/assets/licenses/license_dk0552877m_front.png" },
    "DHAKA METRO-GA 31-9957": { no: "DK0319957L", name: "Mohammad Tanvir Hossain", front: "/static/assets/licenses/license_dk0319957l_front.png" },
    "DHAKA METRO-GA 13-4567": { no: "DK0123456L", name: "Mohammad Rafiqul Islam", front: "/static/assets/licenses/license_dk0123456l_front.png" },
    "DHAKA METRO-HA 12-3456": { no: "DK0882194M", name: "Tanvir Ahmed Shakib", front: "/static/assets/licenses/license_dk0882194m_front.png" },
    "DHAKA METRO-LA 45-8912": { no: "DK0458912P", name: "Nusrat Jahan Chowdhury", front: "/static/assets/licenses/license_dk0458912p_front.png" },
    "CHATTA METRO-CHA 11-2233": { no: "CT0112233M", name: "Syed Farhan Ali", front: "/static/assets/licenses/license_ct0112233m_front.png" }
  };

  const dlInfo = dlMap[v.vehicle_number] || {
    no: v.license_number || "DK0123456L",
    name: v.owner_name || "Mohammad Rafiqul Islam",
    front: "/static/assets/licenses/license_dk0123456l_front.png"
  };

  const dlDriverEl = document.getElementById("modal-dl-driver-name");
  const dlNumEl = document.getElementById("modal-dl-number");
  const dlPrevEl = document.getElementById("modal-dl-preview-img");
  if (dlDriverEl) dlDriverEl.innerText = dlInfo.name;
  if (dlNumEl) dlNumEl.innerText = dlInfo.no;
  if (dlPrevEl) dlPrevEl.src = dlInfo.front;

  const statusEl = document.getElementById("modal-pay-status");
  statusEl.innerText = v.payment_status || "PENDING";
  statusEl.className = `status-pill ${v.payment_status === 'PAID' ? 'status-paid' : 'status-pending'}`;

  const pdfBtn = document.getElementById("modal-pdf-btn");
  if (v.challan_number) {
    pdfBtn.href = `/api/challans/${v.challan_number}/download`;
    pdfBtn.style.display = "inline-flex";
  } else {
    pdfBtn.style.display = "none";
  }

  document.getElementById("evidence-modal").classList.remove("hidden");
}

function closeModal() {
  document.getElementById("evidence-modal").classList.add("hidden");
}

// ================= BRTA ELECTRONIC DRIVING LICENSE MODAL LOGIC =================
let currentLoadedLicenseNo = "DK0123456L";

async function openDriverLicenseModal(query = "DK0123456L") {
  const modal = document.getElementById("license-modal");
  if (!modal) return;

  const cleanQuery = (query || "DK0123456L").trim();
  currentLoadedLicenseNo = cleanQuery;

  // Update active chip button if matching
  document.querySelectorAll(".driver-chip").forEach(btn => {
    btn.classList.toggle("active", btn.id.includes(cleanQuery.toLowerCase()));
  });

  try {
    const res = await fetch(`/api/brta/license/${encodeURIComponent(cleanQuery)}`);
    if (!res.ok) {
      console.warn("License lookup failed for", cleanQuery);
      return;
    }
    const data = await res.json();

    // 1. Text Details
    const safeSet = (id, val) => {
      const el = document.getElementById(id);
      if (el) el.innerText = val || "--";
    };

    safeSet("dl-name-en", data.driver_name);
    safeSet("dl-name-bn", data.driver_bangla_name);
    safeSet("dl-father", data.father_or_husband);
    safeSet("dl-dob", data.date_of_birth);
    safeSet("dl-blood", data.blood_group);
    safeSet("dl-nid", data.nid_number);
    safeSet("dl-number-display", data.license_number);
    safeSet("dl-type", data.license_type);
    safeSet("dl-circle", data.issuing_circle);
    safeSet("dl-issue", data.issue_date);
    safeSet("dl-expiry", data.expiry_date);
    safeSet("dl-linked-plate", data.linked_vehicle_reg);
    safeSet("dl-chip-uid", data.chip_uid);

    const statusBadge = document.getElementById("dl-status-badge");
    if (statusBadge) {
      statusBadge.innerText = data.status || "ACTIVE / VALID";
      statusBadge.className = data.status && data.status.includes("ACTIVE") ? "badge badge-success" : "badge badge-danger";
    }

    // 2. Demerit Points
    const usedPoints = data.demerit_points || 0;
    const maxPoints = data.max_demerit_points || 12;
    const pointsScore = document.getElementById("dl-points-score");
    const pointsFill = document.getElementById("dl-points-fill");
    const pointsCaption = document.getElementById("dl-points-caption");

    if (pointsScore) pointsScore.innerText = `${usedPoints} / ${maxPoints} Points Accrued`;
    if (pointsFill) {
      const pct = Math.min(100, Math.round((usedPoints / maxPoints) * 100));
      pointsFill.style.width = `${pct}%`;
      if (usedPoints >= 8) {
        pointsFill.style.background = "linear-gradient(90deg, #F59E0B, #EF4444)";
      } else {
        pointsFill.style.background = "linear-gradient(90deg, #10B981, #F59E0B)";
      }
    }
    if (pointsCaption) {
      const remaining = Math.max(0, maxPoints - usedPoints);
      pointsCaption.innerHTML = `✅ <strong>${remaining} Points Remaining</strong>. Under Section 114, reaching 12 demerit points results in automatic driving license suspension for 1 year.`;
    }

    // 3. Vehicle Classes
    const classesCont = document.getElementById("dl-classes-container");
    if (classesCont) {
      const classesStr = data.vehicle_classes || "LIGHT, MOTORCYCLE";
      let pillsHtml = "";
      if (classesStr.includes("LIGHT")) pillsHtml += '<span class="class-pill active">🚗 Light Motor Vehicle (Private Car / Microbus)</span> ';
      if (classesStr.includes("MOTORCYCLE")) pillsHtml += '<span class="class-pill active">🏍️ Motorcycle (Two-Wheeler)</span> ';
      if (classesStr.includes("MEDIUM") || classesStr.includes("PSV")) pillsHtml += '<span class="class-pill active">🚐 Public Service Vehicle (PSV Bus/Truck)</span> ';
      classesCont.innerHTML = pillsHtml || '<span class="class-pill active">🚗 Authorized Motor Vehicle</span>';
    }

    // 4. Card Images
    const frontImg = document.getElementById("dl-card-img-front");
    const backImg = document.getElementById("dl-card-img-back");
    if (frontImg && data.card_front_url) frontImg.src = data.card_front_url;
    if (backImg && data.card_back_url) backImg.src = data.card_back_url;

    // Reset to front view
    switchLicenseCardSide("front");

    // 5. Connectivity Ping Telemetry
    if (data.connectivity && data.connectivity.socket_latency_ms) {
      const pingEl = document.getElementById("dl-ping-time");
      if (pingEl) pingEl.innerText = `${data.connectivity.socket_latency_ms} ms`;
    }

    modal.classList.remove("hidden");
  } catch (err) {
    console.error("Error loading driving license:", err);
  }
}

function loadDriverLicenseModal(dlNumber) {
  openDriverLicenseModal(dlNumber);
}

function switchLicenseCardSide(side) {
  const frontImg = document.getElementById("dl-card-img-front");
  const backImg = document.getElementById("dl-card-img-back");
  const btnFront = document.getElementById("btn-show-front");
  const btnBack = document.getElementById("btn-show-back");

  if (side === "front") {
    if (frontImg) frontImg.classList.remove("hidden");
    if (backImg) backImg.classList.add("hidden");
    if (btnFront) btnFront.classList.add("active");
    if (btnBack) btnBack.classList.remove("active");
  } else {
    if (frontImg) frontImg.classList.add("hidden");
    if (backImg) backImg.classList.remove("hidden");
    if (btnFront) btnFront.classList.remove("active");
    if (btnBack) btnBack.classList.add("active");
  }
}

function closeDriverLicenseModal() {
  const modal = document.getElementById("license-modal");
  if (modal) modal.classList.add("hidden");
}

function openDriverLicenseModalFromEvidence() {
  const dlNumEl = document.getElementById("modal-dl-number");
  const dlNo = dlNumEl ? dlNumEl.innerText.trim() : "DK0123456L";
  openDriverLicenseModal(dlNo);
}

// ================= CITIZEN PUBLIC PORTAL & VEHICLE REGISTRY =================
async function citizenSearchChallans() {
  const query = document.getElementById("citizen-search-input").value.trim();
  const listEl = document.getElementById("citizen-challans-list");
  const clearedSection = document.getElementById("citizen-cleared-section");
  const paidListEl = document.getElementById("citizen-paid-list");
  const vehCardEl = document.getElementById("citizen-vehicle-summary");
  const pendingBadge = document.getElementById("citizen-pending-count-badge");
  const clearedBadge = document.getElementById("citizen-cleared-count-badge");

  if (!query) return;

  listEl.innerHTML = `<div class="empty-state-citizen"><span class="empty-icon-lg">⏳</span><h3>Querying Central BRTA Database...</h3><p>Retrieving vehicle registration, fitness compliance, and traffic violation records...</p></div>`;

  try {
    // 1. Parallel fetch for challans and BRTA vehicle record
    const [challansRes, brtaRes] = await Promise.allSettled([
      fetch(`/api/challans/search/${encodeURIComponent(query)}`),
      fetch(`/api/brta/lookup/${encodeURIComponent(query)}`)
    ]);

    let challans = [];
    if (challansRes.status === "fulfilled" && challansRes.value.ok) {
      challans = await challansRes.value.json();
    }

    let veh = null;
    if (brtaRes.status === "fulfilled" && brtaRes.value.ok) {
      veh = await brtaRes.value.json();
    } else if (challans.length > 0 && challans[0].vehicle_number) {
      // Lookup using vehicle number from challan
      const fallbackRes = await fetch(`/api/brta/lookup/${encodeURIComponent(challans[0].vehicle_number)}`);
      if (fallbackRes.ok) veh = await fallbackRes.json();
    }

    // 2. Render BRTA Vehicle Card & Linked Smart Card Driving License
    let dlRecord = null;
    try {
      const dlRes = await fetch(`/api/brta/license/${encodeURIComponent(query)}`);
      if (dlRes.ok) dlRecord = await dlRes.json();
    } catch (e) {}

    if (veh && vehCardEl) {
      vehCardEl.classList.remove("hidden");
      vehCardEl.innerHTML = `
        <div class="cv-header">
          <div class="cv-title-wrap">
            <h3>🏛️ CENTRAL BRTA MOTOR VEHICLE REGISTRATION RECORD</h3>
            <span style="font-size:12px; color:var(--text-muted);">Verified against Government of Bangladesh National Registry</span>
          </div>
          <div class="cv-plate-pill">
            <span>🇧🇩</span> ${veh.registration_number || query}
          </div>
        </div>
        <div class="cv-specs-grid">
          <div class="cv-spec-item">
            <span class="spec-label">Registered Owner</span>
            <span class="spec-val">${veh.owner_name || 'Citizen of Bangladesh'}</span>
          </div>
          <div class="cv-spec-item">
            <span class="spec-label">Vehicle Class</span>
            <span class="spec-val">${veh.vehicle_class || 'Motor Vehicle'}</span>
          </div>
          <div class="cv-spec-item">
            <span class="spec-label">Tax Token Expiry</span>
            <span class="spec-val">${veh.tax_token_expiry || '2027-01-15'}</span>
          </div>
          <div class="cv-spec-item">
            <span class="spec-label">Fitness Certificate</span>
            <span class="spec-val">${veh.fitness_expiry || '2026-11-30'}</span>
          </div>
          <div class="cv-spec-item">
            <span class="spec-label">Engine / Chassis</span>
            <span class="spec-val">${veh.engine_number ? veh.engine_number.substring(0, 10) + '...' : 'ENG-88219'}</span>
          </div>
          <div class="cv-spec-item">
            <span class="spec-label">BRTA Registration Status</span>
            <span class="spec-val" style="color:#006A4E;">${veh.status || 'ACTIVE & COMPLIANT'}</span>
          </div>
        </div>
        <div class="cv-license-connect-box">
          <div class="lic-connect-left">
            <span class="lic-icon">🪪</span>
            <div>
              <strong>Linked Smart Card Driving Licence: <span class="mono-font" style="color:#0369A1;">${dlRecord ? dlRecord.license_number : 'DK0123456L'}</span></strong>
              <small style="display:block; color:#475569;">Status: ${dlRecord ? dlRecord.status : 'ACTIVE / VALID'} | Permitted: ${dlRecord ? dlRecord.vehicle_classes : 'LIGHT, MOTORCYCLE'} | Chip: ISO 7816 AFIS</small>
            </div>
          </div>
          <button type="button" class="btn btn-outline-info btn-sm" onclick="openDriverLicenseModal('${dlRecord ? dlRecord.license_number : 'DK0123456L'}')">
            🪪 View Official Smart Card Licence (Front &amp; Back) ➔
          </button>
        </div>
      `;
    } else if (vehCardEl) {
      vehCardEl.classList.add("hidden");
    }

    // 3. Process Challans
    const pendingChallans = challans.filter(c => c.payment_status !== "PAID");
    const paidChallans = challans.filter(c => c.payment_status === "PAID");

    if (pendingBadge) pendingBadge.innerText = `${pendingChallans.length} ACTION REQUIRED`;
    if (clearedBadge) clearedBadge.innerText = `${paidChallans.length} CLEARED`;

    if (!challans || challans.length === 0) {
      listEl.innerHTML = `
        <div class="empty-state-citizen" style="border-color: rgba(0, 230, 118, 0.3);">
          <span class="empty-icon-lg" style="color:#00E676;">✅</span>
          <h3 style="color:#00E676;">No Outstanding Violations Found!</h3>
          <p>Registration <strong>${query}</strong> is in full compliance with DMP & BRTA regulations. No pending traffic e-challans exist.</p>
        </div>
      `;
      if (clearedSection) clearedSection.classList.add("hidden");
      return;
    }

    // Render Pending Challans
    if (pendingChallans.length === 0) {
      listEl.innerHTML = `
        <div class="empty-state-citizen" style="border-color: rgba(0, 230, 118, 0.3);">
          <span class="empty-icon-lg" style="color:#00E676;">🎉</span>
          <h3 style="color:#00E676;">All Clear! Zero Pending Fines</h3>
          <p>All previously issued traffic e-challans for this vehicle have been settled.</p>
        </div>
      `;
    } else {
      const visiblePending = pendingChallans.slice(0, 20);
      const capNotice = pendingChallans.length > 20
        ? `<div class="citizen-cap-notice">Showing latest <strong>20</strong> of <strong>${pendingChallans.length.toLocaleString()}</strong> pending E-Challans for fast portal loading.</div>`
        : "";
      listEl.innerHTML = capNotice + visiblePending.map(c => {
        const photoUrl = c.evidence_image ? `/evidence/${c.evidence_image.split(/[\\/]/).pop()}` : `/static/placeholder.jpg`;
        const fineFormatted = (c.fine_amount || 1000).toLocaleString();

        return `
          <div class="citizen-challan-card unpaid">
            <div class="ccc-top-bar">
              <div class="ccc-id-wrap">
                <span class="ccc-id">${c.challan_number}</span>
                <span class="badge badge-danger">🔴 UNPAID - ACTION REQUIRED</span>
              </div>
              <div class="ccc-section-code">
                ⚖️ ${c.section_violated || "Road Transport Act 2018"}
              </div>
            </div>

            <div class="ccc-body-grid">
              <!-- Evidence Snapshot Thumbnail with Zoom -->
              <div class="ccc-evidence-preview" onclick="openEvidenceModalById('${c.violation_id}')" title="Click to inspect 3-angle photographic evidence">
                <img src="${photoUrl}" alt="Photographic Proof" onerror="this.src='/static/placeholder.jpg'" />
                <div class="ccc-preview-overlay">
                  <span>📸 CCTV PROOF</span>
                  <span>🔍 CLICK TO INSPECT</span>
                </div>
              </div>

              <!-- Violation Specifics -->
              <div class="ccc-details-col">
                <div class="ccc-offense-title">${c.violation_type}</div>
                <div class="ccc-meta-row">
                  <span>📅 Date: <strong>${c.timestamp}</strong></span>
                  <span>📍 Location: <strong>${c.location || 'Shahbagh Intersection, Dhaka'}</strong></span>
                </div>
                <div class="ccc-meta-row">
                  <span>⚡ Speed Recorded: <strong>${c.speed ? c.speed.toFixed(1) : '45.0'} km/h</strong> (Limit: ${c.speed_limit || 50} km/h)</span>
                  <span>🚗 Plate: <strong>${c.vehicle_number}</strong></span>
                </div>
                <div class="ccc-due-notice">
                  ⚠️ Notice: Statutory settlement window is 15 calendar days from issuance.
                </div>
              </div>

              <!-- Action & Settlement Box -->
              <div class="ccc-action-col">
                <div class="ccc-fine-amount">৳${fineFormatted}</div>
                <div class="ccc-fine-sub">Convenience Fee: ৳0 (Official)</div>
                <div class="ccc-btns-wrap">
                  <button class="btn btn-success" onclick="openPaymentModalFor('${c.challan_number}', '${c.vehicle_number}', '${c.violation_type}', ${c.fine_amount})">
                    💳 Pay Fine (bKash/Nagad)
                  </button>
                  <button class="btn btn-outline btn-sm" onclick="openEvidenceModalById('${c.violation_id}')">
                    🔍 Inspect Photo Proof
                  </button>
                  <a href="/api/challans/${c.challan_number}/download" target="_blank" class="btn btn-outline btn-sm">
                    📄 Official E-Challan PDF
                  </a>
                  <button class="btn btn-outline-warning btn-sm" onclick="openDisputeModal('${c.challan_number}', '${c.violation_type}', ${c.fine_amount})">
                    ⚖️ Dispute / Contest Fine
                  </button>
                </div>
              </div>
            </div>
          </div>
        `;
      }).join("");
    }

    // Render Cleared / Paid Challans (cap to latest 15 for instant DOM performance)
    if (paidChallans.length > 0 && clearedSection && paidListEl) {
      clearedSection.classList.remove("hidden");
      paidListEl.innerHTML = paidChallans.slice(0, 15).map(c => {
        const photoUrl = c.evidence_image ? `/evidence/${c.evidence_image.split(/[\\/]/).pop()}` : `/static/placeholder.jpg`;
        const fineFormatted = (c.fine_amount || 1000).toLocaleString();

        return `
          <div class="citizen-challan-card paid">
            <div class="ccc-top-bar">
              <div class="ccc-id-wrap">
                <span class="ccc-id">${c.challan_number}</span>
                <span class="badge badge-success">🟢 PAID & CLEARED</span>
              </div>
              <div class="ccc-section-code" style="color: #34D399;">
                Transaction ID: <strong>${c.transaction_id || 'MFS-CONFIRMED'}</strong>
              </div>
            </div>

            <div class="ccc-body-grid">
              <div class="ccc-evidence-preview" onclick="openEvidenceModalById('${c.violation_id}')">
                <img src="${photoUrl}" alt="Photographic Proof" onerror="this.src='/static/placeholder.jpg'" />
                <div class="ccc-preview-overlay">
                  <span>📸 VERIFIED PROOF</span>
                  <span>CLEARED</span>
                </div>
              </div>

              <div class="ccc-details-col">
                <div class="ccc-offense-title">${c.violation_type}</div>
                <div class="ccc-meta-row">
                  <span>📅 Date: <strong>${c.timestamp}</strong></span>
                  <span>📍 Location: <strong>${c.location || 'Shahbagh Intersection, Dhaka'}</strong></span>
                </div>
                <div class="ccc-meta-row">
                  <span>🚗 Plate: <strong>${c.vehicle_number}</strong></span>
                  <span>💳 Method: <strong>${c.payment_method || 'bKash MFS'}</strong></span>
                </div>
                <div style="font-size: 12px; color: #10B981; margin-top: 4px;">
                  ✓ Central BRTA clearance certificate issued and digitally stamped.
                </div>
              </div>

              <div class="ccc-action-col">
                <div class="ccc-fine-amount paid-amount">৳${fineFormatted}</div>
                <div class="ccc-fine-sub">STATUS: SETTLED IN FULL</div>
                <div class="ccc-btns-wrap">
                  <a href="/api/challans/${c.challan_number}/download" target="_blank" class="btn btn-primary btn-sm">
                    📄 Download Clearance Certificate (PDF)
                  </a>
                  <button class="btn btn-outline btn-sm" onclick="openEvidenceModalById('${c.violation_id}')">
                    🔍 View Archived Proof
                  </button>
                </div>
              </div>
            </div>
          </div>
        `;
      }).join("");
    } else if (clearedSection) {
      clearedSection.classList.add("hidden");
    }

  } catch (err) {
    console.error("Citizen search error:", err);
    listEl.innerHTML = `<div class="empty-state-citizen"><span class="empty-icon-lg">⚠️</span><h3>Connection Error</h3><p>Unable to retrieve records from BRTA server. Please verify connection.</p></div>`;
  }
}

function quickSearch(plate) {
  document.getElementById("citizen-search-input").value = plate;
  citizenSearchChallans();
}

// ================= CITIZEN DISPUTE / APPEAL FLOW =================
let activeDisputeChallan = null;

function openDisputeModal(challanNo, offense, amount) {
  activeDisputeChallan = { challanNo, offense, amount };
  document.getElementById("disp-challan-id").innerText = challanNo;
  document.getElementById("disp-offense").innerText = offense;
  document.getElementById("disp-amount").innerText = `৳${amount.toLocaleString()}`;
  document.getElementById("disp-reason-select").value = "";
  document.getElementById("disp-notes").value = "";

  document.getElementById("dispute-modal").classList.remove("hidden");
}

function closeDisputeModal() {
  document.getElementById("dispute-modal").classList.add("hidden");
  activeDisputeChallan = null;
}

async function submitDispute() {
  if (!activeDisputeChallan) return;
  const challanNo = activeDisputeChallan.challanNo;
  const reason = document.getElementById("disp-reason-select").value;
  if (!reason) {
    alert("Please select a statutory ground for your dispute.");
    return;
  }
  const name = document.getElementById("disp-citizen-name").value.trim() || "Citizen of Bangladesh";
  const phone = document.getElementById("disp-citizen-phone").value.trim() || "01711234567";
  const notes = document.getElementById("disp-notes").value.trim();

  const btn = document.getElementById("btn-submit-dispute");
  btn.innerText = "Submitting to Review Board...";
  btn.disabled = true;

  try {
    const res = await fetch(`/api/challans/${challanNo}/dispute`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        reason: reason,
        citizen_name: name,
        citizen_phone: phone,
        notes: notes
      })
    });
    const result = await res.json();
    if (result.success) {
      alert(`[DISPUTE SUBMITTED SUCCESSFULLY]\nTracking Reference: ${result.dispute_id}\n\n${result.message}`);
      closeDisputeModal();
      await loadAllData();
    } else {
      alert("Failed to lodge dispute. Please check your information.");
    }
  } catch (err) {
    console.error("Dispute error:", err);
    alert("An error occurred while submitting your dispute.");
  } finally {
    btn.innerText = "⚖️ Submit Dispute to BRTA Review Board";
    btn.disabled = false;
  }
}

// ==========================================================================
// IN-DEPTH BANGLADESH MULTI-STAGE PAYMENT GATEWAY SYSTEM
// Stage 1: Method Selection (bKash / Nagad / Rocket / Upay / Sonali Bank)
// Stage 2: Dynamic Branded Gateway Panel with custom TrxID input & verification
// Stage 3: Official BRTA Clearance Certificate & PDF Download
// ==========================================================================

let selectedGateway = "bKash";
let currentPaymentStage = 1;

function selectPaymentGateway(gateway) {
  selectedGateway = gateway;

  // Update hidden radio button
  const radios = document.querySelectorAll('input[name="pay-method-choice"]');
  radios.forEach(r => {
    r.checked = (r.value === gateway);
  });

  // Update visually active card styling
  const cards = document.querySelectorAll(".method-card-new");
  cards.forEach(c => {
    const r = c.querySelector('input[name="pay-method-choice"]');
    if (r && r.value === gateway) {
      c.classList.add("active");
    } else {
      c.classList.remove("active");
    }
  });
}

function goToPaymentStage(stage) {
  currentPaymentStage = stage;
  const stage1 = document.getElementById("pay-stage-1");
  const stage2 = document.getElementById("pay-stage-2");
  const stage3 = document.getElementById("pay-stage-3");

  const pill1 = document.getElementById("pay-nav-step-1");
  const pill2 = document.getElementById("pay-nav-step-2");
  const pill3 = document.getElementById("pay-nav-step-3");

  if (stage1) stage1.classList.toggle("hidden", stage !== 1);
  if (stage2) stage2.classList.toggle("hidden", stage !== 2);
  if (stage3) stage3.classList.toggle("hidden", stage !== 3);

  if (pill1) {
    pill1.classList.toggle("active", stage === 1);
    pill1.classList.toggle("completed", stage > 1);
  }
  if (pill2) {
    pill2.classList.toggle("active", stage === 2);
    pill2.classList.toggle("completed", stage > 2);
  }
  if (pill3) {
    pill3.classList.toggle("active", stage === 3);
    pill3.classList.toggle("completed", stage === 3);
  }
}

function proceedToActualGatewayPanel() {
  goToPaymentStage(2);

  // Hide all dynamic panels first
  document.getElementById("gateway-panel-bkash")?.classList.add("hidden");
  document.getElementById("gateway-panel-nagad")?.classList.add("hidden");
  document.getElementById("gateway-panel-rocket")?.classList.add("hidden");
  document.getElementById("gateway-panel-bank")?.classList.add("hidden");

  // Show active panel based on selectedGateway
  if (selectedGateway === "bKash") {
    document.getElementById("gateway-panel-bkash")?.classList.remove("hidden");
  } else if (selectedGateway === "Nagad") {
    document.getElementById("gateway-panel-nagad")?.classList.remove("hidden");
  } else if (selectedGateway === "Rocket" || selectedGateway === "Upay") {
    document.getElementById("gateway-panel-rocket")?.classList.remove("hidden");
  } else {
    document.getElementById("gateway-panel-bank")?.classList.remove("hidden");
  }
}

function backToGatewaySelection() {
  goToPaymentStage(1);
}

function generateAndFillTrxId(prefix) {
  let trx = "";
  const chars = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
  let randomStr = "";
  for (let i = 0; i < 7; i++) {
    randomStr += chars.charAt(Math.floor(Math.random() * chars.length));
  }

  if (prefix === "BKASH") {
    trx = "9A" + randomStr;
    const input = document.getElementById("bkash-trx-id");
    if (input) {
      input.value = trx;
      highlightField(input);
    }
  } else if (prefix === "NAGAD") {
    trx = "NG" + randomStr;
    const input = document.getElementById("nagad-trx-id");
    if (input) {
      input.value = trx;
      highlightField(input);
    }
  } else if (prefix === "ROCKET") {
    trx = "RK" + Math.floor(100000 + Math.random() * 900000);
    const input = document.getElementById("rocket-trx-id");
    if (input) {
      input.value = trx;
      highlightField(input);
    }
  } else if (prefix === "SONALI") {
    trx = "TR-DMP-" + Math.floor(10000 + Math.random() * 90000);
    const input = document.getElementById("bank-trx-id");
    if (input) {
      input.value = trx;
      highlightField(input);
    }
  }
  return trx;
}

function highlightField(el) {
  el.style.transition = "background-color 0.2s, box-shadow 0.2s";
  el.style.backgroundColor = "rgba(56, 189, 248, 0.25)";
  el.style.boxShadow = "0 0 10px rgba(56, 189, 248, 0.6)";
  setTimeout(() => {
    el.style.backgroundColor = "";
    el.style.boxShadow = "";
  }, 400);
}

function openPaymentModalFor(challanNo, plate, offense, amount) {
  activeChallanForPay = { challanNo, plate, offense, amount };

  // Fill stage 1 summary
  const challanEl = document.getElementById("pay-challan-id");
  const plateEl = document.getElementById("pay-vehicle-no");
  const offenseEl = document.getElementById("pay-offense-desc");
  const amountEl = document.getElementById("pay-amount-display");

  if (challanEl) challanEl.innerText = challanNo;
  if (plateEl) plateEl.innerText = plate;
  if (offenseEl) offenseEl.innerText = offense;
  if (amountEl) amountEl.innerText = `৳${amount.toLocaleString()}`;

  // Fill dynamic panel amounts
  const amtStr = `৳${amount.toLocaleString()}`;
  const bkAmt = document.getElementById("bkash-display-amount");
  const ngAmt = document.getElementById("nagad-display-amount");
  const rkAmt = document.getElementById("rocket-display-amount");
  const bkBankAmt = document.getElementById("bank-display-amount");
  if (bkAmt) bkAmt.innerText = amtStr;
  if (ngAmt) ngAmt.innerText = amtStr;
  if (rkAmt) rkAmt.innerText = amtStr;
  if (bkBankAmt) bkBankAmt.innerText = amtStr;

  // Update button texts with amount
  const bkBtn = document.getElementById("btn-submit-bkash");
  const ngBtn = document.getElementById("btn-submit-nagad");
  if (bkBtn) bkBtn.innerHTML = `<span>Confirm bKash Payment (${amtStr})</span> ➔`;
  if (ngBtn) ngBtn.innerHTML = `<span>Confirm Nagad Payment (${amtStr})</span> ➔`;

  // Pre-generate TrxIDs so fields are ready
  generateAndFillTrxId("BKASH");
  generateAndFillTrxId("NAGAD");
  generateAndFillTrxId("ROCKET");
  generateAndFillTrxId("SONALI");

  // Reset to Stage 1 and default bKash
  selectPaymentGateway("bKash");
  goToPaymentStage(1);

  // Show modal
  document.getElementById("payment-modal").classList.remove("hidden");
}

function closePaymentModal() {
  document.getElementById("payment-modal").classList.add("hidden");
  activeChallanForPay = null;
  goToPaymentStage(1);
}

async function submitInDepthPayment(method) {
  if (!activeChallanForPay) return;
  const challanNo = activeChallanForPay.challanNo;

  let walletNumber = "";
  let trxId = "";

  if (method === "bKash") {
    walletNumber = document.getElementById("bkash-account-number")?.value.trim() || "01711234567";
    trxId = document.getElementById("bkash-trx-id")?.value.trim() || generateAndFillTrxId("BKASH");
  } else if (method === "Nagad") {
    walletNumber = document.getElementById("nagad-account-number")?.value.trim() || "01711234567";
    trxId = document.getElementById("nagad-trx-id")?.value.trim() || generateAndFillTrxId("NAGAD");
  } else if (method === "Rocket" || method === "Upay") {
    walletNumber = document.getElementById("rocket-account-number")?.value.trim() || "017112345678";
    trxId = document.getElementById("rocket-trx-id")?.value.trim() || generateAndFillTrxId("ROCKET");
  } else {
    walletNumber = document.getElementById("bank-account-number")?.value.trim() || "SB-TREASURY-01";
    trxId = document.getElementById("bank-trx-id")?.value.trim() || generateAndFillTrxId("SONALI");
  }

  // Show verification loading overlay
  const overlay = document.getElementById("payment-verifying-overlay");
  const titleEl = document.getElementById("verifying-status-title");
  const descEl = document.getElementById("verifying-status-desc");

  if (overlay) overlay.classList.remove("hidden");
  if (titleEl) titleEl.innerText = `Connecting to ${method} Gateway...`;
  if (descEl) descEl.innerText = `Validating TrxID (${trxId}) with Bangladesh Bank switch...`;

  try {
    // Artificial small delay for realistic UX verification (600ms)
    await new Promise(r => setTimeout(r, 600));

    const res = await fetch(`/api/challans/${challanNo}/pay`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        payment_method: method,
        payer_name: "Citizen Motorist",
        card_or_vpa: walletNumber,
        transaction_id: trxId
      })
    });

    const result = await res.json();
    if (result.success) {
      // Transition to Stage 3: Official Clearance Receipt
      goToPaymentStage(3);

      // Populate Receipt Details
      const recChallan = document.getElementById("rec-challan-no");
      const recPlate = document.getElementById("rec-plate-no");
      const recMethod = document.getElementById("rec-method");
      const recTrx = document.getElementById("rec-trx-id");
      const recAmount = document.getElementById("rec-amount");
      const recTime = document.getElementById("rec-timestamp");
      const pdfBtn = document.getElementById("btn-download-receipt-pdf");

      if (recChallan) recChallan.innerText = challanNo;
      if (recPlate) recPlate.innerText = activeChallanForPay.plate;

      const recLogo = document.getElementById("rec-gateway-logo");
      if (recLogo) {
        if (method === "bKash") recLogo.src = "/static/assets/logos/bkash.svg";
        else if (method === "Nagad") recLogo.src = "/static/assets/logos/nagad.svg";
        else if (method === "Rocket") recLogo.src = "/static/assets/logos/rocket.svg";
        else if (method === "Upay") recLogo.src = "/static/assets/logos/upay.svg";
        else if (method === "Sonali Bank") recLogo.src = "/static/assets/logos/sonali_bank.svg";
        else recLogo.src = "/static/assets/logos/nexuspay.svg";
      }

      if (recMethod) {
        recMethod.innerText = method;
        recMethod.className = `rec-badge-mfs ${method.toLowerCase().replace(/\s+/g, '')}`;
      }
      if (recTrx) recTrx.innerText = result.transaction_id || trxId;
      if (recAmount) recAmount.innerText = `৳${activeChallanForPay.amount.toLocaleString()}`;
      if (recTime) recTime.innerText = new Date().toLocaleString("en-GB");
      if (pdfBtn) pdfBtn.href = `/api/challans/${challanNo}/pdf`;

      // Refresh citizen search & admin data in background
      await citizenSearchChallans();
      await loadAllData();

      // Trigger viva demo stepper state if active
      if (typeof onDemoPaymentSuccess === "function") {
        onDemoPaymentSuccess(result);
      }
    } else {
      alert(`Payment Processing Failed: ${result.detail || 'Could not verify transaction.'}`);
    }
  } catch (err) {
    console.error("Payment failure:", err);
    alert("Payment network error. Please try again.");
  } finally {
    if (overlay) overlay.classList.add("hidden");
  }
}

// Legacy alias
async function submitPayment() {
  await submitInDepthPayment(selectedGateway);
}

// ==========================================================================
// LIVE PROJECT IMPLEMENTATION & DEFENSE DEMO CONTROLLER
// Real Camera Detection -> ANPR -> BRTA Case -> Owner Login -> bKash Settlement
// ==========================================================================

let latestDemoResult = null;
let demoHubCollapsed = true;

function toggleDemoHubCollapse() {
  demoHubCollapsed = !demoHubCollapsed;
  const hub = document.getElementById("demo-flow-hub");
  const icon = document.getElementById("demo-hub-toggle-icon");
  if (hub) {
    if (demoHubCollapsed) {
      hub.classList.add("collapsed");
      if (icon) icon.innerText = "+ 4-Step Guide";
    } else {
      hub.classList.remove("collapsed");
      if (icon) icon.innerText = "− Hide Guide";
    }
  }
}

function onDemoVehicleChange() {
  resetDemoStepsUI();
}

function resetDemoStepsUI() {
  document.getElementById("demo-step-1")?.classList.add("active");
  document.getElementById("demo-step-1")?.classList.remove("completed");
  
  const step2 = document.getElementById("demo-step-2");
  if (step2) {
    step2.classList.remove("active", "completed");
    const desc = document.getElementById("demo-step-2-desc");
    if (desc) desc.innerText = "Awaiting camera detection to register case...";
    document.getElementById("demo-step-2-result")?.classList.add("hidden");
  }

  const step3 = document.getElementById("demo-step-3");
  if (step3) {
    step3.classList.remove("active", "completed");
    const btn3 = document.getElementById("btn-run-step3");
    if (btn3) btn3.disabled = true;
  }

  const step4 = document.getElementById("demo-step-4");
  if (step4) {
    step4.classList.remove("active", "completed");
    const btn4 = document.getElementById("btn-run-step4");
    if (btn4) btn4.disabled = true;
  }

  document.getElementById("demo-feedback-banner")?.classList.add("hidden");
}

async function executeStep1Detection() {
  const select = document.getElementById("demo-vehicle-select");
  const value = select ? select.value : "DHAKA METRO-LA 55-2877|Motorcycle|Triple Riding|user_recorded_bike_triple_no_helmet.mp4";
  const parts = value.split("|");
  const plate = parts[0];
  const vehType = parts[1];
  const vioType = parts[2];
  const videoClip = parts[3] || null;

  const btnStep1 = document.getElementById("btn-run-step1");
  if (btnStep1) {
    btnStep1.innerHTML = `<span>Scanning Video...</span> ⏳`;
    btnStep1.disabled = true;
  }

  // Open Scanner Modal
  openScannerModal(plate, vioType, videoClip);

  try {
    const res = await fetch("/api/demo/run-real-video-detection", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        vehicle_plate: plate,
        violation_type: vioType,
        source: vioType === "Over Speeding" ? "Airport Road Highway / Kuril Expressway (DMP Radar Cam-08)" : "Shahbagh Intersection, Dhaka (DMP Cam-04)",
        speed: vioType === "Over Speeding" ? 84.6 : 46.2,
        video_clip: videoClip
      })
    });

    const result = await res.json();
    if (result.success) {
      latestDemoResult = result;

      // Animate telemetry
      setTimeout(() => {
        updateScannerTelemetry(result);
      }, 500);

      // Update Step 1 & 2 Cards
      setTimeout(() => {
        document.getElementById("demo-step-1")?.classList.add("completed");
        
        const step2 = document.getElementById("demo-step-2");
        if (step2) {
          step2.classList.add("active", "completed");
          const desc = document.getElementById("demo-step-2-desc");
          if (desc) desc.innerText = "Case registered & synced with BRTA database.";
          document.getElementById("demo-step-2-result")?.classList.remove("hidden");
          const challanEl = document.getElementById("demo-res-challan");
          if (challanEl) challanEl.innerText = result.challan_number;
          const plateEl = document.getElementById("demo-res-plate");
          if (plateEl) plateEl.innerText = result.plate;
          const fineEl = document.getElementById("demo-res-fine");
          if (fineEl) fineEl.innerText = `৳${result.fine_amount}`;
          const ownerEl = document.getElementById("demo-res-owner");
          if (ownerEl) ownerEl.innerText = result.owner_name;
        }

        // Unlock Step 3
        const step3 = document.getElementById("demo-step-3");
        if (step3) {
          step3.classList.add("active");
          const btn3 = document.getElementById("btn-run-step3");
          if (btn3) {
            btn3.disabled = false;
            btn3.innerHTML = `👤 Log In as ${result.owner_name.split(' ')[0]} ➔`;
          }
        }

        // Show Feedback Alert Banner
        const banner = document.getElementById("demo-feedback-banner");
        if (banner) {
          banner.classList.remove("hidden");
          const fbText = document.getElementById("demo-feedback-text");
          if (fbText) {
            fbText.innerText = `🚨 Video detected ${result.violation_type}! Case ${result.challan_number} issued for ${result.plate} (Owner: ${result.owner_name}).`;
          }
          const actBtn = document.getElementById("btn-feedback-action");
          if (actBtn) actBtn.innerText = `Switch to Owner Login (${result.owner_name.split(' ')[0]}) ➔`;
        }

        // Reload dashboard live feed
        loadAllData(false);

        if (btnStep1) {
          btnStep1.innerHTML = `▶ Run Video Detection`;
          btnStep1.disabled = false;
        }
      }, 1000);
    }
  } catch (err) {
    console.error("Step 1 detection failed:", err);
    if (btnStep1) {
      btnStep1.innerHTML = `▶ Run Video Detection`;
      btnStep1.disabled = false;
    }
  }
}

const categoryVideoMap = {
  "Triple Riding": "/sample-videos/real_motorcycle_triple_riding.mp4",
  "No Helmet": "/sample-videos/real_helmet_detection_stream.mp4",
  "Signal Jumping": "/sample-videos/real_traffic_signal_violation.mp4",
  "Over Speeding": "/sample-videos/real_car_tracking_highway.mp4"
};

let scannerBlobUrl = null;
let scannerMainEvidenceUrl = null;

function openScannerModal(plate, vioType, customClip, isBlobUrl = false) {
  const modal = document.getElementById("scanner-modal");
  if (!modal) return;

  if (scannerBlobUrl) {
    URL.revokeObjectURL(scannerBlobUrl);
    scannerBlobUrl = null;
  }
  scannerMainEvidenceUrl = null;

  // Show active scan overlays while inference runs
  document.getElementById("scanner-laser-line")?.classList.remove("hidden");
  document.getElementById("scanner-reticle")?.classList.remove("hidden");
  document.getElementById("scanner-view-toggle")?.classList.add("hidden");

  const statusLbl = document.getElementById("scanner-status-lbl");
  if (statusLbl) {
    statusLbl.innerText = "SCANNING";
    statusLbl.style.color = "#38BDF8";
  }
  const confEl = document.getElementById("scanner-conf");
  if (confEl) confEl.innerText = "...";
  const fpsEl = document.getElementById("scanner-fps");
  if (fpsEl) fpsEl.innerText = isBlobUrl ? "LIVE FILE" : "30.0";
  const camIdEl = document.getElementById("scanner-cam-id");
  if (camIdEl) camIdEl.innerText = isBlobUrl ? "UPLOAD STREAM" : "DMP AI STREAM";
  const locEl = document.getElementById("scanner-loc");
  if (locEl) locEl.innerText = isBlobUrl ? "RECORDED FOOTAGE" : "DHAKA METRO CORRIDOR";

  const plateEl = document.getElementById("scanner-plate-display");
  if (plateEl) plateEl.innerText = "Scanning OCR...";
  const plateCrop = document.getElementById("scanner-plate-crop");
  if (plateCrop) plateCrop.classList.add("hidden");
  const vioEl = document.getElementById("scanner-vio-display");
  if (vioEl) vioEl.innerText = `Detecting ${vioType || "Traffic"}...`;
  const ownerEl = document.getElementById("scanner-owner-display");
  if (ownerEl) ownerEl.innerText = "Querying BRTA Registry...";
  const tagEl = document.getElementById("scanner-reticle-tag");
  if (tagEl) tagEl.innerText = isBlobUrl ? "ANALYZING UPLOAD..." : "LOCKING TARGET...";

  const scannerVideo = document.getElementById("scanner-video-player");
  const frameImg = document.getElementById("scanner-frame-img");
  let videoUrl = "";
  if (isBlobUrl && customClip) {
    scannerBlobUrl = customClip;
    videoUrl = customClip;
  } else {
    videoUrl = customClip ? `/sample-videos/${customClip}` : (categoryVideoMap[vioType] || "/sample-videos/dhaka_traffic_sample.mp4");
  }

  if (scannerVideo) {
    scannerVideo.src = videoUrl;
    scannerVideo.classList.remove("hidden");
    if (frameImg) frameImg.classList.add("hidden");
    scannerVideo.load();
    scannerVideo.play().catch(e => console.log("Scanner video autoplay blocked:", e));
  } else if (frameImg) {
    frameImg.classList.remove("hidden");
    frameImg.src = `/api/stream?t=${Date.now()}`;
  }

  modal.classList.remove("hidden");
}

function switchScannerMedia(mode) {
  const scannerVideo = document.getElementById("scanner-video-player");
  const frameImg = document.getElementById("scanner-frame-img");
  const btnVid = document.getElementById("btn-view-ai-video");
  const btnSnap = document.getElementById("btn-view-ai-snap");

  if (mode === "snapshot" && scannerMainEvidenceUrl && frameImg) {
    frameImg.src = scannerMainEvidenceUrl;
    frameImg.classList.remove("hidden");
    if (scannerVideo) {
      scannerVideo.pause();
      scannerVideo.classList.add("hidden");
    }
    btnVid?.classList.remove("active");
    btnSnap?.classList.add("active");
  } else if (scannerVideo) {
    if (frameImg) frameImg.classList.add("hidden");
    scannerVideo.classList.remove("hidden");
    scannerVideo.play().catch(() => {});
    btnVid?.classList.add("active");
    btnSnap?.classList.remove("active");
  }
}

function updateScannerTelemetry(result) {
  // Remove active scan overlays so AI video plays cleanly without visual clash
  document.getElementById("scanner-laser-line")?.classList.add("hidden");
  document.getElementById("scanner-reticle")?.classList.add("hidden");

  const statusLbl = document.getElementById("scanner-status-lbl");
  if (statusLbl) {
    statusLbl.innerText = "CONFIRMED";
    statusLbl.style.color = "#00E676";
  }

  const em = result.efficiency_metrics;
  const confEl = document.getElementById("scanner-conf");
  if (confEl) confEl.innerText = em ? `${em.detection_coverage_pct}%` : "94.0%";
  const fpsEl = document.getElementById("scanner-fps");
  if (fpsEl) fpsEl.innerText = em ? `${em.processing_fps} FPS` : "30.0";
  const locEl = document.getElementById("scanner-loc");
  if (locEl && result.location) locEl.innerText = result.location.toUpperCase();

  const plateEl = document.getElementById("scanner-plate-display");
  const plateCrop = document.getElementById("scanner-plate-crop");
  const vioEl = document.getElementById("scanner-vio-display");
  const ownerEl = document.getElementById("scanner-owner-display");

  if (plateEl) plateEl.innerText = result.plate;
  if (plateCrop && result.evidence && result.evidence.plate) {
    plateCrop.src = result.evidence.plate;
    plateCrop.classList.remove("hidden");
  }
  if (vioEl) vioEl.innerText = `${result.violation_type} (৳${result.fine_amount})`;
  if (ownerEl) ownerEl.innerText = `${result.owner_name} (${result.owner_phone})`;

  const btnProceed = document.getElementById("btn-scanner-proceed");
  if (btnProceed && result.owner_name) {
    const first = result.owner_name.split(" ")[0];
    btnProceed.innerText = `👤 Log In as ${first} & Pay ৳${result.fine_amount} ➔`;
  }

  const scannerVideo = document.getElementById("scanner-video-player");
  if (scannerVideo && result.video_clip_url) {
    if (!scannerVideo.src.includes(result.video_clip_url)) {
      scannerVideo.src = result.video_clip_url;
      scannerVideo.load();
      scannerVideo.play().catch(e => console.log(e));
    }
  }

  if (result.evidence && result.evidence.main) {
    scannerMainEvidenceUrl = result.evidence.main;
    document.getElementById("scanner-view-toggle")?.classList.remove("hidden");
    switchScannerMedia("video");
  }
}

function closeScannerModal() {
  if (scannerBlobUrl) {
    URL.revokeObjectURL(scannerBlobUrl);
    scannerBlobUrl = null;
  }
  const modal = document.getElementById("scanner-modal");
  if (modal) modal.classList.add("hidden");
  
  const scannerVideo = document.getElementById("scanner-video-player");
  if (scannerVideo) {
    scannerVideo.pause();
    scannerVideo.removeAttribute("src");
    scannerVideo.load();
  }
}

function proceedFromScannerToStep3() {
  closeScannerModal();
  executeStep3OwnerLogin();
}

async function executeStep3OwnerLogin() {
  const result = latestDemoResult || {
    plate: "DHAKA METRO-GA 31-9957",
    owner_name: "Mohammad Tanvir Hossain",
    owner_phone: "01712319957",
    challan_number: "DMP-20261104-GA31",
    violation_type: "Signal Jumping",
    fine_amount: 1000
  };

  // 1. Switch to Citizen Portal
  switchPortal("citizen");

  // 2. Set Citizen Session & Inputs
  citizenSession = {
    success: true,
    role: "CITIZEN",
    user: {
      id: "cit-demo",
      name: result.owner_name,
      phone: result.owner_phone,
      vehicle_number: result.plate,
      role: "CITIZEN_PORTAL"
    }
  };
  localStorage.setItem("citizen_session", JSON.stringify(citizenSession));

  const identInput = document.getElementById("citizen-login-ident");
  const plateInput = document.getElementById("citizen-login-plate");
  if (identInput) identInput.value = result.owner_phone;
  if (plateInput) plateInput.value = result.plate;

  citizenLoginVisible = false;
  renderPortalStates();

  // 3. Search challans for this vehicle
  const searchInput = document.getElementById("citizen-search-input");
  if (searchInput) searchInput.value = result.plate;
  await citizenSearchChallans();

  // 4. Update Step 3 & 4 Status
  document.getElementById("demo-step-3")?.classList.add("completed");
  const step4 = document.getElementById("demo-step-4");
  if (step4) {
    step4.classList.add("active");
    const btn4 = document.getElementById("btn-run-step4");
    if (btn4) {
      btn4.disabled = false;
      btn4.innerHTML = `🌸 Pay ৳${result.fine_amount} via bKash`;
    }
  }

  // 5. Highlight the newly generated challan card with glowing border and scroll
  setTimeout(() => {
    const cards = document.querySelectorAll(".citizen-challan-card.unpaid");
    if (cards.length > 0) {
      cards[0].classList.add("challan-new-highlight");
      cards[0].scrollIntoView({ behavior: "smooth", block: "center" });
    }
  }, 400);
}

function executeStep4Payment() {
  if (latestDemoResult) {
    openPaymentModalFor(
      latestDemoResult.challan_number,
      latestDemoResult.plate,
      latestDemoResult.violation_type,
      latestDemoResult.fine_amount
    );
  } else {
    const firstPayBtn = document.querySelector(".citizen-challan-card.unpaid .btn-success");
    if (firstPayBtn) {
      firstPayBtn.click();
    } else {
      openPaymentModalFor("DMP-20261029-GA13", "DHAKA METRO-GA 13-4567", "Signal Jumping", 1000);
    }
  }

  setTimeout(() => {
    selectPaymentGateway("bKash");
    proceedToActualGatewayPanel();
    generateAndFillTrxId("BKASH");
    const bkAcc = document.getElementById("bkash-account-number");
    if (bkAcc && latestDemoResult && latestDemoResult.owner_phone) {
      bkAcc.value = latestDemoResult.owner_phone;
    }
  }, 150);
}

function onDemoPaymentSuccess(payResult) {
  const step4 = document.getElementById("demo-step-4");
  if (step4) {
    step4.classList.remove("active");
    step4.classList.add("completed");
    const desc = document.getElementById("demo-step-4-desc");
    if (desc) {
      desc.innerHTML = `<strong style="color:#00E676;">✓ PAID & CLEARED!</strong> Txn: ${payResult.transaction_id || 'BKASH-CONFIRMED'}`;
    }
    const btn4 = document.getElementById("btn-run-step4");
    if (btn4) {
      btn4.disabled = true;
      btn4.innerHTML = `✓ Fine Settled via bKash`;
      btn4.className = "btn btn-success btn-sm btn-block";
    }
  }

  const banner = document.getElementById("demo-feedback-banner");
  if (banner) {
    banner.classList.remove("hidden");
    const icon = document.getElementById("demo-feedback-icon");
    if (icon) icon.innerText = "🎉";
    const text = document.getElementById("demo-feedback-text");
    if (text) {
      text.innerHTML = `<strong>Real Project Implementation Flow Complete!</strong> Fine paid via bKash. Digital Clearance Certificate generated.`;
    }
    const actBtn = document.getElementById("btn-feedback-action");
    if (actBtn && latestDemoResult) {
      actBtn.innerText = "📄 Download Clearance Certificate (PDF) ➔";
      actBtn.onclick = () => window.open(`/api/challans/${latestDemoResult.challan_number}/download`, '_blank');
    }
  }
}

async function runFullAutoDemonstration() {
  const btn = document.getElementById("btn-demo-walkthrough");
  if (btn) {
    btn.innerHTML = `<span>Running Auto Demo...</span> 🚀`;
    btn.disabled = true;
  }

  // Switch to Admin panel first so professor sees the camera
  switchPortal("admin");

  // Run Step 1 Detection
  await executeStep1Detection();

  // Give teacher 5.5 seconds to clearly view the video footage, bounding box, and recognized plate
  let secondsLeft = 5;
  const procBtn = document.getElementById("btn-scanner-proceed");
  const countTimer = setInterval(() => {
    secondsLeft--;
    if (procBtn && secondsLeft > 0) {
      procBtn.innerHTML = `👤 Proceed to Car Owner E-Challan & bKash Payment (${secondsLeft}s) ➔`;
    }
  }, 1000);

  setTimeout(async () => {
    clearInterval(countTimer);
    if (procBtn) {
      procBtn.innerHTML = `👤 Proceed to Car Owner E-Challan & bKash Payment ➔`;
    }
    closeScannerModal();
    await executeStep3OwnerLogin();

    if (btn) {
      btn.innerHTML = `⚡ 1-Click Complete End-to-End Walkthrough`;
      btn.disabled = false;
    }

    const hub = document.getElementById("demo-flow-hub");
    if (hub) hub.scrollIntoView({ behavior: "smooth", block: "start" });
  }, 5500);
}

// ==================== SYSTEM ARCHITECTURE, SQLITE DB & AI MODEL LAB ====================
let systemLabLoadedOnce = false;
let cachedBackendRoutes = [];
let activeInspectorTable = "violations";

function switchSystemSubtab(subId) {
  document.querySelectorAll(".sys-subtab-btn").forEach(b => {
    b.classList.toggle("active", b.dataset.sub === subId);
  });
  document.querySelectorAll(".sys-subpanel").forEach(p => {
    p.classList.toggle("active", p.id === `sys-panel-${subId}`);
  });
}

async function loadSystemLab(forceRefresh = false) {
  if (systemLabLoadedOnce && !forceRefresh) return;
  const refreshBtn = document.getElementById("btn-refresh-syslab");
  if (refreshBtn) {
    refreshBtn.disabled = true;
    refreshBtn.textContent = "Syncing...";
  }
  try {
    await Promise.all([
      loadArchitectureRegistry(),
      loadDatabaseInspector(activeInspectorTable),
      loadModelLab(),
    ]);
    systemLabLoadedOnce = true;
  } catch (err) {
    console.error("Failed loading System Lab:", err);
  } finally {
    if (refreshBtn) {
      refreshBtn.disabled = false;
      refreshBtn.textContent = "Refresh Live Telemetry";
    }
  }
}

async function loadArchitectureRegistry() {
  const res = await fetch("/api/system/architecture");
  if (!res.ok) return;
  const data = await res.json();

  cachedBackendRoutes = data.endpoints || [];
  const apiCountEl = document.getElementById("sys-api-count");
  if (apiCountEl) apiCountEl.textContent = `${data.total_api_endpoints || 0} REST Routes`;

  const stackEl = document.getElementById("sys-runtime-stack");
  if (stackEl && data.runtime) {
    stackEl.textContent = `Python ${data.runtime.python} · FastAPI ${data.runtime.fastapi} · OpenCV ${data.runtime.opencv}`;
  }

  filterBackendRoutes();
}

function filterBackendRoutes() {
  const tbody = document.getElementById("sys-routes-tbody");
  if (!tbody) return;
  const q = (document.getElementById("sys-route-filter")?.value || "").trim().toLowerCase();
  const filtered = cachedBackendRoutes.filter(r =>
    !q ||
    r.path.toLowerCase().includes(q) ||
    (r.summary || "").toLowerCase().includes(q) ||
    (r.methods || []).join(",").toLowerCase().includes(q)
  );

  if (!filtered.length) {
    tbody.innerHTML = `<tr><td colspan="4" class="text-center">No matching endpoints.</td></tr>`;
    return;
  }

  tbody.innerHTML = filtered.map(r => {
    const primaryMethod = (r.methods && r.methods[0]) || "GET";
    const isTestable = primaryMethod === "GET" && !r.path.includes("{") && r.path !== "/api/stream";
    const methodCls = primaryMethod === "GET" ? "sys-method-get" : "sys-method-post";
    return `
      <tr>
        <td><span class="sys-method-pill ${methodCls}">${escapeHtml(r.methods.join(", "))}</span></td>
        <td class="mono-font" style="font-size:12px;">${escapeHtml(r.path)}</td>
        <td style="font-size:12px; color:#94A3B8;">${escapeHtml(r.summary || r.name || "API route")}</td>
        <td>
          ${isTestable
            ? `<button type="button" class="btn btn-outline-info btn-sm" onclick="testLiveEndpoint('${escapeHtml(r.path)}')">Test</button>`
            : `<span class="sys-muted" style="font-size:11px;">${primaryMethod === "GET" ? "Param / Stream" : "POST"}</span>`}
        </td>
      </tr>
    `;
  }).join("");
}

async function testLiveEndpoint(path) {
  const urlEl = document.getElementById("sys-tester-url");
  const outEl = document.getElementById("sys-tester-output");
  if (urlEl) urlEl.textContent = `GET ${path}`;
  if (outEl) outEl.textContent = "Fetching live JSON from FastAPI server...";
  try {
    const t0 = performance.now();
    const res = await fetch(path);
    const ms = Math.round(performance.now() - t0);
    const text = await res.text();
    let formatted = text;
    try {
      formatted = JSON.stringify(JSON.parse(text), null, 2);
    } catch (_) {}
    if (urlEl) urlEl.textContent = `GET ${path}  (${res.status} OK · ${ms} ms)`;
    if (outEl) outEl.textContent = formatted.slice(0, 6000);
  } catch (err) {
    if (outEl) outEl.textContent = `Request failed: ${err.message}`;
  }
}

async function loadDatabaseInspector(tableName = activeInspectorTable) {
  activeInspectorTable = tableName || "violations";
  const res = await fetch(`/api/system/database-inspector?table=${encodeURIComponent(activeInspectorTable)}&limit=12`);
  if (!res.ok) return;
  const data = await res.json();
  renderDatabaseInspector(data);
}

function renderDatabaseInspector(data) {
  const totalRows = (data.tables || []).reduce((acc, t) => acc + (t.row_count || 0), 0);
  const dbRowsEl = document.getElementById("sys-db-rows");
  if (dbRowsEl) dbRowsEl.textContent = `${totalRows.toLocaleString()} Total Rows`;
  const dbFileEl = document.getElementById("sys-db-file");
  if (dbFileEl) dbFileEl.textContent = `${data.database_file} (${data.database_size_kb} KB · 7 Tables)`;

  const summaryLine = document.getElementById("sys-db-summary-line");
  if (summaryLine) {
    summaryLine.textContent = `Showing latest ${(data.rows || []).length} rows from "${data.selected_table}" (${(data.schema || []).length} columns)`;
  }

  const pillsEl = document.getElementById("sys-db-table-pills");
  if (pillsEl) {
    pillsEl.innerHTML = (data.tables || []).map(t => `
      <button type="button" class="sys-table-pill ${t.name === data.selected_table ? "active" : ""}" onclick="loadDatabaseInspector('${escapeHtml(t.name)}')">
        <span class="mono-font">${escapeHtml(t.name)}</span>
        <span class="sys-pill-count">${t.row_count}</span>
      </button>
    `).join("");
  }

  const schemaEl = document.getElementById("sys-db-schema-strip");
  if (schemaEl) {
    schemaEl.innerHTML = (data.schema || []).map(col => `
      <span class="sys-col-chip ${col.pk ? "pk" : ""}">
        ${col.pk ? "<strong>PK</strong> " : ""}
        <span class="mono-font">${escapeHtml(col.name)}</span>
        <small>${escapeHtml(col.type)}</small>
      </span>
    `).join("");
  }

  const thead = document.getElementById("sys-db-thead");
  const tbody = document.getElementById("sys-db-tbody");
  const cols = (data.schema || []).map(c => c.name);
  if (thead) {
    thead.innerHTML = `<tr>${cols.map(c => `<th class="mono-font">${escapeHtml(c)}</th>`).join("")}</tr>`;
  }
  if (tbody) {
    const rows = data.rows || [];
    if (!rows.length) {
      tbody.innerHTML = `<tr><td colspan="${Math.max(1, cols.length)}" class="text-center">Table "${escapeHtml(data.selected_table)}" currently has 0 rows.</td></tr>`;
    } else {
      tbody.innerHTML = rows.map(row => `
        <tr>
          ${cols.map(c => {
            const raw = row[c] === null || row[c] === undefined ? "NULL" : String(row[c]);
            return `<td class="mono-font" style="font-size:11.5px; max-width:220px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;" title="${escapeHtml(raw)}">${escapeHtml(raw)}</td>`;
          }).join("")}
        </tr>
      `).join("");
    }
  }
}

async function loadModelLab() {
  const res = await fetch("/api/system/model-lab");
  if (!res.ok) return;
  const data = await res.json();
  renderModelLab(data);
}

function renderModelLab(data) {
  const metrics = data.metrics || {};
  const model = metrics.model || {};
  const ds = metrics.dataset || {};
  const ev = metrics.evaluation || {};

  const mSizeEl = document.getElementById("sys-model-size");
  if (mSizeEl) mSizeEl.textContent = `${model.file_size_mb || "--"} MB ONNX`;
  const mMetaEl = document.getElementById("sys-model-meta");
  if (mMetaEl) mMetaEl.textContent = `${model.onnx_layers || "--"} Layers · ${model.input_resolution || "640x640"} · OpenCV DNN`;

  const dsCountEl = document.getElementById("sys-dataset-counts");
  if (dsCountEl) dsCountEl.textContent = `${ds.total_images || 0} Frames (${ds.train_images || 0}T / ${ds.val_images || 0}V)`;
  const dsBoxesEl = document.getElementById("sys-dataset-boxes");
  if (dsBoxesEl) dsBoxesEl.textContent = `${ds.total_annotations || 0} YOLO Boxes · ${ds.source_videos_count || 0} Videos`;

  const evalTsEl = document.getElementById("sys-eval-timestamp");
  if (evalTsEl && metrics.evaluated_at) {
    evalTsEl.textContent = `Measured on CPU (${model.runtime_backend}) · ${metrics.evaluated_at.replace("T", " ").slice(0, 19)} UTC`;
  }

  const evalRow = document.getElementById("sys-eval-metrics-row");
  if (evalRow) {
    evalRow.innerHTML = `
      <div class="sys-eval-box">
        <span>Detection Coverage</span>
        <strong>${ev.detection_coverage_pct ?? "--"}%</strong>
      </div>
      <div class="sys-eval-box">
        <span>Mean Confidence</span>
        <strong>${ev.mean_confidence ? (ev.mean_confidence * 100).toFixed(1) + "%" : "--"}</strong>
      </div>
      <div class="sys-eval-box">
        <span>CPU Latency / Frame</span>
        <strong>${ev.avg_inference_ms ?? "--"} ms</strong>
      </div>
      <div class="sys-eval-box">
        <span>Measured FPS</span>
        <strong>${ev.estimated_fps ?? "--"} FPS</strong>
      </div>
    `;
  }

  const barsEl = document.getElementById("sys-class-bars");
  if (barsEl) {
    const dist = ev.class_distribution || {};
    const maxVal = Math.max(1, ...Object.values(dist));
    const entries = Object.entries(dist).sort((a, b) => b[1] - a[1]);
    barsEl.innerHTML = entries.map(([cls, cnt]) => {
      const pct = Math.round((cnt / maxVal) * 100);
      return `
        <div class="sys-bar-row">
          <span class="sys-bar-label mono-font">${escapeHtml(cls)}</span>
          <div class="sys-bar-track"><div class="sys-bar-fill" style="width:${pct}%"></div></div>
          <span class="sys-bar-val mono-font">${cnt}</span>
        </div>
      `;
    }).join("");
  }

  const galleryEl = document.getElementById("sys-val-gallery");
  if (galleryEl) {
    const samples = (metrics.val_samples || []).slice(0, 6);
    galleryEl.innerHTML = samples.map(s => `
      <div class="sys-val-card">
        <img src="${s.pred_url}?t=${Date.now()}" alt="${escapeHtml(s.id)}" loading="lazy" />
        <div class="sys-val-meta">
          <div class="sys-val-top">
            <strong class="mono-font">${escapeHtml(s.id)}</strong>
            <span>${s.detections_count} boxes · ${(s.avg_conf * 100).toFixed(0)}%</span>
          </div>
          <div class="sys-val-classes">${escapeHtml((s.classes || []).join(", ") || "background")} · ${s.inference_ms} ms</div>
        </div>
      </div>
    `).join("");
  }

  const yamlEl = document.getElementById("sys-data-yaml-code");
  if (yamlEl) yamlEl.textContent = data.data_yaml || "# data.yaml not found";

  const scriptEl = document.getElementById("sys-train-script-code");
  if (scriptEl) scriptEl.textContent = data.train_script || "# train_yolo_model.py not found";
}

async function rerunModelEvaluation() {
  const btn = document.getElementById("btn-run-model-eval");
  if (btn) {
    btn.disabled = true;
    btn.textContent = "Evaluating Val Split...";
  }
  try {
    const res = await fetch("/api/system/model-lab/evaluate", { method: "POST" });
    if (res.ok) {
      const data = await res.json();
      renderModelLab(data);
    }
  } catch (err) {
    console.error("Model re-evaluation failed:", err);
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.textContent = "Re-run Validation";
    }
  }
}

function escapeHtml(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

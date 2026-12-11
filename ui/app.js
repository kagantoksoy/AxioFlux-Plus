/* ==========================================================================
   AxioFlux+ — Dynamic Industry Search, Dependent Departments & BI Workspace
   Supported Languages: German (de) & English (en) Only
   ========================================================================== */

const state = {
  lang: "de",
  industryId: "ind-mfg-machinery",
  departmentId: null,
  companyName: "",
  searchQuery: "",
  industries: [],
  departments: [],
  activeModule: null,
  workspace: null,
  selectedCode: null,
};

function getDict(lang = state.lang) {
  const store = window.AXIOFLUX_I18N || {};
  return store[lang] || store.de || {};
}

function t() {
  return getDict(state.lang);
}

function notify(msg) {
  const bar = document.getElementById("toast-bar");
  if (!bar) return;
  const el = document.createElement("div");
  el.className = "toast-item";
  el.textContent = msg;
  bar.appendChild(el);
  setTimeout(() => {
    el.remove();
  }, 3400);
}

function showScreen(screenId, transitionText) {
  const overlay = document.getElementById("transition-overlay");
  const label = document.getElementById("transition-label");
  if (overlay && label) {
    label.textContent = transitionText || t().transitionDefault;
    overlay.classList.add("is-visible");
  }

  setTimeout(() => {
    document
      .querySelectorAll(".stage-screen")
      .forEach((s) => s.classList.remove("is-active"));
    const target = document.getElementById(screenId);
    if (target) target.classList.add("is-active");
    if (overlay) overlay.classList.remove("is-visible");
    if (typeof AxioFluxCharts !== "undefined" && AxioFluxCharts.resizeAllVisible) {
      setTimeout(() => AxioFluxCharts.resizeAllVisible(), 70);
    }
  }, 220);
}

function fmtCurrency(val, decimals = 0) {
  const locale = state.lang === "de" ? "de-DE" : "en-US";
  return new Intl.NumberFormat(locale, {
    style: "currency",
    currency: "EUR",
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  }).format(Number(val || 0));
}

function fmtKpiVal(kpi) {
  const dict = t();
  if (kpi.fmt === "eur") return fmtCurrency(kpi.value, 0);
  if (kpi.fmt === "pct") return dict.pct(kpi.value);
  if (kpi.fmt === "days") return dict.days(kpi.value);
  return String(kpi.value ?? "");
}

function applyStaticLanguage() {
  const dict = t();
  const isDe = state.lang === "de";
  document.documentElement.lang = state.lang;

  document.querySelectorAll(".lang-btn").forEach((btn) => {
    btn.classList.toggle("is-active", btn.dataset.lang === state.lang);
  });

  const setText = (id, text) => {
    const el = document.getElementById(id);
    if (el && typeof text === "string") el.textContent = text;
  };

  setText("chrome-welcome-title", dict.chromeWelcomeTitle);
  setText("emblem-badge", dict.emblemBadge);
  setText("welcome-heading", dict.welcomeHeading);
  setText("welcome-copy", dict.welcomeCopy);
  setText("btn-go-setup", dict.startSetup);
  setText("btn-shortcut-hub", dict.shortcutOpenMenu);
  setText("btn-shortcut-csv", dict.shortcutOpenCsv);

  const highlightCards = document.querySelectorAll("#welcome-highlights .highlight-box");
  (dict.highlights || []).forEach((item, idx) => {
    const card = highlightCards[idx];
    if (!card) return;
    const strong = card.querySelector("strong");
    const span = card.querySelector("span");
    if (strong) strong.textContent = item.title;
    if (span) span.textContent = item.desc;
  });

  setText("btn-back-welcome", dict.backWelcome);
  setText("chrome-setup-title", dict.chromeSetupTitle);
  setText("setup-search-heading", dict.searchHeading);
  setText("industry-search-label", dict.searchLabel);
  const searchInput = document.getElementById("industry-search-input");
  if (searchInput) searchInput.placeholder = dict.searchPlaceholder || "";

  setText("setup-dept-heading", dict.deptHeading);
  setText("company-name-label", dict.companyNameLabel);
  const nameInput = document.getElementById("company-name-input");
  if (nameInput) nameInput.placeholder = dict.companyNamePlaceholder || "";

  setText("btn-enter-hub", dict.enterHub);
  setText("btn-change-context", dict.changeContext);
  setText("btn-csv-template", dict.csvTemplate);
  setText("btn-csv-upload-label", dict.csvUpload);
  setText("btn-back-hub", dict.backHub);
  setText("btn-ws-switch-dept", dict.switchRole);

  void isDe;
}

async function fetchIndustries(query = "") {
  const res = await fetch(`/api/industries?q=${encodeURIComponent(query)}&limit=40`);
  if (!res.ok) return { industries: [], total_catalog: 0 };
  return res.json();
}

async function fetchDepartmentsForIndustry(industryId) {
  const res = await fetch(
    `/api/departments?industry_id=${encodeURIComponent(industryId)}`
  );
  if (!res.ok) return [];
  const data = await res.json();
  return Array.isArray(data.departments) ? data.departments : [];
}

function renderIndustryResults(payload) {
  const listEl = document.getElementById("industry-results-list");
  const countEl = document.getElementById("industry-search-count");
  if (!listEl) return;

  const isDe = state.lang === "de";
  const dict = t();
  const rows = Array.isArray(payload.industries) ? payload.industries : [];
  state.industries = rows;

  if (countEl && dict.searchCount) {
    countEl.textContent = dict.searchCount(rows.length, payload.total_catalog || rows.length);
  }

  if (rows.length === 0) {
    listEl.innerHTML = `<div class="sub-caption">${
      isDe ? "Kein passender Geschäftszweig gefunden." : "No matching industry found."
    }</div>`;
    return;
  }

  listEl.innerHTML = rows
    .map((ind) => {
      const selected = ind.id === state.industryId ? "is-selected" : "";
      const title = isDe ? ind.name_de : ind.name_en;
      const dom = isDe ? ind.domain_de : ind.domain_en;
      return `
      <button type="button" class="industry-item-btn ${selected}" data-industry-id="${ind.id}">
        <div class="industry-item-top">
          <strong>${title}</strong>
          <span class="industry-code-badge">${ind.code}</span>
        </div>
        <div class="industry-item-sub">${dom}</div>
      </button>`;
    })
    .join("");

  listEl.querySelectorAll(".industry-item-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const clickedId = btn.dataset.industryId;
      if (!clickedId) return;
      state.industryId = clickedId;
      state.departmentId = null;

      const found = state.industries.find((x) => x.id === clickedId);
      const nameInput = document.getElementById("company-name-input");
      if (found && nameInput) {
        const suggested = isDe ? found.default_company_de : found.default_company_en;
        nameInput.value = suggested;
        state.companyName = suggested;
      }

      renderIndustryResults(payload);
      await loadAndRenderDepartments(clickedId);
    });
  });
}

async function loadAndRenderDepartments(industryId) {
  const isDe = state.lang === "de";
  const chosenInd = state.industries.find((x) => x.id === industryId);
  const bannerEl = document.getElementById("selected-industry-banner");
  if (bannerEl && chosenInd) {
    bannerEl.textContent = isDe
      ? `Gewählt: ${chosenInd.name_de} (${chosenInd.domain_de})`
      : `Selected: ${chosenInd.name_en} (${chosenInd.domain_en})`;
  }

  const depts = await fetchDepartmentsForIndustry(industryId);
  state.departments = depts;
  if (!state.departmentId && depts.length > 0) {
    state.departmentId = depts[0].id;
  }

  const stackEl = document.getElementById("department-choices");
  if (!stackEl) return;

  if (depts.length === 0) {
    stackEl.innerHTML = `<div class="sub-caption">${t().deptWaiting}</div>`;
    return;
  }

  stackEl.innerHTML = depts
    .map((d) => {
      const sel = d.id === state.departmentId ? "is-selected" : "";
      return `
      <button type="button" class="choice-tile ${sel}" data-dept-id="${d.id}">
        <strong>${isDe ? d.name_de : d.name_en}</strong>
        <span>${isDe ? d.focus_de : d.focus_en}</span>
      </button>`;
    })
    .join("");

  stackEl.querySelectorAll(".choice-tile").forEach((tile) => {
    tile.addEventListener("click", () => {
      state.departmentId = tile.dataset.deptId;
      stackEl
        .querySelectorAll(".choice-tile")
        .forEach((el) => el.classList.toggle("is-selected", el === tile));
    });
  });
}

async function syncContextToBackend() {
  const res = await fetch("/api/context", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      industry_id: state.industryId,
      department_id: state.departmentId,
      company_name: state.companyName || null,
      lang: state.lang,
    }),
  });
  if (!res.ok) throw new Error("Context sync failed.");
  const ctx = await res.json();
  state.industryId = ctx.industry_id;
  state.departmentId = ctx.department_id;
  state.companyName = ctx.company_name;
  return ctx;
}

async function loadWorkspace() {
  const res = await fetch("/api/workspace");
  if (!res.ok) throw new Error("Workspace load failed.");
  state.workspace = await res.json();
  if (Array.isArray(state.workspace.items) && state.workspace.items.length > 0) {
    if (!state.selectedCode) state.selectedCode = state.workspace.items[0].code;
  }
  renderHub();
  if (state.activeModule) {
    renderModule(state.activeModule);
  }
}

function renderHub() {
  const ws = state.workspace;
  if (!ws) return;
  const ctx = ws.context || {};
  const dict = t();
  const isDe = state.lang === "de";

  document.getElementById("hub-company-title").textContent = ctx.company_name || "AxioFlux+";
  document.getElementById("hub-context-subtitle").textContent = `${
    isDe ? ctx.industry_name_de : ctx.industry_name_en
  } • ${isDe ? ctx.department_name_de : ctx.department_name_en}`;

  document.getElementById("hub-dept-heading").textContent = `${
    isDe ? ctx.department_name_de : ctx.department_name_en
  } — ${dict.controlMenuSuffix}`;

  document.getElementById("hub-dept-desc").textContent = isDe
    ? ctx.summary_de || ctx.department_focus_de
    : ctx.summary_en || ctx.department_focus_en;

  const kpiRow = document.getElementById("hub-kpi-row");
  kpiRow.innerHTML = (ws.kpis || [])
    .map(
      (k) => `
      <div class="kpi-card">
        <div class="label">${isDe ? k.label_de : k.label_en}</div>
        <div class="val">${fmtKpiVal(k)}</div>
        <div class="sub">${isDe ? k.sub_de : k.sub_en}</div>
      </div>`
    )
    .join("");

  const mods = ws.modules || [];
  const grid = document.getElementById("hub-modules-grid");
  grid.innerHTML = mods
    .map(
      (m) => `
      <button type="button" class="module-tile" data-module="${m.id}">
        <span class="module-tag">${isDe ? m.tag_de : m.tag_en}</span>
        <strong>${isDe ? m.title_de : m.title_en}</strong>
        <p>${isDe ? m.desc_de : m.desc_en}</p>
        <span class="sub-caption">${isDe ? m.badge_de : m.badge_en}</span>
      </button>`
    )
    .join("");

  grid.querySelectorAll(".module-tile").forEach((btn) => {
    btn.addEventListener("click", () => openModule(btn.dataset.module));
  });
}

function openModule(moduleId) {
  state.activeModule = moduleId;
  renderModule(moduleId);
  showScreen("screen-workspace", t().transitionWorkspace);
}

function renderModule(moduleId) {
  const ws = state.workspace;
  if (!ws) return;
  const ctx = ws.context || {};
  const dict = t();
  const lbl = dict.labels || {};
  const hdr = dict.headers || {};
  const isDe = state.lang === "de";

  const mods = ws.modules || [];
  const curMod = mods.find((m) => m.id === moduleId) || mods[0];

  document.getElementById("ws-module-title").textContent = curMod
    ? isDe
      ? curMod.title_de
      : curMod.title_en
    : moduleId;

  document.getElementById("ws-context-tag").textContent = `${ctx.company_name || "AxioFlux+"} • ${
    isDe ? ctx.industry_name_de : ctx.industry_name_en
  } • ${isDe ? ctx.department_name_de : ctx.department_name_en}`;

  const container = document.getElementById("ws-content");

  if (moduleId === "costs") {
    const note = isDe ? ws.narratives?.costs?.de : ws.narratives?.costs?.en;
    const rowsHtml = (ws.cost_lines || [])
      .map(
        (c) => `
        <tr>
          <td><strong>${c.code}</strong></td>
          <td>${isDe ? c.name_de : c.name_en}</td>
          <td>${isDe ? c.category_de : c.category_en}</td>
          <td>${c.driver}</td>
          <td>${c.flow_type}</td>
          <td>${fmtCurrency(c.monthly_amount)}</td>
          <td>${fmtCurrency(c.unit_cost, 2)}</td>
          <td>${dict.pct(c.variance_pct)}</td>
          <td>${c.payment_term_days}d</td>
          <td>${isDe ? c.supplier_or_account_de : c.supplier_or_account_en}</td>
        </tr>`
      )
      .join("");

    container.innerHTML = `
      ${note ? `<div class="context-banner"><p>${note}</p></div>` : ""}
      <div class="workspace-card">
        <h3>${lbl.costsTableTitle}</h3>
        <table class="bi-table">
          <thead>
            <tr>
              <th>${hdr.code}</th>
              <th>${hdr.item}</th>
              <th>${hdr.group}</th>
              <th>${hdr.driver}</th>
              <th>${hdr.flow}</th>
              <th>${hdr.amount}</th>
              <th>${hdr.unitCost}</th>
              <th>${hdr.variance}</th>
              <th>${hdr.term}</th>
              <th>${hdr.partner}</th>
            </tr>
          </thead>
          <tbody>${rowsHtml}</tbody>
        </table>
      </div>
      <div class="workspace-card">
        <h3>${lbl.costsChartTitle}</h3>
        <div id="plot-costs" class="chart-box"></div>
      </div>`;

    if (typeof AxioFluxCharts !== "undefined") {
      AxioFluxCharts.renderCostBarChart("plot-costs", ws.cost_lines || [], state.lang);
    }
    return;
  }

  if (moduleId === "credit_trade" || moduleId === "cashflow") {
    const f = ws.finance || {};
    const note = isDe ? ws.narratives?.balance?.de : ws.narratives?.balance?.en;
    container.innerHTML = `
      ${note ? `<div class="context-banner"><p>${note}</p></div>` : ""}
      <div class="kpi-grid">
        <div class="kpi-card">
          <div class="label">${lbl.receivables}</div>
          <div class="val">${fmtCurrency(f.receivables)}</div>
          <div class="sub">${lbl.dso(f.dso_days)} • ${lbl.overdueAr}: ${fmtCurrency(f.overdue_receivables)}</div>
        </div>
        <div class="kpi-card">
          <div class="label">${lbl.payables}</div>
          <div class="val">${fmtCurrency(f.payables)}</div>
          <div class="sub">${lbl.dpo(f.dpo_days)} • ${lbl.upcomingAp}: ${fmtCurrency(f.upcoming_payables_14d)}</div>
        </div>
        <div class="kpi-card">
          <div class="label">${lbl.loans}</div>
          <div class="val">${fmtCurrency(f.loans_total)}</div>
          <div class="sub">${lbl.interestMo(fmtCurrency(f.monthly_loan_interest))} (${Number(f.interest_rate_pct || 0).toFixed(2)}%)</div>
        </div>
        <div class="kpi-card">
          <div class="label">${lbl.nwc}</div>
          <div class="val">${fmtCurrency(f.net_working_capital)}</div>
          <div class="sub">${lbl.cccFormula(f.dio_days, f.dso_days, f.dpo_days, f.ccc_days)}</div>
        </div>
      </div>
      <div class="workspace-card">
        <div id="plot-finance" class="chart-box"></div>
      </div>`;

    if (typeof AxioFluxCharts !== "undefined") {
      AxioFluxCharts.renderFinanceStructureChart("plot-finance", f, state.lang);
    }
    return;
  }

  if (moduleId === "curves") {
    const items = ws.items || [];
    const curCode = state.selectedCode || items[0]?.code || "";
    const optionsHtml = items
      .map(
        (it) =>
          `<option value="${it.code}" ${it.code === curCode ? "selected" : ""}>${
            it.code
          } — ${isDe ? it.name_de : it.name_en} (${isDe ? it.trade_mode_de : it.trade_mode_en})</option>`
      )
      .join("");

    container.innerHTML = `
      <div class="split-grid">
        <div class="workspace-card">
          <h3>${curMod ? (isDe ? curMod.title_de : curMod.title_en) : ""}</h3>
          <div style="display:flex; flex-direction:column; gap:12px;">
            <label style="font-size:13px; font-weight:600;">${lbl.selectItem}</label>
            <select id="curve-item-select">${optionsHtml}</select>
            <label style="font-size:13px; font-weight:600;">
              ${lbl.priceShift} <strong id="curve-shift-label">0.0%</strong>
            </label>
            <input type="range" id="curve-shift-range" min="-25" max="25" step="1" value="0" />
            <div id="curve-metrics" class="sub-caption" style="display:flex; flex-direction:column; gap:5px;"></div>
            <div id="curve-commentary" class="sub-caption"></div>
          </div>
        </div>
        <div class="workspace-card">
          <h3>${lbl.curveChartTitle}</h3>
          <div id="plot-curve-main" class="chart-box"></div>
        </div>
      </div>
      <div class="workspace-card">
        <h3>${lbl.wtpChartTitle}</h3>
        <div id="plot-wtp-sub" class="chart-box"></div>
      </div>`;

    const sel = document.getElementById("curve-item-select");
    const rng = document.getElementById("curve-shift-range");
    const lblShift = document.getElementById("curve-shift-label");

    const updateCurve = async () => {
      const sh = Number(rng.value || 0);
      state.selectedCode = sel.value;
      lblShift.textContent = `${sh > 0 ? "+" : ""}${sh.toFixed(1)}%`;

      const res = await fetch(
        `/api/curve/${encodeURIComponent(sel.value)}?price_shift_pct=${sh}`
      );
      if (!res.ok) return;
      const d = await res.json();

      document.getElementById("curve-metrics").innerHTML = `
        <div>${lbl.currentPrice}: <strong>${fmtCurrency(d.base_price, 2)}</strong></div>
        <div>${lbl.optimalPrice}: <strong>${fmtCurrency(d.optimal_price, 2)}</strong></div>
        <div>${lbl.candidatePrice}: <strong>${fmtCurrency(d.candidate_price, 2)}</strong></div>
        <div>${lbl.candidateProfit}: <strong>${fmtCurrency(d.candidate_profit)}</strong></div>
        <div>${lbl.breakevenUnits}: <strong>${Number(d.breakeven_units || 0).toFixed(0)}</strong></div>
        <div>${lbl.wtpCorridor}: <strong>${fmtCurrency(d.price_floor, 2)} – ${fmtCurrency(d.price_ceiling, 2)}</strong></div>`;

      const comm = isDe ? d.commentary?.de : d.commentary?.en;
      const cEl = document.getElementById("curve-commentary");
      if (cEl && comm) cEl.textContent = comm;

      if (typeof AxioFluxCharts !== "undefined") {
        AxioFluxCharts.renderPricingCurve(d, state.lang, "plot-curve-main");
        AxioFluxCharts.renderWtpCorridor(d, state.lang, "plot-wtp-sub");
      }
    };

    sel.addEventListener("change", updateCurve);
    rng.addEventListener("input", updateCurve);
    updateCurve();
    return;
  }

  if (moduleId === "segments") {
    const note = isDe ? ws.narratives?.segments?.de : ws.narratives?.segments?.en;
    const rowsHtml = (ws.segments || [])
      .map(
        (s) => `
        <tr>
          <td><strong>${isDe ? s.name_de : s.name_en}</strong></td>
          <td>${isDe ? s.channel_de : s.channel_en}</td>
          <td>${dict.pct(s.revenue_share_pct)}</td>
          <td>${fmtCurrency(s.avg_order_value, 2)}</td>
          <td>${s.orders_per_month}</td>
          <td>${dict.pct(s.retention_pct)}</td>
          <td>${dict.pct(s.gross_margin_pct)}</td>
          <td>${s.payment_days}d</td>
          <td>${isDe ? s.risk_tier_de : s.risk_tier_en}</td>
        </tr>`
      )
      .join("");

    container.innerHTML = `
      ${note ? `<div class="context-banner"><p>${note}</p></div>` : ""}
      <div class="workspace-card">
        <h3>${lbl.clientsTableTitle}</h3>
        <table class="bi-table">
          <thead>
            <tr>
              <th>${hdr.segment}</th>
              <th>${hdr.channel}</th>
              <th>${hdr.share}</th>
              <th>${hdr.avgOrder}</th>
              <th>${hdr.ordersMo}</th>
              <th>${hdr.retention}</th>
              <th>${hdr.margin}</th>
              <th>${hdr.payDays}</th>
              <th>${hdr.risk}</th>
            </tr>
          </thead>
          <tbody>${rowsHtml}</tbody>
        </table>
      </div>
      <div class="workspace-card">
        <h3>${lbl.clientsChartTitle}</h3>
        <div id="plot-segments" class="chart-box"></div>
      </div>`;

    if (typeof AxioFluxCharts !== "undefined") {
      AxioFluxCharts.renderClientSegmentsChart("plot-segments", ws.segments || [], state.lang);
    }
    return;
  }

  if (moduleId === "breakeven" || moduleId === "abc_xyz") {
    const rowsHtml = (ws.items || [])
      .map(
        (it) => `
        <tr>
          <td><strong>${it.code}</strong></td>
          <td>${isDe ? it.name_de : it.name_en}</td>
          <td>${isDe ? it.category_de : it.category_en}</td>
          <td>${fmtCurrency(it.current_price, 2)}</td>
          <td>${fmtCurrency(it.unit_cost, 2)}</td>
          <td>${fmtCurrency(it.current_price - it.unit_cost, 2)}</td>
          <td>${dict.pct(it.margin_pct)}</td>
          <td>${fmtCurrency(it.monthly_profit)}</td>
          <td>${it.lead_time_days}d</td>
          <td><strong>${it.abc_class}${it.xyz_class}</strong></td>
        </tr>`
      )
      .join("");

    container.innerHTML = `
      <div class="workspace-card">
        <h3>${curMod ? (isDe ? curMod.title_de : curMod.title_en) : ""}</h3>
        <table class="bi-table">
          <thead>
            <tr>
              <th>${hdr.code}</th>
              <th>${hdr.item}</th>
              <th>${hdr.group}</th>
              <th>${hdr.price}</th>
              <th>${hdr.unitCost}</th>
              <th>${hdr.unitMargin}</th>
              <th>${hdr.margin}</th>
              <th>${hdr.monthlyProfit}</th>
              <th>${hdr.leadDays}</th>
              <th>${hdr.abcxyz}</th>
            </tr>
          </thead>
          <tbody>${rowsHtml}</tbody>
        </table>
      </div>
      <div class="workspace-card">
        <h3>${lbl.itemsChartTitle}</h3>
        <div id="plot-items-perf" class="chart-box"></div>
      </div>`;

    const el = document.getElementById("plot-items-perf");
    if (el && typeof Plotly !== "undefined") {
      Plotly.react(
        el,
        [
          {
            type: "bar",
            name: isDe ? "Monatsgewinn (EUR)" : "Monthly Profit (EUR)",
            x: (ws.items || []).map((x) => x.code),
            y: (ws.items || []).map((x) => x.monthly_profit),
            marker: { color: "#0f766e", cornerradius: 5 },
          },
          {
            type: "bar",
            name: isDe ? "Monatsumsatz (EUR)" : "Monthly Revenue (EUR)",
            x: (ws.items || []).map((x) => x.code),
            y: (ws.items || []).map((x) => x.monthly_revenue),
            marker: { color: "#b8292f", cornerradius: 5 },
          },
        ],
        {
          barmode: "group",
          margin: { t: 24, b: 48, l: 74, r: 20 },
          paper_bgcolor: "rgba(0,0,0,0)",
          plot_bgcolor: "rgba(255,252,246,0.62)",
        },
        { responsive: true, displayModeBar: false }
      );
    }
    return;
  }

  if (moduleId === "scenario") {
    container.innerHTML = `
      <div class="split-grid">
        <div class="workspace-card">
          <h3>${curMod ? (isDe ? curMod.title_de : curMod.title_en) : ""}</h3>
          <div style="display:flex; flex-direction:column; gap:12px;">
            <label style="font-size:13px; font-weight:600;">
              ${lbl.costDelta} <strong id="sc-cost-val">+2.0%</strong>
            </label>
            <input type="range" id="sc-cost-range" min="-15" max="30" step="0.5" value="2" />
            <label style="font-size:13px; font-weight:600;">
              ${lbl.volPriceDelta} <strong id="sc-drv-val">0.0%</strong>
            </label>
            <input type="range" id="sc-drv-range" min="-25" max="25" step="0.5" value="0" />
            <div id="sc-metrics" class="sub-caption" style="display:flex; flex-direction:column; gap:5px;"></div>
            <div id="sc-commentary" class="sub-caption"></div>
          </div>
        </div>
        <div class="workspace-card">
          <h3>${lbl.scenarioChartTitle}</h3>
          <div id="plot-scenario-main" class="chart-box"></div>
        </div>
      </div>
      <div class="workspace-card">
        <h3>${lbl.mcChartTitle}</h3>
        <div id="plot-scenario-mc" class="chart-box"></div>
      </div>`;

    const cRange = document.getElementById("sc-cost-range");
    const dRange = document.getElementById("sc-drv-range");

    const runScenario = async () => {
      const cVal = Number(cRange.value || 0);
      const dVal = Number(dRange.value || 0);
      document.getElementById("sc-cost-val").textContent = `${cVal > 0 ? "+" : ""}${cVal.toFixed(1)}%`;
      document.getElementById("sc-drv-val").textContent = `${dVal > 0 ? "+" : ""}${dVal.toFixed(1)}%`;

      const res = await fetch(
        `/api/scenario?cost_shift_pct=${cVal}&driver_shift_pct=${dVal}`
      );
      if (!res.ok) return;
      const d = await res.json();

      const pLbl = isDe ? d.primary_metric_label_de : d.primary_metric_label_en;
      const sLbl = isDe ? d.secondary_metric_label_de : d.secondary_metric_label_en;
      const tLbl = isDe ? d.tertiary_metric_label_de : d.tertiary_metric_label_en;

      document.getElementById("sc-metrics").innerHTML = `
        <div><strong>${pLbl}</strong></div>
        <div>${lbl.baseValue}: <strong>${fmtCurrency(d.base_primary_val)}</strong></div>
        <div>${lbl.simValue}: <strong>${fmtCurrency(d.sim_primary_val)}</strong></div>
        <div>${lbl.deltaValue}: <strong>${fmtCurrency(d.primary_delta_eur)} (${Number(d.primary_delta_pct || 0).toFixed(1)}%)</strong></div>
        <div>${sLbl}: <strong>${fmtCurrency(d.sim_secondary_val)}</strong></div>
        <div>${tLbl}: <strong>${fmtCurrency(d.sim_tertiary_val)}</strong></div>
        <div>P10 / P50 / P90: <strong>${fmtCurrency(d.mc_p10)} / ${fmtCurrency(d.mc_p50)} / ${fmtCurrency(d.mc_p90)}</strong></div>`;

      const comm = isDe ? d.commentary?.de : d.commentary?.en;
      const commEl = document.getElementById("sc-commentary");
      if (commEl && comm) commEl.textContent = comm;

      if (typeof AxioFluxCharts !== "undefined") {
        AxioFluxCharts.renderScenarioComparison("plot-scenario-main", d, state.lang);
        AxioFluxCharts.renderMonteCarloHistogram("plot-scenario-mc", d, state.lang);
      }
    };

    cRange.addEventListener("input", runScenario);
    dRange.addEventListener("input", runScenario);
    runScenario();
  }
}

document.addEventListener("DOMContentLoaded", async () => {
  applyStaticLanguage();

  try {
    const initSearch = await fetchIndustries("");
    renderIndustryResults(initSearch);
    await loadAndRenderDepartments(state.industryId);
    await syncContextToBackend();
    await loadWorkspace();
  } catch (_err) {
    // Fallback if server is still warming up
  }

  document.querySelectorAll(".lang-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      state.lang = btn.dataset.lang === "en" ? "en" : "de";
      applyStaticLanguage();
      const sRes = await fetchIndustries(state.searchQuery);
      renderIndustryResults(sRes);
      await loadAndRenderDepartments(state.industryId);
      try {
        await syncContextToBackend();
        await loadWorkspace();
      } catch (_err) {
        // Keep UI responsive
      }
    });
  });

  document.getElementById("btn-go-setup")?.addEventListener("click", async () => {
    const sRes = await fetchIndustries(state.searchQuery);
    renderIndustryResults(sRes);
    await loadAndRenderDepartments(state.industryId);
    showScreen("screen-setup", t().transitionDefault);
  });

  document.getElementById("btn-shortcut-hub")?.addEventListener("click", async () => {
    try {
      await syncContextToBackend();
      await loadWorkspace();
      showScreen("screen-hub", t().transitionHub);
    } catch (err) {
      notify(String(err.message || err));
    }
  });

  document.getElementById("btn-back-welcome")?.addEventListener("click", () => {
    showScreen("screen-welcome", t().transitionDefault);
  });

  const searchInput = document.getElementById("industry-search-input");
  if (searchInput) {
    searchInput.addEventListener("input", async (e) => {
      state.searchQuery = e.target.value || "";
      const payload = await fetchIndustries(state.searchQuery);
      renderIndustryResults(payload);
    });
  }

  document.getElementById("btn-enter-hub")?.addEventListener("click", async () => {
    const input = document.getElementById("company-name-input");
    state.companyName = input ? input.value.trim() : "";
    try {
      await syncContextToBackend();
      await loadWorkspace();
      showScreen("screen-hub", t().transitionHub);
      notify(t().contextUpdated);
    } catch (err) {
      notify(String(err.message || err));
    }
  });

  document.getElementById("btn-change-context")?.addEventListener("click", async () => {
    const sRes = await fetchIndustries(state.searchQuery);
    renderIndustryResults(sRes);
    await loadAndRenderDepartments(state.industryId);
    showScreen("screen-setup", t().transitionDefault);
  });

  document.getElementById("btn-ws-switch-dept")?.addEventListener("click", async () => {
    const sRes = await fetchIndustries(state.searchQuery);
    renderIndustryResults(sRes);
    await loadAndRenderDepartments(state.industryId);
    showScreen("screen-setup", t().transitionDefault);
  });

  document.getElementById("btn-back-hub")?.addEventListener("click", () => {
    state.activeModule = null;
    showScreen("screen-hub", t().transitionHub);
  });

  document.getElementById("csv-file-input")?.addEventListener("change", async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const fd = new FormData();
    fd.append("file", file);
    try {
      const res = await fetch("/api/upload-csv", { method: "POST", body: fd });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || t().csvError);
      await loadWorkspace();
      notify(t().csvLoaded(data.row_count ?? 0, data.dataset_name ?? file.name));
    } catch (err) {
      notify(String(err.message || t().csvError));
    } finally {
      e.target.value = "";
    }
  });
});
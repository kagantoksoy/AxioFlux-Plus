/* ==========================================================================
   AxioFlux+ — Bilingual Plotly Chart Renderer (DE / EN Only)
   ========================================================================== */

const AxioFluxCharts = (() => {
  const PALETTE = {
    crimson: "#b8292f",
    crimsonSoft: "rgba(184, 41, 47, 0.14)",
    turquoise: "#0f766e",
    turquoiseSoft: "rgba(15, 118, 110, 0.14)",
    emerald: "#134e3a",
    ochre: "#9a6b1f",
    slate: "#3c4b52",
    grid: "rgba(23, 33, 36, 0.09)",
    paper: "rgba(0, 0, 0, 0)",
    plotBg: "rgba(255, 252, 246, 0.62)",
  };

  function resolveDict(lang = "de") {
    if (typeof getDict === "function") {
      return getDict(lang);
    }
    const store = window.AXIOFLUX_I18N || {};
    return store[lang] || store.de || {};
  }

  function baseLayout(lang = "de", extra = {}) {
    const dict = resolveDict(lang);
    const merged = Object.assign(
      {
        paper_bgcolor: PALETTE.paper,
        plot_bgcolor: PALETTE.plotBg,
        font: {
          family: "Inter, Segoe UI, Roboto, sans-serif",
          size: 12,
          color: "#172124",
        },
        margin: { t: 28, r: 30, b: 56, l: 72 },
        hovermode: "closest",
        legend: {
          orientation: "h",
          y: -0.22,
          x: 0,
          font: { size: 11.5 },
        },
        xaxis: {
          gridcolor: PALETTE.grid,
          zerolinecolor: PALETTE.grid,
        },
        yaxis: {
          gridcolor: PALETTE.grid,
          zerolinecolor: PALETTE.grid,
        },
      },
      extra
    );
    delete merged._dict;
    void dict;
    return merged;
  }

  function renderPlot(containerId, traces, layout) {
    const el = document.getElementById(containerId);
    if (!el || typeof Plotly === "undefined") return;
    Plotly.react(el, traces, layout, {
      responsive: true,
      displaylogo: false,
      modeBarButtonsToRemove: ["lasso2d", "select2d"],
    });
  }

  function resizeAllVisible() {
    if (typeof Plotly === "undefined") return;
    document
      .querySelectorAll(".stage-screen.is-active .chart-box")
      .forEach((box) => {
        if (box && box.offsetParent !== null) {
          try {
            Plotly.Plots.resize(box);
          } catch (_err) {
            // Ignore resize errors when hidden
          }
        }
      });
  }

  function renderCostBarChart(containerId, costLines = [], lang = "de") {
    const isDe = lang === "de";
    const labels = costLines.map((c) => (isDe ? c.name_de : c.name_en));
    const amounts = costLines.map((c) => Number(c.monthly_amount ?? c.amount ?? 0));
    const colors = costLines.map((c) => {
      if (c.flow_type === "purchase_cost" || c.flow_type === "direct_delivery") {
        return PALETTE.crimson;
      }
      if (c.driver === "fixed") return PALETTE.ochre;
      if (c.driver === "semi_fixed") return PALETTE.emerald;
      return PALETTE.turquoise;
    });

    const traces = [
      {
        type: "bar",
        name: isDe ? "Monatliche Kosten (EUR)" : "Monthly Cost (EUR)",
        x: labels,
        y: amounts,
        marker: { color: colors, cornerradius: 5 },
      },
    ];

    const layout = baseLayout(lang, {
      margin: { t: 24, r: 24, b: 96, l: 78 },
      showlegend: false,
      xaxis: { tickangle: -16, gridcolor: PALETTE.grid },
      yaxis: { title: "EUR (€)", gridcolor: PALETTE.grid },
    });
    renderPlot(containerId, traces, layout);
  }

  function renderFinanceStructureChart(containerId, finance = {}, lang = "de") {
    const isDe = lang === "de";
    const labels = isDe
      ? [
          "Forderungen (AR)",
          "Verbindlichkeiten (AP)",
          "Kreditbestand",
          "Bestandswert",
          "Kassenbestand",
          "Net Working Capital",
        ]
      : [
          "Receivables (AR)",
          "Payables (AP)",
          "Loan Debt",
          "Inventory",
          "Cash on Hand",
          "Net Working Capital",
        ];

    const values = [
      Number(finance.receivables || 0),
      Number(finance.payables || 0),
      Number(finance.loans_total || finance.loans || 0),
      Number(finance.inventory_value || 0),
      Number(finance.cash_on_hand || 0),
      Number(finance.net_working_capital || 0),
    ];

    const colors = [
      PALETTE.turquoise,
      PALETTE.crimson,
      PALETTE.ochre,
      PALETTE.emerald,
      "#1d6f8a",
      PALETTE.slate,
    ];

    const traces = [
      {
        type: "bar",
        x: labels,
        y: values,
        marker: { color: colors, cornerradius: 6 },
      },
    ];

    const layout = baseLayout(lang, {
      margin: { t: 24, r: 24, b: 78, l: 78 },
      showlegend: false,
      xaxis: { tickangle: -12, gridcolor: PALETTE.grid },
      yaxis: { title: "EUR (€)", gridcolor: PALETTE.grid },
    });
    renderPlot(containerId, traces, layout);
  }

  function renderPricingCurve(data, lang = "de", containerId = "plot-curve-main") {
    const isDe = lang === "de";
    const prices = data.price_grid || [];
    const profits = data.profit_grid || [];
    const demands = data.demand_grid || [];

    const traces = [
      {
        type: "scatter",
        mode: "lines+markers",
        name: isDe ? "Monatsgewinn (EUR)" : "Monthly Profit (EUR)",
        x: prices,
        y: profits,
        line: { color: PALETTE.crimson, width: 3 },
        marker: { size: 5, color: PALETTE.crimson },
        yaxis: "y1",
      },
      {
        type: "scatter",
        mode: "lines",
        name: isDe ? "Nachfrage / Einheiten" : "Demand / Units",
        x: prices,
        y: demands,
        line: { color: PALETTE.turquoise, width: 2.3, dash: "dot" },
        yaxis: "y2",
      },
    ];

    if (data.optimal_price !== undefined && data.optimal_profit !== undefined) {
      traces.push({
        type: "scatter",
        mode: "markers",
        name: isDe ? "Optimalpreis" : "Optimal Price",
        x: [data.optimal_price],
        y: [data.optimal_profit],
        marker: { color: PALETTE.ochre, size: 11, symbol: "diamond" },
        yaxis: "y1",
      });
    }

    if (data.candidate_price !== undefined && data.candidate_profit !== undefined) {
      traces.push({
        type: "scatter",
        mode: "markers",
        name: isDe ? "Kandidatenpreis" : "Candidate Price",
        x: [data.candidate_price],
        y: [data.candidate_profit],
        marker: { color: "#172124", size: 10, symbol: "circle" },
        yaxis: "y1",
      });
    }

    const layout = baseLayout(lang, {
      xaxis: { title: isDe ? "Preis (EUR)" : "Price (EUR)", gridcolor: PALETTE.grid },
      yaxis: { title: isDe ? "Gewinn (EUR)" : "Profit (EUR)", gridcolor: PALETTE.grid },
      yaxis2: {
        title: isDe ? "Einheiten" : "Units",
        overlaying: "y",
        side: "right",
        showgrid: false,
      },
    });
    renderPlot(containerId, traces, layout);
  }

  function renderWtpCorridor(data, lang = "de", containerId = "plot-curve-main") {
    const isDe = lang === "de";
    const traces = [
      {
        type: "scatter",
        mode: "lines+markers",
        name: isDe ? "Kaufakzeptanz (%)" : "WTP Acceptance (%)",
        x: data.wtp_prices || [],
        y: data.wtp_acceptance_pct || [],
        line: { color: PALETTE.turquoise, width: 3 },
        marker: { color: PALETTE.crimson, size: 7 },
        fill: "tozeroy",
        fillcolor: PALETTE.turquoiseSoft,
      },
    ];

    const layout = baseLayout(lang, {
      xaxis: { title: isDe ? "Preispunkt (EUR)" : "Price Point (EUR)", gridcolor: PALETTE.grid },
      yaxis: {
        title: isDe ? "Akzeptanz (%)" : "Acceptance (%)",
        range: [0, 105],
        gridcolor: PALETTE.grid,
      },
    });
    renderPlot(containerId, traces, layout);
  }

  function renderClientSegmentsChart(containerId, segments = [], lang = "de") {
    const isDe = lang === "de";
    const labels = segments.map((s) => (isDe ? s.name_de : s.name_en));
    const shares = segments.map((s) => Number(s.revenue_share_pct ?? s.share_pct ?? 0));
    const margins = segments.map((s) => Number(s.gross_margin_pct ?? s.margin_pct ?? 0));

    const traces = [
      {
        type: "bar",
        name: isDe ? "Umsatzanteil (%)" : "Revenue Share (%)",
        x: labels,
        y: shares,
        marker: { color: PALETTE.turquoise, cornerradius: 5 },
      },
      {
        type: "bar",
        name: isDe ? "Bruttomarge (%)" : "Gross Margin (%)",
        x: labels,
        y: margins,
        marker: { color: PALETTE.crimson, cornerradius: 5 },
      },
    ];

    const layout = baseLayout(lang, {
      barmode: "group",
      yaxis: { title: "%", gridcolor: PALETTE.grid },
    });
    renderPlot(containerId, traces, layout);
  }

  function renderScenarioComparison(containerId, simData = {}, lang = "de") {
    const isDe = lang === "de";
    const labels = isDe ? ["Basiswert", "Simulationswert"] : ["Baseline", "Simulated"];
    const baseVal = Number(simData.base_primary_val ?? simData.base_metric ?? 0);
    const simVal = Number(simData.sim_primary_val ?? simData.sim_metric ?? 0);
    const deltaVal = Number(simData.primary_delta_eur ?? simData.delta_eur ?? simVal - baseVal);

    const traces = [
      {
        type: "bar",
        x: labels,
        y: [baseVal, simVal],
        marker: {
          color: [PALETTE.turquoise, deltaVal >= 0 ? PALETTE.emerald : PALETTE.crimson],
          cornerradius: 6,
        },
        width: 0.44,
      },
    ];

    const layout = baseLayout(lang, {
      showlegend: false,
      yaxis: { title: "EUR (€)", gridcolor: PALETTE.grid },
    });
    renderPlot(containerId, traces, layout);
  }

  function renderMonteCarloHistogram(containerId, mcData = {}, lang = "de") {
    const isDe = lang === "de";
    const traces = [
      {
        type: "bar",
        name: isDe ? "Simulationspfade" : "Simulation Runs",
        x: mcData.mc_hist_x || mcData.histogram_x || [],
        y: mcData.mc_hist_y || mcData.histogram_y || [],
        marker: { color: PALETTE.crimson, cornerradius: 3 },
      },
    ];

    const layout = baseLayout(lang, {
      showlegend: false,
      xaxis: { title: "EUR (€)", gridcolor: PALETTE.grid },
      yaxis: { title: isDe ? "Häufigkeit" : "Frequency", gridcolor: PALETTE.grid },
    });
    renderPlot(containerId, traces, layout);
  }

  return {
    resizeAllVisible,
    renderCostBarChart,
    renderFinanceStructureChart,
    renderPricingCurve,
    renderWtpCorridor,
    renderClientSegmentsChart,
    renderScenarioComparison,
    renderMonteCarloHistogram,
  };
})();
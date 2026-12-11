# AxioFlux+

> **Business Intelligence & Financial Analysis Engine** — Interactive analytical modules for cost structure, credit & receivables/payables, demand & pricing curves, customer segments, break-even analysis, ABC/XYZ classification, cash flow dynamics, and scenario / Monte Carlo simulation, with full **English (EN)** and **German (DE)** UI support.

---

## Overview

**AxioFlux+** is a Python-backed analytical and visualization workbench designed to turn operational and financial figures into structured decision insights. It combines deterministic financial/operational modeling, narrative commentary generation, and interactive browser/desktop visualizations in a single local workflow.

### Key Capabilities

* **Multi-Module Analytical Engine:** Dedicated calculations across core operational and financial dimensions (core/analytics_engine.py, core/models.py, core/narrative_engine.py).
* **Automated Narrative Commentary:** Context-aware analytical notes summarizing cost drivers, credit balance, customer segments, pricing corridors, and scenario outcomes.
* **Interactive Data Visualizations:** Chart rendering for cost bars, financial structure, demand/pricing curves, WTP corridors, customer segments, scenario comparisons, and Monte Carlo distributions (ui/charts.js).
* **Bilingual Interface (EN / DE):** Switchable English and German labels, copy, and analytical text (ui/i18n.js).
* **Local Web & Desktop Launcher:** Runs a local backend server (server.py) with desktop window support (desktop_app.py), icon generation (icon_builder.py), and quick launch via Launch_AxioFlux.bat.

---

## Analytical Modules

1. **Cost & Purchasing Analysis:** Breaks down cost lines and monthly revenue context.
2. **Credit & Receivables / Payables (AR/AP):** Evaluates credit exposure and financial balance indicators.
3. **Demand Curves & Pricing / WTP:** Models price-demand relationships and willingness-to-pay corridors.
4. **Customer Segments:** Analyzes customer segment structure and contributions.
5. **Break-Even Analysis:** Examines profitability thresholds and operating leverage.
6. **ABC / XYZ Classification:** Categorizes items/lines by value and demand/variability behavior.
7. **Cash Flow Dynamics:** Tracks cash inflows, outflows, and liquidity trajectory.
8. **Scenario & Monte Carlo Simulation:** Compares alternative scenarios and probabilistic outcome distributions.

---

## Project Structure

`	ext
AxioFlux+/
├── core/
│   ├── __init__.py
│   ├── analytics_engine.py
│   ├── models.py
│   └── narrative_engine.py
├── ui/
│   ├── index.html
│   ├── app.js
│   ├── charts.js
│   ├── i18n.js
│   ├── styles.css
│   └── axioflux.ico
├── desktop_app.py
├── icon_builder.py
├── install_desktop_app.py
├── server.py
├── Launch_AxioFlux.bat
├── requirements.txt
└── .gitignore
`

---

## Getting Started

### Prerequisites

* **Python 3.10+** (tested with Python 3.13)
* Dependencies listed in 
equirements.txt

### Installation

`ash
git clone [https://github.com/kagantoksoy/AxioFlux-Plus.git](https://github.com/kagantoksoy/AxioFlux-Plus.git)
cd AxioFlux-Plus
pip install -r requirements.txt
`

### Running the Application

* **Windows Quick Launch:** Double-click Launch_AxioFlux.bat or run it from PowerShell:
  `powershell
  .\Launch_AxioFlux.bat
  `
* **Server Mode:**
  `ash
  python server.py
  `
* **Desktop Mode:**
  `ash
  python desktop_app.py
  `

---

## Notes & Status

* Built as an applied business intelligence and quantitative decision-support project.
* Local runtime artifacts (__pycache__/, 
untime.log, virtual environments) are excluded via .gitignore.
